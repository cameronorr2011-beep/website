// Wall dressing: grime streaks under every drip and pipe, moss at the base, layered graffiti,
// tape flyers, stickers, old poster layers, louver vents, fuse boxes, power meters and conduit runs.
import * as THREE from 'three';
import * as TD from './textures_detail.js';

export function buildWallDetail(W, D, root) {
  const M = W.M, T = W.T;
  const WL = -2.07, WR = 2.07;
  const X = (side, d = 0) => side < 0 ? WL + d : WR - d;
  const RY = (side) => side < 0 ? Math.PI / 2 : -Math.PI / 2;
  const decalMat = (tex, o = {}) => {
    const m = new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: o.rough ?? 0.86, metalness: o.metal ?? 0.04, opacity: o.opacity ?? 1, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, envMapIntensity: o.env ?? 0.35 });
    if ((o.env ?? 0) > 0.6) m.envMap = W.envMap;
    return m;
  };
  // wall decal plane (visible from Fix 01)
  const wdecal = (side, tex, z, y, w, h, o = {}) => {
    const mat = o.mat || decalMat(tex, o);
    return W.addStates(root, new THREE.PlaneGeometry(w, h), [null, mat, mat], { pos: [X(side, o.off ?? 0.012), y, z], rot: [0, RY(side), o.roll ?? 0], visibleFrom: 1, cast: false, receive: false, renderOrder: o.order ?? 0 });
  };

  // ------------------------------------------------------------------ grime streaks: under sills, AC units, pipes, vents and boxes
  const streaks = [
    // side, z, yTop, w, h, tex, opacity
    [-1, -3.36, 4.0, 0.85, 2.0, 0, 0.8], [-1, -4.7, 4.0, 0.8, 1.8, 1, 0.75], [-1, -6.75, 3.86, 0.85, 2.3, 2, 0.85],
    [-1, -8.55, 3.86, 0.85, 2.1, 0, 0.8], [-1, -7.6, 5.2, 0.9, 2.6, 1, 0.7], [-1, -9.9, 3.76, 0.9, 2.2, 2, 0.8],
    [1, -5.4, 3.95, 0.9, 2.2, 0, 0.8], [1, -7.6, 5.2, 0.9, 2.6, 1, 0.7], [1, -9.8, 5.3, 0.95, 3.0, 2, 0.75],
    [1, -3.95, 3.1, 0.85, 1.7, 0, 0.8],
    // AC units
    [-1, -3.62, 3.3, 0.5, 1.6, 2, 0.9], [-1, -4.56, 4.54, 0.5, 1.7, 0, 0.85], [-1, -7.66, 6.0, 0.5, 2.0, 1, 0.8],
    [1, -6.16, 4.26, 0.5, 1.5, 2, 0.85], [1, -8.96, 6.0, 0.5, 2.0, 0, 0.75], [1, -9.76, 3.56, 0.5, 1.8, 1, 0.85], [1, -5.4, 3.66, 0.55, 1.3, 2, 0.85],
    // drip points under horizontal runs, brackets and boxes
    [-1, -2.12, 3.1, 0.4, 1.6, 1, 0.8], [-1, -5.72, 3.1, 0.36, 1.4, 0, 0.85], [-1, -7.15, 3.2, 0.4, 1.9, 2, 0.9],
    [1, -6.92, 3.05, 0.4, 1.8, 1, 0.85], [1, -8.45, 3.1, 0.36, 1.5, 0, 0.8], [1, -9.9, 3.0, 0.4, 1.7, 2, 0.8],
    [-1, -6.95, 2.3, 0.5, 1.2, 2, 0.85], [1, -6.85, 2.26, 0.46, 1.1, 0, 0.85], [-1, -10.55, 2.36, 0.42, 1.2, 1, 0.8], [1, -11.25, 2.36, 0.42, 1.2, 2, 0.8],
    [-1, -7.05, 1.62, 0.3, 1.1, 0, 0.8], [-1, -7.4, 1.62, 0.3, 1.1, 1, 0.75], [-1, -8.05, 1.5, 0.34, 1.1, 2, 0.8],
    [1, -2.12, 2.1, 0.36, 1.5, 0, 0.8], [1, -8.1, 2.16, 1.3, 1.5, 1, 0.55],
  ];
  for (const [side, z, yTop, w, h, k, op] of streaks) wdecal(side, D.streak[k], z, yTop - h / 2, w, h, { opacity: op, rough: 0.92, roll: (k - 1) * 0.05 });
  // damp, mossy grime strip along the wall bases
  const grimeSegs = [
    [-1, -3.3, 3.4, 0], [-1, -6.2, 3.6, 1], [-1, -9.6, 3.4, 0], [-1, -12.0, 1.2, 1],
    [1, -2.7, 2.2, 1], [1, -4.4, 1.3, 0], [1, -7.6, 3.4, 1], [1, -10.5, 3.6, 0],
  ];
  for (const [side, z, w, k] of grimeSegs) {
    wdecal(side, D.baseGrime[k], z, 0.25, w, 0.5, { rough: 0.96, opacity: 0.95, off: 0.008, order: -1 });
  }

  // ------------------------------------------------------------------ layered graffiti (Fix 01)
  const grafMat = new Map();
  const graf = (text, opts, side, z, y, w, h, roll = 0) => {
    if (!grafMat.has(text)) grafMat.set(text, decalMat(D.ctex(TD.makeGraffitiCanvas({ text, ...opts })), { rough: 0.66, env: 0.4 }));
    wdecal(side, null, z, y, w, h, { mat: grafMat.get(text), roll, off: 0.014 });
  };
  // tag on the dark metal kick under the stall opening (sits 0.07 proud of the wall face)
  if (!grafMat.has('NITE OWL')) grafMat.set('NITE OWL', decalMat(D.ctex(TD.makeGraffitiCanvas({ text: 'NITE OWL', color: '#ff3d9a', seed: 2, sub: 'SECTOR 09', w: 768, h: 384 })), { rough: 0.66, env: 0.4 }));
  wdecal(-1, null, -4.45, 0.5, 0.95, 0.42, { mat: grafMat.get('NITE OWL'), roll: -0.01, off: 0.072 });
  graf('RULES', { color: '#efff3b', seed: 5, w: 640, h: 320 }, -1, -7.86, 1.08, 1.0, 0.48, 0.02);
  graf('NO FUTURE', { color: '#35e7ff', seed: 8, w: 900, h: 380 }, -1, -10.62, 1.28, 1.25, 0.6, -0.02);
  graf('VOID', { color: '#ff2d8a', seed: 11, sub: 'FM 99.3', w: 768, h: 384 }, 1, -8.12, 1.42, 1.25, 0.62, 0.015);
  graf('SYNTH', { color: '#9bff4d', seed: 14, w: 768, h: 360 }, 1, -6.66, 1.42, 0.95, 0.46, -0.02);
  graf('K-07', { color: '#ff7a2f', seed: 17, w: 700, h: 340 }, 1, -11.3, 1.3, 1.05, 0.5, 0.02);
  graf('GHOST', { color: '#ffffff', seed: 21, w: 700, h: 320 }, 1, -9.5, 1.78, 0.8, 0.36, 0.03);

  // ------------------------------------------------------------------ old poster layers peeking out behind the main posters (Fix 01)
  const oldPoster = (tex, side, z, y, w, h, roll) => {
    const map = tex.clone(); map.needsUpdate = true; map.wrapS = map.wrapT = THREE.ClampToEdgeWrapping;
    const m = new THREE.MeshStandardMaterial({ map, roughness: 0.88, color: 0x8a8272, envMapIntensity: 0.25 });
    W.addStates(root, new THREE.PlaneGeometry(w, h), [null, m, m], { pos: [X(side, 0.011), y, z], rot: [0, RY(side), roll], visibleFrom: 1, cast: false, receive: false });
  };
  oldPoster(T.posterD, -1, -5.92, 2.2, 0.72, 0.92, 0.12); oldPoster(T.posterC, -1, -8.42, 1.98, 0.8, 1.02, -0.1);
  oldPoster(T.posterA, 1, -6.68, 1.64, 0.72, 0.9, -0.11); oldPoster(T.posterB, 1, -10.3, 2.34, 0.66, 0.86, 0.13);
  oldPoster(T.posterB, -1, -9.5, 2.58, 0.62, 0.82, 0.14); oldPoster(T.posterD, 1, -11.32, 1.98, 0.78, 0.98, -0.13);

  // ------------------------------------------------------------------ tape flyers
  const flyers = [
    [-1, -7.42, 1.6, 0, 0.05], [-1, -8.74, 1.72, 1, -0.06], [-1, -10.02, 1.56, 2, 0.04],
    [1, -9.22, 1.66, 3, -0.05], [1, -9.6, 1.34, 4, 0.07], [1, -11.02, 1.66, 5, -0.03], [1, -6.98, 1.86, 0, 0.06],
  ];
  for (const [side, z, y, fi, roll] of flyers) {
    const w = 0.25, h = 0.335;
    wdecal(side, D.flyers[fi], z, y, w, h, { rough: 0.82, roll, off: 0.016 });
    for (const dz of [-w / 2 + 0.03, w / 2 - 0.03]) W.box(root, M.paper, [0.01, 0.032, 0.075], [X(side, 0.03), y + h / 2 - 0.02, z + dz], { rot: [0, 0, 0.45], raw: 0x9d988d, cast: false, receive: false, visibleFrom: 1 });
  }

  // ------------------------------------------------------------------ stickers (Fix 01)
  const sticker = (kind, side, z, y, size = 0.13, roll = 0) => wdecal(side, D.stickers[kind], z, y, size, size, { rough: 0.5, env: 0.7, roll, off: 0.02, order: 1 });
  sticker('hazard', -1, -6.86, 1.44); sticker('k07', -1, -7.56, 1.52, 0.15, 0.1); sticker('barcode', -1, -8.2, 1.42, 0.14, -0.06);
  sticker('arrow', -1, -8.6, 1.62, 0.12); sticker('void', -1, -10.2, 1.46, 0.14, 0.08); sticker('warn', -1, -10.66, 1.62, 0.13, -0.1);
  sticker('synth', -1, -5.68, 1.56, 0.14, 0.05); sticker('price', -1, -5.68, 1.36, 0.11, -0.08);
  sticker('k07', 1, -6.46, 1.06, 0.14, 0.06); sticker('round', 1, -8.58, 1.98, 0.14, -0.05); sticker('warn', 1, -9.04, 1.66, 0.13, 0.07);
  sticker('live', 1, -9.42, 1.28, 0.13, -0.06); sticker('synth', 1, -11.08, 1.36, 0.14, 0.05); sticker('barcode', 1, -11.5, 1.7, 0.13, -0.04);
  sticker('arrow', 1, -7.02, 2.08, 0.12, 0.1); sticker('hazard', 1, -10.12, 1.5, 0.13, -0.08);
  // stickers, taped flyer, seams and grime on the right vending machine side panel (faces the camera)
  {
    const vz = -1.92 + 0.43;
    const sm = (tex, rough = 0.5, env = 0.7) => decalMat(tex, { rough, env });
    const sideDecal = (tex, x, y, w, h, rz, dz, mat) => W.addStates(root, new THREE.PlaneGeometry(w, h), [null, mat, mat], { pos: [x, y, vz + dz], rot: [0, 0, rz], visibleFrom: 1, cast: false, receive: false });
    // sheet joints and rusty weather strips on the painted metal
    for (const sx of [1.6, 1.84]) W.box(root, M.metalDark, [0.016, 1.86, 0.012], [sx, 1.07, vz + 0.004], { raw: 0x454a52, cast: false });
    W.box(root, M.rust, [0.58, 0.03, 0.014], [1.72, 2.01, vz + 0.004], { raw: 0x5a544e, cast: false });
    W.box(root, M.rust, [0.58, 0.03, 0.014], [1.72, 0.15, vz + 0.004], { raw: 0x5a544e, cast: false });
    // rain streaks, rust tears and road grime at the base
    sideDecal(D.streak[1], 1.88, 1.42, 0.28, 1.05, 0.02, 0.006, sm(D.streak[1], 0.86, 0.2));
    sideDecal(D.streak[2], 1.49, 1.3, 0.22, 0.8, -0.03, 0.006, sm(D.streak[2], 0.86, 0.2));
    sideDecal(D.baseGrime[0], 1.72, 0.27, 0.56, 0.3, 0.0, 0.008, sm(D.baseGrime[0], 0.9, 0.15));
    // taped flyer with two tape strips
    sideDecal(D.flyers[3], 1.7, 1.58, 0.25, 0.33, 0.05, 0.01, sm(D.flyers[3], 0.82, 0.2));
    for (const [dx, dy, rz] of [[-0.115, 0.15, 0.5], [0.12, 0.16, -0.4]]) W.box(root, M.paper, [0.08, 0.028, 0.006], [1.7 + dx, 1.58 + dy, vz + 0.014], { rot: [0, 0, rz], raw: 0x9d988d, cast: false, visibleFrom: 1, receive: false });
    // layered stickers
    sideDecal(D.stickers.void, 1.52, 1.2, 0.16, 0.16, 0.08, 0.012, sm(D.stickers.void));
    sideDecal(D.stickers.synth, 1.9, 1.02, 0.14, 0.14, -0.1, 0.012, sm(D.stickers.synth));
    sideDecal(D.stickers.warn, 1.6, 0.96, 0.12, 0.12, 0.12, 0.012, sm(D.stickers.warn));
    sideDecal(D.stickers.price, 1.9, 1.86, 0.11, 0.11, -0.06, 0.012, sm(D.stickers.price));
  }

  // ------------------------------------------------------------------ louver vents + round vents (with bolts and streaks)
  const louver = (side, z, y, w = 0.42, h = 0.3) => {
    W.box(root, M.metalDark, [0.06, h + 0.07, w + 0.07], [X(side, 0.03), y, z], { raw: 0x4a4f57, cast: false });
    W.box(root, M.rubber, [0.04, h - 0.02, w - 0.02], [X(side, 0.058), y, z], { raw: 0x22252a, cast: false });
    for (let k = 0; k < 6; k++) W.box(root, M.metal, [0.055, 0.018, w - 0.04], [X(side, 0.066), y - h / 2 + 0.05 + k * (h - 0.08) / 5, z], { rot: [0, 0, side < 0 ? -0.55 : 0.55], raw: 0x565c66, cast: false });
    for (const dz of [-w / 2 - 0.01, w / 2 + 0.01]) for (const dy of [-h / 2 - 0.01, h / 2 + 0.01]) W.cyl(root, M.rust, 0.011, 0.011, 0.02, [X(side, 0.035), y + dy, z + dz], { rot: [0, 0, Math.PI / 2], seg: 6, raw: 0x5a544e, cast: false });
  };
  louver(-1, -6.95, 2.3, 0.44, 0.3); louver(-1, -10.55, 2.36, 0.36, 0.26);
  louver(1, -6.86, 2.22, 0.4, 0.28); louver(1, -11.26, 2.36, 0.38, 0.26); louver(1, -2.12, 3.42, 0.4, 0.28);
  const roundVent = (side, z, y, r = 0.15) => {
    W.cyl(root, M.metalDark, r, r, 0.05, [X(side, 0.025), y, z], { rot: [0, 0, Math.PI / 2], seg: 20, raw: 0x4a4f57, cast: false });
    W.cyl(root, M.rubber, r * 0.78, r * 0.78, 0.04, [X(side, 0.05), y, z], { rot: [0, 0, Math.PI / 2], seg: 18, raw: 0x22252a, cast: false });
    W.cyl(root, M.metal, 0.03, 0.03, 0.06, [X(side, 0.06), y, z], { rot: [0, 0, Math.PI / 2], seg: 10, raw: 0x565c66, cast: false });
    for (let k = 0; k < 5; k++) { const a = k / 5 * Math.PI * 2; W.box(root, M.metal, [0.012, r * 0.72, r * 0.3], [X(side, 0.062), y + Math.cos(a) * r * 0.4, z + Math.sin(a) * r * 0.4], { rot: [a + 0.4, 0.5, 0], raw: 0x565c66, cast: false }); }
    for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; W.cyl(root, M.rust, 0.011, 0.011, 0.02, [X(side, 0.035), y + Math.cos(a) * (r + 0.01), z + Math.sin(a) * (r + 0.01)], { rot: [0, 0, Math.PI / 2], seg: 6, raw: 0x5a544e, cast: false }); }
  };
  roundVent(-1, -8.02, 2.58, 0.15); roundVent(1, -9.4, 2.72, 0.16); roundVent(-1, -11.02, 2.72, 0.14);

  // ------------------------------------------------------------------ fuse boxes and power meters
  const fuseBox = (side, z, y, w = 0.34, h = 0.46) => {
    const g = W.group(root, 'fuse'); root.add(g);
    W.box(g, M.metal, [0.13, h, w], [X(side, 0.065), y, z], { raw: 0x666c75 });
    W.box(g, M.metalDark, [0.025, h - 0.05, w - 0.05], [X(side, 0.135), y, z], { raw: 0x4a4f57, cast: false });
    W.box(g, M.rubber, [0.012, 0.012, w - 0.07], [X(side, 0.149), y + h * 0.3, z], { raw: 0x24272c, cast: false });
    for (const dy of [-h * 0.3, h * 0.3]) W.box(g, M.metalDark, [0.03, 0.07, 0.024], [X(side, 0.15), y + dy, z - w * 0.47], { raw: 0x3f444c, cast: false });
    W.box(g, M.steel, [0.035, 0.09, 0.028], [X(side, 0.16), y - 0.02, z + w * 0.3], { raw: 0x71777f, cast: false });
    W.box(g, M.paintYellow, [0.012, 0.075, 0.1], [X(side, 0.152), y + 0.13, z - w * 0.16], { raw: 0x8a8470, cast: false });
    W.box(g, M.rubber2, [0.01, 0.04, 0.06], [X(side, 0.152), y + 0.13, z - w * 0.16], { raw: 0x2c3036, cast: false });
    W.cyl(g, M.metal, 0.018, 0.018, 1.5, [X(side, 0.045), y + h / 2 + 0.73, z - w * 0.2], { seg: 8, raw: 0x5a6069, cast: false });
    W.cyl(g, M.metal, 0.014, 0.014, 0.9, [X(side, 0.04), y - h / 2 - 0.45, z + w * 0.2], { seg: 8, raw: 0x555b64, cast: false });
    W.box(g, M.metalDark, [0.085, 0.05, 0.065], [X(side, 0.05), y + h / 2 + 0.07, z - w * 0.2], { raw: 0x464b53, cast: false });
    for (const cy of [y + h / 2 + 0.3, y + h / 2 + 0.9, y + h / 2 + 1.3]) W.box(g, M.metalDark, [0.08, 0.035, 0.07], [X(side, 0.04), cy, z - w * 0.2], { raw: 0x464b53, cast: false });
  };
  fuseBox(-1, -8.05, 1.62); fuseBox(1, -6.98, 1.5, 0.3, 0.4); fuseBox(-1, -5.66, 1.66, 0.26, 0.34);
  const meter = (side, z, y) => {
    W.box(root, M.metalDark, [0.1, 0.26, 0.2], [X(side, 0.05), y, z], { raw: 0x555b64 });
    W.box(root, M.rust, [0.125, 0.024, 0.225], [X(side, 0.065), y + 0.142, z], { raw: 0x5a544e, cast: false });
    W.add(root, new THREE.SphereGeometry(0.075, 14, 10), M.glassSmudge, { pos: [X(side, 0.105), y + 0.02, z], scale: [0.55, 1.0, 1.0], raw: 0x7d848d });
    W.cyl(root, M.ceramic, 0.056, 0.056, 0.012, [X(side, 0.1), y + 0.02, z], { rot: [0, 0, Math.PI / 2], seg: 14, raw: 0x9a9b97, cast: false });
    W.box(root, M.rubber2, [0.01, 0.012, 0.072], [X(side, 0.111), y + 0.02, z], { raw: 0x35383f, cast: false });
    W.box(root, M.paintRed, [0.012, 0.02, 0.03], [X(side, 0.108), y - 0.03, z + 0.04], { raw: 0x7a5a57, cast: false });
    W.cyl(root, M.metal, 0.016, 0.016, 1.3, [X(side, 0.028), y + 0.84, z], { seg: 6, raw: 0x5a6069, cast: false });
    W.box(root, M.metalDark, [0.075, 0.04, 0.06], [X(side, 0.038), y + 0.18, z], { raw: 0x464b53, cast: false });
  };
  meter(-1, -7.05, 1.86); meter(-1, -7.38, 1.86); meter(1, -2.2, 2.42); meter(1, -10.95, 1.9); meter(1, -11.22, 1.9);
  // breaker box above the right vending machine + its conduit run up to the wall pipes
  W.box(root, M.metal, [0.14, 0.36, 0.28], [X(1, 0.07), 2.44, -2.12], { raw: 0x666c75 });
  W.box(root, M.metalDark, [0.025, 0.3, 0.22], [X(1, 0.148), 2.44, -2.12], { raw: 0x4a4f57, cast: false });
  W.box(root, M.steel, [0.035, 0.08, 0.025], [X(1, 0.168), 2.42, -2.01], { raw: 0x71777f, cast: false });
  W.box(root, M.paintRed, [0.012, 0.035, 0.06], [X(1, 0.165), 2.54, -2.2], { raw: 0x7a5a57, cast: false });
  W.cyl(root, M.metal, 0.02, 0.02, 2.2, [X(1, 0.045), 3.74, -2.12], { seg: 8, raw: 0x5a6069, cast: false });
  W.cyl(root, M.metal, 0.02, 0.02, 1.46, [X(1, 0.045), 2.92, -1.58], { seg: 8, raw: 0x5a6069, cast: false });
  for (const cy of [2.3, 2.85, 3.4]) W.box(root, M.metalDark, [0.08, 0.035, 0.07], [X(1, 0.04), cy, -1.58], { raw: 0x464b53, cast: false });

  // ------------------------------------------------------------------ conduit runs with clamps and junction boxes
  const conduitRun = (side, z0, z1, y) => {
    const len = Math.abs(z1 - z0), zm = (z0 + z1) / 2;
    W.cyl(root, M.metal, 0.022, 0.022, len, [X(side, 0.036), y, zm], { rot: [Math.PI / 2, 0, 0], seg: 8, raw: 0x5d636d, cast: false });
    W.cyl(root, M.paintTeal, 0.015, 0.015, len, [X(side, 0.082), y + 0.01, zm], { rot: [Math.PI / 2, 0, 0], seg: 8, raw: 0x5b6a72, cast: false });
    W.cyl(root, M.paintOrange, r0(0.011), r0(0.011), len, [X(side, 0.115), y + 0.012, zm], { rot: [Math.PI / 2, 0, 0], seg: 6, raw: 0x7b5a48, cast: false });
    const n = Math.max(2, Math.round(len / 0.85));
    for (let k = 0; k <= n; k++) {
      const z = z0 + (z1 - z0) * k / n;
      W.box(root, M.metalDark, [0.135, 0.05, 0.03], [X(side, 0.07), y, z], { raw: 0x454a52, cast: false });
    }
    W.box(root, M.metal, [0.09, 0.16, 0.15], [X(side, 0.05), y - 0.07, z0 + Math.sign(z1 - z0) * 0.3], { raw: 0x5d636d });
  };
  function r0(v) { return v; }
  conduitRun(-1, -5.58, -7.92, 2.06); conduitRun(-1, -8.15, -11.3, 2.14);
  conduitRun(1, -6.22, -6.8, 2.0); conduitRun(1, -8.95, -11.7, 2.12); conduitRun(1, -2.32, -2.6, 3.05);
  // vertical conduits: left far wall and right far wall
  for (const [side, z, y0, y1] of [[-1, -7.56, 1.2, 4.8], [-1, -10.86, 0.3, 5.2], [1, -6.42, 0.3, 3.9], [1, -11.62, 0.3, 5.0]]) {
    W.cyl(root, M.metal, 0.024, 0.024, y1 - y0, [X(side, 0.04), (y0 + y1) / 2, z], { seg: 8, raw: 0x5a6069, cast: false });
    W.cyl(root, M.paintTeal, 0.014, 0.014, y1 - y0, [X(side, 0.08), (y0 + y1) / 2, z + 0.05], { seg: 6, raw: 0x5b6a72, cast: false });
    for (let yy = y0 + 0.4; yy < y1; yy += 1.15) W.box(root, M.metalDark, [0.11, 0.04, 0.09], [X(side, 0.055), yy, z + 0.02], { raw: 0x454a52, cast: false });
  }
}
