// Ramen stall, arcade front, vending machines, neon blade signs, posters and coloured light pools.
import * as THREE from 'three';
import * as TX from './textures.js';
import * as TD from './textures_detail.js';
import { addNeon } from './neon.js';

export function buildShops(W) {
  const M = W.M, T = W.T;
  const root = W.group(W.scene, 'shops');
  W.animators = W.animators || [];

  // ============================================================ RAMEN STALL (left)
  // header + jambs around the recessed opening z -2.2 .. -5.35, y 0.94 .. 2.40
  W.box(root, M.wallWarm, [0.50, 0.64, 3.60], [-2.31, 2.72, -3.78], { raw: 0x6c7179 });
  for (const z of [-2.10, -5.45]) {
    W.box(root, M.woodDark, [0.44, 1.48, 0.20], [-2.28, 1.67, z], { raw: 0x62666d });
  }
  // interior dark shell
  W.box(root, M.rubber2, [0.56, 1.46, 0.06], [-2.31, 1.67, -2.22], { raw: 0x3f434a, cast: false });
  W.box(root, M.rubber2, [0.56, 1.46, 0.06], [-2.31, 1.67, -5.32], { raw: 0x3f434a, cast: false });
  W.box(root, M.rubber2, [0.56, 0.06, 3.12], [-2.31, 2.385, -3.77], { raw: 0x3f434a, cast: false });
  W.box(root, M.woodDark, [0.58, 0.06, 3.16], [-2.30, 0.965, -3.78], { raw: 0x5a4d42, cast: false });
  // warm kitchen back wall
  {
    const map = T.kitchen;
    const dim = new THREE.MeshBasicMaterial({ map, color: 0x4a4038, toneMapped: false });
    const bright = new THREE.MeshBasicMaterial({ map, color: new THREE.Color(1.14, 1.07, 0.98), toneMapped: false, fog: false });
    W.addStates(root, new THREE.PlaneGeometry(2.98, 1.44), [W.rawMat(0x747981), dim, bright], { pos: [-2.60, 1.67, -3.78], rot: [0, Math.PI / 2, 0], visibleFrom: 0, cast: false, receive: false });
  }
  // chef silhouette inside
  const chefMat = new THREE.MeshStandardMaterial({ color: 0x1b0e0a, roughness: 0.85, metalness: 0 });
  const chef = new THREE.Group(); chef.position.set(-2.25, 1.0, -3.55); root.add(chef);
  W.cyl(chef, chefMat, 0.19, 0.23, 0.62, [0, 0.34, 0], { seg: 12, raw: 0x555a62 });
  W.sphere(chef, chefMat, 0.13, [0, 0.78, 0], { raw: 0x555a62 });
  W.cyl(chef, M.paintRed, 0.135, 0.135, 0.07, [0, 0.85, 0], { seg: 12, raw: 0x6a5a57 });
  W.cyl(chef, chefMat, 0.055, 0.06, 0.5, [-0.2, 0.42, 0.08], { rot: [0.5, 0, 0.3], seg: 8, raw: 0x555a62 });
  W.cyl(chef, chefMat, 0.055, 0.06, 0.5, [0.2, 0.42, 0.08], { rot: [0.5, 0, -0.3], seg: 8, raw: 0x555a62 });

  // noren curtain strips (indigo fabric)
  const norenMaps = TX.makeFabricMaps({ seed: 71, base: [22, 30, 66] });
  const norenMat = W.pbr(norenMaps, { roughness: 0.95, normalScale: 0.5 });
  const norenDecal = TX.makeDecalTex({ w: 128, h: 128, text: 'R', color: '#efe4cb', size: 104 });
  const norenDecalMat = new THREE.MeshStandardMaterial({ map: norenDecal, transparent: true, roughness: 0.9, depthWrite: false });
  const noren = [];
  for (let i = 0; i < 5; i++) {
    const z = -2.52 - i * 0.58;
    const g = new THREE.Group(); g.position.set(-2.02, 2.39, z); root.add(g);
    W.box(g, norenMat, [0.022, 0.40, 0.44], [-0.01, -0.20, 0], { raw: 0x50556b, cast: true, receive: false });
    W.add(g, new THREE.PlaneGeometry(0.27, 0.27), norenDecalMat, { pos: [0.006, -0.23, 0], rot: [0, Math.PI / 2, 0], visibleFrom: 1, raw: 0x8a8f98, cast: false, receive: false });
    noren.push(g);
  }
  // rod
  W.cyl(root, M.metalDark, 0.022, 0.022, 3.3, [-2.01, 2.39, -3.8], { rot: [Math.PI / 2, 0, 0], seg: 8, raw: 0x4c5159 });

  // counter + slatted front
  W.box(root, M.wood, [0.44, 0.085, 3.32], [-1.88, 0.98, -3.78], { raw: 0x7a746a });
  W.box(root, M.woodDark, [0.06, 0.93, 3.30], [-1.675, 0.485, -3.78], { raw: 0x646058 });
  for (let i = 0; i < 12; i++) W.box(root, M.wood, [0.028, 0.86, 0.055], [-1.638, 0.48, -2.2 - i * 0.29], { raw: 0x757066, cast: false });
  W.box(root, M.paintRed, [0.07, 0.11, 3.32], [-1.65, 0.10, -3.78], { raw: 0x6f6262, cast: false });

  // stools
  for (const z of [-2.82, -3.72, -4.62]) {
    W.cyl(root, M.paintRed, 0.175, 0.165, 0.085, [-1.28, 0.66, z], { seg: 18, raw: 0x7a6d6b });
    W.cyl(root, M.metal, 0.035, 0.035, 0.62, [-1.28, 0.35, z], { seg: 10, raw: 0x60656e });
    W.cyl(root, M.metalDark, 0.21, 0.23, 0.045, [-1.28, 0.035, z], { seg: 16, raw: 0x555a62 });
    W.add(root, new THREE.TorusGeometry(0.16, 0.014, 6, 20), M.metal, { pos: [-1.28, 0.23, z], rot: [Math.PI / 2, 0, 0], raw: 0x5b6069, cast: false });
  }
  // ramen bowls + chopsticks + bottles on the counter
  const bowlGeo = new THREE.CylinderGeometry(0.115, 0.062, 0.078, 18, 1, true);
  for (const z of [-2.95, -3.72, -4.48]) {
    W.add(root, bowlGeo, M.ceramic, { pos: [-1.87, 1.065, z], raw: 0xa9aaa6, cast: true });
    W.cyl(root, M.liquid, 0.102, 0.102, 0.012, [-1.87, 1.085, z], { seg: 18, raw: 0x7a6a5c, cast: false });
    W.cyl(root, M.ceramic, 0.06, 0.06, 0.02, [-1.87, 1.03, z], { seg: 14, raw: 0x9a9b97, cast: false });
    for (const dx of [0.02, 0.055]) W.cyl(root, M.woodDark, 0.006, 0.006, 0.24, [-1.87 + dx, 1.10, z + 0.06], { rot: [Math.PI / 2 - 0.18, 0, 0.2], seg: 5, raw: 0x4a4640, cast: false });
    W.sphere(root, M.ceramic, 0.035, [-1.87, 1.10, z - 0.05], { scale: [1.5, 0.5, 1.0], seg: 10, rings: 6, raw: 0xa0a29f, cast: false });
    W.cyl(root, M.green, 0.006, 0.006, 0.11, [-1.81, 1.105, z - 0.02], { rot: [0.3, 0, 0.6], seg: 3, raw: 0x4f6a55, cast: false });
  }
  for (const [z, c] of [[-2.42, M.paintOrange], [-5.08, M.paintTeal], [-5.2, M.paintCream]]) {
    W.cyl(root, c, 0.028, 0.036, 0.22, [-1.97, 1.13, z], { seg: 10, raw: 0x7a7f86 });
    W.cyl(root, M.metalDark, 0.014, 0.02, 0.07, [-1.97, 1.275, z], { seg: 8, raw: 0x545961 });
  }

  // awning (sloping down toward the alley) + valance + warm under-strips
  const awningMat = W.pbr(TX.makeFabricMaps({ seed: 33, base: [24, 66, 78] }), { roughness: 0.9, normalScale: 0.5 });
  W.box(root, awningMat, [1.0, 0.045, 3.68], [-1.57, 2.86, -3.78], { rot: [0, 0, -0.23], raw: 0x56626a });
  W.box(root, M.paintRed, [0.025, 0.20, 3.68], [-1.085, 2.61, -3.78], { raw: 0x7a5a57, cast: false });
  W.box(root, M.paintCream, [0.03, 0.045, 3.68], [-1.078, 2.72, -3.78], { raw: 0x8a8b8c, cast: false });
  for (const z of [-2.08, -5.48]) W.cyl(root, M.metalDark, 0.025, 0.025, 1.02, [-1.56, 2.71, z], { rot: [0, 0, 1.06], seg: 8, raw: 0x535860 });
  const stripMat = (col) => {
    const dim = new THREE.MeshStandardMaterial({ color: 0x4b463c, roughness: 0.7 });
    const bright = new THREE.MeshBasicMaterial({ color: new THREE.Color(col[0] * 1.55, col[1] * 1.55, col[2] * 1.55), toneMapped: false, fog: false });
    return [W.rawMat(0x7a7c7e), dim, bright];
  };
  for (const z of [-2.55, -3.35, -4.15, -4.95]) {
    W.addStates(root, new THREE.BoxGeometry(0.06, 0.025, 0.5), stripMat([1.0, 0.62, 0.30]), { pos: [-1.50, 2.70, z], cast: false, receive: false });
  }

  // hanging paper lanterns under the awning
  const lanternGeo = new THREE.LatheGeometry([
    new THREE.Vector2(0.035, -0.19), new THREE.Vector2(0.10, -0.175), new THREE.Vector2(0.145, -0.10), new THREE.Vector2(0.158, -0.01),
    new THREE.Vector2(0.15, 0.085), new THREE.Vector2(0.10, 0.165), new THREE.Vector2(0.035, 0.19),
  ], 16);
  const lanternTexs = [T.lanternRed, T.lanternOrange, T.lanternRed, T.lanternPink, T.lanternOrange, T.lanternRed];
  const lanterns = [];
  const lz = [-2.36, -2.98, -3.62, -4.24, -4.86, -5.22];
  for (let i = 0; i < lz.length; i++) {
    const z = lz[i], x = -1.17, y = 2.29 + (i === 5 ? -0.06 : 0);
    const g = new THREE.Group(); g.position.set(x, y, z); root.add(g);
    const map = lanternTexs[i];
    const dim = new THREE.MeshStandardMaterial({ map, color: 0x8f7d70, roughness: 0.8 });
    const bright = new THREE.MeshBasicMaterial({ map, color: new THREE.Color(1.22, 1.14, 1.04), toneMapped: false, fog: false });
    W.addStates(g, lanternGeo, [W.rawMat(0xb58e78), dim, bright], { raw: 0xb58e78, cast: true, receive: false });
    W.cyl(g, M.rubber, 0.055, 0.06, 0.045, [0, 0.2, 0], { seg: 10, raw: 0x4e5258, cast: false });
    W.cyl(g, M.rubber, 0.055, 0.055, 0.04, [0, -0.2, 0], { seg: 10, raw: 0x4e5258, cast: false });
    W.cyl(g, M.rubber, 0.007, 0.007, 0.26, [0, 0.35, 0], { seg: 5, raw: 0x3c4047, cast: false });
    W.cyl(g, M.paintRed, 0.01, 0.016, 0.16, [0, -0.3, 0], { seg: 6, raw: 0x6c5a58, cast: false });
    lanterns.push({ g, phase: i * 1.31, amp: 0.045 + (i % 2) * 0.018 });
  }
  // two lanterns on the upper facade
  for (const [z, y] of [[-6.4, 2.72], [-7.2, 2.72]]) {
    const g = new THREE.Group(); g.position.set(-1.86, y, z); root.add(g);
    const map = T.lanternOrange;
    W.addStates(g, lanternGeo, [W.rawMat(0xb58e78), new THREE.MeshStandardMaterial({ map, color: 0x8f7d70, roughness: 0.8 }), new THREE.MeshBasicMaterial({ map, color: new THREE.Color(1.2, 1.12, 1.0), toneMapped: false, fog: false })], { scale: 0.85, cast: false, receive: false });
    W.cyl(g, M.rubber, 0.007, 0.007, 0.4, [0, 0.36, 0], { seg: 5, raw: 0x3c4047, cast: false });
    lanterns.push({ g, phase: 2 + z, amp: 0.03 });
  }

  // ============================================================ ARCADE FRONT (right)
  // header + jambs for opening z -2.75 .. -6.05, y 0.05 .. 2.42
  W.box(root, M.wallBlue, [0.52, 0.62, 3.42], [2.30, 2.71, -4.40], { raw: 0x686e77 });
  for (const z of [-2.64, -6.16]) W.box(root, M.brickCoolLow, [0.46, 1.52, 0.24], [2.27, 1.70, z], { raw: 0x5f646d });
  W.box(root, M.rubber2, [0.56, 1.48, 0.06], [2.32, 1.24, -2.78], { raw: 0x40444b, cast: false });
  W.box(root, M.rubber2, [0.56, 1.48, 0.06], [2.32, 1.24, -6.02], { raw: 0x40444b, cast: false });
  W.box(root, M.rubber2, [0.56, 0.06, 3.30], [2.32, 2.40, -4.40], { raw: 0x40444b, cast: false });
  W.box(root, M.metalDark, [0.52, 0.055, 3.35], [2.10, 0.035, -4.40], { raw: 0x50555d, cast: false });
  {
    const map = T.arcade;
    const dim = new THREE.MeshBasicMaterial({ map, color: 0x3c3540, toneMapped: false });
    const bright = new THREE.MeshBasicMaterial({ map, color: new THREE.Color(1.2, 1.13, 1.2), toneMapped: false, fog: false });
    W.addStates(root, new THREE.PlaneGeometry(3.18, 2.32), [W.rawMat(0x737880), dim, bright], { pos: [2.61, 1.25, -4.42], rot: [0, -Math.PI / 2, 0], cast: false, receive: false });
  }
  // arcade cabinets inside the entrance
  const cabMats = [[M.paintRed, [1.0, 0.25, 0.55]], [M.paintBlue, [0.25, 0.72, 1.0]]];
  for (let k = 0; k < 2; k++) {
    const z = k === 0 ? -3.35 : -5.42, x = 2.20, [cabMat, scrCol] = cabMats[k];
    W.box(root, cabMat, [0.42, 1.72, 0.58], [x, 0.90, z], { raw: 0x5e636c });
    W.box(root, M.rubber2, [0.24, 0.34, 0.44], [x - 0.19, 1.44, z], { rot: [0, 0, 0.16], raw: 0x3d4148, cast: false });
    const dimS = new THREE.MeshBasicMaterial({ color: 0x2c2c34, toneMapped: false });
    const brS = new THREE.MeshBasicMaterial({ color: new THREE.Color(scrCol[0] * 1.6, scrCol[1] * 1.6, scrCol[2] * 1.6), toneMapped: false, fog: false });
    W.addStates(root, new THREE.PlaneGeometry(0.34, 0.26), [W.rawMat(0x4c5158), dimS, brS], { pos: [x - 0.245, 1.47, z], rot: [0, -Math.PI / 2, 0.16], cast: false, receive: false });
  }
  // arcade threshold step light
  W.addStates(root, new THREE.BoxGeometry(0.05, 0.03, 3.0), stripMat([1.0, 0.25, 0.6]), { pos: [2.085, 2.385, -4.4], cast: false, receive: false });

  // ============================================================ VENDING MACHINES
  const vending = (parent, { x, z, ry, tex, bodyMat, stripCol, name }) => {
    const g = new THREE.Group(); g.position.set(x, 0.09, z); g.rotation.y = ry; parent.add(g);
    const w = 0.86, h = 1.96, d = 0.58;
    W.box(g, bodyMat, [w, h, d], [0, h / 2, 0], { raw: 0x6f747c });
    W.box(g, M.metalDark, [w + 0.03, 0.08, d + 0.03], [0, 0.04, 0], { raw: 0x484d55 });
    W.box(g, M.metalDark, [w + 0.03, 0.07, d + 0.03], [0, h - 0.03, 0], { raw: 0x484d55 });
    // front trim
    for (const sx of [-1, 1]) W.box(g, M.metalDark, [0.045, h - 0.1, 0.04], [sx * (w / 2 - 0.02), h / 2, d / 2 + 0.015], { raw: 0x454a52, cast: false });
    W.box(g, M.metalDark, [w, 0.05, 0.04], [0, 0.30, d / 2 + 0.015], { raw: 0x454a52, cast: false });
    const dim = new THREE.MeshBasicMaterial({ map: tex, color: 0x2a2d33, toneMapped: false });
    const bright = new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(1.32, 1.32, 1.32), toneMapped: false, fog: false });
    W.addStates(g, new THREE.PlaneGeometry(w - 0.09, h - 0.19), [null, dim, bright], { pos: [0, h / 2 + 0.03, d / 2 + 0.012], visibleFrom: 1, cast: false, receive: false });
    // top LED strip
    W.addStates(g, new THREE.BoxGeometry(w - 0.2, 0.028, 0.035), stripMat(stripCol), { pos: [0, h + 0.03, d / 2 - 0.02], cast: false, receive: false });
    // side vents
    for (let k = 0; k < 5; k++) W.box(g, M.rubber2, [0.02, 0.034, d * 0.5], [w / 2 + 0.004, 0.45 + k * 0.07, 0], { raw: 0x363a41, cast: false });
    // delivery flap, coin panel, rubber feet (detail pass)
    W.box(g, M.rubber2, [w - 0.3, 0.19, 0.05], [0, 0.42, d / 2 + 0.02], { raw: 0x2e3238, cast: false });
    W.box(g, M.metal, [w - 0.24, 0.03, 0.06], [0, 0.525, d / 2 + 0.032], { raw: 0x656b74, cast: false });
    W.box(g, M.metalDark, [0.15, 0.3, 0.03], [w / 2 - 0.13, 0.86, d / 2 + 0.022], { raw: 0x4a4f57, cast: false });
    W.cyl(g, M.rubber2, 0.012, 0.012, 0.03, [w / 2 - 0.13, 0.94, d / 2 + 0.04], { rot: [Math.PI / 2, 0, 0], seg: 8, raw: 0x2c3036, cast: false });
    for (let k = 0; k < 3; k++) W.box(g, M.rubber2, [0.05, 0.03, 0.02], [w / 2 - 0.13, 0.82 - k * 0.05, d / 2 + 0.04], { raw: 0x22262c, cast: false });
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) W.cyl(g, M.rubber, 0.042, 0.048, 0.05, [sx * (w / 2 - 0.08), -0.06, sz * (d / 2 - 0.08)], { seg: 8, raw: 0x30343b, cast: false });
    return g;
  };
  W.vendRight = vending(root, { x: 1.72, z: -1.92, ry: -Math.PI / 2, tex: T.vendA, bodyMat: M.paintRed, stripCol: [1.0, 0.25, 0.6] });
  W.vendLeft = vending(root, { x: -1.74, z: -6.15, ry: Math.PI / 2, tex: T.vendB, bodyMat: M.paintTeal, stripCol: [0.2, 1.0, 0.95] });

  // ============================================================ NEON BLADE SIGNS
  const signRoot = W.groups.signs = W.group(root, 'signs');
  const NT = (name, opts) => W.neonTex(name, opts);
  const signBoard = (g, w, h, pos, depth = 0.07) => {
    W.box(g, M.metalDark, [w, h, depth], pos, { raw: 0x484d55 });
    W.box(g, M.metal, [w + 0.04, 0.045, depth + 0.025], [pos[0], pos[1] + h / 2 + 0.012, pos[2]], { raw: 0x5c626b, cast: false });
    W.box(g, M.metal, [w + 0.04, 0.045, depth + 0.025], [pos[0], pos[1] - h / 2 - 0.012, pos[2]], { raw: 0x5c626b, cast: false });
  };
  const blade = (g, tex, { w, h, x, y, z, base = 2.6, flicker = null, double = false }) => {
    signBoard(g, w, h, [x, y, z]);
    const n = addNeon(W, g, tex, { w: w * 0.97, h: h * 0.97, pos: [x, y, z + 0.045], base, visibleFrom: 1, flicker });
    if (double) addNeon(W, g, tex, { w: w * 0.97, h: h * 0.97, pos: [x, y, z - 0.045], rot: [0, Math.PI, 0], base, visibleFrom: 1 });
    // top hanging bracket back to the wall
    W.cyl(g, M.metalDark, 0.018, 0.018, 0.95, [x + (x < 0 ? -0.46 : 0.46), y + h / 2 + 0.1, z], { rot: [0, 0, Math.PI / 2], seg: 6, raw: 0x4a4f57, cast: false });
    return n;
  };
  // main left RAMEN sign (amber/orange with red border)
  blade(signRoot, NT('ramen', { w: 1024, h: 512, text: 'RAMEN', sub: 'NIGHT OWL · HOT BROTH · 24H', color: '#ff8a1e', secondary: '#ff2d5f', subColor: '#ffe9b8', border: 'double', size: 300, weight: '', glow: 1.05 }), { w: 1.26, h: 0.63, x: -1.18, y: 2.90, z: -2.62, base: 2.75, flicker: { speed: 5.2, phase: 0.4 }, double: true });
  // vertical NIGHT OWL sign further down the left wall
  blade(signRoot, NT('nightowl', { w: 320, h: 900, vertical: true, text: 'RAMEN', sub: 'NIGHT OWL', color: '#ff3d3d', secondary: '#ffb13b', border: 'double', size: 170, glow: 0.95 }), { w: 0.48, h: 1.34, x: -1.62, y: 2.98, z: -5.56, base: 2.45, flicker: { speed: 2.1, phase: 1.9, buzz: 0.27 }, double: true });
  // small OPEN sign at the stall edge
  blade(signRoot, NT('open', { w: 512, h: 300, text: 'OPEN', color: '#ff2d55', border: 'rect', size: 190, glow: 0.9 }), { w: 0.58, h: 0.34, x: -1.52, y: 2.26, z: -2.14, base: 2.45, double: false });

  // right VOID ARCADE sign (cyan + pink border)
  blade(signRoot, NT('void', { w: 1024, h: 512, text: 'VOID ARCADE', sub: 'INSERT COIN · LEVEL 4', color: '#35e7ff', secondary: '#ff2d8a', subColor: '#ffe6f2', border: 'double', size: 200, glow: 1.05 }), { w: 1.28, h: 0.64, x: 1.33, y: 2.9, z: -2.85, base: 2.45, flicker: { speed: 4.0, phase: 2.6 }, double: true });
  // vertical SYNTH sign (pink)
  blade(signRoot, NT('synth', { w: 300, h: 960, vertical: true, text: 'SYNTH', color: '#ff2d8a', secondary: '#35e7ff', border: 'double', size: 190, glow: 0.95 }), { w: 0.44, h: 1.38, x: 1.64, y: 2.82, z: -5.38, base: 2.5, flicker: { speed: 3.1, phase: 0.2, buzz: 0.19 }, double: true });
  // small vertical PLAY neon near the vending machine
  blade(signRoot, NT('play', { w: 300, h: 560, vertical: true, text: 'PLAY', color: '#efff3b', border: 'rect', size: 170, glow: 0.9 }), { w: 0.32, h: 0.6, x: 1.68, y: 2.0, z: -1.58, base: 2.05, double: false });

  // far signs on both walls
  blade(signRoot, NT('bar', { w: 300, h: 820, vertical: true, text: 'BAR', color: '#35e7ff', border: 'double', secondary: '#ffb13b', size: 190 }), { w: 0.42, h: 1.1, x: 1.62, y: 3.92, z: -7.55, base: 2.3, double: true });
  blade(signRoot, NT('hotel', { w: 300, h: 920, vertical: true, text: 'HOTEL', color: '#ff2d8a', border: 'double', secondary: '#efff3b', size: 150 }), { w: 0.42, h: 1.3, x: -1.62, y: 3.95, z: -7.9, base: 2.3, flicker: { speed: 1.7, phase: 4.1 }, double: true });
  // wide noodle-house sign on the left, beyond the stall
  blade(signRoot, NT('noodle', { w: 1024, h: 300, text: 'NOODLES  //  24H', color: '#efff3b', border: 'underline', secondary: '#ff2d8a', size: 150 }), { w: 1.25, h: 0.38, x: -1.50, y: 2.86, z: -6.75, base: 2.25, double: false });

  // ============================================================ POSTERS (Fix 01)
  const posterMat = (tex) => {
    const map = tex.clone(); map.needsUpdate = true; map.wrapS = map.wrapT = THREE.ClampToEdgeWrapping;
    const nmap = W.T.normalNoise.clone(); nmap.needsUpdate = true; nmap.repeat.set(2, 2);
    return new THREE.MeshStandardMaterial({ map, roughness: 0.7, metalness: 0.0, normalMap: nmap, normalScale: new THREE.Vector2(0.35, 0.35), envMapIntensity: 0.4 });
  };
  const posters = [
    [-1, -5.86, 2.18, 0.55, 0.74, T.posterB, 0.02], [-1, -6.42, 1.38, 0.50, 0.68, T.posterA, -0.04],
    [-1, -8.35, 1.95, 0.64, 0.86, T.posterC, 0.035], [-1, -9.45, 2.62, 0.46, 0.62, T.posterA, -0.06],
    [1, -6.62, 1.62, 0.55, 0.74, T.posterD, 0.03], [1, -7.35, 2.42, 0.50, 0.68, T.posterB, -0.05],
    [1, -11.25, 1.95, 0.62, 0.84, T.posterC, 0.04], [1, -10.35, 2.35, 0.50, 0.68, T.posterD, -0.03],
    [-1, -10.3, 1.88, 0.56, 0.76, T.posterD, 0.02], [1, -9.4, 3.1, 0.42, 0.56, T.posterA, 0.08],
  ];
  for (const [side, z, y, w, h, tex, rz] of posters) {
    const x = side < 0 ? -2.022 : 2.022, ry = side < 0 ? Math.PI / 2 : -Math.PI / 2;
    const mat = posterMat(tex);
    W.addStates(root, new THREE.PlaneGeometry(w, h), [null, mat, mat], { pos: [x, y, z], rot: [0, ry, rz], visibleFrom: 1, cast: false, receive: false });
    // duct-tape corners (present only with the poster)
    for (const [dy, dz] of [[h / 2 - 0.03, w / 2 - 0.04], [h / 2 - 0.03, -w / 2 + 0.04]]) {
      W.box(root, M.paper, [0.012, 0.035, 0.09], [x + (side < 0 ? 0.016 : -0.016), y + dy, z + dz], { rot: [0, 0, 0.5], raw: 0x9d988d, cast: false, receive: false, visibleFrom: 1 });
    }
  }

  // ============================================================ PAINTED SHOP SIGNAGE (Fix 01)
  const paintPanelTex = (opts) => { const map = TX.canvasTex(TD.makePaintedSignCanvas(opts), { srgb: true, wrap: false }); return map; };
  const panelMat = (tex, extra = {}) => new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8, metalness: 0.05, envMapIntensity: 0.35, ...extra });
  {
    // lettering along the ramen awning valance
    const t = paintPanelTex({ text: 'NIGHT OWL RAMEN  ·  HOT BROTH  ·  OPEN 24H', bg: '#8e1f20', ink: '#f4e8cd', accent: '#f4e8cd', w: 1400, h: 96, border: false, seed: 4 });
    const m = panelMat(t);
    W.addStates(root, new THREE.PlaneGeometry(3.3, 0.17), [null, m, m], { pos: [-1.066, 2.615, -3.78], rot: [0, Math.PI / 2, 0], visibleFrom: 1, cast: false, receive: false });
    // painted board above the arcade opening (lit by the pink spill)
    const t2 = paintPanelTex({ text: 'VOID ARCADE', sub: 'TOKENS  ·  PRIZES  ·  OPEN ALL NIGHT', bg: '#11131c', ink: '#f2ecdc', accent: '#35e7ff', icon: 'arrow', w: 1024, h: 230, seed: 9 });
    const m2 = panelMat(t2);
    W.box(root, M.metalDark, [0.07, 0.5, 2.5], [2.055, 2.74, -4.40], { raw: 0x484d55, cast: false });
    W.box(root, M.rust, [0.095, 0.035, 2.58], [2.025, 3.0, -4.40], { raw: 0x5c5650, cast: false });
    W.box(root, M.rust, [0.095, 0.035, 2.58], [2.025, 2.48, -4.40], { raw: 0x5c5650, cast: false });
    W.addStates(root, new THREE.PlaneGeometry(2.4, 0.44), [null, m2, m2], { pos: [2.012, 2.74, -4.40], rot: [0, -Math.PI / 2, 0], visibleFrom: 1, cast: false, receive: false });
    // two gooseneck lamps over the board
    for (const gz of [-3.55, -5.25]) {
      W.cyl(root, M.metalDark, 0.02, 0.02, 0.34, [1.9, 3.16, gz], { rot: [0, 0, Math.PI / 2 - 0.35], seg: 6, raw: 0x4a4f57, cast: false });
      W.cyl(root, M.metalDark, 0.075, 0.04, 0.09, [1.74, 3.26, gz], { seg: 12, raw: 0x4a4f57, cast: false });
      W.addStates(root, new THREE.SphereGeometry(0.032, 10, 8), stripMat([1.0, 0.7, 0.4]), { pos: [1.74, 3.21, gz], cast: false, receive: false });
    }
  }

  // ============================================================ COLOURED LIGHT POOLS (Fix 03)
  const pools = W.groups.pools = W.group(root, 'pools'); pools.userData.hideInReflection = true;
  const addPool = (color, x, z, w, d, opacity, rot = 0) => {
    const mat = new THREE.MeshBasicMaterial({ map: T.radial, color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mat);
    m.rotation.set(-Math.PI / 2, 0, rot); m.position.set(x, 0.018, z); m.renderOrder = 2; m.visible = false; pools.add(m); return m;
  };
  W.poolList = [
    addPool(new THREE.Color(1.0, 0.42, 0.14), -1.25, -3.65, 4.0, 5.6, 0.25, 0.08),
    addPool(new THREE.Color(1.0, 0.18, 0.52), 1.18, -4.25, 4.0, 5.2, 0.22, -0.1),
    addPool(new THREE.Color(0.14, 0.72, 1.0), 0.15, -6.6, 4.2, 6.2, 0.16, 0.0),
    addPool(new THREE.Color(0.55, 0.28, 1.0), 0.0, -10.8, 5.4, 6.6, 0.16, 0.0),
    addPool(new THREE.Color(1.0, 0.75, 0.45), -1.35, 0.6, 2.8, 3.6, 0.11, 0.0),
  ];

  // ============================================================ ANIMATION (sway, chef)
  W.animators.push((t, stage) => {
    for (let i = 0; i < noren.length; i++) noren[i].rotation.x = Math.sin(t * 1.25 + i * 0.9) * 0.065 + Math.sin(t * 2.7 + i) * 0.02;
    for (const L of lanterns) { L.g.rotation.z = Math.sin(t * 1.35 + L.phase) * L.amp; L.g.rotation.x = Math.sin(t * 1.05 + L.phase * 1.4) * L.amp * 0.8; }
    chef.position.y = 1.0 + Math.sin(t * 1.7) * 0.012; chef.rotation.y = Math.sin(t * 0.6) * 0.14;
  });
}
