// Street-level detail: cracks, oil, puddles, manholes, curb joints, drains, bollards, bike rack,
// a parked bike, a tipped bin, cardboard, ground cables/hoses, moss and scattered litter.
import * as THREE from 'three';

export function buildGroundDetail(W, D, root) {
  const M = W.M, T = W.T;
  const rnd = W.rnd || (W.rnd = (() => { let a = 20261231; return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; })());

  // ------------------------------------------------------------------ ground decals
  const groundDecal = (tex, { x, z, w, d, rot = 0, rough = 0.94, metal = 0, env = 0.0, y = 0.007, order = 1, color = 0xffffff }) => {
    const mat = new THREE.MeshStandardMaterial({ map: tex, color, transparent: true, roughness: rough, metalness: metal, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, envMapIntensity: env });
    if (env > 0.5) mat.envMap = W.envMap;
    return W.addStates(root, new THREE.PlaneGeometry(w, d), [null, mat, mat], { pos: [x, y, z], rot: [-Math.PI / 2, 0, rot], visibleFrom: 1, cast: false, receive: false, renderOrder: order });
  };
  // branching cracks and patched potholes
  const cracks = [
    [-0.7, 0.2, 1.9, 1.7, 0.4], [0.75, -0.35, 1.6, 1.5, 1.2], [-0.95, -2.9, 1.6, 1.6, 2.0],
    [0.4, -3.9, 1.8, 1.6, 0.2], [1.0, -5.4, 1.5, 1.5, 1.7], [-0.7, -6.1, 1.6, 1.5, 0.8],
    [0.2, -7.35, 1.7, 1.6, 2.6], [-1.0, -8.55, 1.5, 1.4, 1.1], [0.7, -9.3, 1.6, 1.5, 0.5],
  ];
  cracks.forEach(([x, z, w, d, rot], i) => groundDecal(D.crack[i % 3], { x, z, w, d, rot, y: 0.0075, color: 0x8a8a8a }));
  // oily sheen patches
  const oils = [
    [-0.55, -2.05, 1.5, 1.4, 0.4], [1.05, -3.75, 1.2, 1.3, 1.9], [-0.95, -0.35, 1.3, 1.1, 2.4],
    [0.35, -5.85, 1.5, 1.5, 0.9], [-1.15, -6.9, 1.1, 1.2, 1.4], [0.9, -8.4, 1.3, 1.4, 0.3], [0.05, -1.15, 1.0, 1.0, 2.8],
  ];
  oils.forEach(([x, z, w, d, rot], i) => groundDecal(D.oil[i % 2], { x, z, w, d, rot, rough: 0.16, metal: 0.35, env: 1.0, y: 0.0085 }));

  // ------------------------------------------------------------------ puddles (own shader: mirror at Fix 04, dark wet disc before)
  const puddleDefs = [
    [-0.4, 1.0, 0.95, 1.05, 0, [0.30, 0.42, 0.58]],
    [-0.72, -0.85, 1.05, 1.45, 1, [0.28, 0.38, 0.55]],
    [-0.42, -2.55, 1.2, 1.55, 2, [0.26, 0.36, 0.52]],
    [0.82, -3.25, 0.95, 1.35, 3, [0.3, 0.38, 0.56]],
    [-1.05, -4.75, 0.8, 0.95, 1, [0.26, 0.35, 0.5]],
    [0.55, -6.3, 1.35, 1.85, 0, [0.28, 0.38, 0.54]],
    [-0.95, -7.9, 0.9, 1.2, 2, [0.25, 0.34, 0.5]],
    [0.25, -8.9, 1.1, 1.4, 3, [0.27, 0.36, 0.52]],
    [1.58, -5.14, 0.72, 0.78, 2, [0.28, 0.37, 0.52]],
    [-1.72, -5.48, 0.7, 0.78, 0, [0.27, 0.36, 0.5]],
    [-1.0, -3.02, 0.78, 0.86, 3, [0.27, 0.36, 0.52]],
  ];
  const puddleVS = `varying vec2 vUv; varying vec3 vWPos; void main(){ vUv = uv; vec4 wp = modelMatrix * vec4(position,1.0); vWPos = wp.xyz; gl_Position = projectionMatrix * viewMatrix * wp; }`;
  const puddleFS = `precision highp float; uniform sampler2D uReflection; uniform sampler2D tAlpha; uniform mat4 uReflectMatrix; uniform float uWet, uRain, uTime; uniform vec3 uTint; varying vec2 vUv; varying vec3 vWPos;
    void main(){
      float m = texture2D(tAlpha, vUv).a;
      if (m < 0.01) discard;
      vec2 p = vWPos.xz;
      float r1 = sin(p.x * 23.0 + uTime * 8.5 + sin(p.y * 15.0 + uTime * 0.7)) * sin(p.y * 19.0 - uTime * 9.0);
      float r2 = sin(length(p - vec2(-0.3, -1.3)) * 42.0 - uTime * 13.0);
      float rip = (r1 * 0.6 + r2 * 0.5) * uRain;
      vec4 rc = uReflectMatrix * vec4(vWPos, 1.0); vec2 ruv = rc.xy / max(0.0001, rc.w);
      vec2 d = vec2(rip * 0.0026, rip * 0.0062);
      float edge = smoothstep(0.02, 0.55, m);
      float spread = mix(0.011, 0.0034, edge);
      vec3 refl = texture2D(uReflection, clamp(ruv + d, vec2(0.002), vec2(0.998))).rgb * 0.32
        + texture2D(uReflection, clamp(ruv + d + vec2(0.0, spread), vec2(0.002), vec2(0.998))).rgb * 0.24
        + texture2D(uReflection, clamp(ruv + d - vec2(0.0, spread), vec2(0.002), vec2(0.998))).rgb * 0.24
        + texture2D(uReflection, clamp(ruv + d + vec2(spread * 0.6, 0.0), vec2(0.002), vec2(0.998))).rgb * 0.1
        + texture2D(uReflection, clamp(ruv + d - vec2(spread * 0.6, 0.0), vec2(0.002), vec2(0.998))).rgb * 0.1;
      vec3 V = normalize(cameraPosition - vWPos); float fres = pow(1.0 - clamp(V.y, 0.0, 1.0), 1.6);
      vec3 dark = uTint * (0.045 + 0.07 * fres);
      vec3 col = mix(dark, refl * (0.3 + 0.26 * fres) * vec3(0.82, 0.9, 1.0) + uTint * 0.05, uWet);
      col += vec3(0.06, 0.09, 0.12) * smoothstep(0.52, 0.9, rip) * uRain;
      gl_FragColor = vec4(col, m * 0.93);
    }`;
  const U = W.U;
  for (const [x, z, w, d, k, tint] of puddleDefs) {
    const alphaTex = new THREE.CanvasTexture(D.puddle[k]); alphaTex.needsUpdate = true; alphaTex.wrapS = alphaTex.wrapT = THREE.ClampToEdgeWrapping;
    const mat = new THREE.ShaderMaterial({
      uniforms: { uReflection: U.uReflection, uReflectMatrix: U.uReflectMatrix, uWet: U.uWet, uRain: U.uRain, uTime: U.uTime, tAlpha: { value: alphaTex }, uTint: { value: new THREE.Color(...tint) } },
      vertexShader: puddleVS, fragmentShader: puddleFS, transparent: true, depthWrite: false, side: THREE.FrontSide,
    });
    W.addStates(root, new THREE.PlaneGeometry(w, d), [null, mat, mat], { pos: [x, 0.011 + k * 0.0007, z], rot: [-Math.PI / 2, 0, k * 1.31 + x], visibleFrom: 1, cast: false, receive: false, renderOrder: 2 });
  }

  // ------------------------------------------------------------------ manholes
  const manholeMat = W.pbr({ map: D.manhole, normalMap: T.normalNoise }, { roughness: 0.64, metalness: 0.26, normalScale: 0.5, envMapIntensity: 0.3 });
  manholeMat.envMap = W.envMap; manholeMat.normalMap = T.asphalt.normalMap; manholeMat.normalScale.set(0.8, 0.8); manholeMat.needsUpdate = true;
  const manhole = (x, z, r, ry) => {
    const g = W.group(root, 'manhole'); g.position.set(x, 0, z); g.rotation.y = ry;
    W.add(g, new THREE.CylinderGeometry(r, r, 0.026, 28), manholeMat, { pos: [0, 0.013, 0], raw: 0x555a62, cast: false });
    W.add(g, new THREE.TorusGeometry(r + 0.012, 0.026, 8, 30), M.rust, { pos: [0, 0.012, 0], rot: [Math.PI / 2, 0, 0], raw: 0x5c5650, cast: false });
    for (let k = 0; k < 8; k++) { const a = k / 8 * Math.PI * 2 + 0.2; W.cyl(g, M.metalDark, 0.017, 0.017, 0.03, [Math.cos(a) * (r - 0.02), 0.02, Math.sin(a) * (r - 0.02)], { seg: 6, raw: 0x3f444c, cast: false }); }
    for (const dx of [-0.07, 0.07]) W.box(g, M.rubber, [0.028, 0.012, 0.07], [dx, 0.03, 0.02], { rot: [0, 0.4, 0], raw: 0x22262b, cast: false });
  };
  manhole(-0.12, -1.55, 0.44, 0.3); manhole(0.48, -6.25, 0.36, 1.1);

  // ------------------------------------------------------------------ curb joints, chips, drain inlets, extra grates
  for (let z = 2.2; z > -13.6; z -= 1.25) {
    for (const sx of [-1, 1]) {
      W.box(root, M.rubber, [0.445, 0.014, 0.022], [sx * 2.26, 0.092, z], { raw: 0x3a3e45, cast: false, receive: false });
      if (rnd() < 0.4) W.box(root, M.rust, [0.06 + rnd() * 0.05, 0.05, 0.05 + rnd() * 0.08], [sx * 2.225, 0.07, z + 0.3 + rnd() * 0.4], { raw: 0x55504c, cast: false });
    }
  }
  const grate = (sx, gz) => {
    W.box(root, M.metalDark, [0.30, 0.022, 0.52], [sx * 1.86, 0.014, gz], { raw: 0x3e434b, cast: false, receive: true });
    for (let k = 0; k < 5; k++) W.box(root, M.rubber, [0.24, 0.028, 0.035], [sx * 1.86, 0.02, gz - 0.18 + k * 0.09], { raw: 0x24272c, cast: false, receive: false });
    for (const dz of [-0.265, 0.265]) W.box(root, M.metal, [0.36, 0.026, 0.036], [sx * 1.86, 0.018, gz + dz], { raw: 0x5a6069, cast: false });
    for (const dx of [-0.168, 0.168]) W.box(root, M.metal, [0.036, 0.026, 0.57], [sx * 1.86 + dx, 0.018, gz], { raw: 0x5a6069, cast: false });
    W.box(root, M.rubber, [0.02, 0.078, 0.42], [sx * 2.034, 0.05, gz], { raw: 0x25282d, cast: false });
  };
  for (const gz of [-1.4, -3.4, -5.6, -8.2, -10.4]) for (const sx of [-1, 1]) grate(sx, gz);
  grate(1, -0.08); grate(-1, -12.0); grate(1, -12.0);

  // ------------------------------------------------------------------ bollards
  const bollard = (x, z) => {
    const g = W.group(root, 'bollard'); g.position.set(x, 0, z);
    W.cyl(g, M.paintYellow, 0.072, 0.082, 0.82, [0, 0.45, 0], { seg: 16, raw: 0x767b83 });
    W.sphere(g, M.paintYellow, 0.075, [0, 0.86, 0], { scale: [1, 0.72, 1], seg: 14, rings: 8, raw: 0x767b83 });
    W.cyl(g, M.rubber, 0.085, 0.095, 0.09, [0, 0.045, 0], { seg: 16, raw: 0x4a4f57 });
    W.cyl(g, M.paintWhite, 0.0755, 0.0765, 0.1, [0, 0.62, 0], { seg: 16, raw: 0x8a8f96, cast: false });
    W.cyl(g, M.rubber, 0.0745, 0.0755, 0.07, [0, 0.75, 0], { seg: 16, raw: 0x3f434a, cast: false });
    W.cyl(g, M.rust, 0.086, 0.09, 0.02, [0, 0.11, 0], { seg: 16, raw: 0x5c5650, cast: false });
    W.cyl(g, M.metal, 0.012, 0.012, 0.02, [0, 0.9, 0], { seg: 6, raw: 0x6a7079, cast: false });
    return g;
  };
  bollard(1.86, 0.42); bollard(1.86, -0.22); bollard(-1.86, -8.55); bollard(1.9, -9.05); bollard(-1.88, -10.9); bollard(1.88, -10.8);
  // stickers on bollards
  const stickMat = (tex) => new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.55, metalness: 0.05, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, envMapIntensity: 0.3 });
  const sticker = (tex, pos, rot, size = 0.12) => W.addStates(root, new THREE.PlaneGeometry(size, size), [null, stickMat(tex), stickMat(tex)], { pos, rot, visibleFrom: 1, cast: false, receive: false });
  sticker(D.stickers.k07, [1.86, 0.5, 0.42 + 0.083], [0, 0, 0], 0.11);
  sticker(D.stickers.round, [1.86, 0.5, -0.22 + 0.083], [0, 0, 0], 0.1);
  sticker(D.stickers.hazard, [1.88, 0.48, -10.8 + 0.083], [0, 0, 0], 0.12);

  // ------------------------------------------------------------------ bike rack + parked bicycle (right foreground)
  {
    const rack = W.group(root, 'bikeRack'); root.add(rack);
    for (const z of [-0.42, -1.02]) {
      for (const x of [1.56, 2.0]) {
        W.cyl(rack, M.steel, 0.026, 0.026, 0.8, [x, 0.41, z], { seg: 10, raw: 0x6a7079 });
        W.cyl(rack, M.rust, 0.07, 0.075, 0.028, [x, 0.02, z], { seg: 12, raw: 0x5a544e, cast: false });
      }
      W.cyl(rack, M.steel, 0.026, 0.026, 0.46, [1.78, 0.81, z], { rot: [0, 0, Math.PI / 2], seg: 10, raw: 0x6a7079 });
      for (const x of [1.56, 2.0]) W.sphere(rack, M.steel, 0.03, [x, 0.81, z], { seg: 10, rings: 6, raw: 0x6a7079, cast: false });
      // cross bar with chipped paint + U lock hanging
      W.cyl(rack, M.paintYellow, 0.018, 0.018, 0.46, [1.78, 0.55, z], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x807c6a, cast: false });
    }
    W.box(rack, M.metalDark, [0.16, 0.13, 0.05], [1.78, 0.5, -0.42], { rot: [0, 0.2, 0.1], raw: 0x3f444c, cast: false });
  }
  const tube = (parent, a, b, r, mat, raw = 0x6a7079, seg = 8) => {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), len = d.length();
    const m = W.cyl(parent, mat, r, r, len, [(A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2], { seg, raw });
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
    return m;
  };
  {
    const bk = W.group(root, 'bicycle'); bk.position.set(1.77, 0.0, -0.74); bk.rotation.set(0, 0.1, -0.13); root.add(bk);
    const FR = M.paintTeal, RAW = 0x5a7a80;
    for (const wz of [-0.52, 0.5]) {
      W.add(bk, new THREE.TorusGeometry(0.31, 0.028, 10, 26), M.rubber, { pos: [0, 0.33, wz], rot: [0, Math.PI / 2, 0], raw: 0x2c3036 });
      W.add(bk, new THREE.TorusGeometry(0.272, 0.012, 6, 26), M.steel, { pos: [0, 0.33, wz], rot: [0, Math.PI / 2, 0], raw: 0x6a7079, cast: false });
      W.cyl(bk, M.metalDark, 0.03, 0.03, 0.1, [0, 0.33, wz], { rot: [0, 0, Math.PI / 2], seg: 10, raw: 0x4a4f57, cast: false });
      for (let k = 0; k < 6; k++) W.box(bk, M.steel, [0.008, 0.53, 0.008], [0, 0.33, wz], { rot: [k * Math.PI / 6, 0, 0], raw: 0x666c75, cast: false });
    }
    const BB = [0, 0.31, -0.08], seat = [0, 0.88, -0.22], headT = [0, 0.94, 0.36], headB = [0, 0.72, 0.42];
    tube(bk, BB, [0, 0.33, -0.52], 0.02, FR, RAW); tube(bk, seat, [0, 0.33, -0.52], 0.018, FR, RAW);
    tube(bk, seat, headT, 0.022, FR, RAW); tube(bk, BB, headB, 0.024, FR, RAW); tube(bk, seat, [0, 0.99, -0.26], 0.016, M.steel, 0x6a7079);
    tube(bk, headT, [0, 1.05, 0.4], 0.016, M.steel, 0x6a7079);
    W.cyl(bk, M.steel, 0.013, 0.013, 0.48, [0, 1.05, 0.42], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x6a7079 });
    for (const sx of [-0.22, 0.22]) W.cyl(bk, M.rubber, 0.017, 0.017, 0.1, [sx, 1.05, 0.42], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x2c3036, cast: false });
    for (const sx of [-0.045, 0.045]) tube(bk, [sx, 0.72, 0.42], [sx, 0.33, 0.5], 0.014, FR, RAW, 6);
    W.box(bk, M.rubber2, [0.11, 0.045, 0.25], [0, 1.01, -0.28], { raw: 0x34383f });
    W.cyl(bk, M.metalDark, 0.085, 0.085, 0.016, [0.05, 0.31, -0.08], { rot: [0, 0, Math.PI / 2], seg: 14, raw: 0x4a4f57, cast: false });
    for (const sx of [-1, 1]) { W.box(bk, M.steel, [0.02, 0.18, 0.03], [sx * 0.08, 0.31 + sx * 0.05, -0.08], { rot: [0, 0, sx * 0.5], raw: 0x6a7079, cast: false }); W.box(bk, M.rubber, [0.09, 0.022, 0.06], [sx * 0.13, 0.31 + sx * 0.1, -0.08], { raw: 0x2c3036, cast: false }); }
    // chain guard, rear rack, front basket
    W.box(bk, M.paintTeal, [0.018, 0.07, 0.46], [0.07, 0.36, -0.3], { raw: RAW, cast: false });
    W.box(bk, M.metalDark, [0.16, 0.02, 0.34], [0, 0.76, -0.56], { raw: 0x4a4f57, cast: false });
    for (const sx of [-0.06, 0.06]) tube(bk, [sx, 0.76, -0.66], [sx, 0.34, -0.52], 0.01, M.metalDark, 0x4a4f57, 5);
    for (const [bx, by, bz, sx, sy, sz] of [[0, 0.86, 0.64, 0.28, 0.02, 0.24], [0, 0.99, 0.52, 0.28, 0.24, 0.016], [0, 0.99, 0.76, 0.28, 0.24, 0.016], [-0.14, 0.99, 0.64, 0.016, 0.24, 0.24], [0.14, 0.99, 0.64, 0.016, 0.24, 0.24]]) W.box(bk, M.metalDark, [sx, sy, sz], [bx, by, bz], { raw: 0x4a4f57, cast: false });
    W.box(bk, M.cardboard, [0.24, 0.16, 0.2], [0, 0.93, 0.64], { raw: 0x8a8275, cast: false });
    W.cyl(bk, M.metalDark, 0.014, 0.016, 0.3, [-0.16, 0.16, 0.08], { rot: [0, 0, 0.5], seg: 6, raw: 0x4a4f57, cast: false });
    // lock cable to the rack
    tube(bk, [0.05, 0.62, 0.22], [0.16, 0.62, 0.6], 0.014, M.rubber, 0x2c3036, 6);
  }

  // ------------------------------------------------------------------ tipped bin + lid + spill (right, by the shutter)
  {
    const bin = W.group(root, 'tippedBin'); bin.position.set(1.3, 0.25, -7.3); bin.rotation.set(0, 0.35, Math.PI / 2 - 0.06); root.add(bin);
    W.cyl(bin, M.rust, 0.23, 0.205, 0.64, [0, 0, 0], { seg: 20, raw: 0x5a544e });
    for (const yy of [-0.16, 0.14]) W.add(bin, new THREE.TorusGeometry(0.236, 0.012, 6, 22), M.rust, { pos: [0, yy, 0], rot: [Math.PI / 2, 0, 0], raw: 0x55504c, cast: false });
    W.add(bin, new THREE.TorusGeometry(0.232, 0.016, 6, 22), M.metalDark, { pos: [0, 0.32, 0], rot: [Math.PI / 2, 0, 0], raw: 0x444950, cast: false });
    W.cyl(bin, M.metalDark, 0.205, 0.205, 0.02, [0, -0.32, 0], { seg: 20, raw: 0x444950, cast: false });
    for (const sx of [-1, 1]) W.box(bin, M.metalDark, [0.03, 0.1, 0.16], [sx * 0.24, 0.1, 0], { raw: 0x444950, cast: false });
    // lid on the ground + handle
    const lid = W.group(root, 'binLid'); lid.position.set(0.92, 0.035, -7.08); lid.rotation.set(0.06, 0.5, 0.05); root.add(lid);
    W.cyl(lid, M.rust, 0.25, 0.25, 0.03, [0, 0, 0], { seg: 20, raw: 0x5a544e });
    W.box(lid, M.metalDark, [0.1, 0.035, 0.04], [0, 0.03, 0], { raw: 0x444950, cast: false });
    // spilled trash
    const canAt = (x, z, rot, c) => { W.cyl(root, c, 0.033, 0.033, 0.11, [x, 0.038, z], { rot: [Math.PI / 2, 0, rot], seg: 10, raw: 0x7a7f86, cast: false }); };
    canAt(0.92, -7.42, 0.7, M.paintRed); canAt(1.06, -7.66, 2.1, M.steel); canAt(0.78, -7.28, 1.4, M.paintTeal);
    W.sphere(root, M.paper, 0.055, [1.04, 0.06, -7.5], { scale: [1, 0.9, 1.1], seg: 8, rings: 6, raw: 0xa9a79f, cast: false });
    W.sphere(root, M.paper, 0.045, [0.86, 0.055, -7.56], { seg: 8, rings: 6, raw: 0xa9a79f, cast: false });
    W.box(root, M.cardboard, [0.26, 0.015, 0.2], [0.98, 0.018, -7.3], { rot: [0, 0.7, 0.05], raw: 0x8a8275, cast: false });
    W.cyl(root, M.glassSmudge, 0.034, 0.036, 0.2, [0.86, 0.045, -7.72], { rot: [Math.PI / 2, 0, 0.5], seg: 10, raw: 0x7d848d, cast: false });
    W.cyl(root, M.glassSmudge, 0.014, 0.02, 0.09, [0.75, 0.045, -7.66], { rot: [Math.PI / 2, 0, 0.5], seg: 8, raw: 0x7d848d, cast: false });
  }

  // ------------------------------------------------------------------ cardboard, styrofoam box, pallet scrap
  W.box(root, M.cardboard, [0.02, 0.92, 0.62], [1.99, 0.48, -8.55], { rot: [0.05, 0.02, 0.15], raw: 0x8a8275 });
  W.box(root, M.cardboard, [0.02, 0.74, 0.5], [1.94, 0.39, -8.32], { rot: [-0.08, -0.05, 0.2], raw: 0x847c70 });
  W.box(root, M.cardboard, [0.42, 0.3, 0.34], [0.95, 0.155, -6.08], { rot: [0, 0.32, 0], raw: 0x8a8275 });
  for (const [dx, dz, rz, ry] of [[-0.2, 0, 0.5, 0.32], [0.2, 0, -0.5, 0.32], [0, -0.16, 0.15, 0.32], [0, 0.16, 0.15, 0.3]]) W.box(root, M.cardboard, [0.24, 0.012, 0.16], [0.95 + Math.cos(ry) * dx - Math.sin(ry) * dz, 0.3 + (Math.abs(dz) > 0 ? 0.07 : 0.02) * (dz > 0 ? 1 : 0.3), -6.08 + Math.sin(ry) * dx + Math.cos(ry) * dz], { rot: [dz > 0 ? -0.9 : dz < 0 ? -1.2 : 0, ry, rz], raw: 0x8a8275, cast: false });
  W.box(root, M.paintWhite, [0.46, 0.2, 0.32], [0.68, 0.1, -6.02], { rot: [0, -0.24, 0], raw: 0x8e9092 });
  W.box(root, M.paintCream, [0.47, 0.025, 0.1], [0.68, 0.205, -6.02], { rot: [0, -0.24, 0], raw: 0x8a8b8c, cast: false });
  // stacked fish crates (slatted, with ice-blue liner)
  for (let k = 0; k < 2; k++) {
    const cx = 1.32, cy = 0.109 + k * 0.24, cz = -6.02 - k * 0.03, ry = 0.08 - k * 0.14;
    const c = W.group(root, 'fishCrate'); c.position.set(cx, cy, cz); c.rotation.y = ry; root.add(c);
    W.box(c, k ? M.paintYellow : M.paintTeal, [0.52, 0.2, 0.36], [0, 0.1, 0], { raw: 0x6b7079 });
    for (const sx of [-1, 1]) W.box(c, M.rubber2, [0.03, 0.03, 0.4], [sx * 0.235, 0.16, 0], { raw: 0x34383f, cast: false });
    W.box(c, M.rubber, [0.46, 0.022, 0.3], [0, 0.196, 0], { raw: 0x8a97a0, cast: false });
    W.box(c, M.rubber2, [0.2, 0.035, 0.02], [0, 0.11, 0.186], { raw: 0x2e3238, cast: false });
  }
  // leaning wooden pallet against the right wall
  {
    const p = W.group(root, 'pallet'); p.position.set(1.98, 0.42, -7.06); p.rotation.set(0, 0.04, 0.2); root.add(p);
    for (let k = 0; k < 5; k++) W.box(p, M.woodPlank, [0.022, 0.86, 0.104], [0, 0, -0.27 + k * 0.135], { raw: 0x7a6f60 });
    for (const yy of [-0.3, 0.0, 0.3]) W.box(p, M.woodPlank, [0.04, 0.07, 0.62], [-0.02, yy, 0], { raw: 0x74695b, cast: false });
    for (let k = 0; k < 4; k++) W.box(p, M.woodPlank, [0.05, 0.86, 0.07], [-0.035, 0, -0.24 + k * 0.16], { raw: 0x6c6255, cast: false, rot: [0, 0, 0] });
  }

  // ------------------------------------------------------------------ cables and hoses on the ground
  const groundTube = (pts, r, mat, raw = 0x30343b, seg = 26) => {
    const curve = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], p[1] ?? 0.02, p[2])));
    return W.add(root, new THREE.TubeGeometry(curve, seg, r, 6, false), mat, { raw, cast: false, receive: true });
  };
  // garden hose: tap on the left wall, coiled on the pavement
  W.cyl(root, M.metal, 0.024, 0.024, 0.12, [-1.99, 0.62, -5.52], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x5d636d, cast: false });
  W.cyl(root, M.paintRed, 0.034, 0.034, 0.025, [-1.92, 0.62, -5.52], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x7b5a48, cast: false });
  W.box(root, M.metal, [0.03, 0.11, 0.026], [-1.94, 0.7, -5.52], { raw: 0x62686f, cast: false });
  groundTube([[-1.94, 0.62, -5.52], [-1.92, 0.25, -5.5], [-1.9, 0.03, -5.44], [-1.72, 0.03, -5.6], [-1.44, 0.03, -5.56], [-1.3, 0.03, -5.36], [-1.46, 0.03, -5.19], [-1.68, 0.03, -5.26], [-1.64, 0.03, -5.42], [-1.44, 0.03, -5.4], [-1.3, 0.03, -5.5]], 0.022, M.paintRed, 0x7b5a48, 40);
  // black power leads: vending machine, arcade, stall counter, tipped bin, far left
  groundTube([[1.46, 0.04, -1.6], [1.3, 0.024, -1.85], [1.48, 0.024, -2.12], [1.8, 0.024, -2.36], [1.98, 0.05, -2.56], [2.01, 0.4, -2.6]], 0.011, M.rubber);
  groundTube([[2.02, 0.03, -2.64], [1.76, 0.024, -2.92], [1.61, 0.024, -3.42], [1.72, 0.024, -3.98], [1.94, 0.03, -4.36]], 0.009, M.rubber);
  groundTube([[-1.62, 0.06, -3.1], [-1.4, 0.024, -3.46], [-1.32, 0.024, -4.05], [-1.5, 0.024, -4.58], [-1.6, 0.05, -4.98]], 0.011, M.rubber);
  groundTube([[1.96, 0.04, -7.08], [1.62, 0.024, -7.02], [1.28, 0.024, -7.1], [1.06, 0.024, -7.36]], 0.012, M.rubber);
  groundTube([[-2.01, 0.04, -7.36], [-1.86, 0.024, -7.98], [-1.92, 0.024, -8.48], [-2.0, 0.04, -8.84]], 0.009, M.rubber);
  groundTube([[1.95, 0.03, -6.32], [1.6, 0.024, -6.42], [1.1, 0.024, -6.28], [0.72, 0.024, -6.46], [0.5, 0.06, -6.66]], 0.01, M.rubber);

  // ------------------------------------------------------------------ moss clumps and weeds in the joints
  const mossMat = new THREE.MeshStandardMaterial({ color: 0x2c4822, roughness: 1.0, normalMap: T.normalNoise, normalScale: new THREE.Vector2(0.9, 0.9), envMapIntensity: 0.15 });
  const mossSpots = [
    [-2.0, -3.36], [-2.01, -4.52], [-1.98, -6.62], [-2.0, -7.2], [-2.02, -8.2], [-2.0, -9.92], [-1.98, -10.6],
    [2.0, -1.62], [2.0, -2.42], [2.02, -6.36], [2.01, -7.34], [1.98, -8.88], [2.0, -9.96], [2.02, -11.4],
    [-1.72, -0.2], [2.24, -2.14], [-2.24, -5.65], [2.24, -7.25], [-1.25, -2.3], [0.95, -3.55], [-1.05, -6.5], [0.1, -8.3],
  ];
  mossSpots.forEach(([x, z], i) => {
    const r = 0.055 + (i % 4) * 0.02;
    W.add(root, new THREE.IcosahedronGeometry(r, 1), mossMat, { pos: [x, 0.022 + (i % 3) * 0.008, z], scale: [1.5, 0.42, 1.05], rot: [0, i * 1.3, 0], raw: 0x4c5a48, cast: false });
    if (i % 3 === 0) W.add(root, new THREE.ConeGeometry(0.022, 0.14, 4), M.green, { pos: [x + 0.03, 0.07, z + 0.02], rot: [0.1, i, 0.15], raw: 0x55665b, cast: false });
  });

  // ------------------------------------------------------------------ scattered litter
  const paperScrap = (x, z, w, d, r, y = 0.013, tex = null) => {
    if (tex) { const m = new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.85, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: THREE.DoubleSide }); W.addStates(root, new THREE.PlaneGeometry(w, d), [null, m, m], { pos: [x, y + 0.002, z], rot: [-Math.PI / 2, 0, r], visibleFrom: 1, cast: false, receive: false, renderOrder: 1 }); }
    W.plane(root, w, d, M.paper, [x, y, z], [-Math.PI / 2, 0, r], { raw: 0x9c9c99, cast: false, receive: true });
  };
  paperScrap(0.2, 0.55, 0.17, 0.24, 0.6, 0.013, D.flyers[0]);
  paperScrap(-0.45, -1.95, 0.15, 0.21, 1.9);
  paperScrap(0.62, -2.2, 0.14, 0.2, 0.3, 0.013, D.flyers[2]);
  paperScrap(-0.86, -3.45, 0.2, 0.27, 2.4);
  paperScrap(0.35, -5.35, 0.16, 0.22, 1.1, 0.013, D.flyers[3]);
  paperScrap(-0.25, -7.45, 0.17, 0.23, 0.8);
  paperScrap(1.02, -6.95, 0.14, 0.2, 2.9);
  paperScrap(0.1, -8.35, 0.15, 0.22, 1.5, 0.013, D.flyers[5]);
  // leaves near grates and puddles
  const leafMats = [new THREE.MeshStandardMaterial({ color: 0x4a4420, roughness: 0.9 }), new THREE.MeshStandardMaterial({ color: 0x3a2c18, roughness: 0.9 }), new THREE.MeshStandardMaterial({ color: 0x2e3d1f, roughness: 0.9 })];
  const leafSpots = [[1.7, -1.32], [1.62, -3.5], [-1.62, -5.66], [1.7, -5.6], [-1.72, -8.3], [1.66, -8.24], [0.45, -6.4], [-0.55, -2.62], [0.92, -3.4], [-1.02, -4.82], [0.3, -9.0], [1.7, -10.5], [-0.2, 1.1], [0.85, 0.15]];
  leafSpots.forEach(([x, z], i) => W.add(root, new THREE.IcosahedronGeometry(0.04 + (i % 3) * 0.012, 0), leafMats[i % 3], { pos: [x, 0.018, z], scale: [1.5, 0.14, 0.82], rot: [0, i * 1.7, 0.05], raw: 0x565b4a, cast: false }));
  // cigarette ends, caps and small plastic bits
  const buttMat = new THREE.MeshStandardMaterial({ color: 0xd8cfb8, roughness: 0.85 });
  for (let k = 0; k < 12; k++) { const x = [1.2, 1.4, -0.1, 0.8, 1.65, -0.6, 0.3, 1.5, -0.04, 1.3, 0.2, 0.9][k], z = [0.1, -0.28, -1.3, -1.62, -2.2, -2.7, -3.4, -4.1, -5.5, -6.1, -7.7, -8.7][k]; W.cyl(root, buttMat, 0.006, 0.006, 0.032, [x, 0.014, z], { rot: [Math.PI / 2, 0, k * 1.1], seg: 5, raw: 0xa5a39c, cast: false }); }
  const capCols = [M.paintRed, M.paintTeal, M.paintYellow, M.paintBlue, M.paintOrange, M.steel];
  [[1.42, -1.74], [1.36, -1.62], [1.5, -1.8], [-1.5, -6.5], [0.55, -6.72], [1.3, -7.15]].forEach(([x, z], i) => W.cyl(root, capCols[i % 6], 0.017, 0.017, 0.008, [x, 0.012, z], { seg: 10, raw: 0x7a7f86, cast: false }));
  // crushed cup, shards and a broken crate slat
  W.cyl(root, M.paper, 0.036, 0.028, 0.1, [0.15, 0.04, -3.2], { rot: [1.3, 0, 0.4], seg: 10, raw: 0xa9a79f, cast: false });
  W.box(root, M.woodPlank, [0.035, 0.02, 0.34], [-0.3, 0.018, -5.2], { rot: [0, 0.7, 0.03], raw: 0x7a6f60, cast: false });
  W.box(root, M.woodPlank, [0.035, 0.02, 0.22], [-0.48, 0.018, -5.05], { rot: [0, 1.5, 0.04], raw: 0x74695b, cast: false });
  [[0.7, -8.05], [0.62, -8.12], [-0.72, -2.1]].forEach(([x, z], i) => W.box(root, M.glassSmudge, [0.06, 0.01, 0.035], [x, 0.014, z], { rot: [0, i * 1.4, 0.06], raw: 0x8b959e, cast: false }));
}
