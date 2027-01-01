// World core: procedural textures/materials, ground, lights, env map, stage switching,
// and the planar-reflection pass. Geometry lives in city.js / shops.js / character.js / effects.js.
import * as THREE from 'three';
import * as TX from './textures.js';
import * as TD from './textures_detail.js';
import { buildCity } from './city.js';
import { buildShops } from './shops.js';
import { buildProps } from './props.js';
import { buildCharacter } from './character.js';
import { buildEffects } from './effects.js';
import { buildDetails } from './details.js';

const LX = -2.05, RX = 2.05;
export { LX, RX };

const GROUND_HOOK_V = /* glsl */`
varying vec3 vWPos;
varying vec2 vMaskUv;
`;
const GROUND_DECL_F = /* glsl */`
uniform sampler2D uReflection;
uniform sampler2D uMask;
uniform mat4 uReflectMatrix;
uniform float uWet;
uniform float uRain;
uniform float uTime;
varying vec3 vWPos;
varying vec2 vMaskUv;
`;

export function tiled(maps, rx, ry) {
  const o = {};
  for (const k of Object.keys(maps)) {
    const t = maps[k].clone();
    t.repeat.set(rx, ry);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.needsUpdate = true;
    o[k] = t;
  }
  return o;
}

export class World {
  constructor(renderer, W, H) {
    this.renderer = renderer; this.W = W; this.H = H;
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0x262b33);
    this.camera = new THREE.PerspectiveCamera(49.5, W / H, 0.08, 170);
    this.mirrorCam = new THREE.PerspectiveCamera(49.5, W / H, 0.08, 170);
    this.reg = []; this.rawCache = new Map(); this.neonFlicker = []; this.winFlicker = []; this.groups = {};
    this.bgFlat = new THREE.Color(0x2b313a); this.bgNight = new THREE.Color(0x050810);
    this.U = {
      uReflection: { value: null }, uReflectMatrix: { value: new THREE.Matrix4() }, uMask: { value: null },
      uWet: { value: 0 }, uRain: { value: 0 }, uTime: { value: 0 },
    };
    this.stage = 0;
    this._v1 = new THREE.Vector3(); this._v2 = new THREE.Vector3(); this._bias = new THREE.Matrix4().set(
      0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);

    this.buildTextures();
    this.buildMaterials();
    this.buildEnvironment();
    this.buildLights();
    this.buildGround();
    buildCity(this);
    buildShops(this);
    buildProps(this);
    this.character = buildCharacter(this);
    this.effects = buildEffects(this);
    buildDetails(this);
    this.scene.updateMatrixWorld(true);
    this.setStage(0);
    this.updateCamera(0);
  }

  // ------------------------------------------------------------------ materials
  buildTextures() {
    const T = this.T = {};
    T.groundMask = TX.canvasTex(TX.makeGroundMask(900), { srgb: false, wrap: false });
    this.U.uMask.value = T.groundMask;
    T.asphalt = TX.makeAsphaltMaps();
    for (const k of ['map', 'normalMap', 'roughnessDry', 'roughnessWet']) T.asphalt[k].repeat.set(2.3, 23);
    T.brickWarm = TX.makeBrickMaps({ seed: 7, base: [92, 62, 54], mortar: [35, 33, 37] });
    T.brickCool = TX.makeBrickMaps({ seed: 19, base: [52, 64, 82], mortar: [26, 30, 38] });
    T.concreteWarm = TX.makeConcreteMaps({ seed: 11, base: [82, 70, 66], rust: 0.4 });
    T.concreteBlue = TX.makeConcreteMaps({ seed: 23, base: [52, 64, 86], rust: 0.3 });
    T.concreteCool = TX.makeConcreteMaps({ seed: 41, base: [50, 56, 68], rust: 0.35 });
    T.concreteDark = TX.makeConcreteMaps({ seed: 57, base: [38, 42, 52], rust: 0.25, panels: false });
    T.shutter = TX.makeShutterMaps({ seed: 3, base: [84, 92, 106] });
    T.shutterRust = TX.makeShutterMaps({ seed: 14, base: [92, 74, 68] });
    T.metal = TX.makeMetalMaps({ seed: 4, base: [76, 82, 94] });
    T.metalDark = TX.makeMetalMaps({ seed: 9, base: [40, 44, 54] });
    T.normalNoise = TX.makeNormalNoise(256, 8, 1.4);
    T.radial = TX.canvasTex(TX.makeRadialAlpha(128, 2.2), { srgb: false, wrap: false });
    T.mist = TX.canvasTex(TX.makeMistCanvas(4, 256), { srgb: true, wrap: false });
    T.mist2 = TX.canvasTex(TX.makeMistCanvas(9, 256), { srgb: true, wrap: false });
    T.sky = TX.canvasTex(TX.makeSkyCanvas(), { srgb: true, wrap: false });
    T.windowA = TX.canvasTex(TX.makeWindowCanvas({ seed: 5, cols: 7, rows: 22, litChance: 0.36 }), { srgb: true });
    T.windowB = TX.canvasTex(TX.makeWindowCanvas({ seed: 12, cols: 9, rows: 26, litChance: 0.30, base: '#0a0e18' }), { srgb: true });
    T.windowC = TX.canvasTex(TX.makeWindowCanvas({ seed: 21, cols: 6, rows: 18, litChance: 0.42, base: '#0f101c' }), { srgb: true });
    T.posterA = TX.canvasTex(TX.makePosterCanvas({ seed: 1, title: 'NO FUTURE', sub: 'RUN THE NIGHT', scheme: 0 }), { srgb: true, wrap: false });
    T.posterB = TX.canvasTex(TX.makePosterCanvas({ seed: 2, title: 'K-07', sub: 'DELIVERY DIVISION', scheme: 1 }), { srgb: true, wrap: false });
    T.posterC = TX.canvasTex(TX.makePosterCanvas({ seed: 3, title: 'WAKE UP', sub: 'UPGRADE TONIGHT', scheme: 2 }), { srgb: true, wrap: false });
    T.posterD = TX.canvasTex(TX.makePosterCanvas({ seed: 4, title: 'NEON', sub: 'DISTRICT 24H', scheme: 3 }), { srgb: true, wrap: false });
    T.kitchen = TX.canvasTex(TX.makeKitchenCanvas(), { srgb: true, wrap: false });
    T.arcade = TX.canvasTex(this.makeArcadeCanvas(), { srgb: true, wrap: false });
    T.billboard = TX.canvasTex(TX.makeBillboardCanvas('district'), { srgb: true, wrap: false });
    T.billboard2 = TX.canvasTex(TX.makeBillboardCanvas('upgrade'), { srgb: true, wrap: false });
    T.fizz = TX.canvasTex(TX.makeBillboardCanvas('fizz'), { srgb: true, wrap: false });
    T.vendA = TX.canvasTex(TX.makeVendingCanvas({ brand: 'VOLT', tagline: 'ZERO SUGAR // MAX CHARGE', c1: '#ff2d8a', c2: '#3916d8', accent: '#efff3b', seed: 4 }), { srgb: true, wrap: false });
    T.vendB = TX.canvasTex(TX.makeVendingCanvas({ brand: 'SYNTH', tagline: 'CALM IN A CAN // 24H', c1: '#11c7b5', c2: '#0a3a6b', accent: '#ffb13b', seed: 7 }), { srgb: true, wrap: false });
    T.lanternRed = TX.canvasTex(TX.makeLanternCanvas({ color: '#ff4f1c', text: 'RAMEN' }), { srgb: true, wrap: true });
    T.lanternOrange = TX.canvasTex(TX.makeLanternCanvas({ color: '#ff8a24', text: '24H' }), { srgb: true, wrap: true });
    T.lanternPink = TX.canvasTex(TX.makeLanternCanvas({ color: '#ff2d8a', text: 'OPEN' }), { srgb: true, wrap: true });
    // lit room interiors for the side-wall windows
    T.roomWarm = TX.canvasTex(TD.makeInteriorCanvas({ seed: 3, mood: 'warm' }), { srgb: true, wrap: false });
    T.roomCool = TX.canvasTex(TD.makeInteriorCanvas({ seed: 4, mood: 'cool' }), { srgb: true, wrap: false });
    T.roomTv = TX.canvasTex(TD.makeInteriorCanvas({ seed: 5, mood: 'tv' }), { srgb: true, wrap: false });
    T.roomNeon = TX.canvasTex(TD.makeInteriorCanvas({ seed: 6, mood: 'neon' }), { srgb: true, wrap: false });
    T.roomBlinds = TX.canvasTex(TD.makeInteriorCanvas({ seed: 7, mood: 'blinds' }), { srgb: true, wrap: false });
    T.roomGreen = TX.canvasTex(TD.makeInteriorCanvas({ seed: 8, mood: 'green' }), { srgb: true, wrap: false });
    // detail-pass material sets
    T.paintRed = TD.makePaintMaps({ seed: 61, base: [172, 54, 40], rust: 0.5 });
    T.paintOrange = TD.makePaintMaps({ seed: 62, base: [214, 96, 40], rust: 0.42 });
    T.paintTeal = TD.makePaintMaps({ seed: 63, base: [36, 140, 150], rust: 0.45 });
    T.paintYellow = TD.makePaintMaps({ seed: 64, base: [220, 174, 46], rust: 0.38 });
    T.paintBlue = TD.makePaintMaps({ seed: 65, base: [46, 86, 170], rust: 0.4 });
    T.paintCream = TD.makePaintMaps({ seed: 66, base: [206, 198, 178], rust: 0.4 });
    T.cardboard = TD.makeCardboardMaps({ seed: 3 });
    T.wood = TD.makeWoodMaps({ seed: 5 });
    T.tarpBlue = TD.makeTarpMaps({ seed: 6, base: [30, 80, 100] });
    T.rust = TD.makeRustMaps({ seed: 7 });
    T.glassSmudge = TD.makeGlassMaps({ seed: 8 });
  }

  makeArcadeCanvas() {
    const w = 768, h = 512, c = TX.makeCanvas(w, h), ctx = c.getContext('2d'), rnd = TX.mulberry32(715);
    const g = ctx.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#120621'); g.addColorStop(0.45, '#3b0b54'); g.addColorStop(1, '#071126'); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    // glowing arches
    for (let i = 0; i < 5; i++) { ctx.strokeStyle = i % 2 ? 'rgba(53,231,255,0.5)' : 'rgba(255,45,138,0.55)'; ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(w * 0.5, h * 0.72, 90 + i * 54, Math.PI, 0); ctx.stroke(); }
    // big title
    ctx.font = '128px Anton'; ctx.textAlign = 'center'; ctx.fillStyle = '#f7f1e6'; ctx.shadowColor = '#ff2d8a'; ctx.shadowBlur = 26; ctx.fillText('VOID ARCADE', w / 2, 108);
    ctx.shadowColor = '#35e7ff'; ctx.fillStyle = '#35e7ff'; ctx.font = '700 38px Barlow Condensed'; ctx.fillText('PLAY ALL NIGHT  //  LEVEL 4', w / 2, 152); ctx.shadowBlur = 0;
    // arcade cabinets silhouettes with bright screens
    for (let k = 0; k < 5; k++) {
      const x = 40 + k * 148 + rnd() * 10, y = 236, cw = 104, ch = 220;
      ctx.fillStyle = '#070a14'; TX.roundRect?.(ctx, x, y, cw, ch, 10); ctx.fillRect(x, y, cw, ch);
      ctx.fillStyle = ['#35e7ff', '#ff2d8a', '#efff3b', '#ff7a2f', '#8a6bff'][k]; ctx.fillRect(x + 12, y + 22, cw - 24, 74);
      ctx.fillStyle = '#061019'; ctx.fillRect(x + 12, y + 102, cw - 24, 30);
      ctx.fillStyle = ['#ff2d8a', '#35e7ff', '#ff7a2f'][k % 3]; ctx.beginPath(); ctx.arc(x + cw * 0.36, y + 152, 7, 0, TX.TAU); ctx.fill();
      ctx.fillStyle = '#efff3b'; ctx.beginPath(); ctx.arc(x + cw * 0.64, y + 152, 7, 0, TX.TAU); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.fillRect(x, y, 10, ch);
    }
    // floor glow + perspective lines
    const fg = ctx.createLinearGradient(0, 390, 0, h); fg.addColorStop(0, 'rgba(255,45,138,0.36)'); fg.addColorStop(1, 'rgba(8,8,20,0.95)'); ctx.fillStyle = fg; ctx.fillRect(0, 390, w, h - 390);
    ctx.strokeStyle = 'rgba(53,231,255,0.35)'; ctx.lineWidth = 3; for (let i = 0; i < 9; i++) { ctx.beginPath(); ctx.moveTo(w * 0.5 + (i - 4) * 26, 404); ctx.lineTo(w * 0.5 + (i - 4) * 150, h); ctx.stroke(); }
    ctx.fillStyle = 'rgba(0,0,0,0.14)'; for (let y = 0; y < h; y += 4) ctx.fillRect(0, y, w, 1.2);
    // scan + glass reflection
    const gg = ctx.createLinearGradient(0, 0, w, h); gg.addColorStop(0, 'rgba(255,255,255,0.08)'); gg.addColorStop(0.35, 'rgba(255,255,255,0)'); gg.addColorStop(1, 'rgba(255,255,255,0.05)'); ctx.fillStyle = gg; ctx.fillRect(0, 0, w, h);
    return c;
  }

  pbr(maps, o = {}) {
    const m = new THREE.MeshStandardMaterial({
      map: maps.map || null, normalMap: maps.normalMap || null, roughnessMap: maps.roughnessMap || null,
      roughness: o.roughness ?? 1.0, metalness: o.metalness ?? 0.0, color: o.color ?? 0xffffff,
      normalScale: new THREE.Vector2(o.normalScale ?? 0.9, o.normalScale ?? 0.9),
      envMapIntensity: o.envMapIntensity ?? 0.65,
    });
    return m;
  }

  buildMaterials() {
    const T = this.T, M = this.M = {};
    M.wallWarm = this.pbr(tiled(T.concreteWarm, 2.2, 2.6), { roughness: 0.98, normalScale: 0.95 });
    M.wallBlue = this.pbr(tiled(T.concreteBlue, 2.0, 2.4), { roughness: 0.98, normalScale: 0.95 });
    M.wallCool = this.pbr(tiled(T.concreteCool, 2.0, 2.8), { roughness: 0.98, normalScale: 0.9 });
    M.wallDark = this.pbr(tiled(T.concreteDark, 2.4, 2.8), { roughness: 0.96, normalScale: 0.8 });
    M.curb = this.pbr(tiled(T.concreteDark, 1.2, 22), { roughness: 0.95, normalScale: 0.7 });
    M.brickWarmTall = this.pbr(tiled(T.brickWarm, 3.6, 4.4), { roughness: 1.0, normalScale: 1.1 });
    M.brickWarmLow = this.pbr(tiled(T.brickWarm, 1.8, 1.25), { roughness: 1.0, normalScale: 1.1 });
    M.brickWarmMid = this.pbr(tiled(T.brickWarm, 2.6, 2.4), { roughness: 1.0, normalScale: 1.05 });
    M.brickCoolTall = this.pbr(tiled(T.brickCool, 3.2, 4.8), { roughness: 1.0, normalScale: 1.1 });
    M.brickCoolLow = this.pbr(tiled(T.brickCool, 2.0, 1.25), { roughness: 1.0, normalScale: 1.1 });
    M.shutter = this.pbr(tiled(T.shutter, 1.5, 1.25), { roughness: 0.9, metalness: 0.45, normalScale: 1.2 });
    M.shutterRust = this.pbr(tiled(T.shutterRust, 1.4, 1.2), { roughness: 0.95, metalness: 0.35, normalScale: 1.15 });
    M.metal = this.pbr(T.metal, { roughness: 0.8, metalness: 0.78, normalScale: 0.8, envMapIntensity: 0.9 });
    M.metalDark = this.pbr(T.metalDark, { roughness: 0.7, metalness: 0.7, normalScale: 0.75, envMapIntensity: 0.85 });
    M.steel = this.pbr(T.metal, { roughness: 0.55, metalness: 0.9, color: 0xb8c2d0, envMapIntensity: 1.0 });
    M.paintOrange = this.pbr(tiled(T.paintOrange, 1, 1), { roughness: 1.0, metalness: 0.22, normalScale: 0.8, envMapIntensity: 0.45 });
    M.paintRed = this.pbr(tiled(T.paintRed, 1, 1), { roughness: 1.0, metalness: 0.26, normalScale: 0.8, envMapIntensity: 0.45 });
    M.paintTeal = this.pbr(tiled(T.paintTeal, 1, 1), { roughness: 1.0, metalness: 0.26, normalScale: 0.8, envMapIntensity: 0.45 });
    M.paintYellow = this.pbr(tiled(T.paintYellow, 1, 1), { roughness: 1.0, metalness: 0.2, normalScale: 0.8, envMapIntensity: 0.45 });
    M.paintBlue = this.pbr(tiled(T.paintBlue, 1, 1), { roughness: 1.0, metalness: 0.26, normalScale: 0.8, envMapIntensity: 0.45 });
    M.paintCream = this.pbr(tiled(T.paintCream, 1, 1), { roughness: 1.0, metalness: 0.15, normalScale: 0.8, envMapIntensity: 0.45 });
    M.paintWhite = this.pbr(tiled(T.paintCream, 1, 1), { roughness: 1.0, metalness: 0.14, color: 0xf0f0ec, normalScale: 0.8, envMapIntensity: 0.4 });
    M.cardboard = this.pbr(T.cardboard, { roughness: 1.0, normalScale: 1.0, envMapIntensity: 0.25 });
    M.woodPlank = this.pbr(T.wood, { roughness: 1.0, normalScale: 1.0, envMapIntensity: 0.25 });
    M.tarp = this.pbr(T.tarpBlue, { roughness: 1.0, normalScale: 1.25, envMapIntensity: 0.35 });
    M.rust = this.pbr(T.rust, { roughness: 1.0, metalness: 0.35, normalScale: 1.1, envMapIntensity: 0.35 });
    M.glassSmudge = new THREE.MeshStandardMaterial({ color: 0x9fb6c8, roughness: 1.0, metalness: 0.55, roughnessMap: T.glassSmudge.roughnessMap, normalMap: T.glassSmudge.normalMap, normalScale: new THREE.Vector2(0.4, 0.4), envMapIntensity: 0.9 });
    M.rubber = new THREE.MeshStandardMaterial({ color: 0x0a0c11, roughness: 0.8, metalness: 0.0 });
    M.rubber2 = new THREE.MeshStandardMaterial({ color: 0x171a22, roughness: 0.72, metalness: 0.05 });
    M.plastic = new THREE.MeshStandardMaterial({ color: 0x1f2430, roughness: 0.62, metalness: 0.08 });
    M.glass = new THREE.MeshStandardMaterial({ color: 0x07101c, roughness: 0.12, metalness: 0.65, envMapIntensity: 1.3 });
    M.wood = this.pbr(tiled(T.concreteWarm, 3.0, 1.0), { roughness: 0.72, color: 0x9a6133, normalScale: 0.6 });
    M.woodDark = this.pbr(tiled(T.concreteDark, 3.0, 1.0), { roughness: 0.7, color: 0x6a4326, normalScale: 0.6 });
    M.ceramic = new THREE.MeshStandardMaterial({ color: 0xd9d2c2, roughness: 0.32, metalness: 0.0 });
    M.liquid = new THREE.MeshStandardMaterial({ color: 0x8a3a12, roughness: 0.2, metalness: 0.0 });
    M.green = new THREE.MeshStandardMaterial({ color: 0x2c6b3f, roughness: 0.6, metalness: 0.0 });
    M.paper = new THREE.MeshStandardMaterial({ color: 0xd8cfb8, roughness: 0.85, metalness: 0.0 });
  }

  rawMat(color) {
    if (!this.rawCache.has(color)) {
      this.rawCache.set(color, new THREE.MeshStandardMaterial({ color, roughness: 0.92, metalness: 0.0 }));
    }
    return this.rawCache.get(color);
  }

  // cached procedural neon sign textures
  neonTex(name, opts) {
    if (!this._neonCache) this._neonCache = {};
    if (!this._neonCache[name]) this._neonCache[name] = TX.makeNeonTex(opts);
    return this._neonCache[name];
  }

  // ------------------------------------------------------------------ mesh helpers
  regMesh(mesh, opts = {}) {
    const e = {
      mesh, pbr: mesh.material, raw: opts.states ? opts.states[0] : this.rawMat(opts.raw ?? 0x8a8f98),
      states: opts.states || null, visibleFrom: opts.visibleFrom ?? 0, visibleTo: opts.visibleTo ?? 1e9,
      noRawSwap: !!opts.noRawSwap,
    };
    this.reg.push(e); mesh.userData.entry = e;
    mesh.castShadow = opts.cast ?? true; mesh.receiveShadow = opts.receive ?? true;
    return mesh;
  }

  add(parent, geom, mat, opts = {}) {
    const m = new THREE.Mesh(geom, mat);
    const p = opts.pos || [0, 0, 0], r = opts.rot || [0, 0, 0], s = opts.scale ?? 1;
    m.position.set(p[0], p[1], p[2]); m.rotation.set(r[0], r[1], r[2]);
    if (Array.isArray(s)) m.scale.set(s[0], s[1], s[2]); else m.scale.setScalar(s);
    if (opts.name) m.name = opts.name;
    if (opts.renderOrder !== undefined) m.renderOrder = opts.renderOrder;
    parent.add(m);
    if (!opts.noReg) this.regMesh(m, opts);
    return m;
  }

  box(parent, mat, size, pos, opts = {}) {
    return this.add(parent, new THREE.BoxGeometry(size[0], size[1], size[2]), mat, { ...opts, pos });
  }
  cyl(parent, mat, rt, rb, h, pos, opts = {}) {
    return this.add(parent, new THREE.CylinderGeometry(rt, rb, h, opts.seg ?? 14, 1, opts.open ?? false), mat, { ...opts, pos });
  }
  plane(parent, w, h, mat, pos, rot = [0, 0, 0], opts = {}) {
    return this.add(parent, new THREE.PlaneGeometry(w, h, opts.sx ?? 1, opts.sy ?? 1), mat, { ...opts, pos, rot });
  }
  sphere(parent, mat, r, pos, opts = {}) {
    return this.add(parent, new THREE.SphereGeometry(r, opts.seg ?? 20, opts.rings ?? 14), mat, { ...opts, pos });
  }
  group(parent, name = '') { const g = new THREE.Group(); g.name = name; parent.add(g); return g; }

  // Add a 3-state material mesh: [raw/dim, detailed, bright/emissive (stage >= 2)]
  addStates(parent, geom, states, opts = {}) {
    const mat = states[1] || states[2] || states[0] || null;
    const m = this.add(parent, geom, mat || new THREE.MeshBasicMaterial(), { ...opts, states });
    if (!states[0]) { m.castShadow = false; m.receiveShadow = false; }
    return m;
  }

  // ------------------------------------------------------------------ environment map
  buildEnvironment() {
    const env = new THREE.Scene(); env.background = new THREE.Color(0x050912);
    const add = (col, x, y, z, w, h, d, ry = 0) => {
      const mat = new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide }); mat.color.multiplyScalar(5.0);
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(x, y, z); m.rotation.y = ry; env.add(m);
    };
    add(0xff2d8a, 7, 3, -1, 7, 6, 0, -Math.PI / 2);     // pink neon, right
    add(0x22d8ff, -7, 4, -2, 8, 7, 0, Math.PI / 2);     // cyan neon, left
    add(0xff7a2f, -3, 2, 8, 7, 5, 0, Math.PI);          // warm shop glow, front
    add(0xffe8b0, 0, 9, -2, 5, 3, 0, 0);                 // soft overhead
    add(0x6a4dff, 3, 3, -9, 8, 6, 0, 0);                 // violet far
    add(0x0a1f3a, 0, -6, 0, 30, 30, 0, 0);
    const pm = new THREE.PMREMGenerator(this.renderer);
    pm.compileEquirectangularShader();
    this.envMap = pm.fromScene(env, 0.05, 0.1, 40).texture;
    pm.dispose();
    // Software GL is slow at PMREM sampling, so only the hero materials get an env map.
    // Everything else is lit by the hemisphere, key, spots and points (and the wet ground uses its own reflection pass).
    for (const k of ['metal', 'metalDark', 'steel', 'glass', 'paintRed', 'paintOrange', 'paintTeal', 'paintYellow', 'paintBlue', 'paintCream', 'rust', 'glassSmudge']) {
      // (metal + metalDark keep env specular; their diffuse ambient comes from the raised hemisphere light)
      if (this.M[k]) { this.M[k].envMap = this.envMap; this.M[k].needsUpdate = true; }
    }
  }

  // ------------------------------------------------------------------ lights
  buildLights() {
    const raw = this.rawLights = new THREE.Group(); raw.name = 'rawLights'; this.scene.add(raw);
    this.rawHemi = new THREE.HemisphereLight(0xffffff, 0x8e97a3, 1.05); raw.add(this.rawHemi);
    this.rawDir = new THREE.DirectionalLight(0xffffff, 1.42); this.rawDir.position.set(-2.2, 7.5, 5.5); raw.add(this.rawDir);
    this.rawFill = new THREE.DirectionalLight(0xe8eeff, 0.22); this.rawFill.position.set(2.5, 3.0, 4.0); raw.add(this.rawFill);

    const cine = this.cineLights = new THREE.Group(); cine.name = 'cineLights'; this.scene.add(cine);
    const hemi = this.hemiCine = new THREE.HemisphereLight(0x7a90f0, 0x30203f, 2.6); cine.add(hemi);
    const key = this.keyLight = new THREE.DirectionalLight(0xc4d4ff, 2.2);
    key.position.set(-3.0, 7.2, 4.2); key.target.position.set(0.2, 0.9, -1.6); cine.add(key); cine.add(key.target);
    key.castShadow = true; key.shadow.mapSize.set(1024, 1024);
    const sc = key.shadow.camera; sc.left = -5.2; sc.right = 5.2; sc.top = 5.8; sc.bottom = -4.4; sc.near = 1.0; sc.far = 24.0;
    key.shadow.bias = -0.0006; key.shadow.normalBias = 0.03;

    const mkSpot = (color, intensity, pos, target, angle = 0.55, penumbra = 0.85, dist = 18) => {
      const s = new THREE.SpotLight(color, intensity, dist, angle, penumbra, 2.0);
      s.position.set(...pos); s.target.position.set(...target); cine.add(s); cine.add(s.target); return s;
    };
    this.rimPink = mkSpot(0xff2d8a, 78, [3.3, 3.7, -5.2], [0.25, 1.2, -0.2], 0.6, 0.9);
    this.rimCyan = mkSpot(0x22d8ff, 95, [-3.1, 3.3, -5.6], [0.25, 1.25, -0.2], 0.6, 0.9);
    // camera-side bounce on the runner so the back reads clearly
    this.fillChar = mkSpot(0xffd8b8, 165, [-2.3, 3.1, 3.9], [0.25, 1.18, -0.2], 0.5, 0.9, 16);

    const mkPoint = (color, intensity, dist, pos) => { const p = new THREE.PointLight(color, intensity, dist, 2.0); p.position.set(...pos); cine.add(p); return p; };
    this.ptShop = mkPoint(0xff8838, 34, 10, [-1.55, 1.85, -3.7]);
    this.ptArcade = mkPoint(0xff2f8f, 24, 9, [1.45, 1.8, -4.26]);
    this.ptMid = mkPoint(0x2fa8ff, 18, 13, [0.1, 4.6, -9.5]);
    // detail-pass practicals: doorway spill, sodium lamp, caged bulb on the right wall
    this.ptDoor = mkPoint(0xffa050, 5, 3.4, [-1.82, 0.7, -9.33]);
    this.ptSodium = mkPoint(0xff8a3a, 9, 13, [1.35, 5.4, -6.7]);
    this.ptBulb = mkPoint(0xffc070, 3.5, 4.6, [1.3, 2.4, -2.1]);
  }

  // ------------------------------------------------------------------ ground
  buildGround() {
    const U = this.U;
    const makeGroundMat = (roughTex, wetFlag, tag) => {
      const m = new THREE.MeshStandardMaterial({
        map: this.T.asphalt.map, normalMap: this.T.asphalt.normalMap, roughnessMap: roughTex,
        roughness: 1.0, metalness: wetFlag ? 0.22 : 0.04, color: 0xdfe3ea,
        normalScale: new THREE.Vector2(1.15, 1.15), envMapIntensity: wetFlag ? 1.0 : 0.45,
      });
      m.onBeforeCompile = (shader) => {
        shader.uniforms.uReflection = U.uReflection; shader.uniforms.uMask = U.uMask; shader.uniforms.uReflectMatrix = U.uReflectMatrix;
        shader.uniforms.uWet = U.uWet; shader.uniforms.uRain = U.uRain; shader.uniforms.uTime = U.uTime;
        shader.vertexShader = shader.vertexShader
          .replace('#include <common>', '#include <common>\n' + GROUND_HOOK_V)
          .replace('#include <begin_vertex>', '#include <begin_vertex>\n  vWPos = (modelMatrix * vec4(transformed, 1.0)).xyz;\n  vMaskUv = uv;');
        shader.fragmentShader = shader.fragmentShader
          .replace('#include <common>', '#include <common>\n' + GROUND_DECL_F)
          .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
            vec3 gmaskR = texture2D(uMask, vMaskUv).rgb;
            roughnessFactor = mix(roughnessFactor, 0.05, gmaskR.r * uWet);
            roughnessFactor = mix(roughnessFactor, roughnessFactor * 0.42, (1.0 - gmaskR.r) * uWet);`)
          .replace('#include <dithering_fragment>', `
            vec3 gmask = texture2D(uMask, vMaskUv).rgb;
            float puddle = gmask.r;
            float rip = 0.0;
            if (uRain > 0.5) {
              vec2 p = vWPos.xz;
              rip = sin(p.x * 21.0 + uTime * 8.5 + sin(p.y * 13.0)) * sin(p.y * 17.0 - uTime * 9.5) * 0.55
                  + sin(length(p - vec2(0.15, 1.2)) * 34.0 - uTime * 12.0) * 0.35;
            }
            if (uWet > 0.001) {
              vec4 rclip = uReflectMatrix * vec4(vWPos, 1.0);
              vec2 ruv = rclip.xy / max(0.0001, rclip.w);
              vec2 distort = vec2((gmask.g - 0.5) * 0.011 + rip * 0.0026, (gmask.b - 0.5) * 0.008 + rip * 0.0060);
              float spread = mix(0.012, 0.0034, puddle);
              vec3 refl = vec3(0.0);
              refl += texture2D(uReflection, clamp(ruv + distort, vec2(0.002), vec2(0.998))).rgb * 0.44;
              refl += texture2D(uReflection, clamp(ruv + distort + vec2(0.0, spread), vec2(0.002), vec2(0.998))).rgb * 0.28;
              refl += texture2D(uReflection, clamp(ruv + distort - vec2(0.0, spread), vec2(0.002), vec2(0.998))).rgb * 0.28;
              vec3 V = normalize(cameraPosition - vWPos);
              float fres = pow(1.0 - clamp(V.y, 0.0, 1.0), 1.8);
              float wetK = uWet * mix(0.16 + 0.2 * gmask.g, 0.84, puddle) * mix(0.5, 1.0, fres);
              gl_FragColor.rgb = gl_FragColor.rgb * (1.0 - puddle * 0.44 * uWet) + refl * wetK * vec3(0.8, 0.9, 1.0);
              gl_FragColor.rgb += vec3(0.05, 0.085, 0.12) * smoothstep(0.52, 0.9, rip) * puddle * uRain * 1.15;
            }
            #include <dithering_fragment>`);
      };
      m.customProgramCacheKey = () => 'cp-ground-' + tag;
      return m;
    };
    this.groundRawMat = new THREE.MeshStandardMaterial({ color: 0x8b8e93, roughness: 0.93, metalness: 0.0 });
    this.groundDryMat = makeGroundMat(this.T.asphalt.roughnessDry, false, 'dry');
    this.groundWetMat = makeGroundMat(this.T.asphalt.roughnessWet, true, 'wet');
    const geo = new THREE.PlaneGeometry(5.2, 55, 1, 1);
    this.ground = new THREE.Mesh(geo, this.groundRawMat);
    this.ground.rotation.x = -Math.PI / 2; this.ground.position.set(0, 0, -19.5);
    this.ground.receiveShadow = true; this.ground.name = 'wetGround';
    this.scene.add(this.ground);
  }

  setReflectionTexture(tex) { this.U.uReflection.value = tex; }

  // ------------------------------------------------------------------ stage switching
  setStage(stage) {
    this.stage = stage;
    for (const e of this.reg) {
      let mat;
      if (e.noRawSwap) mat = e.pbr;
      else if (e.states) {
        mat = stage >= 2 ? e.states[2] : stage >= 1 ? e.states[1] : e.states[0];
      } else mat = stage >= 1 ? e.pbr : e.raw;
      const vis = mat && stage >= e.visibleFrom && stage <= e.visibleTo;
      e.mesh.visible = !!vis;
      if (mat) e.mesh.material = mat;
    }
    this.ground.material = stage >= 4 ? this.groundWetMat : stage >= 1 ? this.groundDryMat : this.groundRawMat;
    const flat = stage < 3;
    this.rawLights.visible = flat; this.cineLights.visible = !flat;
    this.scene.background.copy(flat ? this.bgFlat : this.bgNight);
    this.scene.fog = stage >= 5 ? this.fog : null;
    this.scene.environment = null; // selective env maps live on the hero materials only (see buildEnvironment)
    this.renderer.shadowMap.enabled = stage >= 3;
    this.renderer.shadowMap.needsUpdate = true;
    this.U.uWet.value = stage >= 4 ? 1 : 0;
    this.U.uRain.value = stage >= 6 ? 1 : 0;
  }

  // ------------------------------------------------------------------ camera / animation
  updateCamera(t) {
    const D = 54.0004, u = Math.min(1, Math.max(0, t / D));
    const e = u * u * (3 - 2 * u);
    const pos = this._v1.set(0.28 - 0.15 * e + Math.sin(t * 0.52) * 0.016, 1.74 - 0.085 * e + Math.sin(t * 0.83 + 1.0) * 0.012, 5.18 - 0.95 * e);
    const tgt = this._v2.set(0.035 - 0.02 * e, 0.95 - 0.03 * e, -3.45);
    this.camera.position.copy(pos); this.camera.lookAt(tgt);
    this.camera.rotateZ(Math.sin(t * 0.37 + 0.5) * 0.0035);
    this.camera.updateMatrixWorld(true);
    this.camDist = Math.hypot(pos.x - 0.25, pos.y - 1.15, pos.z + 0.2);
    this.focus = this.camDist - 0.12;
  }

  update(t, stage, frame) {
    this.updateCamera(t);
    this.U.uTime.value = t;
    // neon buzz: subtle per-sign flicker, never strobing
    for (const f of this.neonFlicker) {
      const base = f.base;
      let k = 0.95 + 0.05 * Math.sin(t * f.speed + f.phase) + 0.025 * Math.sin(t * f.speed * 2.7 + f.phase * 1.3);
      if (f.buzz > 0) {
        const ph = (t * f.buzz + f.phase) % 1.0;
        if (ph < 0.055) k *= 0.55 + 0.25 * Math.sin(t * 90.0 + f.phase);
        else if (ph < 0.085) k *= 0.9;
      }
      const c = base * k;
      f.mesh.userData.neonMat.color.setRGB(c, c, c);
    }
    // lit windows breathe and flicker slightly
    for (const f of this.winFlicker) {
      let k = 0.93 + 0.06 * Math.sin(t * f.speed + f.phase) + 0.025 * Math.sin(t * f.speed * 3.1 + f.phase * 2.0);
      if (f.buzz > 0) { const ph = (t * f.buzz + f.phase) % 1.0; if (ph < 0.05) k *= 0.6 + 0.22 * Math.sin(t * 72.0 + f.phase); }
      f.mat.color.setRGB(f.base * k * f.tint[0], f.base * k * f.tint[1], f.base * k * f.tint[2]);
    }
    for (const fn of this.animators || []) fn(t, stage);
    if (this.poolList) for (const p of this.poolList) p.visible = stage >= 3;
    if (this.skyGlow) this.skyGlow.visible = stage >= 2;
    if (this.character && this.character.update) this.character.update(t, stage);
    if (this.effects && this.effects.update) this.effects.update(t, stage);
    this.scene.updateMatrixWorld(true);
  }

  // ------------------------------------------------------------------ planar reflection
  renderReflection(renderer, rt) {
    const cam = this.camera, mc = this.mirrorCam;
    cam.getWorldDirection(this._v2);
    const tx = cam.position.x + this._v2.x, ty = -(cam.position.y + this._v2.y), tz = cam.position.z + this._v2.z;
    mc.fov = cam.fov; mc.aspect = cam.aspect; mc.near = cam.near; mc.far = cam.far;
    mc.position.set(cam.position.x, -cam.position.y, cam.position.z);
    mc.up.set(0, -1, 0); mc.lookAt(tx, ty, tz);
    mc.projectionMatrix.copy(cam.projectionMatrix); mc.projectionMatrixInverse.copy(cam.projectionMatrixInverse);
    mc.updateMatrixWorld(true);
    this.U.uReflectMatrix.value.copy(this._bias).multiply(mc.projectionMatrix).multiply(mc.matrixWorldInverse);

    const hide = [this.ground];
    for (const g of Object.values(this.groups)) if (g && g.userData && g.userData.hideInReflection) hide.push(g);
    const saved = hide.map(o => o.visible);
    for (const o of hide) o.visible = false;
    const prevAuto = renderer.shadowMap.autoUpdate;
    renderer.shadowMap.autoUpdate = false;
    renderer.setRenderTarget(rt);
    renderer.setClearColor(this.scene.background, 1);
    renderer.clear();
    renderer.render(this.scene, mc);
    renderer.shadowMap.autoUpdate = prevAuto;
    renderer.setRenderTarget(null);
    hide.forEach((o, i) => { o.visible = saved[i]; });
  }
}
