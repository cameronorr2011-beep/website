// K-07, the runner. Built from procedural geometry: cropped techwear jacket, cyber arm bracer,
// neon-edged blade, asymmetric hair with teal tips, back decals and LED trim.
import * as THREE from 'three';
import * as TX from './textures.js';

export function buildCharacter(W) {
  const M = W.M, T = W.T;
  const root = W.charRoot = new THREE.Group(); root.name = 'K07'; root.position.set(0.25, 0, -0.2); root.rotation.y = -0.07;
  W.scene.add(root);

  const jacketF = TX.makeFabricMaps({ seed: 5, base: [30, 39, 66] });
  const pantsF = TX.makeFabricMaps({ seed: 8, base: [41, 46, 60] });
  const orangeF = TX.makeFabricMaps({ seed: 44, base: [198, 88, 36] });
  const darkF = TX.makeFabricMaps({ seed: 51, base: [24, 29, 44] });
  const jacket = W.pbr({ map: jacketF.map, normalMap: T.normalNoise }, { roughness: 0.58, metalness: 0.06, normalScale: 0.55, envMapIntensity: 0.7 });
  const jacketDark = W.pbr({ map: darkF.map, normalMap: T.normalNoise }, { roughness: 0.66, metalness: 0.05, normalScale: 0.55, envMapIntensity: 0.6 });
  const orange = W.pbr({ map: orangeF.map, normalMap: T.normalNoise }, { roughness: 0.56, metalness: 0.08, normalScale: 0.55, envMapIntensity: 0.7 });
  const pants = W.pbr({ map: pantsF.map, normalMap: T.normalNoise }, { roughness: 0.74, metalness: 0.03, normalScale: 0.6, envMapIntensity: 0.45 });
  const leather = new THREE.MeshStandardMaterial({ color: 0x0d1118, roughness: 0.4, metalness: 0.12, envMapIntensity: 0.9 });
  const armor = W.pbr(T.metal, { roughness: 0.52, metalness: 0.82, color: 0x8e99ad, normalScale: 0.7, envMapIntensity: 1.0 });
  const steel = M.steel, rubber = M.rubber;
  const skin = new THREE.MeshStandardMaterial({ color: 0xc68b6f, roughness: 0.62, metalness: 0.0, envMap: W.envMap, envMapIntensity: 0.45 });
  const hair = new THREE.MeshStandardMaterial({ color: 0x0d1526, roughness: 0.48, metalness: 0.1, envMapIntensity: 0.9, normalMap: T.normalNoise, normalScale: new THREE.Vector2(0.4, 0.4) });
  const hairTeal = new THREE.MeshStandardMaterial({ color: 0x12525f, roughness: 0.44, metalness: 0.14, envMapIntensity: 0.9 });

  const emit = (col, base = 2.35) => [W.rawMat(0x4c5159),
    new THREE.MeshStandardMaterial({ color: 0x15171d, roughness: 0.45, metalness: 0.25, emissive: new THREE.Color(col).multiplyScalar(0.12) }),
    new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(base), toneMapped: false, fog: false })];
  const decalMat = (tex) => new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.6, metalness: 0.05, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const capsule = (parent, a, b, r, mat, opts = {}) => {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), mid = A.clone().add(B).multiplyScalar(0.5), dir = B.clone().sub(A);
    const len = dir.length();
    const g = new THREE.CapsuleGeometry(r, Math.max(0.01, len - 2 * r), 6, 14);
    const m = W.add(parent, g, mat, { pos: [mid.x, mid.y, mid.z], raw: opts.raw ?? 0xa9acb1, cast: opts.cast ?? true });
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
    return m;
  };
  const UPV = new THREE.Vector3(0, 1, 0);

  // ============================================================ LEGS + BOOTS (root)
  const addLeg = (hipX, knee, ankle, side) => {
    const hip = [hipX, 0.95, 0.0];
    capsule(root, hip, knee, 0.088, pants, { raw: 0x8e9299 });
    capsule(root, knee, ankle, 0.065, pants, { raw: 0x878b92 });
    // knee pad
    W.sphere(root, leather, 0.082, [knee[0], knee[1], knee[2] - 0.045], { scale: [0.95, 1.12, 0.72], seg: 14, rings: 10, raw: 0x6e7279 });
    W.box(root, armor, [0.125, 0.028, 0.05], [knee[0], knee[1] + 0.075, knee[2] - 0.055], { raw: 0x7b8088, cast: false });
    // thigh strap + cargo pocket / holster
    for (const yy of [0.755, 0.69]) W.box(root, leather, [0.196, 0.034, 0.036], [hipX + side * 0.008, yy, 0.072], { raw: 0x60646b, cast: false });
    W.box(root, leather, [0.036, 0.13, 0.17], [hipX + side * 0.205, 0.69, 0.005], { raw: 0x64686f });
    W.box(root, side > 0 ? armor : leather, [0.062, 0.15, 0.135], [hipX + side * 0.232, 0.69, 0.005], { raw: side > 0 ? 0x787d85 : 0x62666d });
    W.box(root, orange, [0.012, 0.036, 0.06], [hipX + side * 0.268, 0.74, 0.005], { raw: 0x8f7c72, cast: false });
    // boot
    const [bx, by, bz] = ankle;
    W.cyl(root, leather, 0.073, 0.078, 0.23, [bx, by + 0.075, bz], { seg: 14, raw: 0x6c7077 });
    W.sphere(root, leather, 0.085, [bx, by - 0.005, bz - 0.075], { scale: [0.84, 0.72, 1.75], seg: 14, rings: 10, raw: 0x6c7077 });
    W.box(root, rubber, [0.14, 0.052, 0.33], [bx, 0.03, bz - 0.065], { raw: 0x4e5259 });
    W.box(root, rubber, [0.132, 0.085, 0.105], [bx, 0.055, bz + 0.075], { raw: 0x4f535a });
    W.box(root, leather, [0.11, 0.03, 0.03], [bx, by + 0.14, bz + 0.068], { raw: 0x565a61, cast: false });
    W.box(root, orange, [0.035, 0.036, 0.022], [bx + side * 0.06, by + 0.14, bz + 0.07], { raw: 0x8f7c72, cast: false });
    // cyan sole strip
    W.addStates(root, new THREE.BoxGeometry(0.10, 0.012, 0.2), emit([0.18, 0.92, 1.0], 1.5), { pos: [bx, 0.057, bz - 0.08], cast: false, receive: false });
  };
  addLeg(-0.105, [-0.118, 0.53, -0.015], [-0.118, 0.14, 0.0], -1);
  addLeg(0.112, [0.126, 0.54, 0.038], [0.14, 0.14, 0.055], 1);

  // ============================================================ HIPS + BELT
  W.sphere(root, pants, 0.178, [0, 1.0, 0], { scale: [1.08, 0.8, 0.78], seg: 18, rings: 12, raw: 0x8c9097 });
  W.add(root, new THREE.CylinderGeometry(0.182, 0.19, 0.072, 22, 1, true), leather, { pos: [0, 0.995, 0], scale: [1.0, 1.0, 0.76], raw: 0x5c6067 });
  W.box(root, steel, [0.082, 0.062, 0.028], [0.0, 0.995, 0.143], { raw: 0x777c84, cast: false });
  W.box(root, orange, [0.046, 0.036, 0.034], [0.0, 0.995, 0.146], { raw: 0x8d7a70, cast: false });
  // belt pouches + canister
  W.box(root, leather, [0.09, 0.105, 0.062], [-0.135, 0.935, 0.108], { rot: [0.08, 0.25, 0.12], raw: 0x5e6269 });
  W.box(root, leather, [0.095, 0.04, 0.066], [-0.132, 0.972, 0.116], { rot: [0.08, 0.25, 0.12], raw: 0x60646b, cast: false });
  W.box(root, orange, [0.022, 0.022, 0.012], [-0.135, 0.962, 0.15], { raw: 0x8a776d, cast: false });
  W.cyl(root, armor, 0.035, 0.035, 0.12, [0.19, 0.925, 0.02], { rot: [0, 0, 0.16], seg: 12, raw: 0x777c84 });
  W.cyl(root, M.paintTeal, 0.038, 0.038, 0.03, [0.192, 0.955, 0.02], { rot: [0, 0, 0.16], seg: 12, raw: 0x6a7c7f, cast: false });
  W.box(root, leather, [0.06, 0.13, 0.055], [0.155, 0.925, 0.085], { rot: [-0.06, -0.2, -0.1], raw: 0x5f636a }); // small holster on right hip

  // ============================================================ UPPER BODY (pivot at waist)
  const upper = W.upper = new THREE.Group(); root.add(upper);
  // Lathe torso (jacket)
  const prof = [[0.158, 0.99], [0.168, 1.05], [0.184, 1.12], [0.2, 1.22], [0.216, 1.33], [0.232, 1.43], [0.228, 1.5], [0.175, 1.545], [0.11, 1.565]].map(p => new THREE.Vector2(p[0], p[1]));
  W.add(upper, new THREE.LatheGeometry(prof, 28), jacket, { scale: [1, 1, 0.63], raw: 0xaeb1b6 });
  // bomber hem + collar + hood roll
  W.add(upper, new THREE.CylinderGeometry(0.164, 0.17, 0.06, 24, 1, true), jacketDark, { pos: [0, 1.005, 0], scale: [1, 1, 0.66], raw: 0x8f939a });
  W.add(upper, new THREE.CylinderGeometry(0.118, 0.112, 0.135, 22, 1, true), jacketDark, { pos: [0, 1.605, 0.008], scale: [1, 1, 0.88], raw: 0x8a8e95 });
  W.add(upper, new THREE.TorusGeometry(0.117, 0.028, 10, 24), jacketDark, { pos: [0, 1.668, 0.008], rot: [Math.PI / 2, 0, 0], scale: [1, 0.9, 1], raw: 0x898d94 });
  W.sphere(upper, jacketDark, 1, [0, 1.57, 0.075], { scale: [0.21, 0.075, 0.085], seg: 16, rings: 10, raw: 0x898d94 }); // hood bunch
  // asymmetric shoulders: left orange fabric, right gunmetal plate + antenna
  W.sphere(upper, orange, 0.108, [-0.238, 1.468, 0.0], { scale: [1.05, 0.8, 0.95], seg: 16, rings: 10, raw: 0xa58f83 });
  W.sphere(upper, jacket, 0.11, [0.238, 1.462, 0.0], { scale: [1.0, 0.8, 0.95], rot: [0, 0, 0.2], seg: 16, rings: 10, raw: 0xa0a3a9 });
  W.sphere(upper, armor, 0.112, [0.243, 1.487, 0.0], { scale: [1.0, 0.68, 0.93], rot: [0, 0, 0.15], seg: 16, rings: 10, raw: 0x8c9198 });
  W.box(upper, armor, [0.145, 0.035, 0.1], [0.245, 1.545, 0], { rot: [0, 0, 0.15], raw: 0x878c94, cast: false });
  W.addStates(upper, new THREE.BoxGeometry(0.10, 0.016, 0.02), emit([0.18, 0.9, 1.0], 1.7), { pos: [0.25, 1.50, 0.095], rot: [0, 0, 0.16], cast: false, receive: false });
  for (const dx of [-0.045, 0.045]) W.cyl(upper, steel, 0.012, 0.012, 0.02, [0.24 + dx, 1.535, 0.086], { rot: [Math.PI / 2, 0, 0], seg: 8, raw: 0x747980, cast: false });
  W.cyl(upper, steel, 0.008, 0.011, 0.24, [0.305, 1.66, 0.02], { rot: [0.1, 0, -0.12], seg: 6, raw: 0x7a7f86 });
  W.addStates(upper, new THREE.SphereGeometry(0.018, 10, 8), emit([0.2, 0.95, 1.0], 1.9), { pos: [0.292, 1.782, 0.032], cast: false, receive: false });

  // diagonal chest/back strap + buckles + lower back rig
  W.box(upper, leather, [0.048, 0.54, 0.022], [-0.108, 1.285, 0.146], { rot: [0.03, 0, -0.62], raw: 0x666a71 });
  for (const yy of [1.42, 1.18]) W.box(upper, armor, [0.066, 0.038, 0.028], [-0.108 - (yy - 1.285) * 0.72, yy, 0.154], { rot: [0.03, 0, -0.62], raw: 0x777c84, cast: false });
  W.box(upper, leather, [0.115, 0.14, 0.055], [0.105, 1.135, 0.128], { rot: [0.06, 0.14, 0.03], raw: 0x60646b });
  W.box(upper, armor, [0.09, 0.04, 0.03], [0.103, 1.185, 0.155], { rot: [0.06, 0.14, 0.03], raw: 0x767b83, cast: false });
  for (let k = 0; k < 3; k++) W.addStates(upper, new THREE.BoxGeometry(0.05, 0.012, 0.012), emit(k === 1 ? [1.0, 0.45, 0.12] : [0.18, 0.9, 1.0], 2.3), { pos: [0.103 + k * 0.003, 1.098 + k * 0.024, 0.162], rot: [0.06, 0.14, 0.03], cast: false, receive: false });

  // back decals (Fix 01)
  const backDecal = TX.makeDecalTex({ w: 640, h: 288, text: 'K-07', sub: 'NIGHT RUNNER  //  SECTOR 09', color: '#f2ecdd', accent: '#ff8a2f', size: 158, font: 'Anton', extra: (ctx, w, h) => { ctx.fillStyle = '#ff7a2f'; ctx.save(); ctx.translate(w * 0.865, h * 0.42); ctx.transform(1, 0, -0.28, 1, 0, 0); ctx.fillRect(-8, -44, 16, 88); ctx.restore(); } });
  const backMat = decalMat(backDecal);
  W.addStates(upper, new THREE.PlaneGeometry(0.30, 0.135), [null, backMat, backMat], { pos: [0.055, 1.34, 0.152], visibleFrom: 1, cast: false, receive: false });
  const hazard = TX.makeDecalTex({ w: 256, h: 96, text: '///', color: '#ff8a2f', size: 96, font: 'Anton' });
  const hazMat = decalMat(hazard);
  W.addStates(upper, new THREE.PlaneGeometry(0.075, 0.028), [null, hazMat, hazMat], { pos: [-0.186, 1.462, 0.083], rot: [0, 0.15, 0.4], visibleFrom: 1, cast: false, receive: false });
  // spine LED under the lettering
  W.addStates(upper, new THREE.BoxGeometry(0.018, 0.11, 0.014), emit([0.18, 0.92, 1.0], 1.6), { pos: [0.02, 1.115, 0.146], cast: false, receive: false });

  // ============================================================ ARMS
  // left arm: bent, thumb hooked near the belt
  const lS = [-0.245, 1.445, 0.0], lE = [-0.335, 1.175, 0.035], lW = [-0.255, 0.985, 0.085];
  capsule(upper, lS, lE, 0.079, jacket, { raw: 0xa9acb1 });
  capsule(upper, lE, lW, 0.066, jacket, { raw: 0xa4a7ac });
  W.sphere(upper, jacket, 0.082, lE, { seg: 14, rings: 10, raw: 0xa6a9ae });
  // cuff
  {
    const A = new THREE.Vector3(...lE), B = new THREE.Vector3(...lW), dir = B.clone().sub(A).normalize();
    const cuff = W.add(upper, new THREE.CylinderGeometry(0.073, 0.069, 0.062, 14, 1, true), jacketDark, { pos: [B.x - dir.x * 0.045, B.y - dir.y * 0.045, B.z - dir.z * 0.045], raw: 0x888c93 });
    cuff.quaternion.setFromUnitVectors(UPV, dir);
    const ring = W.addStates(upper, new THREE.CylinderGeometry(0.074, 0.074, 0.016, 14, 1, true), emit([1.0, 0.48, 0.14], 1.5), { pos: [B.x - dir.x * 0.07, B.y - dir.y * 0.07, B.z - dir.z * 0.07], cast: false, receive: false });
    ring.quaternion.setFromUnitVectors(UPV, dir);
  }
  W.sphere(upper, leather, 0.06, [-0.233, 0.94, 0.10], { scale: [0.9, 1.15, 0.82], seg: 12, rings: 8, raw: 0x696d74 });
  // left forearm orange stripe patch
  {
    const patch = TX.makeDecalTex({ w: 256, h: 128, text: '07', color: '#f2ecdd', accent: '#ff8a2f', size: 96, font: 'Anton' });
    W.addStates(upper, new THREE.PlaneGeometry(0.1, 0.05), [null, decalMat(patch), decalMat(patch)], { pos: [-0.30, 1.13, 0.103], rot: [0.1, 0.15, -0.45], visibleFrom: 1, cast: false, receive: false });
  }

  // right arm: straight-ish, holding the neon blade
  const rS = [0.245, 1.44, 0.0], rE = [0.332, 1.165, 0.005], rW = [0.382, 0.865, 0.058], rH = [0.395, 0.805, 0.072];
  capsule(upper, rS, rE, 0.079, jacket, { raw: 0xa9acb1 });
  capsule(upper, rE, rW, 0.066, jacket, { raw: 0xa4a7ac });
  W.sphere(upper, jacket, 0.082, rE, { seg: 14, rings: 10, raw: 0xa6a9ae });
  // armored bracer on the right forearm
  {
    const A = new THREE.Vector3(...rE), B = new THREE.Vector3(...rW), dir = B.clone().sub(A).normalize();
    const mid = A.clone().lerp(B, 0.64);
    const br = W.add(upper, new THREE.CylinderGeometry(0.076, 0.068, 0.19, 14, 1, true), armor, { pos: [mid.x, mid.y, mid.z], raw: 0x878c94 });
    br.quaternion.setFromUnitVectors(UPV, dir);
    for (const t of [0.48, 0.8]) {
      const p = A.clone().lerp(B, t);
      const r = W.add(upper, new THREE.CylinderGeometry(0.08, 0.08, 0.026, 14, 1, true), leather, { pos: [p.x, p.y, p.z], raw: 0x5c6067, cast: false });
      r.quaternion.setFromUnitVectors(UPV, dir);
    }
    W.addStates(upper, new THREE.BoxGeometry(0.02, 0.15, 0.018), emit([0.18, 0.92, 1.0], 1.7), { pos: [mid.x + 0.075, mid.y + 0.005, mid.z + 0.022], rot: [0, 0, -0.25], cast: false, receive: false });
  }
  W.sphere(upper, leather, 0.062, rH, { scale: [0.92, 1.12, 0.88], seg: 12, rings: 8, raw: 0x696d74 });

  // ============================================================ NEON KATANA
  const sword = W.sword = new THREE.Group(); sword.position.set(rH[0], rH[1], rH[2] + 0.005); upper.add(sword);
  {
    const dir = new THREE.Vector3(0.62, -0.70, 0.28).normalize();
    sword.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir);
    // hilt above the hand
    W.cyl(sword, leather, 0.023, 0.026, 0.25, [0, 0.115, 0], { seg: 10, raw: 0x63676e });
    for (let k = 0; k < 5; k++) W.cyl(sword, armor, 0.0265, 0.0265, 0.012, [0, 0.03 + k * 0.045, 0], { seg: 10, raw: 0x70757c, cast: false });
    W.sphere(sword, steel, 0.034, [0, 0.255, 0], { scale: [1, 1.15, 1], seg: 12, rings: 8, raw: 0x7c8188 });
    W.addStates(sword, new THREE.TorusGeometry(0.032, 0.009, 6, 16), emit([0.18, 0.92, 1.0], 1.6), { pos: [0, 0.255, 0], rot: [Math.PI / 2, 0, 0], cast: false, receive: false });
    // guard
    W.box(sword, armor, [0.16, 0.034, 0.055], [0, -0.005, 0], { raw: 0x747980 });
    W.box(sword, steel, [0.04, 0.05, 0.065], [0, -0.01, 0], { raw: 0x7a7f86, cast: false });
    // blade: dark spine + bright cyan edge (visible from camera side)
    W.box(sword, steel, [0.058, 0.8, 0.014], [0.0, -0.42, 0], { raw: 0x9a9ea4 });
    W.add(sword, new THREE.ConeGeometry(0.035, 0.135, 4), steel, { pos: [0.0, -0.885, 0], rot: [0, 0, 0], scale: [0.83, 1, 0.3], raw: 0x9a9ea4 });
    W.addStates(sword, new THREE.BoxGeometry(0.016, 0.79, 0.02), emit([0.2, 0.9, 1.0], 1.75), { pos: [0.03, -0.42, 0.012], cast: false, receive: false });
    W.addStates(sword, new THREE.BoxGeometry(0.034, 0.085, 0.022), emit([0.2, 0.9, 1.0], 1.75), { pos: [0.0, -0.826, 0.012], cast: false, receive: false, scale: [0.74, 1, 1] });
    for (let k = 0; k < 3; k++) W.box(sword, leather, [0.052, 0.028, 0.02], [0, -0.12 - k * 0.2, 0.0], { raw: 0x565a61, cast: false });
  }

  // ============================================================ HEAD + HAIR
  const head = W.head = new THREE.Group(); head.position.set(0, 1.655, 0.014); upper.add(head);
  const headBaseYaw = -0.3; head.rotation.y = headBaseYaw;
  W.cyl(head, skin, 0.054, 0.06, 0.13, [0, -0.065, 0.006], { seg: 14, raw: 0xb2b3b5 });
  W.sphere(head, skin, 0.098, [0, 0.015, 0], { scale: [0.9, 1.08, 0.96], seg: 20, rings: 14, raw: 0xbcbdc0 });
  W.sphere(head, skin, 0.076, [0.008, -0.04, -0.028], { scale: [0.9, 0.8, 0.9], seg: 14, rings: 10, raw: 0xb8b9bc }); // jaw
  // ear + cyber ear module on the right side
  W.sphere(head, skin, 0.032, [0.088, -0.005, 0.0], { scale: [0.45, 1.0, 0.7], seg: 10, rings: 8, raw: 0xb0b1b4 });
  W.box(head, armor, [0.032, 0.078, 0.05], [0.094, 0.0, 0.012], { rot: [0, 0, 0.06], raw: 0x7e838b });
  W.box(head, leather, [0.036, 0.024, 0.06], [0.094, 0.04, 0.012], { raw: 0x5e6269, cast: false });
  W.addStates(head, new THREE.SphereGeometry(0.013, 8, 6), emit([0.2, 0.95, 1.0], 1.9), { pos: [0.113, 0.006, 0.02], cast: false, receive: false });
  W.addStates(head, new THREE.BoxGeometry(0.01, 0.045, 0.012), emit([0.2, 0.95, 1.0], 1.7), { pos: [0.112, -0.025, 0.01], cast: false, receive: false });
  W.cyl(head, steel, 0.012, 0.015, 0.08, [0.1, 0.085, 0.015], { rot: [0, 0, -0.16], seg: 6, raw: 0x787d85, cast: false });
  // nape port
  W.cyl(head, armor, 0.028, 0.03, 0.024, [0.0, -0.03, 0.088], { rot: [Math.PI / 2, 0, 0], seg: 12, raw: 0x777c84, cast: false });
  W.addStates(head, new THREE.BoxGeometry(0.02, 0.008, 0.012), emit([1.0, 0.42, 0.12], 1.6), { pos: [0.0, -0.03, 0.102], cast: false, receive: false });

  // hair: sleek swept-back undercut with sculpted ridges (right side stays shaved near the ear)
  W.sphere(head, hair, 0.102, [-0.012, 0.046, 0.014], { scale: [0.92, 0.86, 1.02], seg: 20, rings: 14, raw: 0x7e838b });
  W.sphere(head, hair, 0.074, [-0.058, 0.014, 0.042], { scale: [0.7, 0.95, 0.84], seg: 14, rings: 10, raw: 0x7b8088 });
  const ridges = [
    // x, y, z, sx, sy, sz, rx, ry, rz, mat
    [0.018, 0.107, -0.036, 0.052, 0.026, 0.075, -0.42, 0.05, -0.06, 'h'],
    [-0.040, 0.104, -0.026, 0.046, 0.027, 0.078, -0.38, -0.25, 0.1, 'h'],
    [0.061, 0.084, -0.008, 0.04, 0.027, 0.08, -0.15, 0.35, -0.5, 'h'],
    [-0.074, 0.078, 0.004, 0.034, 0.028, 0.074, -0.1, -0.45, 0.55, 'h'],
    [0.024, 0.089, 0.058, 0.058, 0.032, 0.055, 0.52, 0.18, -0.1, 'h'],
    [-0.040, 0.076, 0.066, 0.048, 0.03, 0.048, 0.55, -0.2, 0.2, 'h'],
    [0.012, 0.062, 0.086, 0.046, 0.028, 0.04, 0.7, 0.1, -0.05, 'h'],
  ];
  for (const [x, y, z, sx, sy, sz, rx, ry, rz, mat] of ridges) W.sphere(head, mat === 't' ? hairTeal : hair, 1, [x, y, z], { scale: [sx, sy, sz], rot: [rx, ry, rz], seg: 14, rings: 9, raw: 0x7c8189 });
  // hair pins (cyan, glow with neon)
  for (const dz of [0.0, 0.036]) W.addStates(head, new THREE.BoxGeometry(0.07, 0.011, 0.012), emit([0.2, 0.95, 1.0], 1.6), { pos: [-0.085, 0.085, 0.025 + dz], rot: [0.1, 0.2, 0.62], cast: false, receive: false });

  // short high ponytail (animated)
  // hero character materials get image-based specular (armor, leather, hair, fabric)
  for (const m of [leather, armor, hair, hairTeal]) { m.envMap = W.envMap; m.needsUpdate = true; }

  const tail = W.hairTail = new THREE.Group(); tail.position.set(-0.035, 0.085, 0.079); head.add(tail);
  W.add(tail, new THREE.TorusGeometry(0.027, 0.012, 8, 16), orange, { pos: [0, 0.0, 0.0], rot: [0.3, 0.2, 0.2], raw: 0x99867c, cast: false }); // hair tie
  const tailSegs = [
    [0.0, 0.025, 0.038, 0.045, 0.072, 0.05, 0.5, 0, 0.05, 'h'],
    [-0.008, 0.005, 0.10, 0.042, 0.075, 0.045, 0.95, 0, 0.15, 'h'],
    [-0.012, -0.035, 0.153, 0.035, 0.068, 0.036, 1.25, 0, 0.22, 'h'],
    [-0.018, -0.092, 0.185, 0.022, 0.068, 0.025, 1.55, 0, 0.25, 't'],
  ];
  for (const [x, y, z, sx, sy, sz, rx, ry, rz, mat] of tailSegs) W.sphere(tail, mat === 't' ? hairTeal : hair, 1, [x, y, z], { scale: [sx, sy, sz], rot: [rx, ry, rz], seg: 12, rings: 9, raw: 0x7c8189 });

  // ============================================================ CONTACT SHADOW (Fix 03)
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(2.1, 1.3), new THREE.MeshBasicMaterial({ map: T.radial, color: 0x000000, transparent: true, opacity: 0.82, depthWrite: false, toneMapped: false }));
  blob.rotation.x = -Math.PI / 2; blob.position.set(0.25, 0.02, -0.12); blob.visible = false; blob.renderOrder = 1; W.scene.add(blob); W.charBlob = blob;

  // ============================================================ ANIMATION
  const baseX = 0.25, baseRotY = -0.07;
  return {
    root, update(t, stage) {
      // quiet breathing + weight shift; no walking, the camera does the moving
      root.position.y = 0.004 * Math.sin(t * 1.65 + 0.4);
      root.position.x = baseX + 0.008 * Math.sin(t * 0.62);
      root.rotation.y = baseRotY + 0.018 * Math.sin(t * 0.48 + 0.3);
      upper.rotation.z = 0.012 * Math.sin(t * 0.86 + 0.5);
      upper.rotation.x = 0.008 * Math.sin(t * 0.72 + 1.1);
      upper.rotation.y = 0.022 * Math.sin(t * 0.41);
      head.rotation.y = headBaseYaw + 0.085 * Math.sin(t * 0.52 + 0.6) + 0.025 * Math.sin(t * 1.3);
      head.rotation.z = 0.025 * Math.sin(t * 0.7 + 2.0);
      tail.rotation.z = 0.11 * Math.sin(t * 1.35 + 0.4);
      tail.rotation.x = 0.07 * Math.sin(t * 1.05 + 1.2);
      sword.rotation.z = 0.02 * Math.sin(t * 1.0 + 0.3);
      W.charBlob.visible = stage >= 3;
    }
  };
}
