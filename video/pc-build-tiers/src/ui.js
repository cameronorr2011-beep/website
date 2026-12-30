// Broadcast-style overlay: animated price tags, parts + FPS panels, burn ribbon,
// word-by-word captions, hook, ranked verdict and call to action.
import { TIERS, MONEY, MONEY2 } from './tiers.js';

const $ = (id) => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const easeOut = (x) => 1 - Math.pow(1 - clamp(x), 3);
const easeIn = (x) => Math.pow(clamp(x), 3);
const easeInOut = (x) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(x));
const easeBack = (x, s = 1.7) => { x = clamp(x); return 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2); };
const pop = (x) => 1 + 0.22 * Math.exp(-clamp(x) * 14) * Math.sin(clamp(x) * 26);

const TITLE_LINES = [
  ['THE RESCUED', 'DESKTOP'], ['THE SURVIVAL', 'BUILD'], ['THE FIRST', 'REAL BUILD'], ['THE BUDGET', 'BUILD'],
  ['THE GOLDILOCKS', 'BUILD'], ['THE ENTHUSIAST', 'BUILD'], ['THE CREATOR', 'BUILD'], ['THE NO-CEILING', 'BUILD'],
];
const SHORT_RANK = ['RESCUED BOX', 'SCAVENGER', 'FIRST REAL', 'BUDGET', 'GOLDILOCKS', 'ENTHUSIAST', 'CREATOR', 'NO-CEILING'];
const AWARDS = [
  { act: 5, kicker: 'BEST VALUE', title: '#05 · THE $1,000 GOLDILOCKS BUILD', detail: 'Real total $989.41 · the 1080p sweet spot that beats its budget', accent: '#36E0C2', ink: '#031C1E', rank: '#5' },
  { act: 6, kicker: 'BEST JUMP', title: '#06 · THE $2,000 ENTHUSIAST BUILD', detail: 'Real total $2,635.66 · 9800X3D + RX 9070 XT, 100+ FPS at 1440p', accent: '#FF4D8D', ink: '#230414', rank: '#6' },
  { act: 8, kicker: 'MOST RIDICULOUS', title: '#08 · THE $5,000 NO-CEILING BUILD', detail: 'Target $5,000 · real December total $8,876.84. The GPU alone is $6,900.', accent: '#FFD84A', ink: '#1F1500', rank: '#8' },
];

export function initUI(data) {
  const timeline = data.timeline;
  const words = timeline.words;
  const segs = timeline.segments;
  const tierSegs = segs.filter(s => s.kind === 'tier');
  const verdictSeg = segs.find(s => s.id === 'verdict');
  const ctaSeg = segs.find(s => s.id === 'cta');
  const vw = words.filter(w => w.seg === 'verdict');
  const iBest1 = vw.findIndex(w => /^best$/i.test(w.text));
  const iBest2 = vw.findIndex((w, i) => i > iBest1 && /^best$/i.test(w.text));
  const iMost = vw.findIndex(w => /^most$/i.test(w.text));
  const awardStarts = [0.02, vw[iBest2].start - verdictSeg.start - 0.10, vw[iMost].start - verdictSeg.start - 0.10];

  // ---------------- build static DOM once
  const ui = $('ui');
  ui.innerHTML = `
    <div class="topbar">
      <div class="brand">PC BUILD TIERS <em>RANKED</em></div>
      <div class="tb-mid">TIER <b id="tbCount">01</b><span>/ 08</span></div>
      <div class="tb-right">US STREET PRICES · DEC 30 2026</div>
      <div class="progress" id="progress">${Array.from({ length: 8 }, () => '<div class="seg"><i></i></div>').join('')}</div>
    </div>
    <div class="hook" id="hook">
      <div class="hbadge top" id="hbTop"><div class="small">TARGET · NO CEILING</div><div class="big">$5,000</div><div class="sub">RTX 5090 · 32GB · LCD · GLASS</div></div>
      <div class="hbadge bot" id="hbBot"><div class="small">CURB RESCUE</div><div class="big">$0</div><div class="sub">BEIGE TOWER · DUST · LINUX</div></div>
      <div class="hook-title" id="hookTitle">
        <div class="hk">8 BUILDS · ONE RANKING · WORST TO BEST</div>
        <div class="hrow"><span class="hl1">PC BUILD TIERS</span><span class="hl2">RANKED</span></div>
      </div>
    </div>
    <div class="tier" id="tier">
      <div class="tagrow" id="tagrow"><span class="tagchip"><span id="tierTag"></span></span><span class="tiersub" id="tierSub"></span></div>
      <div class="title" id="tierTitle"></div>
      <div class="pricebadge" id="priceBadge"><div class="pb-top">TIER BUDGET</div><div class="pb-price" id="pbPrice">$0</div><div class="pb-bot">TARGET PRICE</div></div>
      <div class="totaltag" id="totalTag"><span class="note" id="ttNote">REAL TOTAL</span><b id="ttVal">$0</b></div>
      <div class="rail" id="rail">${Array.from({ length: 8 }, () => '<i></i>').join('')}</div>
      <div class="hud" id="hud">
        <div class="panel parts"><div class="ph">PARTS · REAL 2026 PRICES <span>US RETAIL</span></div><div id="partsRows"></div></div>
        <div class="panel fps"><div class="ph">WHAT IT RUNS <span>EST. FPS</span></div><div id="fpsRows"></div><div class="fnote">DEC 2026 BENCH ESTIMATES · 1080p / 1440p / 4K</div></div>
      </div>
      <div class="burn" id="burn"><span class="bl">BURN</span><b id="burnText"></b></div>
    </div>
    <div class="verdict" id="verdict">
      <div class="vhead" id="vhead"><div class="vh1">THE VERDICT</div><div class="vsub">RANKED · WORST TO BEST · REAL DECEMBER 2026 PRICES</div></div>
      <div class="award" id="award"><div class="rank" id="aRank">#5</div><div class="abody"><div class="kicker" id="aKicker"></div><div class="atitle" id="aTitle"></div><div class="adetail" id="aDetail"></div></div></div>
      <div class="leader" id="leader">
        <div class="lh">FINAL RANKING <span>WORST → BEST</span></div>
        <div class="lgrid">${TIERS.map((t, i) => `<div class="lrow ${[4, 5, 7].includes(i) ? 'star' : ''}"><b>${i + 1}</b><span class="lb">${t.targetLabel}</span><span class="ln">${SHORT_RANK[i]}</span></div>`).join('')}</div>
      </div>
    </div>
    <div class="cta" id="cta">
      <div class="ckicker">YOUR MONEY · YOUR CALL</div>
      <div class="ctitle" id="ctitle">WHICH TIER WOULD <span class="ac">YOU</span> BUILD?</div>
      <div class="cscale" id="cscale">
        <div class="cs-head"><span>THE REAL LADDER</span><span>DEC 2026</span></div>
        <div class="cs-track">${TIERS.map((t, i) => `<div class="cs-dot" style="left:${(i / 7) * 100}%"><i></i><b>${t.targetLabel}</b><em>${t.id === 't5000' ? '$8,877' : MONEY(t.total)}</em></div>`).join('')}</div>
      </div>
      <div class="comment" id="comment">COMMENT YOUR BUDGET</div>
      <div class="follow" id="follow">FOLLOW FOR MORE 3D BUILDS</div>
      <div class="small" id="ctaSmall">FULL PART LISTS · SOURCES · PRICES IN THE DESCRIPTION</div>
    </div>
    <div class="captions" id="captions"></div>
    <div class="footer"><span>REAL PARTS · REAL DEC 2026 PRICES</span><span>FULL PARTS + SOURCES IN DESCRIPTION</span></div>
    <div class="flash" id="flash"></div>
    <div class="grain"></div>
  `;
  // fix leaderboard two-column reading order (1-4 left, 5-8 right) using CSS grid column flow
  const lgrid = document.querySelector('.lgrid');
  lgrid.style.gridTemplateRows = 'repeat(4, 31px)';
  lgrid.style.gridAutoFlow = 'column';

  const els = {
    tbCount: $('tbCount'), progress: [...document.querySelectorAll('#progress .seg i')],
    hook: $('hook'), hbTop: $('hbTop'), hbBot: $('hbBot'), hookTitle: $('hookTitle'),
    tier: $('tier'), tagrow: $('tagrow'), tierTag: $('tierTag'), tierSub: $('tierSub'), tierTitle: $('tierTitle'),
    priceBadge: $('priceBadge'), pbPrice: $('pbPrice'), totalTag: $('totalTag'), ttNote: $('ttNote'), ttVal: $('ttVal'),
    rail: [...document.querySelectorAll('#rail i')], hud: $('hud'), partsRows: $('partsRows'), fpsRows: $('fpsRows'),
    burn: $('burn'), burnText: $('burnText'),
    verdict: $('verdict'), vhead: $('vhead'), award: $('award'), aRank: $('aRank'), aKicker: $('aKicker'), aTitle: $('aTitle'), aDetail: $('aDetail'), leader: $('leader'),
    cta: $('cta'), ctitle: $('ctitle'), cscale: $('cscale'), comment: $('comment'), follow: $('follow'), ctaSmall: $('ctaSmall'), ckicker: document.querySelector('.ckicker'),
    captions: $('captions'), flash: $('flash'), film: $('film'),
  };

  // ---------------- captions chunks
  const chunks = [];
  let cur = [];
  const flush = () => {
    if (!cur.length) return;
    const text = cur.map(w => w.text).join(' ');
    let lines;
    if (cur.length <= 2) lines = [cur];
    else if (cur.length === 3) lines = text.length > 13 ? [cur.slice(0, 2), cur.slice(2)] : [cur];
    else if (cur.length === 4) lines = [cur.slice(0, 2), cur.slice(2)];
    else lines = [cur.slice(0, 2), cur.slice(2)];
    const maxChars = Math.max(...lines.map(l => l.map(w => w.text).join(' ').length));
    const size = maxChars <= 8 ? 94 : maxChars <= 11 ? 86 : maxChars <= 14 ? 78 : maxChars <= 18 ? 68 : 60;
    chunks.push({ words: cur.reduce((a, w) => a.concat([w]), []), lines, start: cur[0].start, lastEnd: cur[cur.length - 1].end, end: cur[cur.length - 1].end + 0.35, size });
    cur = [];
  };
  for (let i = 0; i < words.length; i++) {
    const w = words[i];
    const prev = cur[cur.length - 1];
    const len = cur.reduce((a, x) => a + x.text.length + 1, 0) + w.text.length;
    if (cur.length && (cur.length >= 4 || (prev && w.start - prev.end > 0.17) || len > 24)) flush();
    cur.push(w);
  }
  flush();
  for (let i = 0; i < chunks.length; i++) chunks[i].end = Math.min(chunks[i].end, i + 1 < chunks.length ? chunks[i + 1].start - 0.015 : 1e9);

  let curChunk = -1, curSegKey = '';
  let wordSpans = [];
  const setSegment = (seg) => {
    const ti = seg.kind === 'tier' ? seg.tierIndex : -1;
    if (seg.kind === 'tier') {
      const T = TIERS[ti];
      els.film.style.setProperty('--accent', T.accent);
      els.film.style.setProperty('--accent2', T.accent2);
      els.film.style.setProperty('--ink', T.ink);
      els.hook.style.display = 'none'; els.tier.style.display = 'block'; els.verdict.style.display = 'none'; els.cta.style.display = 'none';
      els.tbCount.textContent = String(ti + 1).padStart(2, '0');
      els.tierTag.textContent = `#${String(ti + 1).padStart(2, '0')} · ${T.tierTag}`;
      els.tierSub.textContent = T.subtitle;
      const lines = TITLE_LINES[ti];
      els.tierTitle.innerHTML = lines.map((l, i) => `<div class="${i === lines.length - 1 && lines.length > 1 ? 'l2' : ''}">${l}</div>`).join('');
      // fit title font so two lines fit in 190px
      const fs = lines.length > 1 ? 88 : 96;
      els.tierTitle.style.fontSize = fs + 'px';
      els.pbPrice.textContent = T.targetLabel;
      els.pbPrice.style.fontSize = T.targetLabel.length >= 6 ? '72px' : '86px';
      const over = T.total > T.target + 1, under = T.total < T.target - 1;
      els.totalTag.className = 'totaltag ' + (over ? 'over' : 'ok');
      els.ttVal.textContent = MONEY2(T.total);
      const note = over ? 'REAL DEC 2026 TOTAL' : under ? 'FULL BUILD TOTAL' : 'RESCUED · TOTAL';
      els.ttNote.textContent = note;
      els.partsRows.innerHTML = T.partList.map(([n, p]) => `<div class="prow"><span class="pname">${n}</span><span class="pprice">${p}</span></div>`).join('');
      els.fpsRows.innerHTML = T.fps.map(([g, v]) => `<div class="frow"><span class="fgame">${g}</span><span class="fval ${/WON'T|won't/i.test(v) ? 'bad' : ''}">${v}</span></div>`).join('');
      els.burnText.textContent = T.burn;
      els.burnText.style.fontSize = T.burn.length > 54 ? '25px' : T.burn.length > 46 ? '27px' : '30px';
      els.rail.forEach((el, i) => { el.className = i <= ti ? 'on' : ''; });
      els.progress.forEach((el, i) => { el.style.width = i < ti ? '100%' : i === ti ? '0%' : '0%'; el.style.background = i < ti ? 'rgba(255,255,255,.55)' : T.accent; });
    } else if (seg.id === 'hook') {
      els.film.style.setProperty('--accent', '#FFD84A'); els.film.style.setProperty('--accent2', '#8A5A00'); els.film.style.setProperty('--ink', '#1F1500');
      els.hook.style.display = 'block'; els.tier.style.display = 'none'; els.verdict.style.display = 'none'; els.cta.style.display = 'none';
      els.tbCount.textContent = '00';
      els.progress.forEach((el, i) => { el.style.width = '0%'; el.style.background = 'rgba(255,255,255,.5)'; });
    } else if (seg.id === 'verdict') {
      els.film.style.setProperty('--accent', '#FFD84A'); els.film.style.setProperty('--accent2', '#8A5A00'); els.film.style.setProperty('--ink', '#1F1500');
      els.hook.style.display = 'none'; els.tier.style.display = 'none'; els.verdict.style.display = 'block'; els.cta.style.display = 'none';
      els.tbCount.textContent = '08';
      els.progress.forEach((el) => { el.style.width = '100%'; el.style.background = '#FFD84A'; });
    } else {
      els.film.style.setProperty('--accent', '#FFD84A'); els.film.style.setProperty('--accent2', '#8A5A00'); els.film.style.setProperty('--ink', '#1F1500');
      els.hook.style.display = 'none'; els.tier.style.display = 'none'; els.verdict.style.display = 'none'; els.cta.style.display = 'block';
      els.tbCount.textContent = '08';
      els.progress.forEach((el) => { el.style.width = '100%'; el.style.background = '#FFD84A'; });
    }
  };

  const showChunk = (idx) => {
    const ch = chunks[idx];
    els.captions.innerHTML = ch.lines.map(line => `<div class="cap-line" style="font-size:${ch.size}px">${line.map(w => `<span class="cap-word" style="font-size:${ch.size}px">${w.text.toUpperCase()}</span>`).join('')}</div>`).join('');
    wordSpans = [...els.captions.querySelectorAll('.cap-word')];
    ch.spanWords = ch.words;
    curChunk = idx;
  };

  let awarded = -1;
  function update(t) {
    // segment lookup
    let seg = segs[0];
    for (const s of segs) if (t >= s.start && t < s.end) { seg = s; break; }
    const key = seg.id;
    if (key !== curSegKey) { setSegment(seg); curSegKey = key; awarded = -1; }
    const lt = t - seg.start, dur = seg.end - seg.start, p = clamp(lt / dur);

    // captions
    let ci = -1;
    for (let i = 0; i < chunks.length; i++) if (t >= chunks[i].start - 0.06 && t < chunks[i].end) { ci = i; break; }
    if (ci !== curChunk) {
      if (ci < 0) { els.captions.innerHTML = ''; wordSpans = []; curChunk = -1; }
      else showChunk(ci);
    }
    if (ci >= 0) {
      const ch = chunks[ci];
      let activeIdx = -1;
      for (let i = 0; i < ch.words.length; i++) if (t >= ch.words[i].start) activeIdx = i;
      for (let i = 0; i < wordSpans.length; i++) {
        const w = ch.words[i], sp = wordSpans[i];
        let cls = 'cap-word', sc = 1, op = 0.82;
        if (t >= w.start - 0.02 && t < w.end + 0.08) {
          cls += ' on'; const a = t - w.start; sc = 1.09 + 0.13 * Math.exp(-Math.max(0, a) * 16); op = 1;
        } else if (t >= w.end + 0.08) { cls += ' done'; op = 1; }
        sp.className = cls; sp.style.opacity = op; sp.style.transform = `scale(${sc.toFixed(3)}) rotate(${(i % 2 ? 0.4 : -0.4)}deg)`;
      }
    }

    // flash at every cut
    const fl = lt < 0.22 ? 0.42 * Math.pow(1 - lt / 0.22, 2) : 0;
    els.flash.style.opacity = fl.toFixed(3);

    if (seg.kind === 'tier') {
      const T = TIERS[seg.tierIndex];
      els.tagrow.style.opacity = easeOut((lt - 0.02) / 0.25);
      els.tagrow.style.transform = `translateX(${(1 - easeOut((lt - 0.02) / 0.28)) * -50}px)`;
      els.tierTitle.style.opacity = easeOut((lt - 0.08) / 0.28);
      els.tierTitle.style.transform = `translateY(${(1 - easeBack((lt - 0.06) / 0.38, 1.3)) * 28}px)`;
      // price badge
      const pb = easeBack((lt - 0.20) / 0.48, 1.8);
      els.priceBadge.style.opacity = clamp((lt - 0.18) / 0.12);
      els.priceBadge.style.transform = `translate(${(1 - pb) * 120}px, ${(1 - pb) * -22}px) rotate(${4 + (1 - pb) * -14}deg) scale(${0.62 + 0.38 * pb})`;
      els.totalTag.style.opacity = clamp((lt - 0.62) / 0.16);
      els.totalTag.style.transform = `translateX(${(1 - easeOut((lt - 0.62) / 0.34)) * 70}px)`;
      const hudIn = easeOut((lt - 0.86) / 0.38);
      els.hud.style.opacity = clamp((lt - 0.84) / 0.2);
      els.hud.style.transform = `translateY(${(1 - hudIn) * 46}px)`;
      const burnIn = easeBack((lt - 1.28) / 0.34, 1.4);
      els.burn.style.opacity = clamp((lt - 1.26) / 0.14);
      els.burn.style.transform = `scaleX(${0.25 + 0.75 * burnIn}) skewX(-2deg)`;
      els.burnText.style.opacity = clamp((lt - 1.45) / 0.15);
      // progress fill current
      els.progress[seg.tierIndex].style.width = clamp((lt - 0.15) / Math.max(0.8, dur * 0.45)) * 100 + '%';
    } else if (seg.id === 'hook') {
      const out = 1 - easeIn((lt - (dur - 0.30)) / 0.30);
      els.hook.style.opacity = out;
      const a = easeBack((lt - 0.05) / 0.36, 2.0), b = easeBack((lt - 0.38) / 0.36, 2.0);
      els.hbTop.style.opacity = clamp((lt - 0.03) / 0.12); els.hbTop.style.transform = `translate(${(1 - a) * -140}px, 0) rotate(-3deg) scale(${0.65 + 0.35 * a})`;
      els.hbBot.style.opacity = clamp((lt - 0.36) / 0.12); els.hbBot.style.transform = `translate(${(1 - b) * 140}px, 0) rotate(-3deg) scale(${0.65 + 0.35 * b})`;
      const ht = easeBack((lt - 0.70) / 0.34, 1.8);
      els.hookTitle.style.opacity = clamp((lt - 0.66) / 0.14);
      els.hookTitle.style.transform = `translateY(${(1 - ht) * 40}px) scale(${0.9 + 0.1 * ht})`;
      els.hookTitle.querySelector('.hl2').style.transform = `rotate(${-2.5 + (1 - ht) * -10}deg) scale(${0.9 + 0.1 * ht})`;
    } else if (seg.id === 'verdict') {
      // header + leaderboard slide in
      const hi = easeOut((lt - 0.02) / 0.32);
      els.vhead.style.opacity = clamp((lt - 0.02) / 0.15); els.vhead.style.transform = `translateY(${(1 - hi) * 30}px)`;
      const li = easeOut((lt - 0.12) / 0.4);
      els.leader.style.opacity = clamp((lt - 0.10) / 0.2); els.leader.style.transform = `translateY(${(1 - li) * 40}px)`;
      // award phase
      let act = lt >= awardStarts[2] ? 2 : lt >= awardStarts[1] ? 1 : 0;
      if (act !== awarded) {
        awarded = act; const A = AWARDS[act];
        els.film.style.setProperty('--accent', A.accent); els.film.style.setProperty('--ink', A.ink);
        els.aRank.textContent = A.rank; els.aKicker.textContent = A.kicker; els.aTitle.textContent = A.title; els.aDetail.textContent = A.detail;
        els.award.style.background = A.accent; els.award.style.color = A.ink;
        const start = act === 0 ? 0.05 : awardStarts[act] - 0.05; els.award.dataset.start = start;
      }
      const st = parseFloat(els.award.dataset.start || 0), al = lt - st;
      const ai = easeBack(al / 0.38, 1.7);
      els.award.style.opacity = clamp(al / 0.14);
      els.award.style.transform = `translateY(${(1 - ai) * 50}px) scale(${0.9 + 0.1 * ai})`;
      // highlight corresponding leader rows
      document.querySelectorAll('.lrow').forEach((el, i) => { el.style.background = (i === [4, 5, 7][awarded] ? 'color-mix(in srgb, ' + AWARDS[awarded].accent + ' 24%, transparent)' : ''); el.style.color = i === [4, 5, 7][awarded] ? '#fff' : ''; });
    } else {
      const ci = easeBack((lt - 0.02) / 0.42, 1.6);
      els.ckicker.style.opacity = clamp(lt / 0.2);
      els.ctitle.style.opacity = clamp((lt - 0.02) / 0.2);
      els.ctitle.style.transform = `translateY(${(1 - ci) * 40}px) scale(${0.92 + 0.08 * ci})`;
      const si = easeOut((lt - 0.35) / 0.45);
      els.cscale.style.opacity = clamp((lt - 0.32) / 0.2); els.cscale.style.transform = `translateY(${(1 - si) * 36}px)`;
      document.querySelectorAll('.cs-dot').forEach((el, i) => { const e = easeBack(clamp((lt - 0.42 - i * 0.055) / 0.32)); el.style.opacity = e; el.style.transform = `translate(-50%, ${(1 - e) * 18}px) scale(${0.7 + 0.3 * e})`; });
      const bi = easeBack((lt - 0.72) / 0.36, 2.2);
      els.comment.style.opacity = clamp((lt - 0.70) / 0.12); els.comment.style.transform = `rotate(-2deg) scale(${0.6 + 0.4 * bi})`;
      els.follow.style.opacity = clamp((lt - 1.0) / 0.25); els.follow.style.transform = `translateY(${(1 - easeOut((lt - 1.0) / 0.3)) * 18}px)`;
      els.ctaSmall.style.opacity = clamp((lt - 1.18) / 0.25);
    }
  }

  return { update, chunks, awardStarts, total: timeline.total };
}
