// Atmosphere & weather: holographic koi, volumetric light cones, mist, steam,
// GPU rain streaks, puddle ripples and far transit pods.
import * as THREE from 'three';
import * as TX from './textures.js';

export function buildEffects(W) {
  const T = W.T, M = W.M;
  const root = W.scene;
  W.fog = new THREE.FogExp2(0x0a162c, 0.0225);

  // ============================================================ HOLOGRAPHIC KOI (Fix 02)
  const holoMat = new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 }, uA: { value: new THREE.Color(0.15, 0.85, 1.0) }, uB: { value: new THREE.Color(1.0, 0.2, 0.62) }, uSeed: { value: 0.0 } },
    vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){ vUv = uv; vec4 wp = modelMatrix * vec4(position,1.0); vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - wp.xyz); gl_Position = projectionMatrix * viewMatrix * wp; }`,
    fragmentShader: `precision highp float; varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      uniform float uTime; uniform vec3 uA; uniform vec3 uB; uniform float uSeed;
      void main(){
        float fres = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 1.2);
        float scan = 0.62 + 0.38 * sin(vUv.y * 190.0 + uTime * 5.0);
        float flow = 0.5 + 0.5 * sin(vUv.x * 18.0 - uTime * 2.2 + uSeed);
        vec3 col = mix(uA, uB, clamp(vUv.x * 1.15 - 0.1 + 0.2 * sin(uTime * 0.7 + uSeed), 0.0, 1.0));
        float glitch = step(0.965, fract(sin(floor(vUv.y * 46.0) * 91.7 + uTime * 0.8) * 43758.5));
        float band = smoothstep(0.0, 0.08, abs(fract(vUv.y * 1.6 + uTime * 0.05) - 0.5));
        float         alpha = (0.22 + fres * 0.78) * scan * (0.75 + 0.25 * flow) * mix(0.35, 1.0, band);
        alpha *= mix(1.0, 0.25, glitch);
        gl_FragColor = vec4(col * (0.62 + fres * 0.95) * alpha, alpha * 0.8);
      }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false,
  });

  const koi = (scale, seed) => {
    const g = new THREE.Group();
    const add = (geom, pos, rot, sc) => { const m = new THREE.Mesh(geom, holoMat); m.position.set(...pos); if (rot) m.rotation.set(...rot); if (sc) m.scale.set(...sc); g.add(m); return m; };
    add(new THREE.SphereGeometry(1, 22, 14), [0, 0, 0], null, [1.35, 0.44, 0.25]);                  // body
    add(new THREE.ConeGeometry(0.46, 0.95, 5), [-1.72, 0.0, 0], [0, 0, Math.PI / 2], [1, 1, 0.12]);  // tail
    add(new THREE.ConeGeometry(0.3, 0.75, 4), [-1.42, 0.34, 0], [0, 0, 0.95], [1, 1, 0.1]);         // upper tail lobe
    add(new THREE.ConeGeometry(0.3, 0.72, 4), [-1.42, -0.34, 0], [0, 0, -0.95], [1, 1, 0.1]);       // lower tail lobe
    add(new THREE.ConeGeometry(0.3, 0.72, 4), [0.05, 0.06, 0], [0, 0, 0.1], [1.7, 0.62, 0.08]);    // dorsal fin (flattened)
    add(new THREE.ConeGeometry(0.26, 0.62, 4), [0.35, -0.26, 0.05], [0, 0, 2.1], [1, 1, 0.1]);       // pectoral
    add(new THREE.ConeGeometry(0.24, 0.6, 4), [0.35, -0.24, -0.05], [0, 0, -2.1], [1, 1, 0.1]);
    add(new THREE.SphereGeometry(0.07, 8, 6), [0.98, 0.14, 0.19], null, [1, 1, 0.5]);               // eye hint
    g.scale.setScalar(scale); g.userData.seed = seed;
    return g;
  };
  const holo = W.groups.holo = W.group(root, 'holoFish');
  const koi1 = koi(0.78, 0.0); const koi2 = koi(0.48, 2.1); const koi3 = koi(0.36, 4.3);
  holo.add(koi1, koi2, koi3);

  // ============================================================ VOLUMETRIC LIGHT CONES + MIST (Fix 05)
  const vol = W.groups.vol = W.group(root, 'volumetrics'); vol.userData.hideInReflection = true;
  const coneMat = (color, opacity, seed) => new THREE.ShaderMaterial({
    uniforms: { uColor: { value: new THREE.Color(...color) }, uOpacity: { value: opacity }, uTime: { value: 0 }, uSeed: { value: seed } },
    vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){ vUv = uv; vec4 wp = modelMatrix * vec4(position,1.0); vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - wp.xyz); gl_Position = projectionMatrix * viewMatrix * wp; }`,
    fragmentShader: `precision highp float; varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      uniform vec3 uColor; uniform float uOpacity; uniform float uTime; uniform float uSeed;
      void main(){
        float rim = pow(abs(dot(normalize(vN), normalize(vV))), 1.55);
        float along = smoothstep(0.0, 0.24, vUv.y) * smoothstep(1.0, 0.7, vUv.y);
        float n1 = 0.62 + 0.38 * sin(vUv.x * 42.0 + vUv.y * 8.0 + uTime * 0.55 + uSeed);
        float n2 = 0.68 + 0.32 * sin(vUv.x * 19.0 - uTime * 0.31 + vUv.y * 15.0 + uSeed * 2.3);
        float dust = pow(max(0.0, sin(vUv.x * 120.0 + uTime * 1.1 + uSeed) * sin(vUv.y * 80.0 - uTime * 0.8)), 8.0);
        float a = rim * along * n1 * n2 * (0.78 + 0.6 * dust) * uOpacity;
        gl_FragColor = vec4(uColor * a * 1.0, a);
      }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false, fog: false,
  });
  const addCone = (from, to, radius, color, opacity, seed = 0) => {
    const A = new THREE.Vector3(...from), B = new THREE.Vector3(...to);
    const dir = B.clone().sub(A), len = dir.length();
    const geo = new THREE.ConeGeometry(radius, len, 28, 8, true); geo.translate(0, -len / 2, 0);
    const mat = coneMat(color, opacity, seed);
    const m = new THREE.Mesh(geo, mat); m.position.copy(A); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir.normalize());
    m.renderOrder = 8; vol.add(m); return m;
  };
  // street-lamp fixtures (physical arms + HDR lenses that appear with neon)
  const emitLens = (col) => [W.rawMat(0x545a63), new THREE.MeshStandardMaterial({ color: 0x22252c, roughness: 0.4, metalness: 0.3 }), new THREE.MeshBasicMaterial({ color: new THREE.Color(col[0] * 2.8, col[1] * 2.8, col[2] * 2.8), toneMapped: false, fog: false })];
  W.cyl(root, M.metalDark, 0.04, 0.045, 0.62, [-1.64, 5.58, -4.3], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x4c5159 });
  W.box(root, M.metalDark, [0.42, 0.09, 0.26], [-1.32, 5.54, -4.3], { raw: 0x484d55 });
  W.addStates(root, new THREE.BoxGeometry(0.34, 0.03, 0.2), emitLens([0.25, 0.82, 1.0]), { pos: [-1.32, 5.485, -4.3], cast: false, receive: false, visibleFrom: 2 });
  W.cyl(root, M.metalDark, 0.04, 0.045, 0.62, [1.64, 6.05, -6.7], { rot: [0, 0, Math.PI / 2], seg: 8, raw: 0x4c5159 });
  W.box(root, M.metalDark, [0.42, 0.09, 0.26], [1.32, 6.01, -6.7], { raw: 0x484d55 });
  W.addStates(root, new THREE.BoxGeometry(0.34, 0.03, 0.2), emitLens([1.0, 0.74, 0.42]), { pos: [1.32, 5.955, -6.7], cast: false, receive: false, visibleFrom: 2 });

  // six soft god-ray cones
  W.cones = [
    addCone([-1.32, 5.48, -4.3], [-0.6, 0.15, -3.4], 1.35, [0.22, 0.75, 1.0], 0.26, 0.3),
    addCone([-1.20, 2.62, -3.4], [-0.55, 0.12, -3.3], 1.25, [1.0, 0.46, 0.16], 0.22, 1.7),
    addCone([1.62, 2.52, -4.35], [0.55, 0.12, -3.7], 1.35, [1.0, 0.16, 0.52], 0.19, 3.1),
    addCone([0.1, 6.35, -7.1], [-0.05, 0.1, -4.6], 1.7, [0.42, 0.56, 1.0], 0.17, 4.4),
    addCone([0.0, 5.0, -10.25], [0.0, 0.15, -8.2], 2.0, [0.55, 0.3, 1.0], 0.18, 5.2),
    addCone([1.32, 5.95, -6.7], [0.45, 0.2, -5.6], 1.45, [1.0, 0.62, 0.3], 0.14, 2.4),
  ];

  // drifting mist cards
  const mists = [];
  const mistDefs = [
    [0.1, 1.1, -5.6, 4.8, 2.0, [0.34, 0.55, 0.95], 0.10], [-1.0, 2.3, -7.4, 4.2, 2.2, [0.75, 0.35, 0.9], 0.085],
    [0.9, 3.0, -8.6, 4.4, 2.4, [0.25, 0.75, 0.95], 0.075], [0.2, 1.5, -9.8, 5.0, 2.2, [0.95, 0.45, 0.65], 0.06],
    [-0.4, 3.8, -6.2, 4.0, 1.8, [0.6, 0.6, 1.0], 0.05],
  ];
  mistDefs.forEach(([x, y, z, w, h, col, op], i) => {
    const mat = new THREE.MeshBasicMaterial({ map: i % 2 ? T.mist2 : T.mist, color: new THREE.Color(...col), transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(x, y, z); m.renderOrder = 7; vol.add(m);
    mists.push({ m, x, y, z, phase: i * 1.7, op, speed: 0.05 + 0.015 * i });
  });

  // ============================================================ STEAM (Fix 05)
  const steam = W.groups.steam = W.group(root, 'steam'); steam.userData.hideInReflection = true;
  const ventMat = [W.rawMat(0x4c5159), new THREE.MeshStandardMaterial({ color: 0x20242c, roughness: 0.55, metalness: 0.5 }), new THREE.MeshStandardMaterial({ color: 0x20242c, roughness: 0.55, metalness: 0.5 })];
  // two floor vents + physical grille
  const addVent = (x, z) => {
    W.box(root, M.metalDark, [0.42, 0.04, 0.6], [x, 0.022, z], { raw: 0x4c5159, cast: false });
    for (let k = 0; k < 5; k++) W.box(root, M.rubber, [0.34, 0.045, 0.035], [x, 0.03, z - 0.2 + k * 0.1], { raw: 0x2e3238, cast: false });
  };
  addVent(-1.55, -5.95); addVent(1.42, -6.55);
  const steamEmitters = [
    { x: -1.55, y: 0.12, z: -5.95, h: 2.7, drift: 0.7, spread: 0.22, size: 0.98, op: 0.25, n: 18, col: 0xbfd4e8 },
    { x: 1.42, y: 0.12, z: -6.55, h: 2.5, drift: -0.55, spread: 0.2, size: 0.92, op: 0.22, n: 16, col: 0xd8c8e8 },
    { x: -1.82, y: 1.12, z: -3.72, h: 0.85, drift: 0.18, spread: 0.12, size: 0.34, op: 0.2, n: 10, col: 0xffe0bc }, // bowl steam
  ];
  const steamSprites = [];
  const rndS = TX.mulberry32(7151);
  for (const e of steamEmitters) {
    for (let i = 0; i < e.n; i++) {
      const mat = new THREE.SpriteMaterial({ map: i % 2 ? T.mist : T.mist2, color: e.col, transparent: true, opacity: 0.0, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, fog: false });
      const sp = new THREE.Sprite(mat); sp.renderOrder = 9; steam.add(sp);
      steamSprites.push({ sp, mat, e, phase: i / e.n + rndS() * 0.04, speed: 0.095 + rndS() * 0.045, ox: (rndS() - 0.5) * e.spread, oz: (rndS() - 0.5) * e.spread, rot: rndS() * 6.28, rotS: (rndS() - 0.5) * 0.5 });
    }
  }

  // ============================================================ RAIN (Fix 06) — billboarded quads, GPU animated
  const rainGroup = W.groups.rain = W.group(root, 'rain'); rainGroup.userData.hideInReflection = true;
  const N_RAIN = 1500;
  const rg = new THREE.BufferGeometry();
  const pos = new Float32Array(N_RAIN * 4 * 3), data = new Float32Array(N_RAIN * 4 * 4), cy = new Float32Array(N_RAIN * 4), col = new Float32Array(N_RAIN * 4 * 3), idx = [];
  const rndR = TX.mulberry32(90210);
  const palette = [[0.58, 0.8, 1.0], [0.42, 0.88, 1.0], [0.72, 0.86, 1.0], [1.0, 0.42, 0.68], [1.0, 0.66, 0.38]];
  for (let i = 0; i < N_RAIN; i++) {
    const x = (rndR() - 0.5) * 6.6, y = rndR() * 13.0, z = -13.2 + rndR() * 17.4;
    const speed = 9.5 + rndR() * 5.2, len = 0.24 + rndR() * 0.30, width = 0.0035 + rndR() * 0.0045;
    const c = palette[rndR() < 0.8 ? Math.floor(rndR() * 3) : 3 + Math.floor(rndR() * 2)];
    const bright = 0.55 + rndR() * 0.45;
    for (let k = 0; k < 4; k++) {
      const v = i * 4 + k, cx = (k === 1 || k === 2) ? 1 : -1, cyv = (k >= 2) ? 1 : 0;
      pos[v * 3] = x; pos[v * 3 + 1] = y; pos[v * 3 + 2] = z;
      data[v * 4] = speed; data[v * 4 + 1] = len; data[v * 4 + 2] = width; data[v * 4 + 3] = cx;
      cy[v] = cyv; col[v * 3] = c[0] * bright; col[v * 3 + 1] = c[1] * bright; col[v * 3 + 2] = c[2] * bright;
    }
    idx.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3);
  }
  rg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  rg.setAttribute('aData', new THREE.BufferAttribute(data, 4));
  rg.setAttribute('aCy', new THREE.BufferAttribute(cy, 1));
  rg.setAttribute('aColor', new THREE.BufferAttribute(col, 3));
  rg.setIndex(idx);
  const rainMat = new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 }, uIntensity: { value: 1.0 } },
    vertexShader: `uniform float uTime; attribute vec4 aData; attribute float aCy; attribute vec3 aColor;
      varying vec2 vUv; varying vec3 vCol; varying float vFade;
      void main(){
        float span = 13.2; float y = mod(position.y - uTime * aData.x, span);
        vec3 center = vec3(position.x - y * 0.115, y - 0.25, position.z);
        vec4 vc = viewMatrix * vec4(center, 1.0);
        vc.x += aData.w * aData.z + aCy * 0.045;
        vc.y += aCy * aData.y;
        gl_Position = projectionMatrix * vc;
        vUv = vec2(aData.w, aCy); vCol = aColor;
        float dist = -vc.z;
        vFade = smoothstep(0.35, 1.3, dist) * (1.0 - smoothstep(17.0, 27.0, dist)) * smoothstep(0.0, 0.9, y) * (1.0 - smoothstep(11.2, 13.0, y));
      }`,
    fragmentShader: `precision highp float; varying vec2 vUv; varying vec3 vCol; varying float vFade; uniform float uIntensity;
      void main(){
        float sx = 1.0 - abs(vUv.x);
        float sy = smoothstep(0.0, 0.28, vUv.y) * (1.0 - smoothstep(0.62, 1.0, vUv.y));
        float a = sx * sx * sy * vFade * uIntensity;
        gl_FragColor = vec4(vCol * (a * 1.12), a * 0.9);
      }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, fog: false,
  });
  const rain = new THREE.Mesh(rg, rainMat); rain.frustumCulled = false; rain.renderOrder = 18; rainGroup.add(rain);

  // ripples on the wet ground
  const N_RIP = 220;
  const rip = new THREE.BufferGeometry();
  const rp = new Float32Array(N_RIP * 4 * 3), rCenter = new Float32Array(N_RIP * 4 * 2), rData = new Float32Array(N_RIP * 4 * 3), rCol = new Float32Array(N_RIP * 4 * 3), ridx = [];
  const rndRip = TX.mulberry32(4242);
  for (let i = 0; i < N_RIP; i++) {
    const x = (rndRip() - 0.5) * 4.0, z = -11.2 + rndRip() * 16.2;
    const phase = rndRip(), speed = 0.65 + rndRip() * 0.75, size = 0.15 + rndRip() * 0.23;
    const tint = rndRip() < 0.72 ? [0.55, 0.8, 1.0] : (rndRip() < 0.5 ? [1.0, 0.45, 0.72] : [0.45, 0.95, 1.0]);
    const br = 0.5 + rndRip() * 0.5;
    for (let k = 0; k < 4; k++) {
      const v = i * 4 + k, cx = (k === 1 || k === 2) ? 1 : -1, cz = (k >= 2) ? 1 : -1;
      rp[v * 3] = cx; rp[v * 3 + 1] = 0; rp[v * 3 + 2] = cz;
      rCenter[v * 2] = x; rCenter[v * 2 + 1] = z;
      rData[v * 3] = phase; rData[v * 3 + 1] = speed; rData[v * 3 + 2] = size;
      rCol[v * 3] = tint[0] * br; rCol[v * 3 + 1] = tint[1] * br; rCol[v * 3 + 2] = tint[2] * br;
    }
    ridx.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3);
  }
  rip.setAttribute('position', new THREE.BufferAttribute(rp, 3));
  rip.setAttribute('aCenter', new THREE.BufferAttribute(rCenter, 2));
  rip.setAttribute('aData', new THREE.BufferAttribute(rData, 3));
  rip.setAttribute('aColor', new THREE.BufferAttribute(rCol, 3));
  rip.setIndex(ridx);
  const ripMat = new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 } },
    vertexShader: `uniform float uTime; attribute vec2 aCenter; attribute vec3 aData; attribute vec3 aColor;
      varying vec2 vUv; varying vec3 vCol; varying float vCyc;
      void main(){
        float cyc = fract(uTime * aData.y + aData.x);
        vCyc = cyc; vUv = position.xz; vCol = aColor;
        float radius = aData.z * (0.08 + cyc * 0.95);
        vec3 p = vec3(aCenter.x + position.x * radius, 0.016, aCenter.y + position.z * radius);
        gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0);
      }`,
    fragmentShader: `precision highp float; varying vec2 vUv; varying vec3 vCol; varying float vCyc;
      void main(){
        float r = length(vUv);
        float ring = smoothstep(0.58, 0.8, r) * (1.0 - smoothstep(0.84, 1.0, r));
        float splash = (1.0 - smoothstep(0.0, 0.3, r)) * (1.0 - smoothstep(0.0, 0.22, vCyc));
        float fade = (1.0 - vCyc) * (1.0 - vCyc * 0.4);
        float a = (ring * 0.8 + splash * 0.85) * fade;
        gl_FragColor = vec4(vCol * a * 1.15, a);
      }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, fog: false,
  });
  const ripples = new THREE.Mesh(rip, ripMat); ripples.frustumCulled = false; ripples.renderOrder = 3; rainGroup.add(ripples);

  // ============================================================ FAR TRANSIT PODS (flying cars)
  const pods = W.groups.pods = W.group(root, 'pods'); pods.userData.hideInReflection = false;
  const podDefs = [
    { y: 7.9, z: -19, speed: 1.1, phase: 0.1, col: [0.45, 0.85, 1.0] }, { y: 8.6, z: -24, speed: 0.8, phase: 0.55, col: [1.0, 0.4, 0.65] },
    { y: 6.9, z: -16, speed: 1.45, phase: 0.82, col: [1.0, 0.8, 0.5] },
  ];
  const podObjs = [];
  for (const pd of podDefs) {
    const g = new THREE.Group(); pods.add(g);
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.1, 0.14), new THREE.MeshBasicMaterial({ color: 0x05070c }));
    g.add(body);
    for (const sx of [-1, 1]) {
      const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color(pd.col[0] * 3, pd.col[1] * 3, pd.col[2] * 3), toneMapped: false, fog: false }));
      lamp.position.set(sx * 0.27, 0, 0.02); lamp.scale.set(2.4, 0.8, 0.8); g.add(lamp);
    }
    // glow halo
    const halo = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.55), new THREE.MeshBasicMaterial({ map: T.radial, color: new THREE.Color(pd.col[0] * 1.6, pd.col[1] * 1.6, pd.col[2] * 1.6), transparent: true, opacity: 0.7, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }));
    halo.position.z = 0.12; halo.renderOrder = 5; g.add(halo);
    podObjs.push({ g, pd });
  }
  W.podsList = podObjs;

  // ============================================================ UPDATE
  return {
    update(t, stage) {
      holo.visible = stage >= 2;
      vol.visible = stage >= 5;
      steam.visible = stage >= 5;
      rainGroup.visible = stage >= 6;
      pods.visible = stage >= 2;
      W.groups.pools.visible = stage >= 3;
      W.bikeGlow.visible = stage >= 3;
      if (W.charBlob) W.charBlob.visible = stage >= 3;

      holoMat.uniforms.uTime.value = t;
      // koi orbit slowly across the gap above the alley
      const placeKoi = (g, cx, cy, cz, rx, ry, rz, period, phase, flip) => {
        const a = (t / period + phase) * Math.PI * 2;
        const x = cx + Math.cos(a) * rx, z = cz + Math.sin(a) * rz, y = cy + Math.sin(a * 2 + phase) * ry;
        g.position.set(x, y, z);
        // tangent heading (approximate) + gentle banking
        const dx = -Math.sin(a) * rx, dz = Math.cos(a) * rz;
        g.rotation.set(0, Math.atan2(-dz, dx) + (flip ? Math.PI : 0), Math.sin(a * 1.5 + phase) * 0.16);
        g.rotation.z += Math.sin(t * 2.2 + phase) * 0.05;
      };
      placeKoi(koi1, 0.2, 3.61, -8.35, 1.22, 0.2, 0.34, 22.0, 0.15, false);
      placeKoi(koi2, 0.55, 4.72, -11.2, 0.8, 0.16, 0.3, 18.0, 0.62, true);
      placeKoi(koi3, -0.5, 3.15, -6.9, 0.62, 0.12, 0.25, 16.0, 0.38, false);

      for (const c of W.cones) { c.material.uniforms.uTime.value = t; }
      for (const mi of mists) { mi.m.position.x = mi.x + Math.sin(t * mi.speed * 2.0 + mi.phase) * 0.45; mi.m.position.y = mi.y + Math.sin(t * mi.speed * 1.3 + mi.phase) * 0.12; mi.m.rotation.z = Math.sin(t * 0.07 + mi.phase) * 0.08; mi.m.material.opacity = mi.op * (0.85 + 0.15 * Math.sin(t * 0.3 + mi.phase)); }
      for (const s of steamSprites) {
        const age = ((t * s.speed + s.phase) % 1 + 1) % 1;
        s.sp.position.set(s.e.x + s.ox + s.e.drift * age * age * 1.8 + Math.sin(age * 5 + s.phase * 20) * 0.08, s.e.y + age * s.e.h, s.e.z + s.oz + Math.cos(age * 3 + s.phase * 11) * 0.06);
        const sc = s.e.size * (0.32 + age * 1.45);
        s.sp.scale.set(sc, sc, 1);
        s.mat.rotation = s.rot + age * s.rotS;
        s.mat.opacity = s.e.op * Math.pow(Math.sin(Math.PI * Math.min(1, age * 1.03)), 1.25);
      }
      rainMat.uniforms.uTime.value = t; ripMat.uniforms.uTime.value = t;
      // far pods drift horizontally across the gap
      for (const { g, pd } of podObjs) {
        const u = ((t * pd.speed * 0.055 + pd.phase) % 1 + 1) % 1;
        const dir = (pd.phase > 0.5) ? -1 : 1;
        g.position.set((u - 0.5) * 15 * dir, pd.y + Math.sin(t * 0.8 + pd.phase * 9) * 0.12, pd.z);
        g.rotation.y = dir > 0 ? 0 : Math.PI;
      }
    }
  };
}
