// K-07 / Cyberpunk Fix Lab — main orchestrator.
// Renders the 3D scene through the HDR post pipeline, builds before/after split frames
// on a 2D snapshot canvas, and drives the DOM motion-graphics overlay deterministically.
import * as THREE from 'three';
import { World } from './core.js';
import { PostPipeline } from './post.js';
import {
  FPS, W as CW, H as CH, INTRO, FIX_DUR, FIX_COUNT, FIX_END, OUTRO_START, OUTRO_SPLIT_IN, OUTRO_SPLIT_OUT, OUTRO_CTA,
  TOTAL, NFRAMES, FIXES, editStateAt, clamp01, easeInOutCubic, easeOutCubic,
} from './timeline.mjs';

const glCanvas = document.getElementById('gl');
const snapCanvas = document.getElementById('snap');
const snapCtx = snapCanvas.getContext('2d');
const uiEl = document.getElementById('ui');

const TUNE = {
  rawExposure: 0.96, exposure: 0.93, flatExposure: 1.1,
  bloomAmt: 0.4, bloomThreshold: 1.02,
  grainAmt: 0.044, vigAmt: 0.31, caaAmt: 0.013,
};
window.CP = { ready: false, frames: NFRAMES, fps: FPS, total: TOTAL, tune: TUNE };

function boot() {
  // Load with the FontFace API directly: CSS-declared faces fail to load in chrome-headless-shell.
  const fonts = [
    ['Anton', '/fonts/Anton-Regular.ttf', { weight: '400' }],
    ['Barlow Condensed', '/fonts/BarlowCondensed-Black.ttf', { weight: '900' }],
    ['Barlow Condensed', '/fonts/BarlowCondensed-Bold.ttf', { weight: '700' }],
    ['Barlow Condensed', '/fonts/BarlowCondensed-Medium.ttf', { weight: '500' }],
    ['IBM Plex Mono', '/fonts/IBMPlexMono-Medium.ttf', { weight: '500' }],
  ];
  let chain = Promise.resolve();
  for (const [family, url, desc] of fonts) {
    chain = chain.then(() => new FontFace(family, `url(${url})`, desc).load().then((face) => { document.fonts.add(face); console.log('[cp] font ok ' + family + ' ' + desc.weight); }).catch((e) => console.log('[cp] font FAIL ' + family + ' :: ' + e)));
  }
  return chain.then(() => document.fonts.ready);
}

boot().then(() => {
  const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: false, alpha: false, stencil: false, depth: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1);
  renderer.setSize(CW, CH, false);
  renderer.toneMapping = THREE.NoToneMapping;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.shadowMap.enabled = true;

  const world = new World(renderer, CW, CH);
  const RENDER_SCALE = 1.0; // 1080x1920 native scene raster -> 1080x1920 composite (detail pass: no upscale)
  const post = new PostPipeline(renderer, CW, CH, RENDER_SCALE);
  window.CP.world = world; window.CP.renderer = renderer; window.CP.post = post;

  // ------------------------------------------------------------------ render passes
  function flagsFor(stage, t, frame, isBefore, st) {
    const f = {
      filmic: false, bloom: false, dof: false, grade: false, ca: false, grain: false, vig: false,
      exposure: TUNE.rawExposure, bloomAmt: TUNE.bloomAmt, bloomThreshold: TUNE.bloomThreshold,
      time: t, seed: (frame % 997) * 0.731 + 1.13, focus: world.focus, flash: 0,
      grainAmt: TUNE.grainAmt, vigAmt: TUNE.vigAmt, caaAmt: TUNE.caaAmt,
    };
    if (stage < 1) return f;
    f.filmic = true; f.exposure = stage <= 2 ? TUNE.flatExposure : TUNE.exposure;
    if (stage >= 2) f.bloom = true;
    if (stage >= 7) f.dof = true;
    if (stage >= 8) f.grade = true;
    if (stage >= 9) f.ca = true;
    if (stage >= 10) { f.grain = true; f.vig = true; }
    if (!isBefore) {
      if (st.phase === 'fix' && st.stage >= 1) f.flash = Math.max(0, 1 - st.local / 0.22) * (st.fixIndex === 0 ? 0.18 : 0.09);
      else if (st.phase === 'outro') f.flash = 0.08 * Math.max(0, 1 - st.outro / 0.22);
    }
    return f;
  }

  function drawStage(stage, t, frame, isBefore, st) {
    world.setStage(stage);
    world.update(t, stage, frame);
    if (stage >= 4) {
      world.renderReflection(renderer, post.reflectionRT);
      world.U.uReflection.value = post.reflectionRT.texture;
    } else {
      world.U.uReflection.value = null;
    }
    renderer.setRenderTarget(post.sceneRT);
    renderer.clear();
    renderer.render(world.scene, world.camera);
    renderer.setRenderTarget(null);
    post.finish(flagsFor(stage, t, frame, isBefore, st));
  }

  // ------------------------------------------------------------------ UI helpers
  const $ = (id) => document.getElementById(id);
  const els = {};
  ['introTop', 'intro', 'hud', 'fixHead', 'outHead', 'caption', 'splitChrome', 'flash', 'inKick', 'inLine1', 'inLine2', 'inLine3', 'inSub',
    'fixNum', 'fixOf', 'fixChip', 'fixKickTxt', 'fixTitle', 'fixSub', 'fixKick', 'brand', 'introChip',
    'outKick', 'outT1', 'outT2', 'outSub', 'outPill', 'outCredit', 'capHook', 'capSpec',
    'divider', 'vsKnob', 'tagBefore', 'tagAfter', 'tagFull', 'tagBeforeTxt', 'tagAfterTxt', 'tagFullTxt',
  ].forEach(id => { els[id] = $(id); });
  const ticks = Array.from(document.querySelectorAll('#ticks i'));
  const txtCache = new Map();
  function setText(key, val) { if (txtCache.get(key) !== val) { txtCache.set(key, val); els[key].textContent = val; } }
  function setHTML(key, val) { if (txtCache.get(key) !== val) { txtCache.set(key, val); els[key].innerHTML = val; } }
  const dispCache = new Map();
  function show(key, on, displayVal = '') {
    const v = on ? displayVal : 'none';
    if (dispCache.get(key) !== v) { dispCache.set(key, v); els[key].style.display = v; }
  }
  function showEl(el, cacheKey, on, displayVal = '') {
    const v = on ? displayVal : 'none';
    if (dispCache.get(cacheKey) !== v) { dispCache.set(cacheKey, v); el.style.display = v; }
  }

  const measureCtx = document.createElement('canvas').getContext('2d');
  const fitCache = new Map();
  function fitSize(text, family, weight, base, maxW) {
    const key = `${family}|${weight}|${base}|${maxW}|${text}`;
    if (fitCache.has(key)) return fitCache.get(key);
    measureCtx.font = `${weight} 100px "${family}"`;
    const w = measureCtx.measureText(text).width || 1;
    const size = Math.min(base, Math.floor((100 * maxW) / w));
    fitCache.set(key, size);
    return size;
  }

  const eo3 = (x) => 1 - Math.pow(1 - clamp01(x), 3);
  const eo5 = (x) => 1 - Math.pow(1 - clamp01(x), 5);
  const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  const beatPulse = (beat, k = 0.02) => 1 + k * Math.exp(-((beat - Math.floor(beat)) * 9));
  const pad2 = (n) => String(n).padStart(2, '0');
  const dash = (s) => s.replace(/-/g, '–');

  function setTicks(fi, fillCur, outro) {
    for (let i = 0; i < 10; i++) {
      let fill = 0;
      if (outro) fill = 1; else if (i < fi) fill = 1; else if (i === fi) fill = clamp01(fillCur);
      const p = (fill * 100).toFixed(1);
      const bg = fill >= 0.999 ? '#f2ff3a' : `linear-gradient(90deg, #f2ff3a ${p}%, rgba(244,239,228,.22) ${p}%)`;
      if (ticks[i]._bg !== bg) { ticks[i]._bg = bg; ticks[i].style.background = bg; }
      if (i === fi && !outro) { if (ticks[i]._sh !== 'on') { ticks[i]._sh = 'on'; ticks[i].style.boxShadow = '0 0 14px rgba(242,255,58,.55)'; } }
      else if (ticks[i]._sh !== 'off') { ticks[i]._sh = 'off'; ticks[i].style.boxShadow = ''; }
    }
  }

  let curFixKey = null, curOutKey = null, curCapKey = null;
  function setFixTexts(fi) {
    const fix = FIXES[fi]; const key = 'f' + fi;
    if (curFixKey === key) return; curFixKey = key;
    setText('fixKickTxt', `FIX ${pad2(fix.n)} · ${fix.chip}`);
    setText('fixTitle', fix.name);
    els.fixTitle.style.fontSize = fitSize(fix.name, 'Anton', 400, 122, 972) + 'px';
    setText('fixSub', fix.sub);
    els.fixSub.style.fontSize = fitSize(fix.sub, 'Barlow Condensed', 500, 43, 972) + 'px';
    curCapKey = key + 'cap';
    setText('capHook', fix.hook);
    setText('capSpec', fix.spec);
    els.capSpec.style.fontSize = fitSize(fix.spec, 'IBM Plex Mono', 500, 23, 836) + 'px';
  }
  function setCaption(key, hook, spec) {
    if (curCapKey === key) return; curCapKey = key;
    setText('capHook', hook); setText('capSpec', spec);
    els.capSpec.style.fontSize = fitSize(spec, 'IBM Plex Mono', 500, 23, 836) + 'px';
  }
  function setOutTexts(sub) {
    const key = 'o_' + sub;
    if (curOutKey === key) return; curOutKey = key;
    let kick, t1, t2, subT, pill = false, credit = false;
    if (sub === 'cta') {
      kick = '100% PROCEDURAL · THREE.JS'; t1 = 'BUILT IN CODE<span class="y">.</span>'; t2 = 'ZERO ASSETS. ZERO SHORTCUTS.';
      subT = 'One scene. Ten fixes. Every pixel rendered from code.'; pill = true; credit = true;
      setCaption('o_cta', 'Like this breakdown? Follow for the next build.', 'Code + music credit in the description · K-07 // CYBERPUNK FIX LAB');
    } else if (sub === 'split' || sub === 'wipe') {
      kick = 'RAW CLAY  //  FINAL MASTER'; t1 = 'SAME SCENE<span class="y">?!</span>'; t2 = 'ONE SHOT · ZERO ASSETS';
      subT = 'Left is raw clay. Right is the final frame.';
      setCaption('o_split', 'Left: raw clay. Right: all ten fixes.', 'Same camera, same geometry, same frame — only the render pipeline differs.');
    } else {
      kick = '10 FIXES LATER'; t1 = 'SAME CAMERA<span class="y">.</span>'; t2 = 'SAME SCENE. SAME CODE.';
      subT = 'Only the rendering changed.';
      setCaption('o_title', 'Ten passes. One alley. No assets.', 'PBR textures · bloom · lights · wet reflections · fog · rain · DOF · grade · CA · grain');
    }
    setText('outKick', kick); setHTML('outT1', t1); setText('outT2', t2); setText('outSub', subT);
    const plain1 = t1.replace(/<[^>]+>/g, '');
    els.outT1.style.fontSize = fitSize(plain1, 'Anton', 400, 152, 972) + 'px';
    els.outT2.style.fontSize = fitSize(t2, 'Barlow Condensed', 900, 64, 972) + 'px';
    els.outSub.style.fontSize = fitSize(subT, 'Barlow Condensed', 500, 44, 972) + 'px';
    show('outPill', pill, 'inline-block'); show('outCredit', credit, 'block');
  }

  function setSplitChrome(opts) {
    // opts: { split, beat, kind: 'fix'|'outro'|'none', wipe, beforeTxt, afterTxt, fullTxt, fullOn, pop, tagBig }
    const { split = 0, beat = 0, kind = 'none', wipe = 0, beforeTxt = '', afterTxt = '', fullTxt = '', fullPop = 0, pop = 0, tagBig = false } = opts;
    const dividerOn = kind !== 'none' && split > 0.001;
    show('divider', dividerOn); show('vsKnob', dividerOn);
    if (dividerOn) {
      const leftPct = (split * 100).toFixed(3) + '%';
      if (els.divider._l !== leftPct) { els.divider._l = leftPct; els.divider.style.left = leftPct; els.vsKnob.style.left = leftPct; }
      els.vsKnob.style.transform = `scale(${(1 + 0.07 * pop).toFixed(3)}) rotate(${(Math.sin(beat * Math.PI) * 3).toFixed(1)}deg)`;
    }
    const tagsOn = kind !== 'none' && split > 0.015 && wipe === 0;
    show('tagBefore', tagsOn, 'inline-flex'); show('tagAfter', tagsOn, 'inline-flex');
    const fullOn = kind !== 'none' && split <= 0.001 && fullPop > 0.001;
    show('tagFull', fullOn, 'inline-flex');
    if (tagsOn) {
      setText('tagBeforeTxt', beforeTxt); setText('tagAfterTxt', afterTxt);
      els.tagBefore.className = 'sideTag before' + (tagBig ? ' big' : ''); els.tagAfter.className = 'sideTag after' + (tagBig ? ' big' : '');
    }
    if (fullOn) {
      setText('tagFullTxt', fullTxt);
      const e = eo3(fullPop);
      els.tagFull.style.opacity = clamp01(fullPop * 3).toFixed(3);
      els.tagFull.style.transform = `scale(${(0.86 + 0.14 * e).toFixed(3)})`;
      els.tagFull.style.transformOrigin = '0% 50%';
    }
  }

  function applyUI(st, t) {
    const flashEl = els.flash;
    if (st.phase === 'intro') {
      show('introTop', true, 'flex'); show('intro', true); show('hud', false); show('fixHead', false); show('outHead', false);
      show('caption', false); show('splitChrome', false); show('flash', true, 'block');
      setSplitChrome({ kind: 'none' });
      // staggered slam-in
      const a = (d, dur = 0.26) => eo3(clamp01((t - d) / dur));
      const e1 = a(0.04), e2 = a(0.08), e3 = a(0.15), e4 = a(0.21), e5 = a(0.34);
      els.inKick.style.opacity = clamp01((t - 0.01) / 0.14).toFixed(3);
      els.inKick.style.transform = `translateY(${((1 - e1) * 26).toFixed(1)}px)`;
      els.inLine1.style.opacity = clamp01((t - 0.04) / 0.10).toFixed(3);
      els.inLine1.style.transform = `translateY(${((1 - e2) * 64).toFixed(1)}px) scale(${(1.16 - 0.16 * e2).toFixed(3)})`;
      els.inLine1.style.transformOrigin = '0% 100%';
      els.inLine2.style.opacity = clamp01((t - 0.12) / 0.10).toFixed(3);
      els.inLine2.style.transform = `translateX(${((1 - e3) * -46).toFixed(1)}px)`;
      els.inLine3.style.opacity = clamp01((t - 0.18) / 0.10).toFixed(3);
      els.inLine3.style.transform = `translateY(${((1 - e4) * 70).toFixed(1)}px) scale(${(1.18 - 0.18 * e4).toFixed(3)})`;
      els.inLine3.style.transformOrigin = '10% 80%';
      els.inSub.style.opacity = clamp01((t - 0.3) / 0.14).toFixed(3);
      els.inSub.style.transform = `translateY(${((1 - e5) * 20).toFixed(1)}px)`;
      // final push on the last half-beat before the drop
      const pre = clamp01((t - (INTRO - 0.5 * 0.3871)) / (0.5 * 0.3871));
      els.intro.style.transform = `scale(${(1 + 0.035 * pre * pre).toFixed(4)})`;
      const beat = t / 0.3871;
      els.inLine3.style.filter = 'none';
      const bp = 1 + 0.018 * Math.exp(-((beat - Math.floor(beat)) * 9));
      els.inLine3.style.marginTop = ((-10) + 0).toString() + 'px';
      void bp;
      flashEl.style.opacity = (pre > 0.7 ? (pre - 0.7) * 0.25 : 0).toFixed(3);
      return;
    }

    if (st.phase === 'fix') {
      const fi = st.fixIndex, fix = st.fix, lt = st.local, beat = st.beat;
      show('introTop', false); show('intro', false); show('hud', true, 'block'); show('fixHead', true, 'block');
      show('outHead', false); show('caption', true, 'block'); show('splitChrome', true, 'block'); show('flash', true, 'block');
      setFixTexts(fi);
      setText('fixNum', `FIX ${pad2(fix.n)}`); setText('fixOf', '/ 10'); setText('fixChip', fix.chip);
      setTicks(fi, beat / 12, false);

      const e = eo5(clamp01(lt / 0.32));
      const p = beatPulse(beat, 0.014);
      els.fixHead.style.opacity = clamp01(lt / 0.07).toFixed(3);
      els.fixHead.style.transform = `translateX(${((1 - e) * -64).toFixed(1)}px) scale(${((1.055 - 0.055 * e) * p).toFixed(4)})`;
      els.fixKick.style.opacity = clamp01((lt - 0.02) / 0.12).toFixed(3);
      els.fixTitle.style.opacity = clamp01((lt - 0.04) / 0.10).toFixed(3);
      els.fixTitle.style.transform = `translateX(${((1 - e) * -36).toFixed(1)}px)`;
      els.fixSub.style.opacity = clamp01((lt - 0.1) / 0.14).toFixed(3);

      const ce = eo3(clamp01(lt / 0.3));
      els.caption.style.opacity = clamp01(lt / 0.12).toFixed(3);
      els.caption.style.transform = `translateY(${((1 - ce) * 22).toFixed(1)}px)`;

      // split labels
      const beforeTxt = fi === 0 ? 'BEFORE · RAW CLAY' : fi === 1 ? 'BEFORE · FIX 01 ON' : `BEFORE · FIXES 01–${pad2(fi)}`;
      const afterTxt = fi === 0 ? 'AFTER · FIX 01 ON' : `AFTER · FIXES 01–${pad2(fix.n)}`;
      const fullPop = st.wipe === 2 ? clamp01((beat - 9) / 0.3) : 0;
      setSplitChrome({
        kind: 'fix', split: st.split, beat, wipe: st.wipe, pop: 1 - Math.exp(-((beat - Math.floor(beat)) * 9)),
        beforeTxt, afterTxt, fullTxt: fi === 0 ? 'FULL FRAME · FIX 01 ON' : `FULL FRAME · FIXES 01–${pad2(fix.n)} ON`, fullPop, tagBig: false,
      });
      // tags pop in just after the fix starts
      if (st.wipe === 0) {
        const te = eo3(clamp01((lt - 0.04) / 0.24));
        els.tagBefore.style.opacity = clamp01((lt - 0.04) / 0.1).toFixed(3);
        els.tagBefore.style.transform = `translateY(${((1 - te) * 16).toFixed(1)}px)`;
        els.tagAfter.style.opacity = clamp01((lt - 0.1) / 0.1).toFixed(3);
        els.tagAfter.style.transform = `translateY(${((1 - eo3(clamp01((lt - 0.1) / 0.24))) * 16).toFixed(1)}px)`;
      }
      flashEl.style.opacity = (Math.max(0, 1 - lt / 0.22) * (fi === 0 ? 0.22 : 0.14)).toFixed(3);
      return;
    }

    // ---------------------------------------------------------------- outro
    const ot = st.outro, sub = st.sub || 'title';
    show('introTop', false); show('intro', false); show('hud', true, 'block'); show('fixHead', false);
    show('outHead', true, 'block'); show('caption', true, 'block'); show('splitChrome', true, 'block'); show('flash', true, 'block');
    setOutTexts(sub);
    setText('fixNum', 'FIX 10'); setText('fixOf', '/ 10'); setText('fixChip', 'FINAL MASTER');
    setTicks(9, 1, true);

    let subStart = 0;
    if (sub === 'split') subStart = OUTRO_SPLIT_IN; else if (sub === 'wipe') subStart = OUTRO_SPLIT_OUT; else if (sub === 'cta') subStart = OUTRO_CTA;
    const local = Math.max(0, ot - subStart);
    const beat = sub === 'split' ? st.beat : (ot / 0.3871);
    const e = eo5(clamp01(local / 0.34));
    const p = beatPulse(beat, 0.012);
    els.outHead.style.opacity = clamp01(local / 0.08).toFixed(3);
    els.outHead.style.transform = `translateX(${((1 - e) * -56).toFixed(1)}px) scale(${((1.05 - 0.05 * e) * p).toFixed(4)})`;
    const ce = eo3(clamp01(local / 0.3));
    els.caption.style.opacity = clamp01(local / 0.12).toFixed(3);
    els.caption.style.transform = `translateY(${((1 - ce) * 20).toFixed(1)}px)`;

    const splitActive = st.split > 0.001;
    const tagsOn = (sub === 'split') && splitActive;
    setSplitChrome({
      kind: (sub === 'split' || sub === 'wipe') ? 'outro' : 'none', split: st.split, beat, wipe: sub === 'wipe' ? 1 : 0,
      pop: 1 - Math.exp(-((beat - Math.floor(beat)) * 9)),
      beforeTxt: 'RAW CLAY · 0 FIXES', afterTxt: 'FINAL · ALL 10 FIXES', fullTxt: '', fullPop: 0, tagBig: true,
    });
    if (tagsOn) {
      const te = eo3(clamp01(local / 0.28));
      els.tagBefore.style.opacity = clamp01(local / 0.12).toFixed(3);
      els.tagBefore.style.transform = `translateY(${((1 - te) * 18).toFixed(1)}px)`;
      els.tagAfter.style.opacity = clamp01((local - 0.08) / 0.12).toFixed(3);
      els.tagAfter.style.transform = `translateY(${((1 - eo3(clamp01((local - 0.08) / 0.28))) * 18).toFixed(1)}px)`;
    }
    const fp = (x) => x >= 0 ? Math.max(0, 1 - x / 0.22) : 0;
    const fl = Math.max(fp(ot), fp(ot - OUTRO_SPLIT_IN), fp(ot - OUTRO_CTA));
    flashEl.style.opacity = (fl * 0.16).toFixed(3);
  }

  // ------------------------------------------------------------------ frame API
  function renderFrame(frame) {
    const f = Math.max(0, Math.min(NFRAMES - 1, Math.round(frame)));
    const t = f / FPS;
    const st = editStateAt(t);
    const after = st.stage;
    const split = st.split;
    uiEl.style.display = 'block';
    if (split > 0.0005) {
      const before = st.phase === 'fix' ? after - 1 : 0;
      drawStage(before, t, f, true, st);
      const wpx = Math.max(1, Math.round(CW * split));
      snapCtx.clearRect(0, 0, CW, CH);
      snapCtx.drawImage(glCanvas, 0, 0, wpx, CH, 0, 0, wpx, CH);
      snapCanvas.style.display = 'block';
    } else {
      snapCanvas.style.display = 'none';
    }
    drawStage(after, t, f, false, st);
    applyUI(st, t);
    return { frame: f, t: +t.toFixed(4), phase: st.phase, stage: after, fix: st.fix ? st.fix.n : 0, split: +split.toFixed(3), sub: st.sub || '', beat: +(st.beat || 0).toFixed(2), focus: +world.focus.toFixed(2) };
  }

  // debug helper: one clean stage without overlay, optional raw/before split
  function debugStage(stage, t = 6.0, split = 0, before = 0) {
    uiEl.style.display = 'none';
    const f = Math.round(t * FPS);
    const st = editStateAt(6.0); // dummy flash-free
    st.phase = 'none'; st.local = 9; st.flash = 0;
    if (split > 0.0005) {
      drawStage(before, t, f, true, st);
      const wpx = Math.max(1, Math.round(CW * split));
      snapCtx.clearRect(0, 0, CW, CH); snapCtx.drawImage(glCanvas, 0, 0, wpx, CH, 0, 0, wpx, CH);
      snapCanvas.style.display = 'block';
    } else snapCanvas.style.display = 'none';
    drawStage(stage, t, f, false, st);
    return { stage, t, split };
  }

  // profiling helper (syncs GL after each phase)
  function bench(frame) {
    const gl = renderer.getContext(); const f = Math.round(frame), t = f / FPS, st = editStateAt(t); const stage = st.stage;
    const now = () => performance.now(); const out = { stage, frame: f }; const px = new Uint8Array(4);
    const sync = () => { renderer.setRenderTarget(null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); };
    let a = now(); world.setStage(stage); world.update(t, stage, f); out.update = Math.round(now() - a);
    a = now(); if (stage >= 4) { world.renderReflection(renderer, post.reflectionRT); world.U.uReflection.value = post.reflectionRT.texture; } else world.U.uReflection.value = null; sync(); out.reflection = Math.round(now() - a);
    a = now(); renderer.setRenderTarget(post.sceneRT); renderer.clear(); renderer.render(world.scene, world.camera); renderer.setRenderTarget(null); gl.readPixels(1, 1, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); out.scene = Math.round(now() - a);
    a = now(); renderer.setRenderTarget(null); post.finish(flagsFor(stage, t, f, false, st)); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); out.post = Math.round(now() - a);
    a = now(); createFrame(); applyUI(st, t); out.ui = Math.round(now() - a);
    out.total = out.update + out.reflection + out.scene + out.post + out.ui;
    return out;
    function createFrame() {}
  }

  window.CP.renderFrame = renderFrame;
  window.CP.bench = bench;
  window.CP.debugStage = debugStage;
  window.CP.applyUI = applyUI;
  window.CP.ready = true;
}).catch((err) => {
  console.error('BOOT ERROR', err);
  window.CP.error = String(err && err.stack || err);
  const pre = document.createElement('pre'); pre.id = 'bootError'; pre.style.cssText = 'position:absolute;z-index:99;top:200px;left:40px;right:40px;color:#ff6b6b;background:#000;padding:20px;font:20px monospace;white-space:pre-wrap;';
  pre.textContent = 'BOOT ERROR\n' + (err && err.stack || err); document.body.appendChild(pre);
});
