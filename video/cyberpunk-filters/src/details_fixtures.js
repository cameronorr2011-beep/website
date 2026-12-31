// Wall fixtures: caged bulkhead lamps, coloured wall washes, drainpipes with hoppers and shoes,
// two service doors (one with light spilling underneath) and a dented roller shutter.
import * as THREE from 'three';
import * as TD from './textures_detail.js';

export function buildFixtureDetail(W, D, root) {
  const M = W.M, T = W.T;
  const WL = -2.07, WR = 2.07;
  const X = (side, d = 0) => side < 0 ? WL + d : WR - d;
  const RY = (side) => side < 0 ? Math.PI / 2 : -Math.PI / 2;
  W.lampList = W.lampList || [];

  // ------------------------------------------------------------------ caged bulkhead lamps + coloured wall washes
  const wallLamp = (side, z, y, col, { speed = 2.0, buzz = 0, phase = 0, glow = 1.0, haloOp = 0.3 } = {}) => {
    W.box(root, M.metalDark, [0.03, 0.2, 0.13], [X(side, 0.015), y + 0.06, z], { raw: 0x464b53, cast: false });
    W.cyl(root, M.metalDark, 0.02, 0.02, 0.2, [X(side, 0.1), y + 0.15, z], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x464b53, cast: false });
    W.cyl(root, M.metalDark, 0.115, 0.07, 0.1, [X(side, 0.2), y + 0.065, z], { seg: 14, raw: 0x4f545c, cast: false });
    const dim = new THREE.MeshStandardMaterial({ color: 0x3a3c42, roughness: 0.5, metalness: 0.2, emissive: new THREE.Color(col[0], col[1], col[2]).multiplyScalar(0.15) });
    const bright = new THREE.MeshBasicMaterial({ color: new THREE.Color(col[0] * 1.9, col[1] * 1.9, col[2] * 1.9), toneMapped: false, fog: false });
    W.addStates(root, new THREE.SphereGeometry(0.062, 12, 8), [W.rawMat(0x6a6f77), dim, bright], { pos: [X(side, 0.2), y - 0.02, z], scale: [1, 0.92, 1], cast: false, receive: false });
    for (let k = 0; k < 3; k++) W.add(root, new THREE.TorusGeometry(0.07, 0.007, 5, 12, Math.PI), M.metalDark, { pos: [X(side, 0.2), y - 0.02, z], rot: [0, 0, k * Math.PI / 3], raw: 0x3f444c, cast: false });
    const halo = new THREE.Mesh(new THREE.PlaneGeometry(0.95 * glow, 0.95 * glow), new THREE.MeshBasicMaterial({ map: T.radial, color: new THREE.Color(col[0], col[1], col[2]), transparent: true, opacity: haloOp, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }));
    halo.position.set(X(side, 0.225), y - 0.03, z); halo.rotation.y = RY(side); halo.renderOrder = 5; halo.visible = false; root.add(halo);
    W.wallGlowList.push(halo);
    W.lampList.push({ mat: bright, base: 1.9, col, speed, buzz, phase, halo, haloOp });
  };
  wallLamp(1, -2.32, 2.58, [0.62, 0.88, 1.0], { speed: 3.1, phase: 0.4, buzz: 0.21, glow: 1.05 });
  wallLamp(-1, -5.68, 2.54, [1.0, 0.62, 0.3], { speed: 2.2, phase: 1.1 });
  wallLamp(1, -7.05, 3.02, [0.55, 0.85, 1.0], { speed: 1.9, phase: 2.2, buzz: 0.17, glow: 1.1 });
  wallLamp(-1, -8.3, 2.66, [1.0, 0.78, 0.45], { speed: 2.6, phase: 3.3, buzz: 0.14 });
  wallLamp(-1, -9.33, 2.46, [1.0, 0.66, 0.34], { speed: 1.6, phase: 4.0, glow: 0.95 });
  wallLamp(1, -10.32, 2.62, [1.0, 0.58, 0.3], { speed: 2.0, phase: 4.4, glow: 1.1 });
  wallLamp(-1, -10.86, 3.05, [0.5, 0.82, 1.0], { speed: 2.8, phase: 5.2, buzz: 0.12 });

  const washCard = (side, z, y, w, h, col, op) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: T.radial, color: new THREE.Color(...col), transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }));
    m.position.set(X(side, 0.028), y, z); m.rotation.y = RY(side); m.renderOrder = 1; m.visible = false; root.add(m); W.wallGlowList.push(m);
  };
  // coloured bounce light: every wall section gets its own tint
  washCard(-1, -3.5, 2.0, 2.6, 2.2, [1.0, 0.42, 0.14], 0.12);
  washCard(-1, -5.9, 2.7, 2.0, 1.9, [1.0, 0.16, 0.2], 0.1);
  washCard(-1, -7.9, 2.2, 2.4, 2.4, [0.35, 0.62, 1.0], 0.09);
  washCard(-1, -10.0, 2.3, 2.2, 2.2, [0.85, 0.72, 0.3], 0.085);
  washCard(1, -3.4, 2.1, 2.6, 2.2, [1.0, 0.18, 0.55], 0.12);
  washCard(1, -5.3, 2.7, 2.0, 1.9, [0.2, 0.82, 1.0], 0.1);
  washCard(1, -7.6, 2.5, 2.4, 2.2, [0.45, 0.75, 1.0], 0.085);
  washCard(1, -10.3, 2.3, 2.4, 2.4, [1.0, 0.5, 0.25], 0.095);
  washCard(1, -1.98, 2.2, 1.9, 2.0, [0.9, 0.3, 0.6], 0.11);

  // ------------------------------------------------------------------ drainpipes with hopper heads, collars, elbows and shoes
  const downpipe = (side, z, yTop = 6.4, yBot = 0.34) => {
    const x = X(side, 0.085), inw = side < 0 ? 1 : -1;
    W.cyl(root, M.metal, 0.05, 0.05, yTop - yBot, [x, (yTop + yBot) / 2, z], { seg: 12, raw: 0x5d636d });
    W.box(root, M.rust, [0.2, 0.24, 0.24], [X(side, 0.1), yTop + 0.06, z], { raw: 0x5a544e });
    W.box(root, M.rubber, [0.15, 0.05, 0.19], [X(side, 0.11), yTop + 0.19, z], { raw: 0x22252a, cast: false });
    for (let yy = yBot + 0.55; yy < yTop - 0.2; yy += 1.25) {
      W.cyl(root, M.metalDark, 0.062, 0.062, 0.045, [x, yy, z], { seg: 12, raw: 0x454a52, cast: false });
      W.box(root, M.metalDark, [0.12, 0.04, 0.035], [X(side, 0.045), yy, z], { raw: 0x454a52, cast: false });
    }
    W.cyl(root, M.metal, 0.05, 0.05, 0.26, [x + inw * 0.05, 0.22, z + 0.12], { rot: [0.75, 0, inw * 0.35], seg: 10, raw: 0x5a6069 });
    W.box(root, M.rust, [0.26, 0.03, 0.2], [x + inw * 0.2, 0.03, z + 0.22], { raw: 0x55504c, cast: false });
  };
  downpipe(1, -0.74, 6.2, 0.34); downpipe(-1, -10.95, 7.4, 0.34); downpipe(1, -11.55, 7.4, 0.34);
  // feet / shoes for the existing wall pipes
  for (const [x, z] of [[-1.96, -2.12], [-1.96, -5.72], [-1.96, -7.15], [1.96, -6.92], [1.96, -8.45], [1.96, -9.9]]) {
    const inw = x < 0 ? 1 : -1;
    W.cyl(root, M.metal, 0.058, 0.058, 0.24, [x + inw * 0.045, 0.2, z + 0.1], { rot: [0.8, 0, inw * 0.32], seg: 10, raw: 0x5a6069 });
  }
  // a wall tap with a drip above the hose coil
  W.cyl(root, M.metal, 0.022, 0.022, 0.14, [X(-1, 0.07), 0.66, -5.52], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x5d636d, cast: false });
  W.box(root, M.metal, [0.03, 0.12, 0.028], [X(-1, 0.14), 0.74, -5.52], { raw: 0x62686f, cast: false });

  // ------------------------------------------------------------------ service doors
  const door = (side, z, label, accent, { base = [62, 76, 92], seed = 3, lightUnder = 0, raw = 0x4f545c } = {}) => {
    const w = 0.84, h = 2.04, y = h / 2 + 0.02;
    W.box(root, M.metalDark, [0.1, h + 0.16, w + 0.2], [X(side, 0.02), y + 0.01, z], { raw: 0x484d55 });
    W.box(root, M.rust, [0.045, h, w], [X(side, 0.045), y, z], { raw });
    const map = D.ctex(TD.makeDoorCanvas({ label, seed, base, accent }), { wrap: false });
    const dm = new THREE.MeshStandardMaterial({ map, roughness: 0.7, metalness: 0.34, envMapIntensity: 0.5 }); dm.envMap = W.envMap;
    W.addStates(root, new THREE.PlaneGeometry(w - 0.02, h - 0.02), [null, dm, dm], { pos: [X(side, 0.07), y, z], rot: [0, RY(side), 0], visibleFrom: 1, cast: false, receive: false });
    for (const dz of [-w / 2 - 0.085, w / 2 + 0.085]) W.box(root, M.metalDark, [0.075, h + 0.1, 0.07], [X(side, 0.05), y + 0.02, z + dz], { raw: 0x454a52, cast: false });
    W.box(root, M.metalDark, [0.075, 0.07, w + 0.24], [X(side, 0.05), y + h / 2 + 0.07, z], { raw: 0x454a52, cast: false });
    const hz = z + w * 0.33;
    W.box(root, M.steel, [0.022, 0.2, 0.055], [X(side, 0.085), 1.02, hz], { raw: 0x747a82, cast: false });
    W.cyl(root, M.steel, 0.013, 0.013, 0.055, [X(side, 0.1), 1.05, hz], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x7a8088, cast: false });
    W.box(root, M.steel, [0.028, 0.028, 0.135], [X(side, 0.128), 1.05, hz + 0.05], { raw: 0x7a8088, cast: false });
    W.cyl(root, M.metalDark, 0.02, 0.02, 0.03, [X(side, 0.092), 0.9, hz], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x3f444c, cast: false });
    for (const hy of [0.42, 1.05, 1.68]) W.box(root, M.metalDark, [0.05, 0.1, 0.03], [X(side, 0.075), hy, z - w * 0.47], { raw: 0x3f444c, cast: false });
    W.cyl(root, M.metalDark, 0.028, 0.028, 0.03, [X(side, 0.08), 1.56, z], { rot: [0, 0, Math.PI / 2], seg: 10, raw: 0x34383f, cast: false });
    W.box(root, M.steel, [0.015, 0.11, 0.26], [X(side, 0.075), 1.12, z], { raw: 0x6f757d, cast: false });
    W.box(root, M.curb, [0.26, 0.055, w + 0.22], [X(side, 0.13), 0.03, z], { raw: 0x666b73, cast: false });
    if (lightUnder) {
      const dim = new THREE.MeshStandardMaterial({ color: 0x4a4034, roughness: 0.6, emissive: new THREE.Color(1.0, 0.62, 0.28).multiplyScalar(0.2) });
      const bright = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 0.98, 0.46), toneMapped: false, fog: false });
      W.addStates(root, new THREE.BoxGeometry(0.03, 0.02, w - 0.12), [null, dim, bright], { pos: [X(side, 0.076), 0.062, z], visibleFrom: 1, cast: false, receive: false });
      const pool = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 2.2), new THREE.MeshBasicMaterial({ map: T.radial, color: new THREE.Color(1.0, 0.56, 0.24), transparent: true, opacity: 0.3, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }));
      pool.rotation.set(-Math.PI / 2, 0, 0.1); pool.position.set(X(side, 0.62), 0.02, z + 0.05); pool.renderOrder = 2; pool.visible = false; root.add(pool);
      W.poolList.push(pool);
    }
  };
  door(-1, -9.33, 'STAFF ONLY', '#e8c22a', { base: [58, 74, 92], seed: 3, lightUnder: 1 });
  door(1, -10.32, 'KEEP OUT', '#ff5a36', { base: [86, 52, 48], seed: 5, raw: 0x5a4a48 });

  // ------------------------------------------------------------------ dented roller shutter (right, in front of wall z -7.31 .. -8.89)
  {
    const sc = 2.14, zc = -8.1, w = 1.58, y0 = 0.06, segs = 6, sh = sc / segs;
    W.box(root, M.metalDark, [0.17, 0.26, w + 0.16], [X(1, 0.085), 2.31, zc], { raw: 0x484d55 });
    for (const dz of [-w / 2 - 0.035, w / 2 + 0.035]) W.box(root, M.metalDark, [0.1, 2.2, 0.075], [X(1, 0.05), 1.16, zc + dz], { raw: 0x444950, cast: false });
    for (let k = 0; k < segs; k++) {
      const yy = y0 + sh * (k + 0.5);
      const dent = k === 2 ? 0.055 : k === 4 ? 0.03 : 0;
      W.box(root, M.shutterRust, [0.05, sh + 0.008, w - 0.02], [X(1, 0.04) - dent, yy, zc + (k === 2 ? 0.03 : 0)], { rot: [0, k === 2 ? 0.035 : 0, k === 2 ? 0.05 : k === 4 ? -0.035 : 0], raw: 0x5c5a5a });
    }
    W.box(root, M.rust, [0.095, 0.075, w], [X(1, 0.062), y0 + 0.035, zc], { raw: 0x55504c, cast: false });
    W.box(root, M.rubber, [0.08, 0.03, w], [X(1, 0.062), y0 - 0.006, zc], { raw: 0x2c3036, cast: false });
    W.cyl(root, M.steel, 0.03, 0.03, 0.055, [X(1, 0.09), 0.46, zc - 0.06], { rot: [0, 0, Math.PI / 2], seg: 10, raw: 0x747a82, cast: false });
    W.box(root, M.metalDark, [0.035, 0.1, 0.07], [X(1, 0.085), 0.33, zc - 0.06], { raw: 0x444950, cast: false });
    W.add(root, new THREE.TorusGeometry(0.052, 0.013, 6, 12, Math.PI), M.steel, { pos: [X(1, 0.105), 0.27, zc - 0.06], rot: [0, 0, 0], raw: 0x767c84, cast: false });
    W.box(root, M.metal, [0.04, 0.085, 0.08], [X(1, 0.105), 0.2, zc - 0.06], { raw: 0x6a7079, cast: false });
    W.box(root, M.paper, [0.012, 0.16, 0.22], [X(1, 0.075), 0.24, zc + 0.5], { rot: [0.1, 0, 0.04], raw: 0x9d988d, cast: false, visibleFrom: 1 });
  }
}
