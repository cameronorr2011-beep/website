// Procedural texture library. Every pixel in the film comes from code in this folder.
// No external images, models, fonts or HDRIs are loaded by the scene.
import * as THREE from 'three';

export const TAU = Math.PI * 2;

export function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function hash2(x, y, s = 0) {
  let h = (Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(s | 0, 1442695041)) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967295;
}
const sm = (t) => t * t * (3 - 2 * t);
export function vnoise(x, y, s = 0) {
  const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy;
  const a = hash2(ix, iy, s), b = hash2(ix + 1, iy, s), c = hash2(ix, iy + 1, s), d = hash2(ix + 1, iy + 1, s);
  const u = sm(fx), v = sm(fy);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
export function fbm(x, y, s = 0, oct = 4, lac = 2, gain = 0.5) {
  let amp = 0.5, f = 1, sum = 0, norm = 0;
  for (let i = 0; i < oct; i++) { sum += amp * vnoise(x * f, y * f, s + i * 31); norm += amp; amp *= gain; f *= lac; }
  return sum / norm;
}
function noiseP(x, y, per, s) {
  const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy;
  const w = (i) => ((i % per) + per) % per;
  const a = hash2(w(ix), w(iy), s), b = hash2(w(ix + 1), w(iy), s), c = hash2(w(ix), w(iy + 1), s), d = hash2(w(ix + 1), w(iy + 1), s);
  const u = sm(fx), v = sm(fy);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
export function fbmP(x, y, per, s = 0, oct = 4, gain = 0.5) {
  let amp = 0.5, f = 1, sum = 0, norm = 0;
  for (let i = 0; i < oct; i++) { sum += amp * noiseP(x * f, y * f, per * f, s + i * 37); norm += amp; amp *= gain; f *= 2; }
  return sum / norm;
}

export function makeCanvas(w, h) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; return c;
}
export function clamp(v, a = 0, b = 255) { return v < a ? a : v > b ? b : v; }
export function rgbStr(r, g, b, a = 1) { return `rgba(${Math.round(clamp(r))},${Math.round(clamp(g))},${Math.round(clamp(b))},${a})`; }
export function hexToRgb(hex) {
  if (typeof hex !== 'string') return [hex.r * 255, hex.g * 255, hex.b * 255];
  const h = hex.replace('#', '');
  return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
}
export function mixRgb(a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }
export function lighten(hex, t) { const c = hexToRgb(hex); return rgbStr(...mixRgb(c, [255, 255, 255], t)); }
export function darken(hex, t) { const c = hexToRgb(hex); return rgbStr(...mixRgb(c, [0, 0, 0], t)); }

export function canvasTex(canvas, { srgb = true, repeat = null, wrap = true, aniso = 8, minFilter = null } = {}) {
  const t = new THREE.CanvasTexture(canvas);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; else t.colorSpace = THREE.NoColorSpace;
  if (wrap) { t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.RepeatWrapping; }
  if (repeat) t.repeat.set(repeat[0], repeat[1]);
  t.anisotropy = aniso;
  if (minFilter) t.minFilter = minFilter;
  t.needsUpdate = true;
  return t;
}

export function normalFromHeight(height, w, h, strength = 2.0, wrap = true) {
  const c = makeCanvas(w, h), ctx = c.getContext('2d'), img = ctx.createImageData(w, h), d = img.data;
  const W = (i) => wrap ? ((i % w) + w) % w : Math.max(0, Math.min(w - 1, i));
  const H = (j) => wrap ? ((j % h) + h) % h : Math.max(0, Math.min(h - 1, j));
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const l = height[H(y) * w + W(x - 1)], r = height[H(y) * w + W(x + 1)];
    const u = height[H(y - 1) * w + W(x)], dn = height[H(y + 1) * w + W(x)];
    let nx = (l - r) * strength, ny = (u - dn) * strength, nz = 1.0;
    const len = Math.hypot(nx, ny, nz) || 1; nx /= len; ny /= len; nz /= len;
    const i = (y * w + x) * 4;
    d[i] = (nx * 0.5 + 0.5) * 255; d[i + 1] = (ny * 0.5 + 0.5) * 255; d[i + 2] = (nz * 0.5 + 0.5) * 255; d[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  return c;
}

// Generates a grayscale-ish roughness canvas from a callback returning 0..1 (0 smooth, 1 rough).
export function mapCanvas(w, h, fn) {
  const c = makeCanvas(w, h), ctx = c.getContext('2d'), img = ctx.createImageData(w, h), d = img.data;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const col = fn(x / w, y / h, x, y), i = (y * w + x) * 4;
    d[i] = clamp(col[0]); d[i + 1] = clamp(col[1]); d[i + 2] = clamp(col[2]); d[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  return c;
}

// ---------------------------------------------------------------------------
// Asphalt
// ---------------------------------------------------------------------------
export function makeAsphaltMaps() {
  const S = 1024;
  const height = new Float32Array(S * S);
  const albedo = makeCanvas(S, S), actx = albedo.getContext('2d'), aimg = actx.createImageData(S, S), ad = aimg.data;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S;
    const big = fbmP(u * 5, v * 5, 5, 11, 4);
    const med = fbmP(u * 18, v * 18, 18, 23, 3);
    const fine = hash2(x, y, 41);
    const grain = fbmP(u * 90, v * 90, 90, 51, 2);
    let base = 20 + big * 18 + med * 13 + grain * 18 + (fine - 0.5) * 14;
    const warm = fbmP(u * 4, v * 4, 4, 71, 3) - 0.5;
    let r = base + warm * 9 + 2, g = base + 1 + warm * 3, b = base + 8 - warm * 4;
    // tar repair patches: darker, smoother
    const patch = fbmP(u * 3 + 2.3, v * 3 + 1.1, 4, 131, 3);
    if (patch > 0.59) { const k = Math.min(1, (patch - 0.59) * 12); r *= 1 - 0.35 * k; g *= 1 - 0.34 * k; b *= 1 - 0.30 * k; base *= 1 - 0.25 * k; }
    const i = (y * S + x) * 4;
    ad[i] = clamp(r); ad[i + 1] = clamp(g); ad[i + 2] = clamp(b); ad[i + 3] = 255;
    height[y * S + x] = 0.42 + big * 0.16 + med * 0.22 + grain * 0.25 + (fine - 0.5) * 0.18 - (patch > 0.59 ? 0.08 : 0);
  }
  actx.putImageData(aimg, 0, 0);
  const rnd = mulberry32(991);
  // aggregate stones
  for (let k = 0; k < 26000; k++) {
    const x = rnd() * S, y = rnd() * S, r = 0.5 + rnd() * 1.8;
    const bright = rnd();
    const c = bright > 0.72 ? 120 + rnd() * 60 : bright > 0.4 ? 70 + rnd() * 30 : 12 + rnd() * 16;
    actx.fillStyle = rgbStr(c, c + (bright > 0.72 ? 2 : 0), c + 4, 0.22 + rnd() * 0.5);
    actx.beginPath(); actx.ellipse(x, y, r, r * (0.5 + rnd() * 0.5), rnd() * 3, 0, TAU); actx.fill();
  }
  // cracks (hand-walked, tile-seamless enough because they avoid wrap border)
  const crack = (x0, y0, len, seed) => {
    const rr = mulberry32(seed); let x = x0, y = y0, ang = rr() * TAU;
    actx.strokeStyle = 'rgba(4,5,8,0.82)'; actx.lineWidth = 1.6 + rr() * 1.6; actx.lineCap = 'round';
    actx.beginPath(); actx.moveTo(x, y);
    for (let i = 0; i < len; i++) {
      ang += (rr() - 0.5) * 0.9; x += Math.cos(ang) * (5 + rr() * 8); y += Math.sin(ang) * (5 + rr() * 8);
      actx.lineTo(x, y);
      if (rr() < 0.13) { actx.moveTo(x, y); actx.lineTo(x + (rr() - 0.5) * 34, y + (rr() - 0.5) * 34); actx.moveTo(x, y); }
    }
    actx.stroke();
  };
  for (let k = 0; k < 9; k++) crack(rnd() * S, rnd() * S, 14 + rnd() * 26, 500 + k);
  // oil stains
  for (let k = 0; k < 16; k++) {
    const x = rnd() * S, y = rnd() * S, r = 24 + rnd() * 90;
    const gr = actx.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, 'rgba(4,6,10,0.34)'); gr.addColorStop(0.6, 'rgba(5,7,11,0.16)'); gr.addColorStop(1, 'rgba(5,7,11,0)');
    actx.fillStyle = gr; actx.fillRect(x - r, y - r, r * 2, r * 2);
  }

  // roughness maps: dry (matte) and wet (slick puddles)
  const roughDry = mapCanvas(S, S, (u, v) => { const n = fbmP(u * 7, v * 7, 7, 211, 3); const c = 214 + n * 34; return [c, c, c]; });
  const roughWet = mapCanvas(S, S, (u, v, x, y) => {
    const n = fbmP(u * 8, v * 8, 8, 211, 3), f = fbmP(u * 24, v * 24, 24, 301, 2);
    const c = 78 + n * 76 + f * 40; return [c, c, c];
  });
  const normal = normalFromHeight(height, S, S, 3.4, true);
  return {
    map: canvasTex(albedo, { srgb: true, repeat: [1, 1] }),
    normalMap: canvasTex(normal, { srgb: false, repeat: [1, 1] }),
    roughnessDry: canvasTex(roughDry, { srgb: false, repeat: [1, 1] }),
    roughnessWet: canvasTex(roughWet, { srgb: false, repeat: [1, 1] }),
  };
}

// A large-scale, non-repeating mask for the ground:
// R = puddle (1 in standing water), G = wet grime variation, B = dry dirt variation.
export function makeGroundMask(seed = 900) {
  const S = 1024;
  const c = mapCanvas(S, S, (u, v, x, y) => {
    // elongated puddles (stretch across the street, compress along depth)
    const field = fbm(u * 3.4 + 4.7, v * 4.6 + 1.9, seed, 5) * 0.66
      + fbm(u * 8.5 + 1.1, v * 12.0 + 3.3, seed + 7, 3) * 0.22
      + fbm(u * 22 + 5.0, v * 28 + 9.0, seed + 13, 2) * 0.12;
    // bias puddles toward the foreground (v high near camera? ground plane uv v grows with +z)
    const fg = Math.max(0, (v - 0.42)) * 0.16;
    const gutter = Math.pow(Math.abs(Math.abs(u - 0.5) * 2 - 0.78), 2) * 0.10;
    const pf = field + fg + gutter;
    let puddle = Math.min(1, Math.max(0, (pf - 0.545) / 0.045));
    puddle = puddle * puddle * (3 - 2 * puddle);
    const grime = fbm(u * 6, v * 10, seed + 21, 4);
    const dirt = fbm(u * 5 + 9, v * 7 + 3, seed + 33, 4);
    return [puddle * 255, Math.min(255, grime * 255 * 1.25), dirt * 255];
  });
  return c;
}

// ---------------------------------------------------------------------------
// Brick, concrete, corrugated shutter, metal
// ---------------------------------------------------------------------------
export function makeBrickMaps({ seed = 1, base = [76, 62, 58], mortar = [40, 40, 44], repeat = [1, 1] } = {}) {
  const S = 1024, height = new Float32Array(S * S);
  const albedo = makeCanvas(S, S), actx = albedo.getContext('2d'), img = actx.createImageData(S, S), d = img.data;
  const rows = 16, cols = 5.333; // bricks per tile
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S;
    const row = Math.floor(v * rows), fy = v * rows - row;
    const offset = (row % 2) * 0.5;
    const colf = u * cols + offset, col = Math.floor(colf), fx = colf - col;
    const bh = hash2(col, row, seed * 13 + 5), bh2 = hash2(col + 7, row + 3, seed * 7 + 11), bh3 = hash2(col + 3, row + 9, seed * 5 + 29);
    const mx = Math.min(fx, 1 - fx) / cols, my = Math.min(fy, 1 - fy) / rows;
    const edge = Math.min(mx, my);
    const mortarW = 0.0020 + hash2(col, row, 81) * 0.0016;
    const bevel = Math.min(1, Math.max(0, (edge - mortarW) / 0.0055));
    // chipped / spalled corners on roughly one brick in seven
    const cdx = Math.min(fx, 1 - fx), cdy = Math.min(fy, 1 - fy);
    const cnum = Math.hypot(cdx * 5.333, cdy * 16) / 0.030;
    const chipR = hash2(col * 3 + 1, row * 5 + 2, seed + 101) > 0.86 ? 0.55 + hash2(col, row, seed + 103) * 0.6 : 0;
    const chipped = chipR > 0 && cnum < chipR && hash2(Math.floor(cdx * 40), Math.floor(cdy * 40), seed + 107) > 0.3;
    const broken = bh3 < 0.035; // a few missing / broken faces
    const isMortar = edge < mortarW * 1.2;
    const n1 = fbmP(u * 9, v * 9, 9, seed + 2, 4), n2 = fbmP(u * 46, v * 46, 46, seed + 9, 2), n3 = fbmP(u * 150, v * 150, 150, seed + 13, 2);
    const grime = fbmP(u * 3.2, v * 2.2, 4, seed + 17, 4);
    const streak = Math.pow(fbmP(u * 14, v * 1.4, 14, seed + 23, 3), 2.2);
    const efflor = Math.max(0, fbmP(u * 5 + 3, v * 5 + 7, 5, seed + 61, 4) - 0.56) * 2.2;
    const mossN = Math.max(0, fbmP(u * 6 + 9, v * 6 + 2, 6, seed + 71, 4) - 0.52) * 2.4;
    let r, g, b, h;
    if (isMortar || chipped || broken) {
      const m = 0.86 + n3 * 0.3;
      r = (mortar[0] + n2 * 24) * m; g = (mortar[1] + n2 * 23) * m; b = (mortar[2] + n2 * 26) * m;
      if (broken) { r *= 0.7; g *= 0.7; b *= 0.74; }
      h = (broken ? 0.05 : 0.16) + n2 * 0.12;
    } else {
      const tone = 0.62 + bh * 0.62 + (n1 - 0.5) * 0.42 + (n2 - 0.5) * 0.16;
      const warm = (bh2 - 0.5) * 30; // per-brick hue shift: some redder, some cooler
      r = base[0] * tone + warm * 0.55; g = base[1] * tone + warm * 0.12; b = base[2] * tone - warm * 0.28;
      if (bh2 > 0.86) { r += 24; g += 13; b += 5; }
      if (bh2 < 0.10) { r *= 0.52; g *= 0.54; b *= 0.6; }
      if (bh3 > 0.8) { r -= 14; g -= 6; b -= 2; }
      if (n2 > 0.70) { r += 20; g += 18; b += 14; }
      if (n3 > 0.82) { r -= 16; g -= 16; b -= 14; }
      const drag = Math.sin(v * 900 + n1 * 12) * 0.5 + 0.5;
      r *= 0.94 + drag * 0.1; g *= 0.94 + drag * 0.1; b *= 0.94 + drag * 0.1;
      h = 0.68 + bevel * 0.26 + (bh - 0.5) * 0.12 + n2 * 0.1 - (1 - bevel) * 0.1;
    }
    // soot + vertical water streaks + mineral bloom
    const dirt = 1 - grime * 0.40 - streak * 0.34;
    r = r * dirt + efflor * 34; g = g * dirt * 0.99 + efflor * 34; b = b * dirt * 1.0 + efflor * 32;
    // green moss / algae in damp pockets
    const damp = Math.min(1, mossN * 0.75);
    r = r * (1 - damp * 0.5) + 34 * damp * 0.5; g = g * (1 - damp * 0.5) + 66 * damp * 0.5; b = b * (1 - damp * 0.5) + 30 * damp * 0.5;
    const i = (y * S + x) * 4;
    d[i] = clamp(r); d[i + 1] = clamp(g); d[i + 2] = clamp(b); d[i + 3] = 255;
    height[y * S + x] = h;
  }
  actx.putImageData(img, 0, 0);
  // scratches, lime runs and moss speckle
  const rnd = mulberry32(seed * 107 + 3);
  for (let k = 0; k < 170; k++) {
    actx.strokeStyle = rnd() < 0.75 ? `rgba(12,10,10,${0.12 + rnd() * 0.22})` : `rgba(196,188,172,${0.08 + rnd() * 0.14})`; actx.lineWidth = 0.6 + rnd() * 1.4;
    const x = rnd() * S, y = rnd() * S, a = rnd() * TAU, l = 5 + rnd() * 30;
    actx.beginPath(); actx.moveTo(x, y); actx.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); actx.stroke();
  }
  for (let k = 0; k < 380; k++) {
    const x = rnd() * S, y = rnd() * S, r = 0.8 + rnd() * 2.6;
    actx.fillStyle = rnd() < 0.5 ? `rgba(30,52,24,${0.12 + rnd() * 0.3})` : `rgba(14,12,10,${0.15 + rnd() * 0.25})`;
    actx.beginPath(); actx.arc(x, y, r, 0, TAU); actx.fill();
  }
  const rough = mapCanvas(S, S, (u, v) => {
    const row = Math.floor(v * rows), fy = v * rows - row, colf = u * cols + (row % 2) * 0.5, col = Math.floor(colf), fx = colf - col;
    const bh = hash2(col, row, seed * 13 + 5);
    const edge = Math.min(Math.min(fx, 1 - fx) / cols, Math.min(fy, 1 - fy) / rows);
    const isM = edge < 0.0026;
    const c = (isM ? 236 : 148 + bh * 74) + fbmP(u * 10, v * 10, 10, seed + 77, 3) * 32;
    return [c, c, c];
  });
  return {
    map: canvasTex(albedo, { srgb: true, repeat }),
    normalMap: canvasTex(normalFromHeight(height, S, S, 2.6, true), { srgb: false, repeat }),
    roughnessMap: canvasTex(rough, { srgb: false, repeat }),
  };
}

export function makeConcreteMaps({ seed = 2, base = [62, 70, 82], repeat = [1, 1], panels = true, rust = 0.35 } = {}) {
  const S = 1024, height = new Float32Array(S * S);
  const albedo = makeCanvas(S, S), actx = albedo.getContext('2d'), img = actx.createImageData(S, S), d = img.data;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S;
    const n1 = fbmP(u * 4, v * 4, 4, seed + 3, 5), n2 = fbmP(u * 16, v * 16, 16, seed + 12, 3), n3 = fbmP(u * 70, v * 70, 70, seed + 19, 2), n4 = fbmP(u * 130, v * 130, 130, seed + 23, 2);
    const pour = fbmP(u * 2 + 1.3, v * 2 + 4.7, 2, seed + 27, 3);
    const trowel = Math.sin((v * 7 + n1 * 1.4) * Math.PI * 2) * 0.05;
    let tone = 0.64 + pour * 0.3 + n1 * 0.34 + (n2 - 0.5) * 0.36 + (n3 - 0.5) * 0.22 + (n4 - 0.5) * 0.12 + trowel;
    let r = base[0] * tone, g = base[1] * tone, b = base[2] * tone;
    // exposed aggregate patches
    const aggr = Math.min(1, Math.max(0, fbmP(u * 11 + 5, v * 11 + 2, 11, seed + 33, 4) - 0.60) * 4.0);
    const speck = n4 > 0.6 ? 1 : 0;
    r = r * (1 - aggr) + (base[0] * 1.45 + 30 * speck) * aggr; g = g * (1 - aggr) + (base[1] * 1.45 + 28 * speck) * aggr; b = b * (1 - aggr) + (base[2] * 1.45 + 26 * speck) * aggr;
    // water stains that run down: three scales
    const drip1 = Math.pow(fbmP(u * 9, v * 1.5, 9, seed + 31, 3), 2.0);
    const drip2 = Math.pow(fbmP(u * 26 + 3, v * 2.2 + 5, 26, seed + 37, 3), 2.6);
    const dripLane = Math.pow(fbmP(u * 5 + 7, v * 0.8 + 1, 5, seed + 43, 2), 3.0);
    const stain = 1 - drip1 * 0.42 - drip2 * 0.3 - dripLane * 0.34;
    r *= stain; g *= stain; b *= stain;
    // mineral bloom / efflorescence
    const eff = Math.max(0, fbmP(u * 7 + 2, v * 7 + 9, 7, seed + 47, 4) - 0.6) * 2.2;
    r += eff * 30; g += eff * 30; b += eff * 28;
    // rust / mineral bloom with narrow runs
    const rustN = fbmP(u * 5 + 3, v * 5 + 1, 5, seed + 41, 4);
    const rm = Math.max(0, rustN - 0.58) * 2.4 * rust;
    const rustLane = Math.max(0, fbmP(u * 22 + 9, v * 1.6 + 3, 22, seed + 51, 3) - 0.52) * 2.2 * rust;
    const rk = Math.min(1, rm + rustLane * 0.7);
    r = r * (1 - rk) + (118 + n3 * 30) * rk; g = g * (1 - rk) + (48 + n3 * 16) * rk; b = b * (1 - rk) + (14 + n3 * 8) * rk;
    // green-black damp + moss patches
    const damp = Math.pow(n1, 3) * 0.6;
    const mossN = Math.max(0, fbmP(u * 8 + 11, v * 8 + 4, 8, seed + 57, 4) - 0.54) * 2.8;
    r -= damp * 18; g += damp * 4; b -= damp * 8;
    const mk = Math.min(1, mossN * 0.8) * 0.65;
    r = r * (1 - mk) + 36 * mk; g = g * (1 - mk) + 62 * mk; b = b * (1 - mk) + 28 * mk;
    let h = 0.55 + n1 * 0.2 + n2 * 0.16 + n3 * 0.1 + (n4 - 0.5) * 0.12 - aggr * 0.12;
    if (panels) {
      // formwork board lines (every 1/8), panel seams (2 x 2) and tie holes with rust tears
      const bl = Math.abs(((v * 8) % 1) - 0.5);
      if (bl > 0.47) { const k = (bl - 0.47) / 0.03; r *= 1 - 0.2 * k; g *= 1 - 0.2 * k; b *= 1 - 0.2 * k; h -= 0.06 * k; }
      const sx = Math.min(u, 1 - u, Math.abs(u - 0.5)), sy = Math.min(v, 1 - v, Math.abs(v - 0.5));
      const seam = Math.min(sx, sy);
      if (seam < 0.006) { const k = 1 - seam / 0.006; r *= 1 - 0.62 * k; g *= 1 - 0.62 * k; b *= 1 - 0.62 * k; h -= 0.34 * k; }
      const hx = Math.abs(((u * 4) % 1) - 0.5), hy = Math.abs(((v * 4) % 1) - 0.5);
      const hd = Math.hypot(hx, hy);
      if (hd < 0.038) { const k = 1 - hd / 0.038; r *= 1 - 0.6 * k; g *= 1 - 0.6 * k; b *= 1 - 0.62 * k; h -= 0.28 * k; }
      const dxh = Math.abs(((u * 4) % 1) - 0.5), dyh = ((v * 4) % 1) - 0.5;
      if (dxh < 0.014 && dyh > 0 && dyh < 0.24) { const k = (1 - dxh / 0.014) * (1 - dyh / 0.24) * rust; r = r * (1 - k * 0.6) + 112 * k * 0.6; g = g * (1 - k * 0.6) + 50 * k * 0.6; b = b * (1 - k * 0.6) + 16 * k * 0.6; }
    }
    const i = (y * S + x) * 4;
    d[i] = clamp(r); d[i + 1] = clamp(g); d[i + 2] = clamp(b); d[i + 3] = 255;
    height[y * S + x] = h;
  }
  actx.putImageData(img, 0, 0);
  // hairline cracks + paint scuffs
  const rnd = mulberry32(seed * 53 + 19);
  for (let k = 0; k < 16; k++) {
    let x = rnd() * S, y = rnd() * S, a = rnd() * TAU;
    actx.strokeStyle = 'rgba(8,10,14,0.55)'; actx.lineWidth = 1.0 + rnd() * 1.4;
    actx.beginPath(); actx.moveTo(x, y);
    for (let i = 0; i < 34; i++) { a += (rnd() - 0.5) * 1.0; x += Math.cos(a) * 9; y += Math.sin(a) * 9; actx.lineTo(x, y); if (rnd() < 0.12) { actx.moveTo(x, y); actx.lineTo(x + (rnd() - 0.5) * 40, y + (rnd() - 0.5) * 40); actx.moveTo(x, y); } }
    actx.stroke();
  }
  for (let k = 0; k < 260; k++) { // moss / lichen speckle
    const x = rnd() * S, y = rnd() * S, r = 1 + rnd() * 4;
    actx.fillStyle = rnd() < 0.55 ? `rgba(34,58,28,${0.10 + rnd() * 0.28})` : `rgba(14,13,12,${0.12 + rnd() * 0.22})`;
    actx.beginPath(); actx.arc(x, y, r, 0, TAU); actx.fill();
  }
  const rough = mapCanvas(S, S, (u, v) => { const c = 192 + fbmP(u * 6, v * 6, 6, seed + 63, 4) * 50 + fbmP(u * 30, v * 30, 30, seed + 67, 2) * 14; return [c, c, c]; });
  return {
    map: canvasTex(albedo, { srgb: true, repeat }),
    normalMap: canvasTex(normalFromHeight(height, S, S, 2.8, true), { srgb: false, repeat }),
    roughnessMap: canvasTex(rough, { srgb: false, repeat }),
  };
}

export function makeShutterMaps({ seed = 3, base = [82, 90, 102], repeat = [1, 1] } = {}) {
  const S = 512, height = new Float32Array(S * S);
  const albedo = makeCanvas(S, S), actx = albedo.getContext('2d'), img = actx.createImageData(S, S), d = img.data;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S;
    const ribs = 22, rf = u * ribs, frac = rf - Math.floor(rf);
    const cor = Math.pow(Math.abs(Math.sin(frac * Math.PI)), 0.55);
    const n1 = fbmP(u * 6, v * 6, 6, seed + 2, 4), n2 = fbmP(u * 30, v * 30, 30, seed + 9, 2);
    const rustN = Math.max(0, fbmP(u * 5 + 2, v * 9 + 1, 5, seed + 15, 4) - 0.5) * 2.2;
    const slat = 0.72 + cor * 0.43;
    let tone = slat * (0.64 + n1 * 0.34 + (n2 - 0.5) * 0.22);
    let r = base[0] * tone, g = base[1] * tone, b = base[2] * tone;
    const rm = Math.min(1, rustN);
    r = r * (1 - rm * 0.5) + 118 * rm * 0.6; g = g * (1 - rm * 0.5) + 58 * rm * 0.6; b = b * (1 - rm * 0.5) + 24 * rm * 0.6;
    // horizontal slat seams
    const rowf = v * 14, rowf2 = rowf - Math.floor(rowf);
    if (rowf2 < 0.035) { r *= 0.45; g *= 0.45; b *= 0.45; }
    // painted tag blocks: hazard yellow strip and black scuffs
    const tagBand = fbm(u * 2.2 + 3, v * 7, seed + 44, 3);
    if (tagBand > 0.64 && v > 0.38 && v < 0.62) { const k = Math.min(1, (tagBand - 0.64) * 8); r = r * (1 - k * 0.6) + 190 * k * 0.6; g = g * (1 - k * 0.6) + 144 * k * 0.6; b = b * (1 - k * 0.6) + 22 * k * 0.6; }
    const i = (y * S + x) * 4;
    d[i] = clamp(r); d[i + 1] = clamp(g); d[i + 2] = clamp(b); d[i + 3] = 255;
    height[y * S + x] = cor * 0.78 + n2 * 0.1 + (rowf2 < 0.035 ? -0.25 : 0);
  }
  actx.putImageData(img, 0, 0);
  // spray-paint scrawl on the shutter
  const rnd = mulberry32(seed * 17 + 5);
  actx.save(); actx.translate(S * 0.5, S * 0.52); actx.rotate(-0.06);
  actx.font = `${88}px Anton`; actx.textAlign = 'center'; actx.textBaseline = 'middle';
  actx.fillStyle = 'rgba(230,238,220,0.52)'; actx.fillText('NO SIGNAL', 0, 0);
  actx.strokeStyle = 'rgba(10,12,16,0.4)'; actx.lineWidth = 3; actx.strokeText('NO SIGNAL', 0, 0);
  actx.restore();
  for (let k = 0; k < 8; k++) {
    actx.strokeStyle = `rgba(238,239,230,${0.12 + rnd() * 0.18})`; actx.lineWidth = 2 + rnd() * 5;
    const x = S * 0.2 + rnd() * S * 0.6, y = S * 0.46 + rnd() * S * 0.14;
    actx.beginPath(); actx.moveTo(x, y); actx.lineTo(x + 30 + rnd() * 90, y + (rnd() - 0.5) * 20); actx.stroke();
  }
  const rough = mapCanvas(S, S, (u, v) => { const c = 120 + fbmP(u * 8, v * 8, 8, seed + 91, 3) * 110; return [c, c, c]; });
  return {
    map: canvasTex(albedo, { srgb: true, repeat }),
    normalMap: canvasTex(normalFromHeight(height, S, S, 3.2, true), { srgb: false, repeat }),
    roughnessMap: canvasTex(rough, { srgb: false, repeat }),
  };
}

export function makeMetalMaps({ seed = 4, base = [72, 78, 88], repeat = [1, 1] } = {}) {
  const S = 512, height = new Float32Array(S * S);
  const albedo = makeCanvas(S, S), actx = albedo.getContext('2d'), img = actx.createImageData(S, S), d = img.data;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S;
    const brush = fbmP(u * 3, v * 60, 3, seed + 2, 2), n = fbmP(u * 6, v * 6, 6, seed + 8, 4);
    const rustN = Math.max(0, fbmP(u * 5, v * 5, 5, seed + 15, 3) - 0.55) * 2.4;
    let tone = 0.7 + brush * 0.34 + (n - 0.5) * 0.3;
    let r = base[0] * tone, g = base[1] * tone, b = base[2] * tone;
    r = r * (1 - rustN * 0.55) + 104 * rustN * 0.6; g = g * (1 - rustN * 0.55) + 54 * rustN * 0.6; b = b * (1 - rustN * 0.55) + 22 * rustN * 0.6;
    const i = (y * S + x) * 4;
    d[i] = clamp(r); d[i + 1] = clamp(g); d[i + 2] = clamp(b); d[i + 3] = 255;
    height[y * S + x] = 0.5 + brush * 0.22 + n * 0.2;
  }
  actx.putImageData(img, 0, 0);
  const rnd = mulberry32(seed * 29 + 1);
  for (let k = 0; k < 26; k++) { // rivets / bolts
    const x = (Math.floor(rnd() * 8) + 0.5) * S / 8, y = (Math.floor(rnd() * 8) + 0.5) * S / 8;
    actx.fillStyle = 'rgba(20,22,26,0.55)'; actx.beginPath(); actx.arc(x + 1.5, y + 2, 4.2, 0, TAU); actx.fill();
    const gr = actx.createRadialGradient(x - 1.5, y - 1.5, 0, x, y, 4.5);
    gr.addColorStop(0, 'rgba(190,200,212,0.85)'); gr.addColorStop(1, 'rgba(60,64,72,0.85)'); actx.fillStyle = gr; actx.beginPath(); actx.arc(x, y, 4, 0, TAU); actx.fill();
  }
  for (let k = 0; k < 30; k++) {
    actx.strokeStyle = `rgba(210,216,225,${0.08 + rnd() * 0.2})`; actx.lineWidth = 0.6 + rnd() * 1.1;
    const x = rnd() * S, y = rnd() * S, a = -0.5 + rnd() * 1.0, l = 10 + rnd() * 40;
    actx.beginPath(); actx.moveTo(x, y); actx.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); actx.stroke();
  }
  const rough = mapCanvas(S, S, (u, v) => { const c = 95 + fbmP(u * 8, v * 14, 8, seed + 37, 3) * 110; return [c, c, c]; });
  return {
    map: canvasTex(albedo, { srgb: true, repeat }),
    normalMap: canvasTex(normalFromHeight(height, S, S, 2.0, true), { srgb: false, repeat }),
    roughnessMap: canvasTex(rough, { srgb: false, repeat }),
  };
}

export function makeFabricMaps({ seed = 5, base = [26, 34, 52], repeat = [1, 1] } = {}) {
  const S = 256;
  const albedo = makeCanvas(S, S), actx = albedo.getContext('2d'), img = actx.createImageData(S, S), d = img.data;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = x / S, v = y / S;
    const weave = (Math.sin(u * 180) * 0.5 + Math.sin(v * 180) * 0.5) * 0.5 + 0.5;
    const n = fbmP(u * 8, v * 8, 8, seed, 4);
    const tone = 0.72 + weave * 0.18 + (n - 0.5) * 0.4;
    // diagonal ripstop grid
    const rip = (Math.abs(((u * 8) % 1) - 0.5) < 0.04 || Math.abs(((v * 8) % 1) - 0.5) < 0.04) ? 1.13 : 1.0;
    const i = (y * S + x) * 4;
    d[i] = clamp(base[0] * tone * rip); d[i + 1] = clamp(base[1] * tone * rip); d[i + 2] = clamp(base[2] * tone * rip); d[i + 3] = 255;
  }
  actx.putImageData(img, 0, 0);
  return { map: canvasTex(albedo, { srgb: true, repeat }) };
}

export function makeNormalNoise(size = 256, seed = 8, strength = 1.5) {
  const h = new Float32Array(size * size);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const u = x / size, v = y / size; h[y * size + x] = fbmP(u * 8, v * 8, 8, seed, 4) * 0.7 + fbmP(u * 32, v * 32, 32, seed + 3, 2) * 0.3; }
  return canvasTex(normalFromHeight(h, size, size, strength, true), { srgb: false });
}

// ---------------------------------------------------------------------------
// Neon signs & lettering
// ---------------------------------------------------------------------------
const FONT_STACK = { display: 'Anton', cond: 'Barlow Condensed', mono: 'IBM Plex Mono' };

function drawGlowText(ctx, text, x, y, { font, size, color, weight = '', align = 'center', blur = 22, strokeW = 0.085, core = true, baseline = 'middle' } = {}) {
  ctx.save();
  ctx.font = `${weight} ${size}px ${font}`;
  ctx.textAlign = align; ctx.textBaseline = baseline; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  const c = color, hi = lighten(color, 0.72);
  // wide halo
  ctx.shadowColor = c; ctx.shadowBlur = blur * 2.1;
  ctx.strokeStyle = c; ctx.lineWidth = size * strokeW * 1.15;
  ctx.strokeText(text, x, y); ctx.strokeText(text, x, y);
  // tube body
  ctx.shadowBlur = blur; ctx.lineWidth = size * strokeW;
  ctx.strokeText(text, x, y);
  // hot core
  if (core) {
    ctx.shadowBlur = blur * 0.45; ctx.shadowColor = hi;
    ctx.fillStyle = hi; ctx.globalAlpha = 0.96;
    ctx.fillText(text, x, y);
    ctx.globalAlpha = 0.7; ctx.fillStyle = '#ffffff'; ctx.shadowBlur = blur * 0.2;
    ctx.fillText(text, x, y);
  }
  ctx.restore();
}
function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath(); ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h); ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r); ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y); ctx.closePath();
}
function glowStroke(ctx, color, w, blur, drawFn) {
  ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = w; ctx.shadowColor = color; ctx.shadowBlur = blur; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  drawFn(); ctx.stroke(); ctx.shadowBlur = blur * 0.35; ctx.strokeStyle = lighten(color, 0.65); ctx.lineWidth = w * 0.45; drawFn(); ctx.stroke(); ctx.restore();
}

export function makeNeonCanvas(opts) {
  const {
    w = 768, h = 256, text = 'RAMEN', sub = '', color = '#ff2e88', secondary = '#2de2ff',
    size = null, vertical = false, border = 'none', icon = null, font = 'display', weight = '',
    glow = 1.0, pad = null, lower = '', subColor = '#fff3d6', lines = null,
  } = opts;
  const c = makeCanvas(w, h), ctx = c.getContext('2d');
  ctx.clearRect(0, 0, w, h);
  const P = pad ?? 0.11 * Math.min(w, h);
  // outer tube frame
  if (border !== 'none') {
    const m = 0.055 * Math.min(w, h), r = opts.radius ?? m * 1.15;
    if (border === 'rect' || border === 'double') {
      glowStroke(ctx, color, Math.max(4, m * 0.26), 26 * glow, () => roundRect(ctx, m, m, w - 2 * m, h - 2 * m, r));
      if (border === 'double') glowStroke(ctx, secondary, Math.max(3, m * 0.15), 20 * glow, () => roundRect(ctx, m * 1.75, m * 1.75, w - 3.5 * m, h - 3.5 * m, r * 0.7));
    } else if (border === 'underline') {
      glowStroke(ctx, color, Math.max(4, h * 0.035), 22 * glow, () => { ctx.beginPath(); ctx.moveTo(w * 0.1, h * 0.86); ctx.lineTo(w * 0.9, h * 0.86); });
    }
  }
  if (Array.isArray(lines)) {
    for (const L of lines) {
      drawGlowText(ctx, L.text, L.x ?? w / 2, L.y ?? h / 2, { font: FONT_STACK[L.font || font], size: L.size, color: L.color || color, weight: L.weight ?? weight, align: L.align || 'center', blur: L.blur ?? 24 * glow, strokeW: L.strokeW ?? 0.085, core: L.core !== false });
    }
    if (icon) icon(ctx, w, h, color, secondary);
    return c;
  }
  if (vertical) {
    const chars = [...text];
    const fs = size ?? Math.min(w * 0.72, (h * 0.8) / chars.length);
    const startY = sub ? h * 0.44 : h * 0.5;
    const step = fs * 0.95;
    const y0 = startY - step * (chars.length - 1) / 2;
    chars.forEach((ch, i) => drawGlowText(ctx, ch, w / 2, y0 + i * step, { font: FONT_STACK[font], size: fs, color, weight, blur: 22 * glow, strokeW: 0.085 }));
    if (sub) drawGlowText(ctx, sub, w / 2, h * 0.9, { font: FONT_STACK.cond, size: Math.min(w * 0.17, fs * 0.32), color: subColor, weight: '700', blur: 12 * glow, strokeW: 0.05, core: true });
  } else {
    const fs = size ?? Math.min(h * 0.56, (w * 0.82) / Math.max(1, text.length * 0.58));
    const ty = sub || lower ? h * 0.44 : h * 0.5;
    if (sub && opts.subTop) drawGlowText(ctx, sub, w / 2, h * 0.2, { font: FONT_STACK.cond, size: fs * 0.3, color: subColor, weight: '700', blur: 12 * glow, strokeW: 0.055 });
    drawGlowText(ctx, text, w / 2, ty, { font: FONT_STACK[font], size: fs, color, weight, blur: 24 * glow, strokeW: 0.085 });
    if (sub && !opts.subTop) drawGlowText(ctx, sub, w / 2, h * 0.81, { font: FONT_STACK.cond, size: fs * (opts.subScale ?? 0.32), color: subColor, weight: '700', blur: 12 * glow, strokeW: 0.05 });
    if (lower) drawGlowText(ctx, lower, w / 2, h * 0.88, { font: FONT_STACK.cond, size: fs * 0.3, color: secondary, weight: '700', blur: 14 * glow, strokeW: 0.055 });
  }
  if (icon) icon(ctx, w, h, color, secondary);
  return c;
}

export function makeNeonTex(opts) { return canvasTex(makeNeonCanvas(opts), { srgb: true, wrap: false }); }

// Generic crisp text decal (transparent background).
export function makeDecalTex({ w = 512, h = 256, text = 'K-07', sub = '', color = '#f1eadb', accent = '#ff7a2f', font = 'Anton', size = null, outline = null, bg = null, align = 'center', skew = 0, extra = null }) {
  const c = makeCanvas(w, h), ctx = c.getContext('2d');
  if (bg) { ctx.fillStyle = bg; ctx.fillRect(0, 0, w, h); }
  ctx.save();
  if (skew) { ctx.translate(w / 2, h / 2); ctx.transform(1, 0, skew, 1, 0, 0); ctx.translate(-w / 2, -h / 2); }
  const fs = size ?? Math.min(h * 0.56, w * 0.82 * 1.65 / Math.max(1, text.length));
  ctx.font = `${fs}px ${font}`; ctx.textAlign = align; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const x = align === 'center' ? w / 2 : align === 'left' ? w * 0.06 : w * 0.94;
  if (outline) { ctx.strokeStyle = outline; ctx.lineWidth = fs * 0.09; ctx.strokeText(text, x, sub ? h * 0.43 : h * 0.5); }
  ctx.fillStyle = color; ctx.fillText(text, x, sub ? h * 0.43 : h * 0.5);
  if (sub) {
    ctx.font = `700 ${fs * 0.3}px Barlow Condensed`; ctx.fillStyle = accent; ctx.fillText(sub, x, h * 0.8);
  }
  if (extra) extra(ctx, w, h);
  ctx.restore();
  return canvasTex(c, { srgb: true, wrap: false });
}

// Painted / paper poster for walls.
export function makePosterCanvas({ seed = 1, w = 384, h = 512, title = 'NO FUTURE', sub = 'SECTOR 09', scheme = 0 } = {}) {
  const c = makeCanvas(w, h), ctx = c.getContext('2d'), rnd = mulberry32(seed * 71 + 5);
  const schemes = [
    { bg: '#e8dfc6', ink: '#16161a', acc: '#ff2f7d', acc2: '#19b5d1' },
    { bg: '#191b24', ink: '#f4eedf', acc: '#efff3b', acc2: '#ff5a36' },
    { bg: '#ff3b7f', ink: '#0b0d14', acc: '#f6f0e0', acc2: '#35e7ff' },
    { bg: '#0c1a24', ink: '#e9f7ef', acc: '#35e7ff', acc2: '#ff7a2f' },
  ];
  const S = schemes[scheme % schemes.length];
  ctx.fillStyle = S.bg; ctx.fillRect(0, 0, w, h);
  // background halftone
  ctx.fillStyle = S.acc2; for (let y = 0; y < h; y += 14) for (let x = (y / 14 % 2) * 7; x < w; x += 14) { const r = 1.5 + 3.5 * (x / w) * rnd(); ctx.globalAlpha = 0.28; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); } ctx.globalAlpha = 1;
  // big circle / geometric icon
  const cx = w * 0.5, cy = h * 0.41;
  ctx.fillStyle = S.acc; ctx.beginPath(); ctx.arc(cx, cy, w * 0.31, 0, TAU); ctx.fill();
  ctx.fillStyle = S.bg; ctx.beginPath(); ctx.arc(cx + w * 0.07, cy - h * 0.04, w * 0.24, 0, TAU); ctx.fill();
  ctx.fillStyle = S.ink; ctx.beginPath(); ctx.arc(cx, cy - h * 0.06, w * 0.08, 0, TAU); ctx.fill();
  ctx.strokeStyle = S.ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(cx, cy, w * 0.36, 0.2, Math.PI - 0.2); ctx.stroke();
  // bars / stripe
  ctx.save(); ctx.translate(w * 0.5, h * 0.68); ctx.rotate(-0.055);
  ctx.fillStyle = S.ink; ctx.fillRect(-w * 0.48, -h * 0.115, w * 0.96, h * 0.115);
  ctx.fillStyle = S.acc2; ctx.fillRect(-w * 0.48, 0, w * 0.96, h * 0.02);
  ctx.font = `${w * 0.22}px Anton`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = S.bg; ctx.fillText(title, 0, -h * 0.052);
  ctx.restore();
  ctx.font = `700 ${w * 0.095}px Barlow Condensed`; ctx.fillStyle = S.ink; ctx.textAlign = 'center'; ctx.fillText(sub, w / 2, h * 0.79);
  ctx.font = `500 ${w * 0.042}px IBM Plex Mono`; ctx.fillStyle = S.ink; ctx.globalAlpha = 0.8; ctx.fillText('NIGHT DISTRICT / 02:47', w / 2, h * 0.86); ctx.globalAlpha = 1;
  // barcode
  ctx.fillStyle = S.ink; let x = w * 0.52; for (let i = 0; i < 26; i++) { const bw = 1 + Math.floor(rnd() * 4); ctx.fillRect(x, h * 0.9, bw, h * 0.05); x += bw + 2 + Math.floor(rnd() * 3); }
  // print wear: scratches, fold, damp blots
  for (let k = 0; k < 160; k++) { ctx.fillStyle = rnd() > 0.5 ? 'rgba(255,255,255,0.07)' : 'rgba(0,0,0,0.10)'; ctx.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 8, 1 + rnd() * 2); }
  const g = ctx.createLinearGradient(0, 0, 0, h); g.addColorStop(0, 'rgba(0,0,0,0.0)'); g.addColorStop(0.75, 'rgba(0,0,0,0.05)'); g.addColorStop(1, 'rgba(0,0,0,0.42)'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  const blot = ctx.createRadialGradient(w * 0.85, h * 0.9, 0, w * 0.85, h * 0.9, w * 0.4); blot.addColorStop(0, 'rgba(18,12,8,0.55)'); blot.addColorStop(1, 'rgba(18,12,8,0)'); ctx.fillStyle = blot; ctx.fillRect(0, 0, w, h);
  // torn corners
  ctx.globalCompositeOperation = 'destination-out';
  for (const [cx2, cy2, rot] of [[0, 0, 0.3], [w, h, -0.4], [w, 0, 1.1]]) {
    ctx.save(); ctx.translate(cx2, cy2); ctx.rotate(rot); ctx.beginPath(); ctx.moveTo(-30, -10); ctx.lineTo(40, -8); ctx.lineTo(36, 10); ctx.lineTo(14, 14); ctx.lineTo(20, 34); ctx.lineTo(-8, 40); ctx.closePath(); ctx.fill(); ctx.restore();
  }
  ctx.globalCompositeOperation = 'source-over';
  return c;
}

// Big holo billboard (horizontal 1024x512) drawn with code-native graphics.
export function makeBillboardCanvas(kind = 'district') {
  const w = 1024, h = 512, c = makeCanvas(w, h), ctx = c.getContext('2d');
  if (kind === 'district') {
    const g = ctx.createLinearGradient(0, 0, w, h); g.addColorStop(0, '#06131d'); g.addColorStop(0.55, '#0b2130'); g.addColorStop(1, '#220a22'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    // giant sun stripes
    ctx.save(); ctx.beginPath(); ctx.arc(w * 0.24, h * 0.56, 180, 0, TAU); ctx.clip();
    const sg = ctx.createLinearGradient(0, h * 0.2, 0, h * 0.92); sg.addColorStop(0, '#ffe33b'); sg.addColorStop(0.5, '#ff7a2f'); sg.addColorStop(1, '#ff2d8a'); ctx.fillStyle = sg; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#0b1a2b'; for (let i = 0; i < 8; i++) { ctx.fillRect(0, h * 0.63 + i * 22, w, 4 + i * 1.7); }
    ctx.restore();
    ctx.strokeStyle = '#35e7ff'; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(w * 0.24, h * 0.56, 196, 0, TAU); ctx.stroke();
    // skyline teeth along bottom
    ctx.fillStyle = '#050b14'; const rnd = mulberry32(5); let x = 0; while (x < w) { const bw = 20 + rnd() * 46, bh = 30 + rnd() * 90; ctx.fillRect(x, h - bh, bw, bh); x += bw + 4; }
    // neon title block
    ctx.font = '146px Anton'; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = '#f6f0e0'; ctx.fillText('NEON', w * 0.44, h * 0.43);
    ctx.fillStyle = '#35e7ff'; ctx.fillText('DISTRICT', w * 0.415, h * 0.69);
    ctx.strokeStyle = '#ff2d8a'; ctx.lineWidth = 4; ctx.strokeRect(w * 0.425, h * 0.76, w * 0.5, 46);
    ctx.font = '700 32px Barlow Condensed'; ctx.fillStyle = '#ffd8e8'; ctx.fillText('SECTOR 09  //  OPEN ALL NIGHT', w * 0.445, h * 0.81);
    ctx.font = '500 20px IBM Plex Mono'; ctx.fillStyle = '#9adbe8'; ctx.fillText('NIGHT DISTRICT TRANSIT AUTHORITY', w * 0.445, h * 0.88);
  } else if (kind === 'upgrade') {
    const g = ctx.createLinearGradient(0, 0, w, h); g.addColorStop(0, '#ff2d8a'); g.addColorStop(0.45, '#7a1bd1'); g.addColorStop(1, '#0a2c46'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    // concentric eye / lens
    for (let i = 0; i < 7; i++) { ctx.strokeStyle = i % 2 ? '#35e7ff' : '#ffe33b'; ctx.lineWidth = 12 - i; ctx.beginPath(); ctx.ellipse(w * 0.7, h * 0.46, 250 - i * 24, 140 - i * 13, -0.25, 0, TAU); ctx.stroke(); }
    ctx.fillStyle = '#06070c'; ctx.beginPath(); ctx.ellipse(w * 0.7, h * 0.46, 98, 112, -0.25, 0, TAU); ctx.fill();
    ctx.fillStyle = '#35e7ff'; ctx.beginPath(); ctx.ellipse(w * 0.72, h * 0.43, 42, 42, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = '#f6f0e0'; ctx.font = '164px Anton'; ctx.textAlign = 'left'; ctx.fillText('UPGRADE', w * 0.055, h * 0.45);
    ctx.fillStyle = '#ffe33b'; ctx.font = '164px Anton'; ctx.fillText('TONIGHT', w * 0.07, h * 0.68);
    ctx.font = '700 36px Barlow Condensed'; ctx.fillStyle = '#06070c'; ctx.fillText('NEW EYES. NEW REFLEXES. ZERO WAITING.', w * 0.075, h * 0.79);
    ctx.font = '500 24px IBM Plex Mono'; ctx.fillStyle = '#f7d7ff'; ctx.fillText('SYNTHLIFE CLINIC · LEVEL 4 · ASK FOR K-07', w * 0.075, h * 0.88);
  } else if (kind === 'fizz') {
    const g = ctx.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#0b4b45'); g.addColorStop(0.5, '#0ad1b7'); g.addColorStop(1, '#06303a'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#efff3b'; ctx.font = '190px Anton'; ctx.textAlign = 'center'; ctx.fillText('NEON FIZZ', w / 2, h * 0.36);
    ctx.fillStyle = '#062027'; ctx.font = '700 55px Barlow Condensed'; ctx.fillText('TASTE THE VOLTAGE', w / 2, h * 0.47);
    // can
    ctx.fillStyle = '#ff2d8a'; roundRect(ctx, w * 0.4, h * 0.53, w * 0.2, h * 0.36, 24); ctx.fill();
    ctx.fillStyle = '#f6f0e0'; roundRect(ctx, w * 0.4, h * 0.53, w * 0.2, 34, 12); ctx.fill();
    ctx.fillStyle = '#0a0c12'; ctx.font = '76px Anton'; ctx.textAlign = 'center'; ctx.fillText('FIZZ', w * 0.5, h * 0.74);
    const rnd = mulberry32(33); for (let i = 0; i < 40; i++) { ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.lineWidth = 2 + rnd() * 3; ctx.beginPath(); ctx.arc(rnd() * w, rnd() * h, 3 + rnd() * 10, 0, TAU); ctx.stroke(); }
  } else { // koi / generic art card
    const g = ctx.createLinearGradient(0, 0, w, h); g.addColorStop(0, '#090b18'); g.addColorStop(0.5, '#20113d'); g.addColorStop(1, '#081e2f'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = '#35e7ff'; ctx.lineWidth = 3; for (let i = 0; i < 9; i++) { ctx.beginPath(); ctx.arc(w * 0.35 + i * 30, h * 0.1 + i * 8, 220 + i * 16, 0.25, 2.4); ctx.stroke(); }
    ctx.fillStyle = '#ff2d8a'; ctx.font = '176px Anton'; ctx.textAlign = 'left'; ctx.fillText('NIGHT', w * 0.06, h * 0.42);
    ctx.fillStyle = '#f6f0e0'; ctx.fillText('RUNNER', w * 0.06, h * 0.67);
    ctx.fillStyle = '#efff3b'; ctx.font = '700 44px Barlow Condensed'; ctx.fillText('K-07 // DELIVERY DIVISION', w * 0.075, h * 0.81);
  }
  // scanline / hologram texture
  ctx.fillStyle = 'rgba(0,0,0,0.20)'; for (let y = 0; y < h; y += 4) ctx.fillRect(0, y, w, 1.4);
  // glitch slices
  const rnd = mulberry32(kind.length * 113); for (let k = 0; k < 5; k++) { const y = rnd() * h, sh = 3 + rnd() * 8; const img = ctx.getImageData(0, y, w, 1); ctx.putImageData(img, (rnd() > 0.5 ? 1 : -1) * (8 + rnd() * 22), y + Math.round(rnd() * sh)); }
  return c;
}

// Bright vending machine front (512 x 1024).
export function makeVendingCanvas({ brand = 'VOLT', tagline = 'ZERO SUGAR // MAX CHARGE', c1 = '#ff2d8a', c2 = '#3b1cff', accent = '#efff3b', seed = 4 } = {}) {
  const w = 512, h = 1024, c = makeCanvas(w, h), ctx = c.getContext('2d'), rnd = mulberry32(seed * 91 + 3);
  const g = ctx.createLinearGradient(0, 0, 0, h); g.addColorStop(0, darken(c1, 0.2)); g.addColorStop(0.42, c2); g.addColorStop(1, '#070b16'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(w * 0.65, 0); ctx.lineTo(w * 0.2, h); ctx.lineTo(0, h); ctx.fill();
  ctx.fillStyle = accent; ctx.fillRect(0, 0, w, 18);
  ctx.font = '150px Anton'; ctx.textAlign = 'center'; ctx.fillStyle = '#f7f2e7'; ctx.shadowColor = c1; ctx.shadowBlur = 20; ctx.fillText(brand, w / 2, 148); ctx.shadowBlur = 0;
  ctx.font = '700 27px Barlow Condensed'; ctx.fillStyle = accent; ctx.fillText(tagline, w / 2, 186);
  // product shelf rows
  const rows = 3, cols = 4, ox = 34, oy = 222, cw = 108, ch = 150;
  for (let r = 0; r < rows; r++) {
    ctx.fillStyle = 'rgba(5,8,16,0.62)'; roundRect(ctx, 20, oy + r * (ch + 26) - 12, w - 40, ch + 18, 12); ctx.fill();
    ctx.fillStyle = 'rgba(210,235,255,0.23)'; ctx.fillRect(26, oy + r * (ch + 26) + ch - 2, w - 52, 4);
    for (let k = 0; k < cols; k++) {
      const x = ox + k * cw, y = oy + r * (ch + 26), hue = ['#efff3b', '#35e7ff', '#ff5a36', '#ff2d8a', '#9bff4d', '#f6f0e0'][(k + r * 2) % 6];
      const bw = 52 + (k % 2) * 8, bh = 108;
      const bg = ctx.createLinearGradient(x, y, x + bw, y + bh); bg.addColorStop(0, hue); bg.addColorStop(0.5, darken(hue, 0.32)); bg.addColorStop(1, hue);
      ctx.fillStyle = bg; roundRect(ctx, x, y + 22, bw, bh, 10); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.55)'; ctx.fillRect(x + 7, y + 34, 6, bh - 24);
      ctx.fillStyle = '#080b12'; ctx.font = '700 25px Barlow Condensed'; ctx.textAlign = 'center'; ctx.fillText(r === 1 && k === 2 ? 'ZERO' : brand.slice(0, 4), x + bw / 2, y + 82);
      ctx.fillStyle = 'rgba(8,10,16,0.85)'; ctx.fillRect(x - 6, y + ch - 16, cw - 20, 22);
      ctx.fillStyle = accent; ctx.font = '500 15px IBM Plex Mono'; ctx.fillText('¥' + (3 + ((k + r) % 4)) + '.50', x + bw / 2 - 6, y + ch); ctx.textAlign = 'left';
    }
  }
  // lower control panel
  ctx.fillStyle = '#080c15'; ctx.fillRect(20, 760, w - 40, 230); ctx.strokeStyle = 'rgba(53,231,255,0.55)'; ctx.lineWidth = 3; ctx.strokeRect(20, 760, w - 40, 230);
  ctx.fillStyle = '#35e7ff'; ctx.fillRect(42, 784, w - 84, 58); ctx.fillStyle = '#041018'; ctx.font = '700 34px Barlow Condensed'; ctx.textAlign = 'center'; ctx.fillText('TAP TO PAY  //  ICE COLD', w / 2, 823);
  ctx.fillStyle = '#0c1320'; roundRect(ctx, w / 2 - 110, 868, 220, 96, 8); ctx.fill(); ctx.strokeStyle = 'rgba(239,255,59,0.4)'; ctx.lineWidth = 2; ctx.stroke();
  for (let i = 0; i < 7; i++) { ctx.fillStyle = i % 2 ? '#1c2a40' : '#131d2d'; ctx.fillRect(w / 2 - 96, 880 + i * 11, 192, 4); }
  ctx.fillStyle = accent; for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.arc(66 + i * 34, 940, 8, 0, TAU); ctx.fill(); }
  ctx.fillStyle = '#f6f0e0'; ctx.font = '500 15px IBM Plex Mono'; ctx.fillText('K-07 // VEND-09', w / 2, 986);
  // glass reflection streak
  const gg = ctx.createLinearGradient(0, 0, w, h); gg.addColorStop(0, 'rgba(255,255,255,0)'); gg.addColorStop(0.42, 'rgba(255,255,255,0.14)'); gg.addColorStop(0.5, 'rgba(255,255,255,0.02)'); gg.addColorStop(1, 'rgba(255,255,255,0)'); ctx.fillStyle = gg; ctx.fillRect(0, 0, w, h);
  // scanlines
  ctx.fillStyle = 'rgba(0,0,0,0.13)'; for (let y = 0; y < h; y += 4) ctx.fillRect(0, y, w, 1);
  return c;
}

// Ramen shop interior seen through the counter window (warm, steamy, detailed).
export function makeKitchenCanvas() {
  const w = 768, h = 512, c = makeCanvas(w, h), ctx = c.getContext('2d'), rnd = mulberry32(4471);
  // warm back wall
  const g = ctx.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#3a1c10'); g.addColorStop(0.35, '#9c4a1d'); g.addColorStop(0.62, '#e08a3a'); g.addColorStop(1, '#2a140e'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  // back wall tiles
  for (let y = 80; y < 360; y += 36) for (let x = 0; x < w; x += 48) { ctx.fillStyle = `rgba(255,210,150,${0.04 + rnd() * 0.08})`; ctx.fillRect(x + 2, y + 2, 44, 32); ctx.strokeStyle = 'rgba(40,20,10,0.35)'; ctx.lineWidth = 2; ctx.strokeRect(x, y, 48, 36); }
  // menu strips on back wall
  for (let i = 0; i < 9; i++) {
    const x = 40 + i * 82 + rnd() * 12, hh = 100 + rnd() * 60, y = 96 + rnd() * 18;
    ctx.fillStyle = i % 3 === 0 ? '#f6e6bd' : '#f1d59a'; ctx.fillRect(x, y, 44, hh);
    ctx.fillStyle = '#26130c'; ctx.font = '700 20px Barlow Condensed'; ctx.textAlign = 'center';
    const words = ['RAMEN', 'MISO', 'SPICY', 'TONKOTSU', 'SHOYU', 'UDON', 'GYOZA', 'TEA', 'BROTH'];
    const wtxt = words[(i + 3) % words.length].split(''); wtxt.forEach((ch, k) => ctx.fillText(ch, x + 22, y + 22 + k * 19));
  }
  // shelves + bottles
  for (const sy of [168, 248, 326]) {
    ctx.fillStyle = '#2b140c'; ctx.fillRect(24, sy, w - 48, 8);
    for (let k = 0; k < 15; k++) {
      const bx = 36 + k * 47 + rnd() * 16, bh = 28 + rnd() * 28, hue = ['#5a2412', '#d9a03c', '#7a3a12', '#2e1a12', '#e6d29a', '#a23a1b'][Math.floor(rnd() * 6)];
      ctx.fillStyle = hue; roundRect(ctx, bx, sy - bh, 18 + rnd() * 8, bh, 4); ctx.fill();
      ctx.fillStyle = 'rgba(255,235,200,0.5)'; ctx.fillRect(bx + 3, sy - bh + 4, 3, bh - 12);
      if (rnd() > 0.5) { ctx.fillStyle = '#e9d6a8'; ctx.fillRect(bx + 1, sy - bh * 0.55, 24, 9); }
    }
  }
  // hanging lamps
  for (const lx of [190, 520, 690]) {
    const lg = ctx.createRadialGradient(lx, 96, 0, lx, 96, 110); lg.addColorStop(0, 'rgba(255,246,210,1)'); lg.addColorStop(0.22, 'rgba(255,190,90,0.9)'); lg.addColorStop(1, 'rgba(255,130,40,0)');
    ctx.fillStyle = lg; ctx.beginPath(); ctx.arc(lx, 96, 110, 0, TAU); ctx.fill();
    ctx.fillStyle = '#1c0e09'; ctx.beginPath(); ctx.moveTo(lx - 36, 84); ctx.lineTo(lx + 36, 84); ctx.lineTo(lx + 20, 56); ctx.lineTo(lx - 20, 56); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#ffe7a8'; ctx.fillRect(lx - 8, 84, 16, 70);
  }
  // chef silhouette (bust) at the counter, centre-left
  ctx.fillStyle = '#1b0d09';
  ctx.beginPath(); ctx.ellipse(360, 342, 64, 74, 0, 0, TAU); ctx.fill(); // torso
  ctx.beginPath(); ctx.arc(360, 248, 36, 0, TAU); ctx.fill(); // head
  ctx.beginPath(); ctx.moveTo(322, 236); ctx.quadraticCurveTo(360, 186, 398, 236); ctx.lineTo(398, 222); ctx.lineTo(322, 222); ctx.closePath(); ctx.fill(); // bandana
  ctx.fillStyle = '#b7351d'; ctx.fillRect(322, 224, 76, 13);
  ctx.fillStyle = '#1b0d09'; ctx.fillRect(334, 300, 22, 92); ctx.fillRect(378, 296, 24, 96); // arms
  ctx.fillStyle = '#e7d9bc'; ctx.fillRect(356, 322, 12, 86); // apron tie
  // steam swirls
  for (let k = 0; k < 16; k++) {
    const sx = 150 + rnd() * 520, sy = 110 + rnd() * 240, r = 30 + rnd() * 70;
    const sg = ctx.createRadialGradient(sx, sy, 0, sx, sy, r); sg.addColorStop(0, `rgba(255,238,210,${0.05 + rnd() * 0.08})`); sg.addColorStop(1, 'rgba(255,238,210,0)'); ctx.fillStyle = sg; ctx.fillRect(sx - r, sy - r, r * 2, r * 2);
  }
  // dark counter / foreground bottom
  const cg = ctx.createLinearGradient(0, h * 0.66, 0, h); cg.addColorStop(0, 'rgba(20,10,8,0)'); cg.addColorStop(0.5, 'rgba(20,10,8,0.8)'); cg.addColorStop(1, 'rgba(10,6,6,1)'); ctx.fillStyle = cg; ctx.fillRect(0, h * 0.6, w, h * 0.4);
  return c;
}

export function makeLanternCanvas({ color = '#ff5a1f', text = 'RAMEN', w = 256, h = 256 } = {}) {
  const c = makeCanvas(w, h), ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(w / 2, h * 0.46, 10, w / 2, h / 2, w * 0.7); g.addColorStop(0, lighten(color, 0.55)); g.addColorStop(0.48, color); g.addColorStop(1, darken(color, 0.5)); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  // paper ribs
  for (let i = 0; i <= 10; i++) { ctx.strokeStyle = `rgba(40,10,4,${i % 2 ? 0.28 : 0.18})`; ctx.lineWidth = i % 2 ? 2.5 : 1.2; ctx.beginPath(); ctx.ellipse(w / 2, h / 2, w * 0.48, h * (0.06 + i * 0.088), 0, 0, TAU); ctx.stroke(); }
  ctx.fillStyle = 'rgba(15,6,4,0.86)'; ctx.font = '84px Anton'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  const chars = [...text.slice(0, 4)]; const fs = Math.min(76, (h * 0.64) / chars.length * 0.95); ctx.font = `${fs}px Anton`;
  chars.forEach((ch, i) => ctx.fillText(ch, w / 2, h * 0.5 + (i - (chars.length - 1) / 2) * fs * 0.95));
  // grime
  const rnd = mulberry32(text.length * 17 + 1); for (let k = 0; k < 30; k++) { ctx.fillStyle = `rgba(20,8,4,${rnd() * 0.14})`; ctx.fillRect(rnd() * w, rnd() * h, 20 + rnd() * 30, 3 + rnd() * 8); }
  return c;
}

// Distant tower facade with window grid (emissive map + albedo).
export function makeWindowCanvas({ seed = 1, cols = 8, rows = 20, base = '#0d131f', litChance = 0.34 } = {}) {
  const w = 256, h = 512, c = makeCanvas(w, h), ctx = c.getContext('2d'), rnd = mulberry32(seed * 131 + 7);
  ctx.fillStyle = base; ctx.fillRect(0, 0, w, h);
  const cw = w / cols, chh = h / rows;
  for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) {
    const x = k * cw + cw * 0.17, y = r * chh + chh * 0.2, ww = cw * 0.66, hh = chh * 0.6;
    const lit = rnd() < litChance;
    if (lit) {
      const pal = ['#ffd28a', '#ffb45e', '#8fe4ff', '#ff7fae', '#f6f0d6', '#6fe7d2'];
      const col = pal[Math.floor(rnd() * pal.length)];
      ctx.fillStyle = col; ctx.globalAlpha = 0.55 + rnd() * 0.45; ctx.fillRect(x, y, ww, hh);
      if (rnd() > 0.6) { ctx.fillStyle = 'rgba(0,0,0,0.45)'; ctx.fillRect(x, y, ww, hh * (0.2 + rnd() * 0.4)); }
      ctx.globalAlpha = 1;
    } else { ctx.fillStyle = `rgba(${20 + rnd() * 22},${28 + rnd() * 26},${44 + rnd() * 34},0.9)`; ctx.fillRect(x, y, ww, hh); }
    ctx.strokeStyle = 'rgba(4,7,12,0.75)'; ctx.lineWidth = 1.5; ctx.strokeRect(x, y, ww, hh);
  }
  // floor ledges
  for (let r = 0; r < rows; r += 1) { ctx.fillStyle = 'rgba(0,0,0,0.3)'; ctx.fillRect(0, r * chh, w, 2); }
  return c;
}

export function makeSkyCanvas() {
  const w = 16, h = 512, c = makeCanvas(w, h), ctx = c.getContext('2d');
  const g = ctx.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#030610'); g.addColorStop(0.45, '#071329'); g.addColorStop(0.72, '#1b1a44'); g.addColorStop(0.9, '#4a1f50'); g.addColorStop(1, '#1a0f28'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  return c;
}

// Soft cloud/mist alpha sprite.
export function makeMistCanvas(seed = 4, size = 256) {
  const c = makeCanvas(size, size), ctx = c.getContext('2d'), img = ctx.createImageData(size, size), d = img.data;
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const u = x / size, v = y / size, dx = u - 0.5, dy = v - 0.5, r = Math.sqrt(dx * dx + dy * dy) * 2;
    const n = fbm(u * 3.8 + seed, v * 3.8 + seed * 2.1, seed + 3, 4);
    let a = Math.max(0, 1 - r); a = a * a * Math.min(1, Math.max(0, (n - 0.25) * 1.9));
    const i = (y * size + x) * 4; d[i] = d[i + 1] = d[i + 2] = 255; d[i + 3] = clamp(a * 255);
  }
  ctx.putImageData(img, 0, 0);
  return c;
}

export function makeGlowCanvas(size = 128, inner = 'rgba(255,255,255,1)', outer = 'rgba(255,255,255,0)') {
  const c = makeCanvas(size, size), ctx = c.getContext('2d'), g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  g.addColorStop(0, inner); g.addColorStop(0.35, lighten('#ffffff', 0).replace('1)', '0.55)')); g.addColorStop(1, outer);
  ctx.fillStyle = g; ctx.fillRect(0, 0, size, size); return c;
}

export function makeRadialAlpha(size = 128, power = 2.0) {
  const c = makeCanvas(size, size), ctx = c.getContext('2d'), img = ctx.createImageData(size, size), d = img.data;
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const dx = (x + 0.5) / size - 0.5, dy = (y + 0.5) / size - 0.5, r = Math.min(1, Math.hypot(dx, dy) * 2);
    const a = Math.pow(Math.max(0, 1 - r), power), i = (y * size + x) * 4; d[i] = d[i + 1] = d[i + 2] = 255; d[i + 3] = clamp(a * 255);
  }
  ctx.putImageData(img, 0, 0); return c;
}

export function makeRoughnessNoise(size = 256, seed = 6, lo = 120, hi = 235) {
  const c = mapCanvas(size, size, (u, v) => { const n = fbmP(u * 6, v * 6, 6, seed, 4); const val = lo + n * (hi - lo); return [val, val, val]; });
  return canvasTex(c, { srgb: false });
}
