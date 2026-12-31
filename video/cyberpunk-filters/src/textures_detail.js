// Detail-pass procedural textures: worn paint, cardboard, wood, tarp, rust, smudged glass,
// and the canvas decals that dress the alley (manhole, cracks, oil, puddles, graffiti,
// stickers, flyers, grime streaks, room interiors, doors, painted signs).
import {
  makeCanvas, canvasTex, clamp, fbmP, hash2, mulberry32, TAU, hexToRgb, rgbStr, lighten, darken,
  mapCanvas, normalFromHeight, mulberry32 as rng,
} from './textures.js';

function rr(ctx, x, y, w, h, r) {
  ctx.beginPath(); ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h); ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r); ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y); ctx.closePath();
}
function rgba(hex, a) { const c = hexToRgb(hex); return `rgba(${c[0]},${c[1]},${c[2]},${a})`; }
function canvasAlpha(w, h, fn) {
  const c = makeCanvas(w, h), ctx = c.getContext('2d'), img = ctx.createImageData(w, h), d = img.data;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const o = fn(x / w, y / h, x, y); const i = (y * w + x) * 4;
    d[i] = clamp(o[0]); d[i + 1] = clamp(o[1]); d[i + 2] = clamp(o[2]); d[i + 3] = clamp((o[3] ?? 1) * 255);
  }
  ctx.putImageData(img, 0, 0); return c;
}

// --------------------------------------------------------------------------- PBR material maps
export function makePaintMaps({ seed = 1, base = [180, 70, 40], chip = [52, 50, 48], rust = 0.4, S = 384 } = {}) {
  const height = new Float32Array(S * S);
  const albedo = makeCanvas(S, S), actx = albedo.getContext('2d'), img = actx.createImageData(S, S), d = img.data;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S;
    const n1 = fbmP(u * 5, v * 5, 5, seed + 3, 4), n2 = fbmP(u * 22, v * 22, 22, seed + 9, 3), n3 = fbmP(u * 70, v * 70, 70, seed + 15, 2);
    const kc = Math.min(1, Math.max(0, fbmP(u * 7 + 1.3, v * 7 + 4.1, 7, seed + 27, 4) - 0.60) * 5.6);
    const rAmt = Math.max(0, fbmP(u * 9 + 5, v * 9 + 2, 9, seed + 41, 4) - 0.5) * 3.0;
    const kr = Math.min(1, rAmt * rust);
    const tone = 0.8 + (n1 - 0.5) * 0.34 + (n2 - 0.5) * 0.22;
    let r = base[0] * tone, g = base[1] * tone, b = base[2] * tone;
    const bleach = Math.max(0, fbmP(u * 3, v * 11, 3, seed + 55, 3) - 0.5) * 1.3;
    r += bleach * 28; g += bleach * 25; b += bleach * 21;
    // faded paint scuffs and dirt runs
    const scuff = Math.max(0, fbmP(u * 12, v * 12, 12, seed + 59, 3) - 0.62) * 3.0;
    r = r * (1 - scuff * 0.35) + 22 * scuff * 0.35; g = g * (1 - scuff * 0.35) + 22 * scuff * 0.35; b = b * (1 - scuff * 0.35) + 24 * scuff * 0.35;
    // paint chips expose primer / bare metal
    r = r * (1 - kc) + chip[0] * kc; g = g * (1 - kc) + chip[1] * kc; b = b * (1 - kc) + chip[2] * kc;
    // rust blooms inside chips and scratches
    r = r * (1 - kr) + (98 + n3 * 52) * kr; g = g * (1 - kr) + (44 + n3 * 24) * kr; b = b * (1 - kr) + (16 + n3 * 10) * kr;
    const grime = Math.max(0, fbmP(u * 4, v * 4, 4, seed + 67, 4) - 0.45) * 0.9;
    const gk = 1 - grime * 0.5;
    r *= gk; g *= gk; b *= gk;
    const i = (y * S + x) * 4; d[i] = clamp(r); d[i + 1] = clamp(g); d[i + 2] = clamp(b); d[i + 3] = 255;
    height[y * S + x] = 0.62 + (n2 - 0.5) * 0.1 - kc * 0.34 - kr * 0.08 + n3 * 0.06;
  }
  actx.putImageData(img, 0, 0);
  const rnd = mulberry32(seed * 71 + 9);
  for (let k = 0; k < 46; k++) {
    actx.strokeStyle = rnd() < 0.45 ? `rgba(232,232,232,${0.05 + rnd() * 0.12})` : `rgba(12,12,14,${0.12 + rnd() * 0.22})`;
    actx.lineWidth = 0.6 + rnd() * 1.2; const x = rnd() * S, y = rnd() * S, a = rnd() * TAU, l = 6 + rnd() * 34;
    actx.beginPath(); actx.moveTo(x, y); actx.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); actx.stroke();
  }
  const rough = mapCanvas(S, S, (u, v) => {
    const chipK = Math.min(1, Math.max(0, fbmP(u * 7 + 1.3, v * 7 + 4.1, 7, seed + 27, 4) - 0.60) * 5.6);
    const c = 118 + fbmP(u * 8, v * 8, 8, seed + 77, 3) * 92 + chipK * 90; return [c, c, c];
  });
  return {
    map: canvasTex(albedo, { srgb: true }),
    normalMap: canvasTex(normalFromHeight(height, S, S, 2.3, true), { srgb: false }),
    roughnessMap: canvasTex(rough, { srgb: false }),
  };
}

export function makeCardboardMaps({ seed = 2, base = [150, 118, 82], S = 256 } = {}) {
  const height = new Float32Array(S * S);
  const albedo = makeCanvas(S, S), actx = albedo.getContext('2d'), img = actx.createImageData(S, S), d = img.data;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S;
    const n1 = fbmP(u * 4, v * 4, 4, seed + 3, 4), n2 = fbmP(u * 16, v * 16, 16, seed + 7, 3), n3 = fbmP(u * 60, v * 60, 60, seed + 11, 2);
    const flute = Math.sin(u * 150 + Math.sin(v * 9) * 1.2) * 0.5 + 0.5;
    let tone = 0.70 + (n1 - 0.5) * 0.3 + (n2 - 0.5) * 0.22 + flute * 0.07 + (n3 - 0.5) * 0.1;
    let r = base[0] * tone, g = base[1] * tone, b = base[2] * tone;
    // wet, darker blotches
    const wet = Math.max(0, fbmP(u * 3 + 2, v * 3 + 7, 3, seed + 21, 4) - 0.5) * 1.9;
    r *= 1 - wet * 0.42; g *= 1 - wet * 0.45; b *= 1 - wet * 0.48;
    // scuffs and creases
    const scuff = Math.max(0, fbmP(u * 9, v * 24, 9, seed + 31, 3) - 0.6) * 3.0;
    r *= 1 - scuff * 0.35; g *= 1 - scuff * 0.35; b *= 1 - scuff * 0.35;
    const crease = Math.abs(((v * 2 + 0.25) % 1) - 0.5);
    const ck = crease < 0.012 ? 1 - crease / 0.012 : 0;
    r *= 1 - ck * 0.32; g *= 1 - ck * 0.32; b *= 1 - ck * 0.32;
    const i = (y * S + x) * 4; d[i] = clamp(r); d[i + 1] = clamp(g); d[i + 2] = clamp(b); d[i + 3] = 255;
    height[y * S + x] = 0.55 + flute * 0.06 + n2 * 0.12 - wet * 0.06 - ck * 0.18;
  }
  actx.putImageData(img, 0, 0);
  // packing tape band + printed marks
  actx.fillStyle = 'rgba(196,170,118,0.5)'; actx.fillRect(0, S * 0.47, S, S * 0.07);
  actx.fillStyle = 'rgba(255,244,212,0.25)'; actx.fillRect(0, S * 0.475, S, S * 0.012);
  actx.strokeStyle = 'rgba(36,28,22,0.55)'; actx.lineWidth = 4; actx.lineCap = 'round';
  const rnd = mulberry32(seed * 13 + 5);
  // "this way up" arrows + fragile glass
  for (let k = 0; k < 2; k++) {
    const ax = S * (0.16 + k * 0.11), ay = S * 0.22;
    actx.beginPath(); actx.moveTo(ax - 12, ay + 18); actx.lineTo(ax, ay - 14); actx.lineTo(ax + 12, ay + 18); actx.stroke();
    actx.beginPath(); actx.moveTo(ax, ay - 14); actx.lineTo(ax, ay + 32); actx.stroke();
  }
  actx.font = `${S * 0.12}px Anton`; actx.textAlign = 'left'; actx.textBaseline = 'middle';
  actx.fillStyle = 'rgba(36,28,22,0.5)'; actx.fillText('K-07', S * 0.42, S * 0.22); actx.fillText('SECTOR 09', S * 0.42, S * 0.34);
  actx.strokeStyle = 'rgba(36,28,22,0.5)'; actx.lineWidth = 3; actx.strokeRect(S * 0.1, S * 0.7, S * 0.3, S * 0.2);
  actx.fillStyle = 'rgba(36,28,22,0.42)'; actx.font = `${S * 0.055}px IBM Plex Mono`; actx.fillText('FRAGILE · 12 KG', S * 0.13, S * 0.8);
  for (let k = 0; k < 30; k++) { actx.fillStyle = `rgba(20,16,12,${0.06 + rnd() * 0.12})`; actx.fillRect(rnd() * S, rnd() * S, 2 + rnd() * 16, 1 + rnd() * 2); }
  const rough = mapCanvas(S, S, (u, v) => { const c = 198 + fbmP(u * 7, v * 7, 7, seed + 41, 3) * 44; return [c, c, c]; });
  return {
    map: canvasTex(albedo, { srgb: true }),
    normalMap: canvasTex(normalFromHeight(height, S, S, 2.4, true), { srgb: false }),
    roughnessMap: canvasTex(rough, { srgb: false }),
  };
}

export function makeWoodMaps({ seed = 3, base = [116, 78, 46], S = 256, planks = 4 } = {}) {
  const height = new Float32Array(S * S);
  const albedo = makeCanvas(S, S), actx = albedo.getContext('2d'), img = actx.createImageData(S, S), d = img.data;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S;
    const pf = v * planks, pi = Math.floor(pf), pv = pf - pi, ph = hash2(pi, 3, seed);
    const seam = pv < 0.045 || pv > 0.955;
    const grain = fbmP(u * 2.5 + pi * 3.1, v * 44 + pi * 7, 2, seed + 5, 4);
    const fine = fbmP(u * 9 + pi, v * 110, 9, seed + 9, 2);
    const ring = Math.sin((v * 70 + grain * 9 + pi * 3) * Math.PI) * 0.5 + 0.5;
    let tone = 0.62 + ph * 0.34 + (grain - 0.5) * 0.5 + (ring - 0.5) * 0.16 + (fine - 0.5) * 0.14;
    let r = base[0] * tone, g = base[1] * tone, b = base[2] * tone;
    // knot
    const kx = (ph * 0.7 + 0.15) * 1.0, ky = (pi + 0.5) / planks, kd = Math.hypot((u - kx) * 1.4, (v - ky) * 3.2);
    if (kd < 0.07) { const kk = 1 - kd / 0.07; r *= 1 - kk * 0.55; g *= 1 - kk * 0.55; b *= 1 - kk * 0.52; }
    // damp, darkening and green tint
    const damp = Math.max(0, fbmP(u * 4 + 3, v * 4 + 1, 4, seed + 17, 4) - 0.5) * 1.8;
    r *= 1 - damp * 0.35; g *= 1 - damp * 0.3; b *= 1 - damp * 0.36;
    if (seam) { r *= 0.3; g *= 0.3; b *= 0.32; }
    const i = (y * S + x) * 4; d[i] = clamp(r); d[i + 1] = clamp(g); d[i + 2] = clamp(b); d[i + 3] = 255;
    height[y * S + x] = seam ? 0.1 : (kd < 0.07 ? 0.46 : 0.56 + (ring - 0.5) * 0.1 + fine * 0.12);
  }
  actx.putImageData(img, 0, 0);
  const rnd = mulberry32(seed * 19 + 3);
  for (let k = 0; k < 26; k++) {
    actx.strokeStyle = `rgba(20,12,8,${0.14 + rnd() * 0.22})`; actx.lineWidth = 0.7 + rnd();
    const x = rnd() * S, y = rnd() * S, l = 8 + rnd() * 40;
    actx.beginPath(); actx.moveTo(x, y); actx.lineTo(x + l, y + (rnd() - 0.5) * 5); actx.stroke();
  }
  const rough = mapCanvas(S, S, (u, v) => { const c = 176 + fbmP(u * 6, v * 14, 6, seed + 47, 3) * 60; return [c, c, c]; });
  return {
    map: canvasTex(albedo, { srgb: true }),
    normalMap: canvasTex(normalFromHeight(height, S, S, 2.6, true), { srgb: false }),
    roughnessMap: canvasTex(rough, { srgb: false }),
  };
}

export function makeTarpMaps({ seed = 4, base = [36, 88, 106], S = 256, folds = 1.0 } = {}) {
  const height = new Float32Array(S * S);
  const albedo = makeCanvas(S, S), actx = albedo.getContext('2d'), img = actx.createImageData(S, S), d = img.data;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S;
    const weave = (Math.sin(u * 240) * 0.5 + Math.sin(v * 240) * 0.5) * 0.5 + 0.5;
    const fold = Math.sin(u * 6.3 + Math.sin(v * 4.1 + seed) * 1.7 + seed * 1.3) * 0.5 + 0.5;
    const fold2 = Math.sin(v * 9.1 + Math.sin(u * 3.3 + seed * 2.1) * 1.3) * 0.5 + 0.5;
    const n = fbmP(u * 7, v * 7, 7, seed + 3, 4), n2 = fbmP(u * 30, v * 30, 30, seed + 7, 2);
    const tone = 0.62 + (n - 0.5) * 0.36 + fold * 0.24 * folds + fold2 * 0.12 * folds + weave * 0.08 + (n2 - 0.5) * 0.1;
    let r = base[0] * tone, g = base[1] * tone, b = base[2] * tone;
    // wet patches + ingrained dirt
    const wet = Math.max(0, fbmP(u * 4 + 5, v * 4 + 2, 4, seed + 19, 4) - 0.48) * 1.8;
    r *= 1 - wet * 0.4; g *= 1 - wet * 0.38; b *= 1 - wet * 0.32;
    // scuff stripes
    const sc = Math.max(0, fbmP(u * 14, v * 14, 14, seed + 23, 3) - 0.63) * 3.0;
    r += sc * 22; g += sc * 22; b += sc * 20;
    const i = (y * S + x) * 4; d[i] = clamp(r); d[i + 1] = clamp(g); d[i + 2] = clamp(b); d[i + 3] = 255;
    height[y * S + x] = 0.42 + fold * 0.42 * folds + fold2 * 0.2 * folds + weave * 0.08 + n2 * 0.08;
  }
  actx.putImageData(img, 0, 0);
  // hem seams + stitched repair patch
  const rnd = mulberry32(seed * 23 + 7);
  actx.strokeStyle = 'rgba(12,18,22,0.4)'; actx.lineWidth = 2;
  for (const yy of [0.08, 0.5, 0.92]) { actx.beginPath(); actx.moveTo(0, S * yy); actx.lineTo(S, S * yy); actx.stroke(); }
  actx.fillStyle = 'rgba(190,186,168,0.55)'; actx.save(); actx.translate(S * 0.7, S * 0.3); actx.rotate(0.2); actx.fillRect(-20, -14, 40, 28); actx.restore();
  actx.strokeStyle = 'rgba(30,30,30,0.6)'; actx.setLineDash([3, 3]); actx.save(); actx.translate(S * 0.7, S * 0.3); actx.rotate(0.2); actx.strokeRect(-22, -16, 44, 32); actx.restore(); actx.setLineDash([]);
  for (let k = 0; k < 18; k++) { actx.fillStyle = `rgba(14,16,18,${0.08 + rnd() * 0.16})`; actx.fillRect(rnd() * S, rnd() * S, 3 + rnd() * 18, 2 + rnd() * 3); }
  const rough = mapCanvas(S, S, (u, v) => { const c = 152 + fbmP(u * 5, v * 5, 5, seed + 37, 3) * 70; return [c, c, c]; });
  return {
    map: canvasTex(albedo, { srgb: true }),
    normalMap: canvasTex(normalFromHeight(height, S, S, 3.4, true), { srgb: false }),
    roughnessMap: canvasTex(rough, { srgb: false }),
  };
}

export function makeRustMaps({ seed = 5, S = 256 } = {}) {
  const height = new Float32Array(S * S);
  const albedo = makeCanvas(S, S), actx = albedo.getContext('2d'), img = actx.createImageData(S, S), d = img.data;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S;
    const n1 = fbmP(u * 6, v * 6, 6, seed + 3, 4), n2 = fbmP(u * 24, v * 24, 24, seed + 7, 3), n3 = fbmP(u * 70, v * 70, 70, seed + 11, 2);
    const flake = Math.max(0, n1 - 0.45) * 2.0;
    const dark = 44 + n2 * 34, mid = 104 + n3 * 60, hot = 150 + n2 * 50;
    const m = Math.min(1, flake);
    let r = dark + (mid - dark) * (0.4 + n2 * 0.5) + hot * Math.max(0, n2 - 0.62) * 1.3;
    let g = 26 + n2 * 26 + hot * 0.32 * Math.max(0, n2 - 0.55) * 1.4;
    let b = 12 + n3 * 18;
    r *= 0.82 + m * 0.3;
    const i = (y * S + x) * 4; d[i] = clamp(r); d[i + 1] = clamp(g); d[i + 2] = clamp(b); d[i + 3] = 255;
    height[y * S + x] = 0.35 + m * 0.3 + n2 * 0.22 + (n3 > 0.7 ? 0.12 : 0);
  }
  actx.putImageData(img, 0, 0);
  const rnd = mulberry32(seed * 31 + 5);
  for (let k = 0; k < 90; k++) { actx.fillStyle = rnd() < 0.5 ? `rgba(28,14,8,${0.2 + rnd() * 0.3})` : `rgba(170,90,36,${0.14 + rnd() * 0.24})`; actx.beginPath(); actx.arc(rnd() * S, rnd() * S, 1 + rnd() * 4, 0, TAU); actx.fill(); }
  const rough = mapCanvas(S, S, (u, v) => { const c = 205 + fbmP(u * 9, v * 9, 9, seed + 43, 3) * 46; return [c, c, c]; });
  return {
    map: canvasTex(albedo, { srgb: true }),
    normalMap: canvasTex(normalFromHeight(height, S, S, 3.0, true), { srgb: false }),
    roughnessMap: canvasTex(rough, { srgb: false }),
  };
}

export function makeGlassMaps({ seed = 6, S = 256 } = {}) {
  const h = new Float32Array(S * S);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S;
    h[y * S + x] = fbmP(u * 5, v * 5, 5, seed + 3, 4) * 0.6 + Math.pow(fbmP(u * 30, v * 2.5, 30, seed + 7, 2), 1.6) * 0.4;
  }
  const rough = mapCanvas(S, S, (u, v) => {
    const smudge = fbmP(u * 6, v * 6, 6, seed + 11, 4), streak = Math.pow(fbmP(u * 34, v * 2.2, 34, seed + 15, 2), 2.0), wipe = Math.abs(fbmP(u * 5, v * 5, 5, seed + 21, 2) - 0.5) * 2;
    const c = 24 + smear(smudge) * 96 + streak * 76 + wipe * 30; return [c, c, c];
  });
  return { roughnessMap: canvasTex(rough, { srgb: false }), normalMap: canvasTex(normalFromHeight(h, S, S, 1.0, true), { srgb: false }) };
}
function smear(v) { return Math.min(1, Math.max(0, (v - 0.42) * 2.4)); }

// --------------------------------------------------------------------------- Ground / wall decals
export function makePuddleCanvas(seed = 1, S = 256) {
  return canvasAlpha(S, S, (u, v) => {
    const dx = u - 0.5, dy = v - 0.5, r = Math.hypot(dx, dy) * 2;
    const ang = Math.atan2(dy, dx);
    const lobe = Math.sin(ang * 2 + seed) * 0.06 + Math.sin(ang * 3 + seed * 2.3) * 0.05 + Math.sin(ang * 5 + seed * 0.7) * 0.03;
    const n = fbmP(u * 4 + seed, v * 4 + seed * 1.7, 4, seed + 5, 4);
    const n2 = fbmP(u * 16, v * 16, 16, seed + 9, 2);
    const edge = 0.70 + lobe + (n - 0.5) * 0.34 + (n2 - 0.5) * 0.07;
    const a = Math.min(1, Math.max(0, (edge - r) / 0.075));
    return [255, 255, 255, a * a * (3 - 2 * a)];
  });
}

export function makeCrackDecal(seed = 1, S = 512) {
  const c = makeCanvas(S, S), ctx = c.getContext('2d'), rnd = mulberry32(seed * 97 + 11);
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const walk = (x, y, a, len, w, depth) => {
    let px = x, py = y, ang = a;
    ctx.beginPath(); ctx.moveTo(px, py);
    for (let i = 0; i < len; i++) {
      ang += (rnd() - 0.5) * 1.05; const st = 6 + rnd() * 10;
      px += Math.cos(ang) * st; py += Math.sin(ang) * st;
      ctx.lineTo(px, py);
      if (depth < 2 && rnd() < 0.16) { ctx.stroke(); walk(px, py, ang + (rnd() < 0.5 ? 1 : -1) * (0.6 + rnd() * 0.7), Math.floor(len * 0.45), w * 0.65, depth + 1); ctx.beginPath(); ctx.moveTo(px, py); }
    }
    ctx.stroke();
    void w;
  };
  for (let k = 0; k < 4; k++) {
    // lighter chipped lip first, then dark crack
    const sx = S * (0.2 + rnd() * 0.6), sy = S * (0.2 + rnd() * 0.6), a = rnd() * TAU;
    ctx.save(); ctx.translate(3, 4); ctx.strokeStyle = 'rgba(205,205,212,0.16)'; ctx.lineWidth = 3 + rnd() * 3; walk(sx, sy, a, 20 + rnd() * 14, 4, 0); ctx.restore();
    ctx.strokeStyle = 'rgba(6,7,10,0.9)'; ctx.lineWidth = 2.2 + rnd() * 2.6; walk(sx, sy, a, 20 + rnd() * 14, 4, 0);
  }
  // patched pothole blobs
  for (let k = 0; k < 5; k++) {
    const x = S * (0.15 + rnd() * 0.7), y = S * (0.15 + rnd() * 0.7), r = 8 + rnd() * 22;
    const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, 'rgba(4,5,7,0.82)'); g.addColorStop(0.6, 'rgba(6,7,10,0.5)'); g.addColorStop(1, 'rgba(6,7,10,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(x, y, r, r * (0.5 + rnd() * 0.4), rnd() * 3, 0, TAU); ctx.fill();
  }
  // fade the decal edges so planes never show a border
  ctx.globalCompositeOperation = 'destination-in';
  const mg = ctx.createRadialGradient(S / 2, S / 2, S * 0.18, S / 2, S / 2, S * 0.5); mg.addColorStop(0, 'rgba(0,0,0,1)'); mg.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = mg; ctx.fillRect(0, 0, S, S);
  return c;
}

export function makeOilDecal(seed = 1, S = 256) {
  return canvasAlpha(S, S, (u, v) => {
    const dx = u - 0.5, dy = v - 0.5, r = Math.hypot(dx, dy) * 2;
    const n = fbmP(u * 3 + seed, v * 3 + seed * 1.3, 3, seed + 7, 4), n2 = fbmP(u * 9, v * 9, 9, seed + 11, 3);
    const edge = 0.62 + (n - 0.5) * 0.5 + Math.sin(Math.atan2(dy, dx) * 3 + seed) * 0.08;
    const a = Math.min(1, Math.max(0, (edge - r) / 0.16)) * (0.55 + n2 * 0.45);
    // oily blue / purple sheen in the RGB
    const sheen = Math.sin(u * 9 + seed) * Math.sin(v * 8 + seed * 2) * 0.5 + 0.5;
    return [8 + sheen * 10, 10 + (1 - sheen) * 8, 16 + sheen * 16, a * 0.86];
  });
}

export function makeRingCanvas(S = 128) {
  return canvasAlpha(S, S, (u, v) => {
    const r = Math.hypot(u - 0.5, v - 0.5) * 2;
    const a = Math.min(1, Math.max(0, (r - 0.5) / 0.12)) * (1 - Math.min(1, Math.max(0, (r - 0.78) / 0.2)));
    return [255, 255, 255, a];
  });
}

export function makeManholeCanvas(seed = 1, S = 512) {
  const c = makeCanvas(S, S), ctx = c.getContext('2d'), img = ctx.createImageData(S, S), d = img.data;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const dx = (x / S - 0.5) * 2, dy = (y / S - 0.5) * 2, r = Math.hypot(dx, dy), a = Math.atan2(dy, dx);
    const n = fbmP(x / S * 10, y / S * 10, 10, seed + 3, 4), n2 = fbmP(x / S * 40, y / S * 40, 40, seed + 7, 2);
    let base = 34 + n * 20 + (n2 - 0.5) * 16;
    let R = base, G = base + 2, B = base + 8;
    // concentric rings + radial ribs + stud grid
    const ring = Math.sin(r * 46) * 0.5 + 0.5, rings2 = r > 0.86 ? 1 : 0;
    if (r < 0.14) { R *= 0.7; G *= 0.7; B *= 0.72; }
    if (r > 0.18 && r < 0.82) {
      const cell = Math.floor(a / TAU * 26 + 0.5);
      const stud = Math.sin(a * 26) > 0.55 && Math.sin(r * 38) > 0.35;
      if (stud) { R += 34; G += 36; B += 40; }
      else if (ring < 0.3 && Math.sin(r * 24) < 0) { R *= 0.62; G *= 0.62; B *= 0.65; }
      void cell;
    }
    if (r > 0.80 && r < 0.90) { R = 58 + n2 * 26; G = 60 + n2 * 24; B = 66 + n2 * 26; }
    if (r > 0.92) { R *= 0.5; G *= 0.5; B *= 0.52; }
    // rust blooms around studs and rim
    const rust = Math.max(0, fbmP(x / S * 6 + 2, y / S * 6 + 5, 6, seed + 15, 4) - 0.5) * 2.0 * (0.4 + r);
    R = R * (1 - Math.min(1, rust)) + 112 * Math.min(1, rust); G = G * (1 - Math.min(1, rust)) + 58 * Math.min(1, rust); B = B * (1 - Math.min(1, rust)) + 24 * Math.min(1, rust);
    // wet darkening blotches
    const wet = Math.max(0, fbmP(x / S * 4 + 7, y / S * 4 + 2, 4, seed + 21, 3) - 0.48) * 1.6;
    R *= 1 - wet * 0.35; G *= 1 - wet * 0.33; B *= 1 - wet * 0.28;
    if (r > 0.99) { R = G = B = 0; }
    const i = (y * S + x) * 4;
    d[i] = clamp(R); d[i + 1] = clamp(G); d[i + 2] = clamp(B); d[i + 3] = r > 0.995 ? 0 : 255;
  }
  ctx.putImageData(img, 0, 0);
  ctx.save(); ctx.translate(S / 2, S / 2);
  ctx.fillStyle = 'rgba(190,196,204,0.5)'; ctx.font = '700 34px Barlow Condensed'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText('SECTOR 09', 0, -S * 0.07); ctx.font = '500 20px IBM Plex Mono'; ctx.fillText('SEWER · 24', 0, S * 0.02);
  ctx.strokeStyle = 'rgba(200,206,214,0.4)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(0, 0, S * 0.12, 0, TAU); ctx.stroke();
  ctx.restore();
  return c;
}

// --------------------------------------------------------------------------- Wall dressing
export function makeStreakCanvas({ seed = 1, w = 256, h = 512, heavy = 1.0, moss = 0.45 } = {}) {
  return canvasAlpha(w, h, (u, v) => {
    // v = 0 is the top of the canvas (source of the drip), v = 1 the tail
    const lanes = Math.pow(fbmP(u * 20, v * 0.9 + 0.3, 20, seed + 3, 3), 2.0);
    const laneSharp = Math.pow(fbmP(u * 44 + 3, v * 0.7, 44, seed + 7, 2), 3.0);
    const run = Math.pow(fbmP(u * 4 + 9, v * 0.55 + 2, 4, seed + 11, 3), 2.6);
    const decay = Math.pow(Math.max(0, 1 - v), 0.55);
    const start = Math.min(1, Math.max(0, v * 14 + 0.25));
    let a = Math.min(1, lanes * 1.25 * heavy + laneSharp * 0.9 * heavy + run * 0.8 * heavy) * decay * start;
    let R = 20, G = 17, B = 13;
    // moss / algae cloud near the top edge and in damp pockets
    const mos = Math.min(1, Math.max(0, fbmP(u * 8 + 4, v * 6 + 1, 8, seed + 17, 4) - 0.5) * 3.2) * moss * Math.max(0.25, 1 - v * 0.9);
    const m = mos; R = R * (1 - m) + 40 * m; G = G * (1 - m) + 64 * m; B = B * (1 - m) + 28 * m;
    a = Math.min(1, a + mos * 0.7);
    return [R, G, B, a];
  });
}

export function makeBaseGrimeCanvas({ seed = 1, w = 512, h = 96 } = {}) {
  return canvasAlpha(w, h, (u, v) => {
    // v = 0 top of strip (up the wall), v = 1 at the ground
    const n = fbmP(u * 9, v * 2.4, 9, seed + 3, 4), n2 = fbmP(u * 36, v * 6, 36, seed + 7, 3);
    const up = Math.pow(Math.max(0, v), 1.5) * (0.55 + n * 0.75) + Math.pow(n2, 3) * v * 0.5 * (0.4 + n);
    const a = Math.min(1, up * 1.25) * (1 - Math.pow(Math.max(0, 1 - v), 6));
    const mos = Math.min(1, Math.max(0, fbmP(u * 11 + 5, v * 3 + 2, 11, seed + 17, 4) - 0.5) * 3.0) * Math.pow(v, 0.8);
    const R = 24 * (1 - mos) + 38 * mos, G = 22 * (1 - mos) + 62 * mos, B = 18 * (1 - mos) + 26 * mos;
    return [R, G, B, Math.min(1, a + mos * 0.75)];
  });
}

export function makeGraffitiCanvas({ text = 'K-07', sub = '', color = '#ff3d9a', seed = 1, w = 768, h = 384, drips = true } = {}) {
  const c = makeCanvas(w, h), ctx = c.getContext('2d'), rnd = mulberry32(seed * 53 + 7);
  ctx.clearRect(0, 0, w, h);
  const fs = Math.min(h * (sub ? 0.58 : 0.68), (w * 0.86) / Math.max(1, text.length * 0.6));
  ctx.save(); ctx.translate(w / 2, h * (sub ? 0.47 : 0.52)); ctx.rotate((rnd() - 0.5) * 0.08); ctx.transform(1, (rnd() - 0.5) * 0.1, (rnd() - 0.5) * 0.12, 1, 0, 0);
  ctx.font = `${fs}px Anton`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  // soft spray halo
  ctx.shadowColor = color; ctx.shadowBlur = 36; ctx.fillStyle = rgba(color, 0.2); ctx.fillText(text, 0, 0); ctx.fillText(text, 0, 0);
  // dark outline overspray
  ctx.shadowBlur = 12; ctx.shadowColor = 'rgba(8,8,12,0.9)'; ctx.strokeStyle = 'rgba(8,8,12,0.85)'; ctx.lineWidth = fs * 0.12; ctx.strokeText(text, 0, 0);
  // body
  ctx.shadowColor = color; ctx.shadowBlur = 8; ctx.strokeStyle = color; ctx.lineWidth = fs * 0.07; ctx.strokeText(text, 0, 0);
  ctx.fillStyle = lighten(color, 0.12); ctx.fillText(text, 0, 0);
  // highlight slash
  ctx.shadowBlur = 0; ctx.fillStyle = 'rgba(255,255,255,0.22)';
  ctx.save(); ctx.beginPath(); ctx.rect(-w * 0.5, -fs * 0.46, w, fs * 0.26); ctx.clip(); ctx.fillText(text, 0, 0); ctx.restore();
  // underline swoosh
  ctx.strokeStyle = lighten(color, 0.3); ctx.lineWidth = fs * 0.06; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-w * 0.36, fs * 0.52); ctx.quadraticCurveTo(0, fs * 0.66, w * 0.38, fs * 0.46); ctx.stroke();
  ctx.restore();
  // spray speckle
  for (let k = 0; k < 420; k++) {
    const x = w * (0.08 + rnd() * 0.84), y = h * (0.12 + rnd() * 0.72), r = 0.5 + rnd() * 2.2;
    if (rnd() < 0.55) { ctx.fillStyle = rgba(color, 0.05 + rnd() * 0.16); ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); }
    else { ctx.fillStyle = `rgba(8,8,12,${0.05 + rnd() * 0.14})`; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); }
  }
  // paint drips from the letter bottoms
  if (drips) {
    ctx.lineCap = 'round';
    for (let k = 0; k < 9; k++) {
      const x = w * (0.16 + rnd() * 0.68), y0 = h * (0.58 + rnd() * 0.1), len = 12 + rnd() * 64;
      ctx.strokeStyle = rgba(color, 0.66 + rnd() * 0.24); ctx.lineWidth = 2 + rnd() * 3.4;
      ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(x + (rnd() - 0.5) * 3, y0 + len); ctx.stroke();
      ctx.fillStyle = rgba(color, 0.8); ctx.beginPath(); ctx.arc(x, y0 + len, 2 + rnd() * 2.2, 0, TAU); ctx.fill();
    }
  }
  if (sub) { ctx.font = `700 ${fs * 0.2}px Barlow Condensed`; ctx.textAlign = 'center'; ctx.fillStyle = lighten(color, 0.45); ctx.fillText(sub, w / 2, h * 0.9); }
  // edge fade
  ctx.globalCompositeOperation = 'destination-in';
  const cg = ctx.createRadialGradient(w / 2, h / 2, w * 0.22, w / 2, h / 2, w * 0.52); cg.addColorStop(0, 'rgba(0,0,0,1)'); cg.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = cg; ctx.fillRect(0, 0, w, h);
  return c;
}

export function makeStickerCanvas(kind = 'hazard', S = 192) {
  const c = makeCanvas(S, S), ctx = c.getContext('2d');
  ctx.clearRect(0, 0, S, S);
  const T = (txt, x, y, size, col, font = 'Anton', align = 'center') => { ctx.font = `${size}px ${font}`; ctx.fillStyle = col; ctx.textAlign = align; ctx.textBaseline = 'middle'; ctx.fillText(txt, x, y); };
  if (kind === 'hazard') {
    ctx.fillStyle = '#e8c22a'; rr(ctx, 8, 28, S - 16, S - 56, 10); ctx.fill();
    ctx.save(); rr(ctx, 8, 28, S - 16, S - 56, 10); ctx.clip(); ctx.fillStyle = '#15161a';
    for (let i = -S; i < S; i += 34) { ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i + 17, 0); ctx.lineTo(i + 17 + S, S); ctx.lineTo(i + S, S); ctx.fill(); }
    ctx.restore();
    ctx.fillStyle = '#e8c22a'; rr(ctx, 42, 56, S - 84, S - 112, 6); ctx.fill(); T('DANGER', S / 2, S / 2 - 6, 34, '#15161a'); T('HIGH VOLT', S / 2, S / 2 + 22, 18, '#15161a', '700 18px Barlow Condensed');
  } else if (kind === 'k07') {
    ctx.fillStyle = '#ff7a2f'; ctx.beginPath(); ctx.arc(S / 2, S / 2, S * 0.44, 0, TAU); ctx.fill();
    ctx.fillStyle = '#10131c'; ctx.beginPath(); ctx.arc(S / 2, S / 2, S * 0.36, 0, TAU); ctx.fill(); T('K-07', S / 2, S / 2 - 4, 54, '#f3eddc'); T('NIGHT RUNNER', S / 2, S / 2 + 34, 15, '#ff8a3a', '700 15px Barlow Condensed');
  } else if (kind === 'void') {
    ctx.fillStyle = '#101018'; rr(ctx, 6, 34, S - 12, S - 68, 8); ctx.fill(); ctx.strokeStyle = '#ff2d8a'; ctx.lineWidth = 5; rr(ctx, 12, 40, S - 24, S - 80, 6); ctx.stroke(); T('VOID', S / 2, S / 2 - 10, 52, '#35e7ff'); T('FM 99.3', S / 2, S / 2 + 28, 22, '#ff2d8a', '700 22px Barlow Condensed');
  } else if (kind === 'synth') {
    ctx.fillStyle = '#0fb4a4'; rr(ctx, 10, 10, S - 20, S - 20, 26); ctx.fill(); T('SYNTH', S / 2, S / 2 - 8, 42, '#f5f1e4'); T('CALM IN A CAN', S / 2, S / 2 + 26, 17, '#08323a', '700 17px Barlow Condensed');
  } else if (kind === 'barcode') {
    ctx.fillStyle = '#e9e4d6'; rr(ctx, 14, 36, S - 28, S - 72, 4); ctx.fill(); ctx.fillStyle = '#0d0f14'; let x = 30;
    const rnd = mulberry32(7); while (x < S - 34) { const bw = 2 + Math.floor(rnd() * 5); ctx.fillRect(x, 48, bw, 68); x += bw + 2 + Math.floor(rnd() * 3); }
    T('SECTOR 09', S / 2, S - 52, 15, '#0d0f14', '500 15px IBM Plex Mono'); T('PROPERTY OF K-07', S / 2, S - 36, 11, '#0d0f14', '500 11px IBM Plex Mono');
  } else if (kind === 'arrow') {
    ctx.fillStyle = '#35e7ff'; ctx.beginPath(); ctx.arc(S / 2, S / 2, S * 0.42, 0, TAU); ctx.fill();
    ctx.fillStyle = '#0a1622'; ctx.beginPath(); ctx.moveTo(44, S / 2 - 14); ctx.lineTo(S / 2 + 10, S / 2 - 14); ctx.lineTo(S / 2 + 10, S / 2 - 34); ctx.lineTo(S - 40, S / 2); ctx.lineTo(S / 2 + 10, S / 2 + 34); ctx.lineTo(S / 2 + 10, S / 2 + 14); ctx.lineTo(44, S / 2 + 14); ctx.closePath(); ctx.fill();
  } else if (kind === 'warn') {
    ctx.fillStyle = '#f1ead6'; ctx.beginPath(); ctx.moveTo(S / 2, 12); ctx.lineTo(S - 12, S - 26); ctx.lineTo(12, S - 26); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = '#16161a'; ctx.lineWidth = 9; ctx.stroke(); T('!', S / 2, S / 2 + 8, 84, '#16161a'); T('24H ACCESS', S / 2, S * 0.78, 15, '#16161a', '700 15px Barlow Condensed');
  } else if (kind === 'price') {
    ctx.fillStyle = '#efff3b'; ctx.beginPath(); ctx.moveTo(18, 18); ctx.lineTo(S - 52, 18); ctx.lineTo(S - 14, S / 2); ctx.lineTo(S - 52, S - 18); ctx.lineTo(18, S - 18); ctx.closePath(); ctx.fill();
    T('¥50', S / 2 - 16, S / 2 - 6, 44, '#10131c'); T('HOT', S / 2 - 14, S / 2 + 30, 18, '#10131c', '700 18px Barlow Condensed');
  } else if (kind === 'round') {
    ctx.fillStyle = '#ff2d8a'; ctx.beginPath(); ctx.arc(S / 2, S / 2, S * 0.42, 0, TAU); ctx.fill(); T('24H', S / 2, S / 2 - 6, 48, '#fff3e0'); T('OPEN', S / 2, S / 2 + 30, 20, '#fff3e0', '700 20px Barlow Condensed');
  } else { // live
    ctx.fillStyle = '#16161c'; rr(ctx, 8, 48, S - 16, S - 96, 12); ctx.fill(); ctx.fillStyle = '#9bff4d'; ctx.beginPath(); ctx.arc(38, S / 2, 9, 0, TAU); ctx.fill(); T('LIVE', S / 2 + 12, S / 2 - 2, 46, '#9bff4d');
  }
  // scuffed edges and scratches
  const rnd = mulberry32(kind.length * 31 + 3);
  ctx.globalCompositeOperation = 'destination-out';
  for (let k = 0; k < 26; k++) { ctx.fillStyle = `rgba(0,0,0,${0.3 + rnd() * 0.5})`; ctx.fillRect(rnd() * S, rnd() * S, 2 + rnd() * 10, 1 + rnd() * 2.5); }
  ctx.globalCompositeOperation = 'source-over';
  return c;
}

export function makeFlyerCanvas({ seed = 1, title = 'LOST CAT', sub = 'REWARD ¥5000', accent = '#ff2f7d', w = 256, h = 340 } = {}) {
  const c = makeCanvas(w, h), ctx = c.getContext('2d'), rnd = mulberry32(seed * 71 + 3);
  ctx.fillStyle = '#e9e2cf'; ctx.fillRect(0, 0, w, h);
  // yellowing and damp corner
  const g = ctx.createLinearGradient(0, 0, 0, h); g.addColorStop(0, 'rgba(255,250,232,0.35)'); g.addColorStop(0.7, 'rgba(120,100,70,0.06)'); g.addColorStop(1, 'rgba(60,46,30,0.34)'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  ctx.fillStyle = accent; ctx.fillRect(0, 0, w, 16);
  ctx.font = `${Math.min(54, w * 0.86 * 1.7 / title.length)}px Anton`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#17171c';
  ctx.fillText(title, w / 2, 54);
  ctx.font = '700 26px Barlow Condensed'; ctx.fillStyle = accent; ctx.fillText(sub, w / 2, 92);
  // little pictogram
  ctx.fillStyle = '#1b1c22'; ctx.beginPath(); ctx.arc(w / 2, 150, 30, 0, TAU); ctx.fill();
  ctx.fillStyle = '#e9e2cf'; ctx.beginPath(); ctx.arc(w / 2 - 11, 144, 5, 0, TAU); ctx.arc(w / 2 + 11, 144, 5, 0, TAU); ctx.fill();
  ctx.fillStyle = '#1b1c22'; ctx.beginPath(); ctx.moveTo(w / 2 - 22, 128); ctx.lineTo(w / 2 - 10, 110); ctx.lineTo(w / 2 - 2, 126); ctx.fill(); ctx.beginPath(); ctx.moveTo(w / 2 + 22, 128); ctx.lineTo(w / 2 + 10, 110); ctx.lineTo(w / 2 + 2, 126); ctx.fill();
  const words = ['K-07', 'SECTOR 09', 'NIGHT OWL', 'NO FUTURE', 'VOLT', 'VOID', 'SYNTH', '24H', 'LEVEL 4'];
  ctx.fillStyle = '#26262c'; ctx.font = '500 13px IBM Plex Mono';
  for (let k = 0; k < 3; k++) { let line = ''; for (let j = 0; j < 5; j++) line += words[Math.floor(rnd() * words.length)] + ' '; ctx.fillText(line.trim(), w / 2, 204 + k * 19); }
  // tear-off tabs
  ctx.strokeStyle = 'rgba(30,30,36,0.6)'; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.moveTo(0, h - 52); ctx.lineTo(w, h - 52); ctx.stroke();
  for (let i = 0; i < 7; i++) {
    const x = (i + 0.5) * w / 7; ctx.beginPath(); ctx.moveTo(i * w / 7, h - 52); ctx.lineTo(i * w / 7, h); ctx.stroke();
    if (rnd() > 0.25) { ctx.save(); ctx.translate(x, h - 26); ctx.rotate(Math.PI / 2); ctx.fillStyle = '#26262c'; ctx.font = '500 11px IBM Plex Mono'; ctx.fillText('K-07 · 555-0199', 0, 0); ctx.restore(); }
  }
  // crease + print wear
  ctx.fillStyle = 'rgba(255,255,255,0.16)'; ctx.fillRect(0, h * 0.5, w, 2); ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.fillRect(0, h * 0.5 + 2, w, 2);
  for (let k = 0; k < 60; k++) { ctx.fillStyle = rnd() > 0.5 ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.1)'; ctx.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 9, 1 + rnd() * 2); }
  const bl = ctx.createRadialGradient(w * 0.9, h * 0.95, 0, w * 0.9, h * 0.95, w * 0.45); bl.addColorStop(0, 'rgba(40,26,14,0.55)'); bl.addColorStop(1, 'rgba(40,26,14,0)'); ctx.fillStyle = bl; ctx.fillRect(0, 0, w, h);
  return c;
}

// Lit room seen through a side-wall window: curtains, lamp, furniture, silhouettes.
export function makeInteriorCanvas({ seed = 1, mood = 'warm', S = 512 } = {}) {
  const c = makeCanvas(S, S), ctx = c.getContext('2d'), rnd = mulberry32(seed * 89 + 13);
  const pal = {
    warm: { wall: ['#3a1a10', '#a8551f', '#e39a4a'], glow: '#ffd28a', amb: 'rgba(255,150,60,' },
    cool: { wall: ['#0a1626', '#143a5c', '#2f7aa6'], glow: '#9fe8ff', amb: 'rgba(80,190,255,' },
    tv: { wall: ['#070b1c', '#1d1746', '#4a2a88'], glow: '#8fe6ff', amb: 'rgba(110,160,255,' },
    neon: { wall: ['#1a0622', '#6a0f52', '#d12a86'], glow: '#ff8ec8', amb: 'rgba(255,70,170,' },
    blinds: { wall: ['#2a1a0c', '#8a4a18', '#f0a040'], glow: '#ffe2a0', amb: 'rgba(255,180,90,' },
    green: { wall: ['#07160f', '#124a32', '#2a8a5c'], glow: '#a8ffcc', amb: 'rgba(90,255,170,' },
  }[mood] || null;
  const P = pal;
  const g = ctx.createLinearGradient(0, 0, 0, S); g.addColorStop(0, P.wall[0]); g.addColorStop(0.45, P.wall[1]); g.addColorStop(1, P.wall[2]);
  ctx.fillStyle = g; ctx.fillRect(0, 0, S, S);
  // wall texture: stripes / tiles
  if (mood === 'green' || seed % 2 === 0) { ctx.strokeStyle = 'rgba(0,0,0,0.22)'; ctx.lineWidth = 2; for (let y = 60; y < S * 0.74; y += 46) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(S, y); ctx.stroke(); } for (let x = 0; x < S; x += 46) { ctx.beginPath(); ctx.moveTo(x, 60); ctx.lineTo(x, S * 0.74); ctx.stroke(); } }
  else { for (let x = 0; x < S; x += 26) { ctx.fillStyle = `rgba(0,0,0,${0.05 + (x / 26 % 2) * 0.06})`; ctx.fillRect(x, 0, 13, S * 0.74); } }
  // window-side light wash
  const lw = ctx.createRadialGradient(S * 0.62, S * 0.3, 10, S * 0.62, S * 0.3, S * 0.62); lw.addColorStop(0, P.glow); lw.addColorStop(0.4, rgba(P.glow, 0.42)); lw.addColorStop(1, rgba(P.glow, 0));
  ctx.fillStyle = lw; ctx.fillRect(0, 0, S, S);
  // floor / table line
  ctx.fillStyle = 'rgba(8,6,8,0.72)'; ctx.fillRect(0, S * 0.76, S, S * 0.24);
  ctx.fillStyle = 'rgba(255,220,180,0.12)'; ctx.fillRect(0, S * 0.76, S, 5);
  // back wall furniture silhouettes
  ctx.fillStyle = 'rgba(8,6,10,0.82)';
  if (mood === 'green') { // shelves + plants
    for (const sy of [S * 0.3, S * 0.46, S * 0.62]) { ctx.fillRect(S * 0.08, sy, S * 0.5, 7); for (let k = 0; k < 7; k++) { ctx.fillRect(S * 0.11 + k * 32 + rnd() * 6, sy - 22 - rnd() * 14, 16 + rnd() * 8, 22 + rnd() * 14); } }
    for (let k = 0; k < 3; k++) { const px = S * (0.66 + k * 0.1); for (let a = 0; a < 5; a++) { ctx.save(); ctx.translate(px, S * 0.72); ctx.rotate((a - 2) * 0.34); ctx.beginPath(); ctx.ellipse(0, -44, 10, 44, 0, 0, TAU); ctx.fill(); ctx.restore(); } ctx.fillRect(px - 14, S * 0.7, 28, 38); }
  } else if (mood === 'tv') { // CRT glow + figure
    const tv = ctx.createRadialGradient(S * 0.66, S * 0.44, 4, S * 0.66, S * 0.44, S * 0.4); tv.addColorStop(0, '#d8f6ff'); tv.addColorStop(0.2, '#5fd0ff'); tv.addColorStop(0.55, 'rgba(90,120,255,0.35)'); tv.addColorStop(1, 'rgba(60,60,200,0)');
    ctx.fillStyle = tv; ctx.fillRect(0, 0, S, S);
    ctx.fillStyle = '#0a0c18'; rr(ctx, S * 0.46, S * 0.3, S * 0.4, S * 0.3, 10); ctx.fill(); ctx.fillStyle = '#7fe2ff'; ctx.fillRect(S * 0.49, S * 0.33, S * 0.34, S * 0.23);
    ctx.fillStyle = 'rgba(10,14,30,0.34)'; for (let y = S * 0.33; y < S * 0.56; y += 8) ctx.fillRect(S * 0.49, y, S * 0.34, 3);
    ctx.fillStyle = 'rgba(8,6,12,0.9)'; ctx.beginPath(); ctx.arc(S * 0.3, S * 0.5, S * 0.075, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.ellipse(S * 0.3, S * 0.74, S * 0.11, S * 0.2, 0, 0, TAU); ctx.fill();
  } else if (mood === 'blinds') { // venetian blinds + cat on the sill
    for (let y = 20; y < S * 0.62; y += 20) { ctx.fillStyle = 'rgba(18,12,8,0.86)'; ctx.fillRect(0, y, S, 12); ctx.fillStyle = rgba(P.glow, 0.4); ctx.fillRect(0, y + 12, S, 4); }
    ctx.fillStyle = 'rgba(8,6,10,0.92)'; const cx = S * 0.68, cy = S * 0.71; ctx.beginPath(); ctx.ellipse(cx, cy, 34, 24, 0, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.arc(cx - 26, cy - 22, 17, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.moveTo(cx - 38, cy - 34); ctx.lineTo(cx - 34, cy - 52); ctx.lineTo(cx - 24, cy - 38); ctx.fill(); ctx.beginPath(); ctx.moveTo(cx - 22, cy - 38); ctx.lineTo(cx - 14, cy - 52); ctx.lineTo(cx - 10, cy - 32); ctx.fill();
    // potted plant left
    ctx.fillStyle = 'rgba(10,8,8,0.9)'; ctx.fillRect(S * 0.12, S * 0.62, 46, 52); for (let a = 0; a < 5; a++) { ctx.save(); ctx.translate(S * 0.12 + 23, S * 0.62); ctx.rotate((a - 2) * 0.36); ctx.beginPath(); ctx.ellipse(0, -52, 12, 54, 0, 0, TAU); ctx.fill(); ctx.restore(); }
  } else { // warm / cool / neon: curtains + table lamp + boxes + frame
    // picture frame
    ctx.strokeStyle = 'rgba(10,8,10,0.8)'; ctx.lineWidth = 8; ctx.strokeRect(S * 0.14, S * 0.14, S * 0.2, S * 0.24); ctx.fillStyle = rgba(P.glow, 0.3); ctx.fillRect(S * 0.16, S * 0.165, S * 0.16, S * 0.19);
    // shelf with clutter
    ctx.fillStyle = 'rgba(10,8,10,0.8)'; ctx.fillRect(S * 0.12, S * 0.52, S * 0.52, 8);
    for (let k = 0; k < 8; k++) { const bh = 18 + rnd() * 30; ctx.fillRect(S * 0.15 + k * 30, S * 0.52 - bh, 12 + rnd() * 12, bh); }
    // lamp on side table
    const lx = S * 0.76, ly = S * 0.42;
    ctx.fillStyle = 'rgba(12,8,8,0.88)'; ctx.fillRect(lx - 36, S * 0.69, 72, 10); ctx.fillRect(lx - 28, S * 0.69, 8, S * 0.07); ctx.fillRect(lx + 20, S * 0.69, 8, S * 0.07);
    ctx.beginPath(); ctx.moveTo(lx - 34, ly + 12); ctx.lineTo(lx + 34, ly + 12); ctx.lineTo(lx + 20, ly - 40); ctx.lineTo(lx - 20, ly - 40); ctx.closePath(); ctx.fill();
    ctx.fillRect(lx - 4, ly + 12, 8, 62);
    const lg = ctx.createRadialGradient(lx, ly + 8, 4, lx, ly + 8, 120); lg.addColorStop(0, rgba(P.glow, 0.98)); lg.addColorStop(0.3, rgba(P.glow, 0.6)); lg.addColorStop(1, rgba(P.glow, 0)); ctx.fillStyle = lg; ctx.beginPath(); ctx.arc(lx, ly + 10, 120, 0, TAU); ctx.fill();
  }
  // curtains on the left and right edges
  for (const side of [0, 1]) {
    const cw = S * (0.16 + (mood === 'warm' ? 0.04 : 0));
    const x0 = side === 0 ? 0 : S - cw;
    for (let i = 0; i < 9; i++) {
      const fx = x0 + (i / 9) * cw, fw = cw / 9;
      const shade = 0.55 + 0.45 * Math.sin(i * 1.7 + side) * 0.5 + 0.2;
      const cg = ctx.createLinearGradient(fx, 0, fx + fw, 0); cg.addColorStop(0, `rgba(10,6,10,${0.86 * shade})`); cg.addColorStop(0.5, rgba(P.wall[1], 0.3)); cg.addColorStop(1, `rgba(8,5,9,${0.9 * shade})`);
      ctx.fillStyle = cg; ctx.fillRect(fx, 0, fw + 1, S);
    }
    // curtain rail
    ctx.fillStyle = 'rgba(6,5,8,0.9)'; ctx.fillRect(0, 8, S, 10);
  }
  // soft inner vignette so the frame is not a flat box
  const vg = ctx.createRadialGradient(S / 2, S * 0.45, S * 0.2, S / 2, S * 0.5, S * 0.78); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(4,4,8,0.62)'); ctx.fillStyle = vg; ctx.fillRect(0, 0, S, S);
  // dust/haze speckle
  for (let k = 0; k < 90; k++) { ctx.fillStyle = rgba(P.glow, 0.04 + rnd() * 0.1); ctx.beginPath(); ctx.arc(rnd() * S, rnd() * S, 0.8 + rnd() * 2, 0, TAU); ctx.fill(); }
  return c;
}

export function makeDoorCanvas({ label = 'STAFF ONLY', seed = 1, base = [64, 78, 92], w = 384, h = 768, accent = '#e8c22a' } = {}) {
  const c = makeCanvas(w, h), ctx = c.getContext('2d'), img = ctx.createImageData(w, h), d = img.data, rnd = mulberry32(seed * 37 + 5);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = x / w, v = y / h;
    const n1 = fbmP(u * 5, v * 5, 5, seed + 3, 4), n2 = fbmP(u * 18, v * 18, 18, seed + 7, 3), n3 = fbmP(u * 60, v * 60, 60, seed + 11, 2);
    const tone = 0.72 + (n1 - 0.5) * 0.36 + (n2 - 0.5) * 0.22 + (n3 - 0.5) * 0.12;
    let R = base[0] * tone, G = base[1] * tone, B = base[2] * tone;
    // peeling paint near the bottom, rust blooms
    const peel = Math.max(0, fbmP(u * 6 + 3, v * 6 + 2, 6, seed + 19, 4) - 0.5) * 2.4 * Math.pow(v, 1.4);
    const pk = Math.min(1, peel);
    R = R * (1 - pk) + 104 * pk; G = G * (1 - pk) + 56 * pk; B = B * (1 - pk) + 26 * pk;
    // grime runs from top and bottom splash
    const run = Math.pow(fbmP(u * 14, v * 1.2, 14, seed + 23, 3), 2.2) * 0.5;
    const splash = Math.pow(v, 4) * 0.5;
    const dirt = 1 - run - splash - Math.max(0, fbmP(u * 4, v * 4, 4, seed + 29, 3) - 0.45) * 0.5;
    R *= dirt; G *= dirt; B *= dirt;
    const i = (y * w + x) * 4; d[i] = clamp(R); d[i + 1] = clamp(G); d[i + 2] = clamp(B); d[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  // recessed panels
  const panel = (x, y, pw, ph) => {
    ctx.fillStyle = 'rgba(0,0,0,0.26)'; ctx.fillRect(x, y, pw, ph);
    ctx.fillStyle = 'rgba(255,255,255,0.07)'; ctx.fillRect(x + 5, y + 5, pw - 10, ph - 10);
    ctx.strokeStyle = 'rgba(6,8,12,0.55)'; ctx.lineWidth = 5; ctx.strokeRect(x, y, pw, ph);
    ctx.strokeStyle = 'rgba(220,228,240,0.14)'; ctx.lineWidth = 2; ctx.strokeRect(x + 5, y + 5, pw - 10, ph - 10);
  };
  panel(w * 0.12, h * 0.06, w * 0.76, h * 0.42); panel(w * 0.12, h * 0.52, w * 0.76, h * 0.3);
  // rivets
  for (let k = 0; k < 12; k++) { const yy = h * (0.03 + k * 0.085); for (const xx of [w * 0.055, w * 0.945]) { ctx.fillStyle = 'rgba(8,10,14,0.7)'; ctx.beginPath(); ctx.arc(xx + 1.5, yy + 2, 4, 0, TAU); ctx.fill(); ctx.fillStyle = 'rgba(190,200,214,0.5)'; ctx.beginPath(); ctx.arc(xx, yy, 3.4, 0, TAU); ctx.fill(); } }
  // kick plate (scuffed steel)
  const kg = ctx.createLinearGradient(0, h * 0.84, 0, h * 0.97); kg.addColorStop(0, '#7f8a99'); kg.addColorStop(0.5, '#5a6472'); kg.addColorStop(1, '#3c444f'); ctx.fillStyle = kg; ctx.fillRect(w * 0.06, h * 0.845, w * 0.88, h * 0.125);
  for (let k = 0; k < 40; k++) { ctx.strokeStyle = rnd() < 0.5 ? 'rgba(220,228,240,0.28)' : 'rgba(10,12,16,0.4)'; ctx.lineWidth = 1 + rnd() * 2; const x = w * (0.07 + rnd() * 0.84), y = h * (0.85 + rnd() * 0.11); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 10 + rnd() * 40, y + (rnd() - 0.5) * 8); ctx.stroke(); }
  // stencilled label
  ctx.save(); ctx.translate(w / 2, h * 0.24); ctx.font = `${Math.min(58, (w * 0.8) / (label.length * 0.52))}px Anton`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(10,12,16,0.35)'; ctx.fillText(label, 2, 3);
  ctx.fillStyle = accent; ctx.globalAlpha = 0.88; ctx.fillText(label, 0, 0); ctx.globalAlpha = 0.4; ctx.fillStyle = '#2a2c30'; ctx.fillText(label, 0, 0);
  ctx.restore();
  // small authority plate + worn sticker
  ctx.fillStyle = '#d9d3c4'; ctx.fillRect(w * 0.56, h * 0.47, w * 0.3, h * 0.035); ctx.fillStyle = '#181a20'; ctx.font = '700 15px Barlow Condensed'; ctx.textAlign = 'center'; ctx.fillText('SECTOR 09 · LEVEL 4', w * 0.71, h * 0.492);
  ctx.fillStyle = 'rgba(53,231,255,0.8)'; ctx.beginPath(); ctx.arc(w * 0.2, h * 0.47, 24, 0, TAU); ctx.fill(); ctx.fillStyle = '#0c1520'; ctx.font = '700 17px Barlow Condensed'; ctx.fillText('K-07', w * 0.2, h * 0.477);
  // scratches
  for (let k = 0; k < 70; k++) { ctx.strokeStyle = rnd() < 0.5 ? `rgba(220,228,238,${0.05 + rnd() * 0.14})` : `rgba(8,10,14,${0.1 + rnd() * 0.2})`; ctx.lineWidth = 0.6 + rnd() * 1.4; const x = rnd() * w, y = rnd() * h, a = rnd() * TAU, l = 6 + rnd() * 34; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); ctx.stroke(); }
  return c;
}

// Painted shop sign for walls and fascias (no light emission; lit by the scene lights).
export function makePaintedSignCanvas({ text = 'VOID ARCADE', sub = 'TOKENS · PRIZES · 24H', bg = '#12161f', ink = '#f2ecdc', accent = '#ff2d8a', w = 1024, h = 256, seed = 1, border = true, icon = null } = {}) {
  const c = makeCanvas(w, h), ctx = c.getContext('2d'), rnd = mulberry32(seed * 41 + 3);
  ctx.fillStyle = bg; ctx.fillRect(0, 0, w, h);
  // painted panel variation (roller streaks + faded patches)
  for (let y = 0; y < h; y += 3) { ctx.fillStyle = `rgba(255,255,255,${0.012 + rnd() * 0.02})`; ctx.fillRect(0, y, w, 1.2); }
  const g = ctx.createLinearGradient(0, 0, 0, h); g.addColorStop(0, 'rgba(255,255,255,0.08)'); g.addColorStop(0.5, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(0,0,0,0.3)'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  if (border) { ctx.strokeStyle = accent; ctx.lineWidth = 8; ctx.strokeRect(12, 12, w - 24, h - 24); ctx.strokeStyle = 'rgba(0,0,0,0.4)'; ctx.lineWidth = 2; ctx.strokeRect(22, 22, w - 44, h - 44); }
  const fs = Math.min(h * (sub ? 0.56 : 0.66), (w * (icon ? 0.66 : 0.84)) / Math.max(1, text.length * 0.58));
  ctx.font = `${fs}px Anton`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const tx = icon ? w * 0.58 : w / 2, ty = sub ? h * 0.43 : h * 0.52;
  ctx.fillStyle = 'rgba(0,0,0,0.45)'; ctx.fillText(text, tx + 5, ty + 6);
  ctx.fillStyle = ink; ctx.fillText(text, tx, ty);
  if (sub) { ctx.font = `700 ${h * 0.17}px Barlow Condensed`; ctx.fillStyle = accent; ctx.fillText(sub, tx, h * 0.8); }
  if (icon === 'arrow') { ctx.fillStyle = accent; ctx.beginPath(); ctx.moveTo(56, h * 0.36); ctx.lineTo(120, h * 0.36); ctx.lineTo(120, h * 0.2); ctx.lineTo(190, h * 0.5); ctx.lineTo(120, h * 0.8); ctx.lineTo(120, h * 0.64); ctx.lineTo(56, h * 0.64); ctx.closePath(); ctx.fill(); }
  else if (icon === 'glass') { ctx.strokeStyle = accent; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(70, h * 0.2); ctx.lineTo(150, h * 0.2); ctx.lineTo(136, h * 0.56); ctx.lineTo(84, h * 0.56); ctx.closePath(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(110, h * 0.56); ctx.lineTo(110, h * 0.84); ctx.moveTo(78, h * 0.84); ctx.lineTo(142, h * 0.84); ctx.stroke(); }
  // paint wear: scratches, chips, rust bleeds from screws
  for (const [sx, sy] of [[26, 26], [w - 26, 26], [26, h - 26], [w - 26, h - 26]]) {
    ctx.fillStyle = 'rgba(12,12,14,0.8)'; ctx.beginPath(); ctx.arc(sx, sy, 6, 0, TAU); ctx.fill();
    const rg = ctx.createLinearGradient(sx, sy, sx, sy + 70); rg.addColorStop(0, 'rgba(120,58,20,0.6)'); rg.addColorStop(1, 'rgba(120,58,20,0)'); ctx.fillStyle = rg; ctx.fillRect(sx - 4, sy, 8, 70);
  }
  for (let k = 0; k < 130; k++) { ctx.fillStyle = rnd() < 0.6 ? `rgba(10,10,12,${0.08 + rnd() * 0.2})` : `rgba(230,230,230,${0.04 + rnd() * 0.1})`; ctx.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 26, 1 + rnd() * 3); }
  for (let k = 0; k < 14; k++) { ctx.fillStyle = `rgba(16,14,12,${0.2 + rnd() * 0.3})`; ctx.beginPath(); ctx.ellipse(rnd() * w, rnd() * h, 3 + rnd() * 16, 2 + rnd() * 5, rnd() * 3, 0, TAU); ctx.fill(); }
  const vg = ctx.createLinearGradient(0, 0, 0, h); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.45)'); ctx.fillStyle = vg; ctx.fillRect(0, 0, w, h);
  return c;
}

export function makeMenuBoardCanvas({ w = 512, h = 640, seed = 1 } = {}) {
  const c = makeCanvas(w, h), ctx = c.getContext('2d'), rnd = mulberry32(seed * 13 + 7);
  ctx.fillStyle = '#14110e'; ctx.fillRect(0, 0, w, h);
  ctx.fillStyle = '#f1e7cf'; ctx.fillRect(18, 18, w - 36, h - 36);
  ctx.fillStyle = '#b8321f'; ctx.fillRect(18, 18, w - 36, 84);
  ctx.font = '58px Anton'; ctx.textAlign = 'center'; ctx.fillStyle = '#f6ecd4'; ctx.fillText('NIGHT OWL', w / 2, 78);
  const items = [['TONKOTSU', '¥ 980'], ['MISO', '¥ 880'], ['SHOYU', '¥ 850'], ['SPICY TAN-TAN', '¥ 1050'], ['GYOZA ×6', '¥ 500'], ['KARAAGE', '¥ 650'], ['EXTRA CHASHU', '¥ 300'], ['BEER', '¥ 550'], ['HIGHBALL', '¥ 480'], ['GENMAICHA', '¥ 250']];
  ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  items.forEach(([n, p], i) => {
    const y = 156 + i * 46;
    ctx.font = '700 32px Barlow Condensed'; ctx.fillStyle = '#1b1714'; ctx.fillText(n, 42, y);
    ctx.font = '500 25px IBM Plex Mono'; ctx.textAlign = 'right'; ctx.fillStyle = '#b8321f'; ctx.fillText(p, w - 42, y); ctx.textAlign = 'left';
    ctx.strokeStyle = 'rgba(30,24,20,0.25)'; ctx.lineWidth = 2; ctx.setLineDash([3, 7]); ctx.beginPath(); ctx.moveTo(46, y + 20); ctx.lineTo(w - 46, y + 20); ctx.stroke(); ctx.setLineDash([]);
  });
  for (let k = 0; k < 40; k++) { ctx.fillStyle = `rgba(60,44,26,${0.03 + rnd() * 0.08})`; ctx.fillRect(rnd() * w, rnd() * h, 10 + rnd() * 40, 2); }
  const g = ctx.createLinearGradient(0, h * 0.7, 0, h); g.addColorStop(0, 'rgba(30,20,10,0)'); g.addColorStop(1, 'rgba(30,20,10,0.35)'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  return c;
}
