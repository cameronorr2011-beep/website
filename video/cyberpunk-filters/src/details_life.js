// Life and light motion: bulb strings, flickering lamps, a swinging shop sign, loose cables,
// fluttering paper, falling drips with splash rings, dust motes, steam vents, a far walker
// with an umbrella and blinking tower beacons.
import * as THREE from 'three';
import * as TD from './textures_detail.js';

export function buildLifeDetail(W, D, root) {
  const M = W.M, T = W.T;
  W.bulbList = W.bulbList || []; W.hangList = []; W.flutterList = [];
  const rnd = W.rnd;

  // ------------------------------------------------------------------ bulb strings across the alley
  const stringLight = (p0, p1, sag, n, col, buzz = 0.25, seed = 0) => {
    const a = new THREE.Vector3(...p0), b = new THREE.Vector3(...p1), pts = [];
    for (let i = 0; i <= 10; i++) { const u = i / 10, p = a.clone().lerp(b, u); p.y -= Math.sin(u * Math.PI) * sag; pts.push(p); }
    const curve = new THREE.CatmullRomCurve3(pts);
    W.add(root, new THREE.TubeGeometry(curve, 26, 0.011, 5, false), M.rubber, { raw: 0x2f333a, cast: false, receive: false });
    for (let k = 0; k < n; k++) {
      const u = (k + 0.5) / n, p = curve.getPoint(u), drop = 0.1 + ((k * 37 + seed * 11) % 5) * 0.022;
      W.cyl(root, M.rubber, 0.006, 0.006, drop, [p.x, p.y - drop / 2, p.z], { seg: 5, raw: 0x2c3036, cast: false });
      W.cyl(root, M.metalDark, 0.02, 0.024, 0.05, [p.x, p.y - drop - 0.02, p.z], { seg: 8, raw: 0x3f444c, cast: false });
      const dim = new THREE.MeshStandardMaterial({ color: 0x4a4438, roughness: 0.4, metalness: 0.15, emissive: new THREE.Color(col[0], col[1], col[2]).multiplyScalar(0.16) });
      const bright = new THREE.MeshBasicMaterial({ color: new THREE.Color(col[0] * 1.9, col[1] * 1.9, col[2] * 1.9), toneMapped: false, fog: false });
      W.addStates(root, new THREE.SphereGeometry(0.036, 12, 9), [W.rawMat(0x8a8f96), dim, bright], { pos: [p.x, p.y - drop - 0.075, p.z], scale: [1, 1.22, 1], cast: false, receive: false });
      W.bulbList.push({ mat: bright, base: 1.9, col, phase: k * 1.7 + seed, speed: 2.2 + (k % 3) * 1.3, buzz });
    }
  };
  stringLight([-2.04, 3.04, -3.1], [2.04, 3.28, -3.38], 0.36, 6, [1.0, 0.72, 0.42], 0.25, 1);
  stringLight([-2.04, 3.02, -4.72], [2.04, 3.36, -4.52], 0.44, 6, [1.0, 0.56, 0.42], 0.3, 2);
  stringLight([-2.04, 3.34, -5.92], [2.04, 3.06, -6.02], 0.38, 5, [0.6, 0.85, 1.0], 0.2, 3);

  // ------------------------------------------------------------------ swinging hanging sign at the arcade entrance (TOKENS · INSERT COIN)
  {
    W.cyl(root, M.metalDark, 0.022, 0.022, 0.7, [1.72, 2.54, -3.7], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x444950 });
    W.box(root, M.metalDark, [0.04, 0.3, 0.16], [2.045, 2.48, -3.7], { raw: 0x444950, cast: false });
    W.cyl(root, M.metalDark, 0.012, 0.012, 0.57, [1.795, 2.71, -3.72], { rot: [0, 0, 2.12], seg: 6, raw: 0x444950, cast: false });
    const piv = W.swing = new THREE.Group(); piv.position.set(1.5, 2.54, -3.7); root.add(piv);
    for (const dx of [-0.2, 0.2]) W.cyl(piv, M.metalDark, 0.006, 0.006, 0.24, [dx, -0.12, 0], { seg: 5, raw: 0x3a3f47, cast: false });
    W.box(piv, M.metalDark, [0.52, 0.36, 0.045], [0, -0.43, 0], { raw: 0x484d55 });
    W.box(piv, M.rust, [0.55, 0.03, 0.058], [0, -0.245, 0], { raw: 0x5a544e, cast: false });
    W.box(piv, M.rust, [0.55, 0.03, 0.058], [0, -0.615, 0], { raw: 0x5a544e, cast: false });
    const tex = D.ctex(TD.makePaintedSignCanvas({ text: 'TOKENS', sub: 'INSERT COIN', bg: '#12131d', ink: '#f4ecd8', accent: '#35e7ff', w: 384, h: 256, seed: 12, border: true }));
    const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.78, metalness: 0.05, envMapIntensity: 0.35 });
    for (const [ry, zz] of [[0, 0.031], [Math.PI, -0.031]]) W.addStates(piv, new THREE.PlaneGeometry(0.48, 0.32), [null, mat, mat], { pos: [0, -0.43, zz], rot: [0, ry, 0], visibleFrom: 1, cast: false, receive: false });
  }

  // ------------------------------------------------------------------ loose hanging cables with plugs
  const hangCable = (px, py, pz, len, plug = true, sway = 0.08) => {
    const g = new THREE.Group(); g.position.set(px, py, pz); root.add(g);
    W.cyl(g, M.rubber, 0.009, 0.009, len, [0, -len / 2, 0], { seg: 6, raw: 0x2c3036, cast: false });
    W.cyl(g, M.rubber, 0.022, 0.022, 0.03, [0, -0.02, 0], { seg: 8, raw: 0x2c3036, cast: false });
    if (plug) { W.box(g, M.rubber2, [0.05, 0.09, 0.035], [0, -len - 0.04, 0], { raw: 0x30343b, cast: false }); W.box(g, M.steel, [0.012, 0.03, 0.03], [-0.02, -len - 0.09, 0], { raw: 0x747a82, cast: false }); }
    W.hangList.push({ g, phase: W.hangList.length * 1.9 + 0.5, sway });
  };
  hangCable(2.02, 2.44, -5.93, 0.62, true, 0.09);
  hangCable(-1.09, 2.63, -4.95, 0.48, true, 0.075);
  hangCable(-1.5, 2.62, -6.25, 0.4, false, 0.07);
  hangCable(1.96, 3.3, -6.35, 0.72, true, 0.06);

  // ------------------------------------------------------------------ fluttering flyers on the wet ground
  const flutterMat = (tex) => new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.85, side: THREE.DoubleSide, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const addFlutter = (fi, x, z, w, h, phase) => {
    W.box(root, M.paper, [w, 0.008, h], [x, 0.012, z], { raw: 0x9c9c99, cast: false, receive: true });
    const m = flutterMat(D.flyers[fi]);
    const p = W.addStates(root, new THREE.PlaneGeometry(w, h, 3, 2), [null, m, m], { pos: [x, 0.03, z], rot: [-Math.PI / 2 + 0.04, 0, 0], visibleFrom: 1, cast: false, receive: false, renderOrder: 1 });
    W.flutterList.push({ p, x, z, phase });
  };
  addFlutter(0, 0.92, -2.05, 0.24, 0.32, 0.3); addFlutter(1, -0.62, -4.35, 0.22, 0.3, 2.2);
  addFlutter(4, 0.8, -7.85, 0.23, 0.31, 4.0); addFlutter(2, -0.15, 1.45, 0.24, 0.32, 5.1);

  // ------------------------------------------------------------------ dripping water + splash rings
  const dropMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.55, 0.72, 0.9), transparent: true, opacity: 0.72, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false });
  const dropGeo = new THREE.SphereGeometry(0.013, 6, 5);
  const ringGeo = new THREE.PlaneGeometry(1, 1); ringGeo.rotateX(-Math.PI / 2);
  const drips = [];
  const addDrip = (x, y, z, lx, lz, period, phase, size = 0.36, fall = 0.5) => {
    const drop = new THREE.Mesh(dropGeo, dropMat); drop.renderOrder = 15; root.add(drop);
    const rmat = new THREE.MeshBasicMaterial({ map: D.ring, color: new THREE.Color(0.62, 0.8, 1.0), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false });
    const ring = new THREE.Mesh(ringGeo, rmat); ring.position.set(lx, 0.026, lz); ring.scale.setScalar(0.05); ring.renderOrder = 3; root.add(ring);
    drips.push({ drop, ring, rmat, x, y, z, lx, lz, period, phase, size, fall });
  };
  addDrip(-1.7, 3.34, -3.74, -1.62, -3.72, 2.9, 0.0, 0.34);
  addDrip(-1.9, 3.86, -6.72, -1.82, -6.7, 3.4, 1.1, 0.36);
  addDrip(1.68, 3.7, -5.2, 1.58, -5.14, 2.6, 0.5, 0.32);
  addDrip(-1.09, 2.6, -2.95, -1.0, -3.02, 2.2, 0.8, 0.3, 0.46);
  addDrip(-1.09, 2.6, -4.7, -1.04, -4.76, 2.5, 1.7, 0.3, 0.46);
  addDrip(-1.93, 1.5, -5.68, -1.74, -5.5, 2.1, 0.3, 0.3, 0.35);
  addDrip(1.92, 2.16, -8.42, 1.84, -8.4, 3.1, 2.0, 0.36);
  addDrip(1.92, 0.62, -0.62, 1.8, -0.52, 2.3, 1.4, 0.3, 0.2);
  addDrip(-1.92, 2.4, -10.86, -1.84, -10.8, 3.8, 0.7, 0.34, 0.44);
  [[0.42, 0.35, 1.1], [-0.42, -2.55, 0.9], [0.55, -6.3, 0.85], [-0.72, -0.85, 1.0], [0.82, -3.25, 0.95], [0.25, -8.9, 1.0], [1.58, -5.14, 1.2], [-1.0, -3.02, 1.15], [-1.72, -5.48, 1.3]]
    .forEach(([x, z, per], i) => addDrip(x + 0.12 * Math.sin(i * 2.1), 1.25, z + 0.1 * Math.cos(i * 1.7), x + 0.12 * Math.sin(i * 2.1), z + 0.1 * Math.cos(i * 1.7), per, i * 0.37, 0.22 + (i % 3) * 0.08, 0.34));

  // ------------------------------------------------------------------ dust motes in the light shafts
  const N_DUST = 320, dpos = new Float32Array(N_DUST * 3), dseed = new Float32Array(N_DUST * 3);
  for (let i = 0; i < N_DUST; i++) {
    dpos[i * 3] = (rnd() - 0.5) * 3.8; dpos[i * 3 + 1] = 0.25 + rnd() * 4.2; dpos[i * 3 + 2] = 1.2 - rnd() * 11.0;
    dseed[i * 3] = rnd(); dseed[i * 3 + 1] = rnd(); dseed[i * 3 + 2] = rnd();
  }
  const dgeo = new THREE.BufferGeometry();
  dgeo.setAttribute('position', new THREE.BufferAttribute(dpos, 3)); dgeo.setAttribute('aSeed', new THREE.BufferAttribute(dseed, 3));
  const dustMat = new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 } },
    vertexShader: `uniform float uTime; attribute vec3 aSeed; varying float vA; varying vec3 vC;
      void main(){
        vec3 p = position; float ph = aSeed.x * 6.283;
        p.x += sin(uTime * (0.16 + aSeed.y * 0.22) + ph) * (0.22 + aSeed.z * 0.3);
        p.y += sin(uTime * (0.11 + aSeed.z * 0.16) + ph * 2.0) * 0.32 + sin(uTime * 0.05 + ph) * 0.2;
        p.z += cos(uTime * (0.13 + aSeed.x * 0.18) + ph) * 0.3;
        vec4 mv = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mv;
        float tw = 0.5 + 0.5 * sin(uTime * (1.2 + aSeed.y * 2.2) + ph * 3.0);
        vA = (0.35 + 0.65 * tw) * (0.35 + 0.65 * aSeed.z);
        vC = mix(vec3(1.0, 0.72, 0.42), vec3(0.5, 0.82, 1.0), step(0.52, aSeed.x));
        gl_PointSize = clamp((2.6 + aSeed.y * 4.4) * (4.2 / max(1.0, -mv.z)), 1.0, 9.0);
      }`,
    fragmentShader: `precision highp float; varying float vA; varying vec3 vC;
      void main(){ vec2 c = gl_PointCoord - 0.5; float d = dot(c, c) * 4.0; float a = max(0.0, 1.0 - d); a = a * a * vA * 0.85; gl_FragColor = vec4(vC * a * 1.6, a); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, fog: false,
  });
  const dust = new THREE.Points(dgeo, dustMat); dust.frustumCulled = false; dust.renderOrder = 16; dust.visible = false; root.add(dust);

  // ------------------------------------------------------------------ low steam: manhole, gutter grates (curl, Fix 05)
  const steam = W.groups.detailSteam = W.group(root, 'detailSteam'); steam.userData.hideInReflection = true;
  const steamDefs = [
    { x: -0.42, y: 0.05, z: -1.46, h: 1.55, drift: -0.45, spread: 0.2, size: 0.62, op: 0.105, n: 13, col: 0xbfd4e8 },
    { x: 1.82, y: 0.05, z: -3.42, h: 1.35, drift: -0.35, spread: 0.18, size: 0.52, op: 0.09, n: 9, col: 0xd8c8e8 },
    { x: 1.84, y: 0.06, z: -5.62, h: 1.25, drift: -0.3, spread: 0.16, size: 0.48, op: 0.085, n: 8, col: 0xc8d8f0 },
  ];
  const steamSprites = [];
  for (const e of steamDefs) {
    for (let i = 0; i < e.n; i++) {
      const mat = new THREE.SpriteMaterial({ map: i % 2 ? T.mist : T.mist2, color: e.col, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, fog: false });
      const sp = new THREE.Sprite(mat); sp.renderOrder = 9; steam.add(sp);
      steamSprites.push({ sp, mat, e, phase: i / e.n + rnd() * 0.04, speed: 0.11 + rnd() * 0.05, ox: (rnd() - 0.5) * e.spread, oz: (rnd() - 0.5) * e.spread, rot: rnd() * 6.28, rotS: (rnd() - 0.5) * 0.7 });
    }
  }

  // ------------------------------------------------------------------ far walker with an umbrella (passes in and out of the neon + puddle reflections)
  const walker = W.group(root, 'walker');
  const sil = new THREE.MeshStandardMaterial({ color: 0x0b0e16, roughness: 0.85, metalness: 0.0, envMapIntensity: 0.2 });
  W.cyl(walker, sil, 0.16, 0.21, 0.86, [0, 1.05, 0], { seg: 12, raw: 0x4a4f57 });
  W.sphere(walker, sil, 0.115, [0, 1.62, 0], { seg: 12, rings: 8, raw: 0x4a4f57 });
  for (const sx of [-0.08, 0.08]) W.cyl(walker, sil, 0.055, 0.065, 0.66, [sx, 0.33, 0], { seg: 8, raw: 0x444950 });
  W.cyl(walker, M.metalDark, 0.012, 0.012, 1.0, [0.17, 1.46, 0], { rot: [0, 0, 0.14], seg: 6, raw: 0x3a3f47, cast: false });
  W.add(walker, new THREE.ConeGeometry(0.52, 0.22, 14, 1, true), M.tarp, { pos: [0.25, 1.97, 0], rot: [0, 0, 0.1], raw: 0x50556b, cast: false });
  walker.position.set(-0.8, 0, -10.35);

  // ------------------------------------------------------------------ blinking beacons on the towers
  const anList = [];
  const beacon = (x, y, z, col) => {
    const dim = new THREE.MeshStandardMaterial({ color: 0x2a2c32, roughness: 0.5, emissive: new THREE.Color(col[0], col[1], col[2]).multiplyScalar(0.12) });
    const mat = new THREE.MeshBasicMaterial({ color: new THREE.Color(col[0] * 2.4, col[1] * 2.4, col[2] * 2.4), toneMapped: false, fog: false });
    W.addStates(root, new THREE.SphereGeometry(0.11, 8, 6), [W.rawMat(0x555a63), dim, mat], { pos: [x, y, z], cast: false, receive: false });
    anList.push({ mat, base: 2.4, col, phase: anList.length * 1.9, speed: 1.1 + anList.length * 0.23 });
  };
  beacon(-5.6, 20.6, -23, [1.0, 0.15, 0.12]); beacon(-1.9, 28.7, -31, [1.0, 0.15, 0.12]); beacon(1.8, 25.0, -27, [1.0, 0.6, 0.15]); beacon(0.1, 34.6, -40, [0.3, 0.85, 1.0]);

  // ------------------------------------------------------------------ per-frame animation
  W.detailAnim.push((t, stage) => {
    // lamps and bulbs: gentle breathing + occasional buzz dip
    const flick = (b, k0 = 1) => {
      let k = 0.9 + 0.08 * Math.sin(t * b.speed + b.phase) + 0.035 * Math.sin(t * b.speed * 3.1 + b.phase * 2.0);
      if (b.buzz > 0) { const ph = (t * b.buzz + b.phase * 0.13) % 1.0; if (ph < 0.05) k *= 0.58 + 0.26 * Math.sin(t * 82 + b.phase); else if (ph < 0.08) k *= 0.9; }
      k *= k0; b.mat.color.setRGB(b.base * k * b.col[0], b.base * k * b.col[1], b.base * k * b.col[2]);
      return k;
    };
    for (const b of W.bulbList) flick(b);
    for (const l of W.lampList) { const k = flick(l); l.halo.material.opacity = l.haloOp * Math.min(1.3, 0.55 + 0.4 * k); }
    for (const g of W.wallGlowList) g.visible = stage >= 3;
    steam.visible = stage >= 5; dust.visible = stage >= 5; dustMat.uniforms.uTime.value = t;
    // swing + hanging cables
    W.swing.rotation.z = Math.sin(t * 1.3) * 0.085 + Math.sin(t * 2.2 + 0.5) * 0.03;
    W.swing.rotation.x = Math.sin(t * 0.9 + 1.0) * 0.035;
    for (const h of W.hangList) { h.g.rotation.z = Math.sin(t * 1.55 + h.phase) * h.sway + Math.sin(t * 2.7 + h.phase * 2) * h.sway * 0.35; h.g.rotation.x = Math.sin(t * 1.1 + h.phase * 1.4) * h.sway * 0.7; }
    // fluttering flyers lift on gusts and settle
    for (const f of W.flutterList) {
      const lift = Math.pow(Math.max(0, Math.sin(t * 2.1 + f.phase)), 3);
      f.p.position.y = 0.036 + lift * 0.13 + 0.015 * Math.sin(t * 3.1 + f.phase);
      f.p.position.x = f.x + lift * 0.06 * Math.sin(t * 1.7 + f.phase);
      f.p.rotation.x = -Math.PI / 2 + 0.05 + lift * (0.55 + 0.32 * Math.sin(t * 4.6 + f.phase));
      f.p.rotation.z = 0.4 * Math.sin(t * 1.4 + f.phase) * lift;
    }
    // drips
    const dk = stage >= 3 ? 1.0 : 0.72;
    dropMat.color.setRGB(0.62 * dk, 0.8 * dk, 1.0 * dk); dropMat.opacity = stage >= 3 ? 0.76 : 0.5;
    for (const d of drips) {
      const age = (((t / d.period + d.phase / d.period) % 1) + 1) % 1;
      if (age < d.fall) {
        const u = age / d.fall;
        d.drop.visible = true; d.drop.position.set(d.x, d.y + (0.026 - d.y) * u * u, d.z); d.drop.scale.set(1, 1.2 + u * 2.4, 1);
        d.ring.visible = false;
      } else {
        d.drop.visible = false;
        const s = (age - d.fall) / (1 - d.fall);
        d.ring.visible = true; d.ring.scale.setScalar(d.size * (0.25 + s * 1.0)); d.rmat.opacity = Math.pow(1 - s, 1.6) * 0.85 * (stage >= 6 ? 1 : 0.7);
      }
    }
    // curl steam
    for (const s of steamSprites) {
      const age = (((t * s.speed + s.phase) % 1) + 1) % 1, e = s.e;
      s.sp.position.set(e.x + s.ox + e.drift * Math.pow(age, 1.7) + Math.sin(age * 7.0 + s.phase * 20) * 0.11 * age, e.y + age * e.h, e.z + s.oz + Math.cos(age * 5.6 + s.phase * 13) * 0.12 * age);
      const sc = e.size * (0.3 + age * 1.55); s.sp.scale.set(sc, sc, 1);
      s.mat.rotation = s.rot + age * s.rotS;
      s.mat.opacity = e.op * Math.pow(Math.sin(Math.PI * Math.min(1, age * 1.03)), 1.25);
    }
    // far walker drifts across the end of the alley
    walker.position.x = Math.sin(t * 0.16 + 0.4) * 1.25;
    walker.position.y = Math.abs(Math.sin(t * 5.2)) * 0.035;
    walker.rotation.z = Math.sin(t * 5.2) * 0.02;
    walker.rotation.y = Math.cos(t * 0.16 + 0.4) > 0 ? 0.22 : -0.22;
    // beacons blink with a slow pulse
    for (const b of anList) {
      const k = 0.12 + 0.88 * Math.pow(Math.max(0, Math.sin(t * b.speed + b.phase)), 4);
      b.mat.color.setRGB(b.base * k * b.col[0], b.base * k * b.col[1], b.base * k * b.col[2]);
    }
  });
}
