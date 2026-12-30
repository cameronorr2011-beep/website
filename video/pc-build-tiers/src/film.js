// Three.js film stage: eight procedural PCs, lighting, camera moves, halo, dust.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { buildPC } from './pcs.js';
import { TIERS } from './tiers.js';
import { radialGlow, mulberry } from './tex.js';
import { initUI } from './ui.js';
import { FONTS } from './fontdata.js';
import { mergeStaticMeshes } from './optimize.js';

const W = 1080, H = 1920;
const TL = window.TIMELINE;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const easeOut = (x) => 1 - Math.pow(1 - clamp(x), 3);
const easeInOut = (x) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(x));
const easeBack = (x, s = 1.7) => { x = clamp(x); return 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2); };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

function main() {
  const canvas = document.getElementById('gl');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1);
  const hiRes = new URLSearchParams(location.search).get('res') === '1080';
  if (hiRes) { renderer.setSize(W, H, false); } else { renderer.setSize(810, 1440, false); canvas.style.width = W + 'px'; canvas.style.height = H + 'px'; }
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(34, W / H, 0.1, 160);
  camera.position.set(16, 4, 7);

  const pmrem = new THREE.PMREMGenerator(renderer);
  const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
  scene.environment = envRT.texture;
  scene.environmentIntensity = 0.5;

  // lights
  const hemi = new THREE.HemisphereLight(0xc4d8ff, 0x1c140c, 0.30);
  scene.add(hemi);
  const key = new THREE.DirectionalLight(0xfff0dc, 1.6); scene.add(key);
  const fill = new THREE.DirectionalLight(0x8fb4ff, 0.48); scene.add(fill);
  const rim = new THREE.PointLight(0xffd84a, 96, 40, 2); scene.add(rim);
  const kick = new THREE.PointLight(0xfff6e8, 24, 26, 2); scene.add(kick);
  const under = new THREE.PointLight(0xffd84a, 22, 20, 2); scene.add(under);

  // halo behind the machine
  const halo = new THREE.Group();
  const haloMatA = new THREE.MeshBasicMaterial({ color: 0xffd84a, transparent: true, opacity: 0.85 });
  const haloMatB = new THREE.MeshBasicMaterial({ color: 0xffd84a, transparent: true, opacity: 0.38 });
  const haloRingA = new THREE.Mesh(new THREE.TorusGeometry(3.05, 0.030, 8, 128), haloMatA);
  const haloRingB = new THREE.Mesh(new THREE.TorusGeometry(3.62, 0.016, 6, 128), haloMatB);
  const haloGlowTex = radialGlow('#ffffff', 0.0);
  const haloGlowMat = new THREE.MeshBasicMaterial({ map: haloGlowTex, transparent: true, opacity: 0.30, blending: THREE.AdditiveBlending, depthWrite: false, color: 0xffd84a });
  const haloGlow = new THREE.Mesh(new THREE.PlaneGeometry(12.5, 12.5), haloGlowMat);
  halo.add(haloGlow, haloRingA, haloRingB);
  halo.renderOrder = -5;
  scene.add(halo);

  // ambient motes
  const motes = makeMotes(90, 5.5, 5.5, 4.5, 0.045, 0.5);
  motes.points.position.set(0, 3.6, 0);
  scene.add(motes.points);

  // build all eight PCs
  const stages = [];
  const allCtx = { fans: [], rgb: [], lcds: [], glows: [], updaters: [] };
  const stageFans = [];
  TIERS.forEach((T, i) => {
    const stage = new THREE.Group();
    const ctx = { fans: [], rgb: [], lcds: [], glows: [], updaters: [] };
    const pc = buildPC(T.id, ctx);
    const animatedMats = new Set([...ctx.rgb.map(e => e.mat), ...ctx.glows.map(g => g.sprite.material)]);
    const mergeInfo = mergeStaticMeshes(pc, animatedMats);
    stage.add(pc);
    // pedestal
    const accentC = new THREE.Color(T.accent);
    const topMat = new THREE.MeshStandardMaterial({ color: 0x141a24, metalness: 0.82, roughness: 0.28, envMapIntensity: 1.0 });
    const baseMat = new THREE.MeshStandardMaterial({ color: 0x090b10, metalness: 0.45, roughness: 0.6 });
    const trimMat = new THREE.MeshStandardMaterial({ color: accentC.clone().multiplyScalar(0.55), emissive: accentC.clone(), emissiveIntensity: 1.9, roughness: 0.28, metalness: 0.2 });
    const pTop = new THREE.Mesh(new THREE.CylinderGeometry(1.86, 1.98, 0.16, 72), topMat); pTop.position.y = -0.08;
    const pBase = new THREE.Mesh(new THREE.CylinderGeometry(2.08, 2.2, 0.3, 72), baseMat); pBase.position.y = -0.31;
    const pRing = new THREE.Mesh(new THREE.TorusGeometry(1.99, 0.028, 8, 100), trimMat); pRing.rotation.x = Math.PI / 2; pRing.position.y = 0.008;
    const pRing2 = new THREE.Mesh(new THREE.TorusGeometry(2.20, 0.02, 8, 100), trimMat); pRing2.rotation.x = Math.PI / 2; pRing2.position.y = -0.175;
    const ped = new THREE.Group(); ped.add(pTop, pBase, pRing, pRing2); stage.add(ped);
    // per-stage dust cloud (t0 gets extra heavy dust)
    if (T.id === 't0') {
      const dust = makeDustCloud(230, T.accent);
      stage.add(dust.points);
      stage.userData.dust = dust;
    }
    stage.visible = false;
    stage.userData.ctx = ctx; stage.userData.trimMat = trimMat; stage.userData.tier = T; stage.userData.mergeInfo = mergeInfo;
    scene.add(stage);
    stages.push(stage);
    for (const f of ctx.fans) { const rec = f; rec.owner = stage; stageFans.push(rec); }
    allCtx.fans.push(...ctx.fans); allCtx.rgb.push(...ctx.rgb); allCtx.glows.push(...ctx.glows); allCtx.lcds.push(...ctx.lcds); allCtx.updaters.push(...ctx.updaters);
  });

  // RGB records: precompute base HSL
  for (const e of allCtx.rgb) {
    e.baseHSL = { h: 0, s: 0, l: 0 }; e.color.getHSL(e.baseHSL);
  }
  for (const g of allCtx.glows) g.baseOpacity = g.sprite.material.opacity;

  const ui = initUI({ timeline: TL });
  const segs = TL.segments;
  const verdictSeg = segs.find(s => s.id === 'verdict');
  // award switch times (same calc as UI)
  const vw = TL.words.filter(w => w.seg === 'verdict');
  const iBest1 = vw.findIndex(w => /^best$/i.test(w.text));
  const iBest2 = vw.findIndex((w, i) => i > iBest1 && /^best$/i.test(w.text));
  const iMost = vw.findIndex(w => /^most$/i.test(w.text));
  const awardAbs = [verdictSeg.start + 0.02, vw[iBest2].start - 0.10, vw[iMost].start - 0.10];
  const AWARD = [4, 5, 7];
  const AWARD_ACCENT = ['#36E0C2', '#FF4D8D', '#FFD84A'];

  // camera curves
  const CAM_PTS = [
    [16.4, 2.4, 7.6], [14.4, 3.4, 5.4], [11.2, 3.9, 4.3], [11.0, 4.5, 2.5],
    [12.6, 7.7, 1.3], [15.8, 6.6, -3.7], [17.4, 4.6, -6.4], [15.2, 5.2, 3.8],
  ];
  const TGT_PTS = [
    [0, 3.15, 0.35], [0, 3.15, 0.25], [0.35, 4.0, 0.12], [0.35, 4.05, -0.1],
    [0, 4.05, -0.15], [0, 3.45, 0], [0, 3.2, 0], [0, 3.15, 0.1],
  ];
  const camCurve = new THREE.CatmullRomCurve3(CAM_PTS.map(p => V3(...p)), false, 'centripetal');
  const tgtCurve = new THREE.CatmullRomCurve3(TGT_PTS.map(p => V3(...p)), false, 'centripetal');
  const perTierJitter = TIERS.map((_, i) => { const r = mulberry(i * 31 + 7); return { x: (r() - 0.5) * 1.6, z: (r() - 0.5) * 1.2, tx: (r() - 0.5) * 0.5, ty: (r() - 0.5) * 0.2 }; });

  const tmpV = new THREE.Vector3(), tmpT = new THREE.Vector3(), viewDir = new THREE.Vector3();

  function applyLights(accentHex, target, cam, mood = 1) {
    const c = new THREE.Color(accentHex);
    rim.color.copy(c);
    under.color.copy(c);
    haloMatA.color.copy(c); haloMatB.color.copy(c); haloGlowMat.color.copy(c);
    viewDir.copy(cam).sub(target).normalize();
    key.position.copy(target).addScaledVector(viewDir, 5.5).add(V3(2.5, 7.5, 3.0));
    key.target.position.copy(target); key.target.updateMatrixWorld();
    fill.position.copy(target).addScaledVector(viewDir, 6.0).add(V3(-5.5, 1.0, -2.5));
    fill.target.position.copy(target); fill.target.updateMatrixWorld();
    rim.position.copy(target).addScaledVector(viewDir, -3.2).add(V3(0.5, 5.2, -2.2));
    kick.position.copy(target).addScaledVector(viewDir, 5.0).add(V3(0.8, -2.0, 1.2));
    kick.intensity = 24 * mood;
    under.position.copy(target).add(V3(0, -2.6, 0));
    rim.intensity = 96 * mood;
    key.intensity = 1.6 * mood; fill.intensity = 0.48 * mood;
  }

  function placeHalo(target, cam, visible, scale = 1) {
    halo.visible = visible;
    if (!visible) return;
    halo.position.copy(target).addScaledVector(viewDir, -2.9);
    halo.lookAt(cam);
    halo.scale.setScalar(scale);
  }

  function updateDynamics(t) {
    // fans
    for (const f of allCtx.fans) {
      const a = t * f.speed * f.direction + f.phase;
      if (f.wobble > 0) {
        f.rotor.rotation.x = a + Math.sin(t * 47 + f.phase) * f.wobble;
        f.rotor.rotation.z = Math.sin(t * 39 + f.phase * 1.7) * f.wobble * 0.7;
        f.rotor.position.x = Math.sin(t * 53 + f.phase) * f.wobble * 0.25;
      } else {
        f.rotor.rotation.x = a;
      }
    }
    // RGB
    const col = new THREE.Color();
    for (const e of allCtx.rgb) {
      const b = e.baseHSL;
      const pulse = 0.88 + 0.12 * Math.sin(t * 2.2 + e.phase);
      if (e.mode === 'static') {
        col.copy(e.color);
        e.mat.color.copy(col); e.mat.emissive.copy(col); e.mat.emissiveIntensity = e.baseIntensity * pulse;
        continue;
      }
      const speed = e.mode === 'ram' ? 0.018 : e.mode === 'fan' ? 0.024 : 0.03;
      const h = ((b.h + e.hueOffset + e.phase * 0.055 + t * speed + 0.04 * Math.sin(t * 0.6 + e.phase)) % 1 + 1) % 1;
      const sat = e.mode === 'ram' ? 0.88 : 0.98;
      const lig = e.mode === 'ram' ? 0.60 : 0.52;
      col.setHSL(h, sat, lig);
      e.mat.color.copy(col); e.mat.emissive.copy(col); e.mat.emissiveIntensity = e.baseIntensity * pulse;
    }
    for (const g of allCtx.glows) {
      g.sprite.material.opacity = g.baseOpacity * (0.80 + 0.20 * Math.sin(t * 2.4 + g.phase));
    }
    for (const u of allCtx.updaters) u(t);
    // dust clouds
    for (const stage of stages) {
      const dust = stage.userData.dust;
      if (dust && stage.visible) dust.update(t);
    }
    // motes
    motes.update(t);
  }

  function setAllHidden() { for (const s of stages) s.visible = false; }

  function shotHook(lt, dur) {
    setAllHidden();
    const top = stages[7], bot = stages[0];
    top.visible = true; bot.visible = true;
    const s = 0.70;
    top.scale.setScalar(s); bot.scale.setScalar(s);
    const rise = easeOut(lt / 0.5);
    top.position.set(-0.14, 6.3 - (1 - rise) * 0.4, 0.12);
    bot.position.set(0.14, 0.22 + (1 - rise) * 0.3, 0.12);
    top.rotation.y = 0.26; bot.rotation.y = 0.34 + 0.03 * Math.sin(lt * 0.9);
    top.rotation.z = 0.012; bot.rotation.z = -0.018;
    const pp = clamp(lt / dur);
    camera.position.set(22.8 - pp * 0.7, 6.15 - pp * 0.3, 10.4 - pp * 0.6);
    tmpT.set(0, 4.95, 0.1);
    camera.lookAt(tmpT);
    camera.fov = 34; camera.updateProjectionMatrix();
    applyLights('#FFD84A', tmpT, camera.position, 1.05);
    placeHalo(tmpT, camera.position, false);
    motes.points.visible = false;
  }

  function shotTier(i, lt, dur) {
    setAllHidden();
    const s = stages[i]; s.visible = true;
    const j = perTierJitter[i];
    const rev = easeOut(lt / 0.52);
    s.scale.setScalar(0.93 + 0.07 * rev);
    s.position.set(0, -0.28 * (1 - rev), 0);
    s.rotation.y = -0.22 * (1 - rev) + 0.03 * Math.sin(lt * 0.7);
    s.rotation.z = 0;
    const p = clamp(lt / dur);
    // hold a little longer in the close-up, then move fast
    const u = clamp(p * 1.0);
    camCurve.getPoint(u, tmpV); tgtCurve.getPoint(u, tmpT);
    camera.position.set(tmpV.x + j.x, tmpV.y + j.ty, tmpV.z + j.z);
    tmpT.x += j.tx;
    camera.lookAt(tmpT);
    camera.fov = 34; camera.updateProjectionMatrix();
    const T = s.userData.tier;
    applyLights(T.accent, tmpT, camera.position, 1.0);
    // halo sits behind case relative to camera; reduce for close-up
    const close = Math.exp(-Math.pow((p - 0.38) / 0.11, 2));
    placeHalo(V3(0, 3.25, 0), camera.position, true, 1.0);
    haloMatA.opacity = 0.82 * (1 - close * 0.55);
    haloMatB.opacity = 0.36 * (1 - close * 0.5);
    haloGlowMat.opacity = 0.30 * (1 - close * 0.7);
    motes.points.visible = true;
  }

  function shotVerdict(lt, dur) {
    setAllHidden();
    let act = 0;
    for (let k = 0; k < 3; k++) if (lt >= awardAbs[k] - verdictSeg.start) act = k;
    const ti = AWARD[act];
    const s = stages[ti]; s.visible = true;
    s.scale.setScalar(1); s.position.set(0, 0, 0); s.rotation.set(0, 0, 0);
    const st = act === 0 ? 0 : awardAbs[act] - verdictSeg.start;
    const u = clamp((lt - st) / Math.max(0.4, (act < 2 ? awardAbs[act + 1] - verdictSeg.start : dur) - st));
    const base = [
      [18.6, 4.7, 5.0, 17.0, 5.3, 8.2],
      [18.8, 4.9, -4.2, 17.0, 5.3, -7.6],
      [19.2, 4.8, 6.4, 16.6, 4.3, 3.6],
    ][act];
    camera.position.set(base[0] + (base[3] - base[0]) * u, base[1] + (base[4] - base[1]) * u, base[2] + (base[5] - base[2]) * u);
    tmpT.set(0, 2.7, 0);
    camera.lookAt(tmpT);
    camera.fov = 34; camera.updateProjectionMatrix();
    const accent = AWARD_ACCENT[act];
    applyLights(accent, tmpT, camera.position, 0.8);
    placeHalo(V3(0, 3.35, 0), camera.position, true, 0.98);
    haloMatA.opacity = 0.8; haloMatB.opacity = 0.34; haloGlowMat.opacity = 0.26;
    motes.points.visible = true;
  }

  function shotCTA(lt, dur) {
    setAllHidden();
    const s = stages[7]; s.visible = true;
    s.scale.setScalar(1); s.position.set(0, 0, 0);
    s.rotation.y = 0.12 + 0.10 * Math.sin(lt * 0.55 + 0.3);
    const u = clamp(lt / dur);
    camera.position.set(16.4 - 1.6 * u, 4.7 - 0.2 * u, 5.0 + 1.6 * u);
    tmpT.set(0, 3.0, 0);
    camera.lookAt(tmpT);
    camera.fov = 34; camera.updateProjectionMatrix();
    applyLights('#FFD84A', tmpT, camera.position, 1.0);
    placeHalo(V3(0, 3.15, 0), camera.position, true, 1.0);
    haloMatA.opacity = 0.75; haloMatB.opacity = 0.3; haloGlowMat.opacity = 0.24;
    motes.points.visible = true;
  }

  function renderAt(t) {
    t = clamp(t, 0, TL.total);
    let seg = segs[0];
    for (const s of segs) if (t >= s.start && t < s.end) { seg = s; break; }
    const lt = t - seg.start, dur = seg.end - seg.start;
    if (seg.id === 'hook') shotHook(lt, dur);
    else if (seg.kind === 'tier') shotTier(seg.tierIndex, lt, dur);
    else if (seg.id === 'verdict') shotVerdict(lt, dur);
    else shotCTA(lt, dur);
    updateDynamics(t);
    ui.update(t);
    renderer.render(scene, camera);
  }

  // first render + API
  ui.update(0);
  renderAt(0);
  window.__film = { renderAt, timeline: TL, renderer, scene, camera, stages, ui, mergeInfo: TIERS.map((_, i) => stages[i].userData.mergeInfo) };
  window.__filmReady = true;
  // expose debug helper for quick capture
  window.__setTime = (t) => { renderAt(t); return t; };
  // dev animation loop if ?play=1
  if (new URLSearchParams(location.search).has('play')) {
    const t0 = performance.now();
    const tick = () => { const t = ((performance.now() - t0) / 1000) % TL.total; renderAt(t); requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  }
}

function makeMotes(count, sx, sy, sz, size, opacity) {
  const rnd = mulberry(777);
  const base = new Float32Array(count * 3), phase = new Float32Array(count), spd = new Float32Array(count);
  const arr = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    base[i * 3] = (rnd() - 0.5) * sx; base[i * 3 + 1] = (rnd() - 0.5) * sy; base[i * 3 + 2] = (rnd() - 0.5) * sz;
    phase[i] = rnd() * 6.28; spd[i] = 0.25 + rnd() * 0.6;
    arr[i * 3] = base[i * 3]; arr[i * 3 + 1] = base[i * 3 + 1]; arr[i * 3 + 2] = base[i * 3 + 2];
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(arr, 3));
  const m = new THREE.PointsMaterial({ size, map: radialGlow('#ffffff', 0.0), transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, color: 0xfff0cf, sizeAttenuation: true });
  const points = new THREE.Points(g, m);
  return {
    points,
    update(t) {
      const a = g.attributes.position.array;
      for (let i = 0; i < count; i++) {
        a[i * 3] = base[i * 3] + Math.sin(t * 0.24 * spd[i] + phase[i]) * 0.32;
        a[i * 3 + 1] = base[i * 3 + 1] + Math.sin(t * 0.18 * spd[i] + phase[i] * 1.6) * 0.22;
        a[i * 3 + 2] = base[i * 3 + 2] + Math.cos(t * 0.2 * spd[i] + phase[i]) * 0.28;
      }
      g.attributes.position.needsUpdate = true;
    },
  };
}

function makeDustCloud(count, accent = '#ffd84a') {
  const rnd = mulberry(99);
  const base = new Float32Array(count * 3), phase = new Float32Array(count), spd = new Float32Array(count);
  const arr = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    const outer = i > count * 0.86;
    base[i * 3] = outer ? (rnd() - 0.5) * 4.4 : (rnd() - 0.5) * 2.5;
    base[i * 3 + 1] = rnd() * 6.3 + 0.1;
    base[i * 3 + 2] = (rnd() - 0.5) * 4.7;
    phase[i] = rnd() * 6.28; spd[i] = 0.3 + rnd() * 0.9;
    arr[i * 3] = base[i * 3]; arr[i * 3 + 1] = base[i * 3 + 1]; arr[i * 3 + 2] = base[i * 3 + 2];
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(arr, 3));
  const m = new THREE.PointsMaterial({ size: 0.045, map: radialGlow('#ffffff', 0.0), transparent: true, opacity: 0.38, depthWrite: false, color: 0xe4d3b0, sizeAttenuation: true });
  const points = new THREE.Points(g, m);
  return {
    points,
    update(t) {
      const a = g.attributes.position.array;
      for (let i = 0; i < count; i++) {
        const sp = spd[i];
        a[i * 3] = base[i * 3] + Math.sin(t * 0.33 * sp + phase[i]) * 0.24;
        a[i * 3 + 1] = base[i * 3 + 1] + Math.sin(t * 0.19 * sp + phase[i] * 1.7) * 0.18 + 0.12 * Math.sin(t * 0.11 + i);
        a[i * 3 + 2] = base[i * 3 + 2] + Math.cos(t * 0.27 * sp + phase[i]) * 0.22;
      }
      g.attributes.position.needsUpdate = true;
    },
  };
}

async function boot() {
  for (const [family, weight, b64] of FONTS) {
    const face = new FontFace(family, `url(data:font/ttf;base64,${b64})`, { weight: String(weight) });
    await face.load();
    document.fonts.add(face);
  }
  await document.fonts.ready;
  main();
}
boot().catch((err) => {
  console.error(err);
  window.__filmError = String(err && err.stack || err);
  const el = document.createElement('pre');
  el.style.cssText = 'position:absolute;z-index:999;left:20px;top:200px;color:#f66;font:16px monospace;white-space:pre-wrap;background:#000c;padding:10px;width:1000px';
  el.textContent = window.__filmError;
  document.body.appendChild(el);
});
