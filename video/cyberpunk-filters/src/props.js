// Street props: hoverbike, crates, bins, cones, litter, a roof cat and a few micro stories.
import * as THREE from 'three';
import * as TX from './textures.js';
import * as TD from './textures_detail.js';

export function buildProps(W) {
  const M = W.M, T = W.T;
  const root = W.group(W.scene, 'props');
  const emitStates = (col) => {
    const dim = new THREE.MeshStandardMaterial({ color: 0x2b2c32, roughness: 0.4, metalness: 0.2 });
    const bright = new THREE.MeshBasicMaterial({ color: new THREE.Color(col[0] * 2.5, col[1] * 2.5, col[2] * 2.5), toneMapped: false, fog: false });
    return [W.rawMat(0x4c5159), dim, bright];
  };

  // ============================================================ HOVERBIKE (right, rear 3/4 view)
  const bike = new THREE.Group(); bike.position.set(1.27, 0.09, -4.55); bike.rotation.y = -0.24; root.add(bike);
  W.bike = bike;
  const wheel = (z) => {
    W.add(bike, new THREE.TorusGeometry(0.315, 0.085, 12, 30), M.rubber, { pos: [0, 0.35, z], rot: [0, Math.PI / 2, 0], raw: 0x2c3036 });
    W.add(bike, new THREE.TorusGeometry(0.245, 0.036, 10, 26), M.steel, { pos: [0, 0.35, z], rot: [0, Math.PI / 2, 0], raw: 0x6a7079 });
    W.cyl(bike, M.metalDark, 0.085, 0.085, 0.12, [0, 0.35, z], { rot: [0, 0, Math.PI / 2], seg: 14, raw: 0x4f545c });
    W.add(bike, new THREE.TorusGeometry(0.19, 0.013, 6, 26), M.steel, { pos: [0, 0.35, z], rot: [0, Math.PI / 2, 0], raw: 0x6f757e, cast: false });
  };
  wheel(-0.72); wheel(0.67);
  // glowing rim rings (appear with neon)
  for (const z of [-0.72, 0.67]) {
    W.addStates(bike, new THREE.TorusGeometry(0.292, 0.012, 6, 30), emitStates([0.18, 0.9, 1.0]), { pos: [0, 0.35, z], rot: [0, Math.PI / 2, 0], cast: false, receive: false });
  }
  // front fork + steering head
  for (const sx of [-0.10, 0.10]) W.cyl(bike, M.steel, 0.032, 0.036, 0.62, [sx, 0.61, -0.68], { rot: [-0.28, 0, 0], seg: 10, raw: 0x666c75 });
  W.cyl(bike, M.metalDark, 0.036, 0.036, 0.52, [0, 0.99, -0.56], { rot: [0, 0, Math.PI / 2], seg: 10, raw: 0x4f545c });
  for (const sx of [-0.26, 0.26]) W.cyl(bike, M.rubber, 0.034, 0.034, 0.14, [sx, 0.99, -0.56], { rot: [0, 0, Math.PI / 2], seg: 10, raw: 0x2f333a });
  // front cowl + headlight
  W.box(bike, M.paintRed, [0.42, 0.34, 0.42], [0, 0.84, -0.62], { rot: [0.32, 0, 0], raw: 0x7a6663 });
  W.cyl(bike, M.metalDark, 0.13, 0.15, 0.10, [0, 0.84, -0.855], { rot: [Math.PI / 2, 0, 0], seg: 18, raw: 0x4a4f57 });
  W.addStates(bike, new THREE.CircleGeometry(0.105, 18), emitStates([1.0, 0.86, 0.55]), { pos: [0, 0.84, -0.91], rot: [0, Math.PI, 0], cast: false, receive: false });
  // main fairing + tank + seat + tail
  W.box(bike, M.paintRed, [0.36, 0.30, 1.02], [0, 0.64, -0.06], { raw: 0x7b6865 });
  W.add(bike, new THREE.SphereGeometry(0.24, 18, 12), M.paintRed, { pos: [0, 0.79, -0.14], scale: [0.86, 0.72, 1.55], raw: 0x7b6865 });
  W.box(bike, M.rubber2, [0.29, 0.085, 0.56], [0, 0.875, 0.34], { raw: 0x34383f });
  W.box(bike, M.paintRed, [0.26, 0.15, 0.42], [0, 0.83, 0.68], { rot: [-0.08, 0, 0], raw: 0x7b6865 });
  W.box(bike, M.metalDark, [0.31, 0.05, 0.26], [0, 0.71, 0.89], { raw: 0x484d55 });
  // tail light bar
  W.addStates(bike, new THREE.BoxGeometry(0.20, 0.055, 0.035), emitStates([1.0, 0.12, 0.32]), { pos: [0, 0.86, 0.905], cast: false, receive: false });
  // side panels + vents
  for (const sx of [-1, 1]) {
    W.box(bike, M.paintDark || M.metalDark, [0.035, 0.22, 0.62], [sx * 0.195, 0.60, -0.02], { raw: 0x545961 });
    for (let k = 0; k < 3; k++) W.box(bike, M.rubber, [0.025, 0.03, 0.28], [sx * 0.22, 0.62 + k * 0.05, -0.08], { rot: [0, 0, sx * 0.3], raw: 0x2e3238, cast: false });
  }
  // exhaust + swingarm + rear fender
  W.cyl(bike, M.steel, 0.055, 0.065, 0.74, [0.20, 0.36, 0.24], { rot: [Math.PI / 2 - 0.1, 0, 0], seg: 12, raw: 0x666c75 });
  W.cyl(bike, M.metalDark, 0.072, 0.072, 0.09, [0.20, 0.34, 0.60], { rot: [Math.PI / 2 - 0.1, 0, 0], seg: 12, raw: 0x484d55 });
  for (const sx of [-0.13, 0.13]) W.box(bike, M.metalDark, [0.04, 0.09, 0.62], [sx, 0.44, 0.46], { rot: [0.12, 0, 0], raw: 0x4b5058 });
  W.box(bike, M.paintRed, [0.26, 0.055, 0.42], [0, 0.69, 0.74], { rot: [0.24, 0, 0], raw: 0x7b6865 });
  // license plate (crisp decal, readable from camera)
  const plate = TX.makeDecalTex({ w: 256, h: 128, text: 'K-07', sub: 'ND-092', color: '#f2ecd9', accent: '#efff3b', font: 'Anton', size: 86, bg: '#10131c' });
  const plateMat = new THREE.MeshStandardMaterial({ map: plate, roughness: 0.5, metalness: 0.3 });
  W.addStates(bike, new THREE.PlaneGeometry(0.24, 0.12), [null, plateMat, plateMat], { pos: [0, 0.70, 0.93], rot: [-0.22, 0, 0], visibleFrom: 1, cast: false, receive: false });
  // underglow strip + kickstand + footpegs
  W.addStates(bike, new THREE.BoxGeometry(0.24, 0.025, 0.9), emitStates([0.15, 0.75, 1.0]), { pos: [0, 0.225, 0.15], cast: false, receive: false });
  W.cyl(bike, M.metalDark, 0.022, 0.026, 0.42, [-0.2, 0.2, 0.1], { rot: [0, 0, 0.62], seg: 8, raw: 0x4a4f57 });
  for (const sx of [-1, 1]) W.cyl(bike, M.steel, 0.028, 0.028, 0.16, [sx * 0.27, 0.42, 0.12], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x646a73 });
  // rear mudguard arc pieces
  for (let k = 0; k < 3; k++) { const a = -0.25 + k * 0.28; W.box(bike, M.paintRed, [0.22, 0.035, 0.2], [0, 0.72 + Math.cos(a) * 0.13, 0.72 + Math.sin(a) * 0.25], { rot: [a + 0.22, 0, 0], raw: 0x776663 }); }
  // glowing under-bike ground pool (stage >= 3; keeps the bike grounded in the dark)
  const bikeGlow = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 2.2), new THREE.MeshBasicMaterial({ map: T.radial, color: new THREE.Color(0.1, 0.55, 0.85), transparent: true, opacity: 0.4, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }));
  bikeGlow.rotation.x = -Math.PI / 2; bikeGlow.position.set(1.15, 0.02, -4.5); bikeGlow.visible = false; root.add(bikeGlow);
  W.bikeGlow = bikeGlow;

  // ============================================================ CRATES (left, foreground + back)
  const crate = (x, y, z, w, h, d, mat, ry = 0) => {
    const g = new THREE.Group(); g.position.set(x, y + h / 2, z); g.rotation.y = ry; root.add(g);
    W.box(g, mat, [w, h, d], [0, 0, 0], { raw: 0x6b7079 });
    W.box(g, M.rubber2, [w + 0.015, 0.035, d + 0.015], [0, h * 0.28, 0], { raw: 0x3a3e45, cast: false });
    W.box(g, M.rubber2, [w + 0.015, 0.035, d + 0.015], [0, -h * 0.28, 0], { raw: 0x3a3e45, cast: false });
    for (const sx of [-0.5, 0.5]) W.box(g, M.rubber2, [0.04, h * 0.9, d + 0.01], [sx * w, 0, 0], { raw: 0x393d44, cast: false });
    return g;
  };
  crate(1.8, 0.09, -3.02, 0.5, 0.36, 0.42, M.paintTeal, 0.08);
  crate(1.76, 0.09, -3.50, 0.54, 0.38, 0.44, M.paintOrange, -0.05);
  crate(1.78, 0.47, -3.25, 0.44, 0.31, 0.36, M.paintYellow, 0.14);
  crate(-1.7, 0.09, -6.72, 0.6, 0.44, 0.5, M.paintBlue, 0.04);
  crate(-1.69, 0.53, -6.74, 0.5, 0.32, 0.42, M.paintCream, -0.08);
  crate(1.78, 0.09, -6.95, 0.58, 0.42, 0.46, M.paintTeal, -0.04);
  crate(1.76, 0.51, -6.92, 0.48, 0.3, 0.4, M.paintOrange, 0.1);
  // cardboard boxes (corrugated maps, tape and print)
  W.box(root, M.cardboard, [0.5, 0.34, 0.42], [1.86, 0.26, -6.22], { rot: [0, 0.2, 0], raw: 0x8a8275 });
  W.box(root, M.cardboard, [0.38, 0.26, 0.34], [1.82, 0.55, -6.2], { rot: [0, -0.15, 0.03], raw: 0x8d8578 });

  // ============================================================ TRASH BAGS
  const bagMaps = TD.makeTarpMaps({ seed: 14, base: [20, 24, 34], folds: 1.5 });
  const bagMat = W.pbr(bagMaps, { roughness: 0.62, metalness: 0.05, normalScale: 1.15, envMapIntensity: 0.5 });
  bagMat.envMap = W.envMap;
  const bag = (x, y, z, r, sy = 0.85, ry = 0) => {
    const m = W.add(root, new THREE.IcosahedronGeometry(r, 2), bagMat, { pos: [x, y + r * sy * 0.8, z], scale: [1.0, sy, 1.0], rot: [0, ry, 0], raw: 0x3a3e45 });
    W.cyl(root, bagMat, 0.045, 0.08, 0.12, [x, y + r * sy * 1.62, z], { seg: 8, raw: 0x34383f, cast: false });
    return m;
  };
  bag(1.86, 0.09, -1.34, 0.23, 0.9, 0.2); bag(1.56, 0.09, -1.3, 0.21, 0.82, 1.1); bag(1.72, 0.09, -1.42, 0.19, 0.86, 2.2);
  bag(-1.72, 0.09, -5.12, 0.27, 0.84, 0.7);
  bag(-1.45, 0.05, 0.75, 0.3, 0.85, 0.1);
  // extra bags around the tipped bin (right, mid distance; added in the detail pass)
  bag(1.2, 0.09, -7.62, 0.27, 0.86, 0.5); bag(1.52, 0.09, -7.78, 0.24, 0.82, 1.7); bag(1.84, 0.09, -7.95, 0.21, 0.88, 2.6);

  // ============================================================ TRAFFIC CONES
  const cone = (x, z, ry = 0) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; root.add(g);
    W.box(g, M.paintOrange, [0.36, 0.045, 0.36], [0, 0.028, 0], { raw: 0x7b6a5e });
    W.cyl(g, M.paintOrange, 0.03, 0.145, 0.56, [0, 0.32, 0], { seg: 14, raw: 0x806d60 });
    W.cyl(g, M.paintCream, 0.068, 0.098, 0.13, [0, 0.37, 0], { seg: 14, raw: 0x9a9892, cast: false });
    W.cyl(g, M.paintCream, 0.038, 0.062, 0.09, [0, 0.50, 0], { seg: 14, raw: 0x9a9892, cast: false });
  };
  cone(0.82, -1.85, 0.3); cone(-0.62, -6.15, -0.4); cone(1.02, -6.45, 0.9);

  // ============================================================ LITTER, CANS, SMALL DETAILS
  const canMat = M.steel;
  for (const [x, z, c, r] of [[-0.2, 1.15, M.paintRed, 0.4], [0.55, 0.2, M.paintTeal, 1.5], [-0.85, -1.15, M.paintYellow, 2.2], [0.95, -3.1, M.paintOrange, 0.8], [-0.4, -5.2, M.paintTeal, 2.8], [0.35, -7.4, M.paintRed, 0.2]]) {
    W.cyl(root, c, 0.033, 0.033, 0.12, [x, 0.06, z], { rot: [Math.PI / 2, 0, r], seg: 10, raw: 0x7a7f86, cast: false });
  }
  const paperMat = new THREE.MeshStandardMaterial({ color: 0xcfc7b2, roughness: 0.9, side: THREE.DoubleSide });
  for (const [x, z, w, d, r] of [[0.15, 2.2, 0.16, 0.23, 0.5], [-0.62, 0.4, 0.2, 0.28, 1.4], [0.82, -1.1, 0.14, 0.2, 2.3], [-0.5, -4.2, 0.18, 0.24, 0.9], [0.55, -5.6, 0.15, 0.2, 2.0]]) {
    W.plane(root, w, d, paperMat, [x, 0.012, z], [-Math.PI / 2, 0, r], { raw: 0x9c9c99, cast: false, receive: true });
  }

  // ============================================================ ROOF CAT (on the back-left crate, eyes glow with neon)
  const cat = new THREE.Group(); cat.position.set(-1.69, 0.85, -6.72); cat.rotation.y = 0.55; root.add(cat);
  const fur = new THREE.MeshStandardMaterial({ color: 0x0b0d13, roughness: 0.65, metalness: 0.02 });
  W.sphere(cat, fur, 0.11, [0, 0.13, 0], { scale: [0.9, 1.15, 1.25], seg: 14, rings: 10, raw: 0x4e5259 });
  W.sphere(cat, fur, 0.085, [0, 0.28, 0.06], { seg: 14, rings: 10, raw: 0x4e525a });
  for (const sx of [-1, 1]) {
    W.add(cat, new THREE.ConeGeometry(0.038, 0.09, 5), fur, { pos: [sx * 0.052, 0.36, 0.055], rot: [0, 0, -sx * 0.2], raw: 0x4e525a, cast: false });
    W.sphere(cat, fur, 0.026, [sx * 0.035, 0.095, 0.12], { scale: [0.9, 0.7, 1.3], seg: 8, rings: 6, raw: 0x4e525a, cast: false });
    W.addStates(cat, new THREE.SphereGeometry(0.012, 8, 6), emitStates([0.3, 1.0, 0.9]), { pos: [sx * 0.032, 0.293, 0.136], cast: false, receive: false });
  }
  // tail curled around the body
  const tailCurve = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 0.06, -0.12), new THREE.Vector3(-0.12, 0.03, -0.14), new THREE.Vector3(-0.17, 0.04, -0.02), new THREE.Vector3(-0.13, 0.05, 0.09)]);
  W.add(cat, new THREE.TubeGeometry(tailCurve, 12, 0.024, 6, false), fur, { raw: 0x4e525a, cast: false });

  // ============================================================ POTTED PLANTS (a bit of life)
  const potMat = new THREE.MeshStandardMaterial({ color: 0x6b4634, roughness: 0.85 });
  const plant = (x, z, s = 1) => {
    const g = new THREE.Group(); g.position.set(x, 0.09, z); g.scale.setScalar(s); root.add(g);
    W.cyl(g, potMat, 0.16, 0.12, 0.24, [0, 0.12, 0], { seg: 14, raw: 0x746b62 });
    for (let k = 0; k < 5; k++) { const a = k * 1.26; W.add(g, new THREE.ConeGeometry(0.055, 0.44, 5), M.green, { pos: [Math.cos(a) * 0.07, 0.42, Math.sin(a) * 0.07], rot: [Math.sin(a) * 0.5, a, -Math.cos(a) * 0.5], raw: 0x55665b, cast: false }); }
  };
  plant(-1.78, -6.95, 0.95); plant(1.82, -1.05, 0.82);
}
