// Architecture: alley shells, upper storeys, skyline, overhead bridge, cables, billboards.
import * as THREE from 'three';
import { addNeon, addHolo } from './neon.js';

export function buildCity(W) {
  const M = W.M, T = W.T;
  const root = W.cityRoot = W.group(W.scene, 'city');
  const LX = -2.05, RX = 2.05;

  // ---------------------------------------------------------------- left side blocks
  // L1 upper (above ramen shop), z 2.6 .. -5.6
  W.box(root, M.wallWarm, [1.5, 9.0, 8.2], [-2.82, 7.5, -1.5], { raw: 0x70757d, cast: true });
  W.box(root, M.brickWarmMid, [0.08, 1.45, 8.2], [-2.04, 3.72, -1.5], { raw: 0x686c73, cast: false });
  // L1 lower solid piece toward camera, z 2.6 .. -2.0
  W.box(root, M.brickWarmLow, [1.5, 3.0, 4.6], [-2.82, 1.5, 0.3], { raw: 0x6b6f76 });
  // L1 shop fascia: header + jambs are built in shops.js; solid wall under the opening
  W.box(root, M.brickWarmLow, [1.5, 0.94, 3.6], [-2.82, 0.47, -3.8], { raw: 0x666a72 });
  W.box(root, M.metalDark, [0.06, 0.98, 3.68], [-2.04, 0.49, -3.8], { raw: 0x454a52, cast: false });

  // L2: z -5.6 .. -11.4, taller
  W.box(root, M.wallCool, [1.6, 13.0, 5.8], [-2.86, 9.5, -8.5], { raw: 0x676c75 });
  W.box(root, M.brickCoolLow, [1.5, 3.0, 5.8], [-2.82, 1.5, -8.5], { raw: 0x5d626b });
  W.box(root, M.brickCoolLow, [0.07, 1.6, 5.8], [-2.09, 3.82, -8.5], { raw: 0x5a5f68, cast: false });
  // L3: z -11.4 .. -25
  W.box(root, M.wallDark, [2.0, 17.0, 13.6], [-3.1, 8.5, -18.2], { raw: 0x545963 });
  W.box(root, M.brickCoolTall, [0.12, 5.0, 13.6], [-2.12, 2.5, -18.2], { raw: 0x525760 });

  // ---------------------------------------------------------------- right side blocks
  // R1: z 2.6 .. -2.5
  W.box(root, M.wallBlue, [1.5, 11.5, 5.1], [2.82, 8.25, 0.05], { raw: 0x6b7079 });
  W.box(root, M.brickCoolTall, [1.5, 2.6, 5.1], [2.82, 1.3, 0.05], { raw: 0x5e636c });
  W.box(root, M.brickCoolLow, [0.07, 1.25, 5.1], [2.04, 3.22, 0.05], { raw: 0x5b6069, cast: false });
  // R2: z -2.5 .. -6.8, arcade floor
  W.box(root, M.wallBlue, [1.5, 10.0, 4.3], [2.82, 7.5, -4.65], { raw: 0x686d76 });
  W.box(root, M.brickCoolLow, [0.07, 1.5, 4.3], [2.04, 3.75, -4.65], { raw: 0x595e67, cast: false });
  W.box(root, M.brickCoolLow, [1.5, 3.0, 0.65], [2.82, 1.5, -2.82 + 0.0], { raw: 0x5c616a, cast: false, pos: [2.82, 1.5, -2.62] });
  // R3: z -6.8 .. -12.2
  W.box(root, M.wallCool, [1.6, 14.2, 5.4], [2.86, 9.1, -9.5], { raw: 0x646973 });
  W.box(root, M.brickCoolLow, [1.5, 3.0, 5.4], [2.82, 1.5, -9.5], { raw: 0x5a5f68 });
  // R4: z -12.2 .. -25
  W.box(root, M.wallDark, [2.0, 18.0, 13.0], [3.1, 9.0, -18.7], { raw: 0x535862 });

  // ---------------------------------------------------------------- sidewalk curbs + drains
  for (const sx of [-1, 1]) {
    W.box(root, M.curb, [0.44, 0.09, 38.0], [sx * 2.26, 0.045, -11.5], { raw: 0x757a82, receive: true, cast: false });
  }
  for (const gz of [-1.4, -3.4, -5.6, -8.2, -10.4]) {
    for (const sx of [-1, 1]) {
      W.box(root, M.metalDark, [0.30, 0.022, 0.52], [sx * 1.86, 0.014, gz], { raw: 0x3e434b, cast: false, receive: true });
      for (let k = 0; k < 5; k++) W.box(root, M.rubber, [0.24, 0.028, 0.035], [sx * 1.86, 0.02, gz - 0.18 + k * 0.09], { raw: 0x24272c, cast: false, receive: false });
    }
  }

  // ---------------------------------------------------------------- wall pipes & conduits
  const pipeZ = (x, y, z0, z1, r, mat, raw = 0x5b616b) => {
    const len = Math.abs(z1 - z0);
    W.cyl(root, mat, r, r, len, [x, y, (z0 + z1) / 2], { rot: [Math.PI / 2, 0, 0], seg: 10, raw });
  };
  const pipeY = (x, z, y0, y1, r, mat, raw = 0x555b64) => W.cyl(root, mat, r, r, Math.abs(y1 - y0), [x, (y0 + y1) / 2, z], { seg: 10, raw });
  pipeZ(-1.98, 3.14, 2.5, -11.6, 0.055, M.metal, 0x5d636d);
  pipeZ(-1.97, 3.30, 1.0, -5.5, 0.032, M.paintOrange, 0x7b5a48);
  pipeZ(1.98, 3.06, 2.5, -12.0, 0.06, M.metal, 0x5d636d);
  pipeZ(1.97, 3.22, -2.4, -12.0, 0.028, M.paintTeal, 0x476069);
  pipeZ(1.96, 2.35, -6.8, -11.8, 0.04, M.metalDark, 0x4d525a);
  for (const [x, z] of [[-1.96, -2.12], [-1.96, -5.72], [-1.96, -7.15], [1.96, -6.92], [1.96, -8.45], [1.96, -9.9]]) {
    pipeY(x, z, 0.1, 10.5, 0.05, M.metal, 0x5a6069);
    for (const y of [1.2, 3.4, 5.8, 7.9]) W.box(root, M.metalDark, [0.16, 0.07, 0.16], [x + (x < 0 ? -0.02 : 0.02), y, z], { raw: 0x454a52, cast: false });
  }
  // conduit boxes
  for (const [x, y, z, side] of [[-2.0, 2.82, -5.05, 1], [2.0, 2.78, -6.5, -1], [-2.0, 3.55, -6.6, 1]]) {
    W.box(root, M.metal, [0.14, 0.34, 0.26], [x + side * 0.06, y, z], { raw: 0x565c66 });
    W.box(root, M.rubber, [0.02, 0.2, 0.16], [x + side * 0.135, y, z], { raw: 0x2e3238, cast: false });
  }

  // ---------------------------------------------------------------- overhead cables
  const cableMat = W.M.rubber;
  const addCable = (p0, p1, sag, r = 0.016, seed = 0) => {
    const a = new THREE.Vector3(...p0), b = new THREE.Vector3(...p1);
    const mid = a.clone().lerp(b, 0.5); mid.y -= sag;
    const q1 = a.clone().lerp(b, 0.25); q1.y -= sag * 0.72; q1.z += 0.15;
    const q2 = a.clone().lerp(b, 0.75); q2.y -= sag * 0.72; q2.z -= 0.12;
    const curve = new THREE.CatmullRomCurve3([a, q1, mid, q2, b]);
    const g = new THREE.TubeGeometry(curve, 22, r, 5, false);
    W.add(root, g, cableMat, { raw: 0x3a3f47, cast: true, receive: false });
  };
  addCable([-2.08, 4.45, -2.5], [2.08, 4.25, -2.2], 0.55, 0.022);
  addCable([-2.08, 4.1, -2.75], [2.08, 4.6, -2.55], 0.42, 0.015);
  addCable([-2.08, 5.0, -4.4], [2.08, 4.7, -4.9], 0.7, 0.02);
  addCable([-2.08, 4.5, -6.1], [2.08, 5.1, -5.7], 0.6, 0.016);
  addCable([-2.08, 5.4, -7.5], [2.08, 5.2, -7.8], 0.8, 0.025);
  addCable([-2.08, 4.9, -9.2], [2.08, 4.8, -9.0], 0.55, 0.016);
  addCable([-1.5, 6.2, -3.2], [1.9, 5.4, -3.6], 0.5, 0.012);
  addCable([-1.8, 5.8, -8.3], [1.7, 6.4, -8.0], 0.65, 0.014);

  // ---------------------------------------------------------------- AC units, balconies, ladders
  const acUnit = (side, y, z) => {
    const x = side < 0 ? -1.86 : 1.86;
    W.box(root, M.metal, [0.36, 0.48, 0.72], [x, y, z], { raw: 0x666c75 });
    W.box(root, M.rubber, [0.02, 0.34, 0.56], [x + (side < 0 ? 0.19 : -0.19), y, z], { raw: 0x2c3036, cast: false });
    W.cyl(root, M.metalDark, 0.19, 0.19, 0.03, [x + (side < 0 ? 0.205 : -0.205), y, z - 0.06], { rot: [0, 0, Math.PI / 2], seg: 18, raw: 0x474c54 });
    W.cyl(root, M.rubber, 0.04, 0.04, 0.05, [x + (side < 0 ? 0.21 : -0.21), y, z - 0.06], { rot: [0, 0, Math.PI / 2], seg: 10, raw: 0x2b2e34 });
    for (let k = 0; k < 4; k++) W.box(root, M.metalDark, [0.026, 0.022, 0.64], [x + (side < 0 ? 0.212 : -0.212), y - 0.15 + k * 0.1, z - 0.06], { raw: 0x3d424a, cast: false });
    for (const dz of [-0.26, 0.26]) W.box(root, M.metalDark, [0.46, 0.045, 0.05], [x + (side < 0 ? 0.06 : -0.06), y - 0.28, z + dz], { raw: 0x4b5058, cast: false });
  };
  acUnit(-1, 4.85, -4.5); acUnit(-1, 6.3, -7.6); acUnit(1, 4.55, -6.1); acUnit(1, 6.6, -8.9); acUnit(1, 3.9, -9.7);

  // fire-escape balcony + ladder on the right, z -7.0 .. -9.2, y 4.15
  W.box(root, M.metalDark, [0.62, 0.06, 2.4], [1.76, 4.15, -8.1], { raw: 0x4c5159 });
  for (let k = 0; k < 7; k++) W.cyl(root, M.metalDark, 0.018, 0.018, 0.82, [1.46, 4.57, -6.96 - k * 0.38], { seg: 6, raw: 0x474c54, cast: false });
  W.cyl(root, M.metalDark, 0.026, 0.026, 2.4, [1.46, 4.98, -8.1], { rot: [Math.PI / 2, 0, 0], seg: 6, raw: 0x474c54, cast: false });
  for (const dz of [-7.3, -8.9]) {
    W.cyl(root, M.metalDark, 0.03, 0.03, 1.25, [1.48, 3.52, dz], { seg: 8, raw: 0x474c54 });
    W.cyl(root, M.metalDark, 0.022, 0.022, 0.6, [1.72, 4.45, dz], { rot: [0, 0, -0.85], seg: 6, raw: 0x474c54, cast: false });
  }
  // ladder rungs on balcony edge
  for (let k = 0; k < 6; k++) W.box(root, M.metalDark, [0.5, 0.022, 0.035], [1.77, 4.22 + k * 0.13, -6.92], { raw: 0x444950, cast: false });

  // ---------------------------------------------------------------- lit windows on side walls
  const winStates = (tex) => {
    const map = tex.clone(); map.needsUpdate = true; map.wrapS = map.wrapT = THREE.ClampToEdgeWrapping;
    const dim = new THREE.MeshBasicMaterial({ map, color: 0x2a2c32, toneMapped: false });
    const bright = new THREE.MeshBasicMaterial({ map, color: new THREE.Color(1.25, 1.25, 1.25), toneMapped: false, fog: false });
    const raw = W.rawMat(0x545a63);
    return [raw, dim, bright];
  };
  const addWin = (side, z, y, w, h, tex, lit = true) => {
    const x = side < 0 ? -2.045 : 2.045, ry = side < 0 ? Math.PI / 2 : -Math.PI / 2;
    W.box(root, M.metalDark, [0.10, h + 0.14, w + 0.14], [x + (side < 0 ? 0.01 : -0.01), y, z], { raw: 0x474c54, cast: false });
    const states = winStates(tex);
    const g = new THREE.PlaneGeometry(w, h);
    W.addStates(root, g, states, { pos: [x + (side < 0 ? 0.065 : -0.065), y, z], rot: [0, ry, 0], visibleFrom: 0, cast: false, receive: false });
    W.box(root, M.metalDark, [0.05, 0.035, w], [x + (side < 0 ? 0.075 : -0.075), y, z], { raw: 0x3c4047, cast: false });
    W.box(root, M.metalDark, [0.05, h, 0.035], [x + (side < 0 ? 0.075 : -0.075), y, z], { raw: 0x3c4047, cast: false });
  };
  addWin(-1, -6.7, 4.55, 0.95, 1.15, T.windowA);
  addWin(-1, -8.5, 4.55, 0.95, 1.15, T.windowB);
  addWin(-1, -7.6, 5.95, 1.05, 1.25, T.windowC);
  addWin(-1, -9.9, 4.45, 1.0, 1.15, T.windowA);
  addWin(1, -5.4, 4.65, 1.0, 1.2, T.windowB);
  addWin(1, -7.6, 5.95, 1.05, 1.25, T.windowA);
  addWin(1, -9.8, 6.1, 1.05, 1.3, T.windowC);
  addWin(-1, -3.3, 4.75, 1.0, 1.15, T.windowC);

  // ---------------------------------------------------------------- overhead bridge at z = -10.8
  W.box(root, M.wallDark, [4.9, 0.86, 1.25], [0, 4.82, -10.9], { raw: 0x5e636c });
  W.box(root, M.metalDark, [4.9, 0.12, 1.42], [0, 4.32, -10.9], { raw: 0x494e56 });
  W.box(root, M.brickCoolLow, [4.4, 0.52, 0.06], [0, 4.86, -10.26], { raw: 0x575c65, cast: false });
  // bridge windows glowing row
  {
    const map = T.windowB.clone(); map.needsUpdate = true; map.wrapS = map.wrapT = THREE.ClampToEdgeWrapping; map.repeat.set(2.4, 0.36); map.offset.set(0.1, 0.2);
    const dim = new THREE.MeshBasicMaterial({ map, color: 0x1c1f26, toneMapped: false });
    const bright = new THREE.MeshBasicMaterial({ map, color: new THREE.Color(1.35, 1.35, 1.35), toneMapped: false, fog: false });
    W.addStates(root, new THREE.PlaneGeometry(3.7, 0.46), [W.rawMat(0x545a63), dim, bright], { pos: [0, 4.86, -10.225], visibleFrom: 0, cast: false, receive: false });
  }
  // bridge underside pipes + rail
  W.cyl(root, M.metal, 0.05, 0.05, 4.6, [0, 4.22, -10.5], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x58606a });
  W.cyl(root, M.paintOrange, 0.028, 0.028, 4.6, [0, 4.18, -10.72], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x775c4b });
  for (let k = 0; k < 6; k++) W.cyl(root, M.metalDark, 0.02, 0.02, 0.55, [-2.0 + k * 0.8, 5.4, -10.3], { seg: 6, raw: 0x464b53, cast: false });
  W.cyl(root, M.metalDark, 0.028, 0.028, 4.2, [0, 5.68, -10.3], { rot: [0, 0, Math.PI / 2], seg: 6, raw: 0x464b53, cast: false });

  // ---------------------------------------------------------------- skyline towers (behind the alley)
  const towerMats = (tex, cols, rows) => {
    const map = tex.clone(); map.needsUpdate = true; map.repeat.set(cols, rows); map.wrapS = map.wrapT = THREE.RepeatWrapping;
    const dim = new THREE.MeshStandardMaterial({ map, color: 0x2a2e38, emissive: 0xffffff, emissiveMap: map, emissiveIntensity: 0.04, roughness: 0.8, metalness: 0.1 });
    const bright = new THREE.MeshStandardMaterial({ map, color: 0x454c5a, emissive: 0xffffff, emissiveMap: map, emissiveIntensity: 1.65, roughness: 0.8, metalness: 0.1 });
    return [W.rawMat(0x565b64), dim, bright];
  };
  const towers = [
    [-5.6, 19, 3.6, 4.0, -23, T.windowA, 3, 5], [-1.9, 27, 3.2, 3.5, -31, T.windowB, 3, 7],
    [1.8, 23, 3.0, 3.6, -27, T.windowC, 3, 6], [5.4, 20, 3.4, 3.8, -22, T.windowA, 3, 5],
    [-8.8, 15, 4.0, 4.0, -18, T.windowC, 3, 4], [8.3, 16, 3.6, 4.0, -17, T.windowB, 3, 4],
    [0.1, 32, 3.4, 3.6, -40, T.windowB, 3, 8], [-3.6, 34, 2.8, 3.0, -37, T.windowA, 2, 8],
    [4.2, 29, 2.8, 3.0, -36, T.windowC, 2, 7],
  ];
  for (const [x, h, w, d, z, tex, cols, rows] of towers) {
    const states = towerMats(tex, cols, rows);
    W.addStates(root, new THREE.BoxGeometry(w, h, d), states, { pos: [x, h / 2, z], cast: false, receive: false });
    // roof accent strips / antennas
    W.box(root, M.metalDark, [w * 0.55, 0.12, d * 0.55], [x, h + 0.5, z], { raw: 0x555b64, cast: false });
    W.cyl(root, M.metalDark, 0.04, 0.05, 2.6, [x + w * 0.2, h + 1.8, z], { seg: 6, raw: 0x4a4f57, cast: false });
  }

  // flying transit lights (slow drifting pods far away; animated in effects)

  // ---------------------------------------------------------------- billboards + bridge signs
  addHolo(W, root, T.billboard, { w: 3.7, h: 1.85, pos: [0.0, 6.7, -13.6], rot: [-0.03, 0, 0], base: 1.65, frame: true, name: 'billboardDistrict' });
  // supports for the big billboard (two truss legs down behind the bridge)
  for (const sx of [-1.2, 1.2]) W.cyl(root, M.metalDark, 0.05, 0.06, 2.4, [sx, 4.9, -13.8], { seg: 6, raw: 0x474c54, cast: false });

  addHolo(W, root, T.billboard2, { w: 1.55, h: 0.8, pos: [1.42, 6.05, -8.55], rot: [0, -0.42, 0], base: 1.8, frame: true, name: 'adUpgrade' });
  addHolo(W, root, T.fizz, { w: 1.35, h: 0.7, pos: [-1.36, 5.65, -8.75], rot: [0, 0.42, 0], base: 1.75, frame: true, name: 'adFizz' });

  // Neon hotel-style vertical sign far right
  const verticalTex = W.T.neon ? null : null; // built below via dynamic import-free call
  void verticalTex;

  // Bridge signs
  addNeon(W, root, W.neonTex('bridge', { w: 1024, h: 256, text: 'NEON DISTRICT', color: '#ff2d8a', border: 'double', secondary: '#35e7ff', sub: 'SECTOR 09  //  ALL NIGHT', lower: '', size: 122 }), {
    w: 2.85, h: 0.70, pos: [0, 5.52, -10.2], base: 2.15, visibleFrom: 1, flicker: { speed: 3.1, phase: 0.7 } });
  addNeon(W, root, W.neonTex('sector', { w: 512, h: 160, text: '← SECTOR 09', color: '#efff3b', border: 'none', size: 88, sub: '', subTop: false }), {
    w: 1.55, h: 0.42, pos: [0.0, 4.86, -10.18], base: 2.2, visibleFrom: 1 });

  // skyline glow cards (large soft additive planes) to fake distant city bounce
  const glowMat = new THREE.MeshBasicMaterial({ map: T.radial, color: new THREE.Color(0x5b49d8), transparent: true, opacity: 0.16, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false });
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(15, 11), glowMat); glow.position.set(0.5, 7.0, -20); glow.visible = false; root.add(glow);
  W.skyGlow = glow;
}
