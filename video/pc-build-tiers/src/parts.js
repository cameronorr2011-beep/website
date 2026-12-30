// Reusable 3D hardware builders: fans with real curved blades, GPUs with shroud
// cut-outs / fin stacks / backplates, RAM, coolers, AIO loops and sleeved cables.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {
  labelTex, lcdTex, sleeveTex, memLabelTex, smallTagTex, barcodeTex, dustAlpha, scratchAlpha,
  canvasTex, mulberry, makeCanvas,
} from './tex.js';

export const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

export function std(opts = {}) {
  return new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 0.0, roughness: 0.6, ...opts });
}
export function phys(opts = {}) {
  return new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 0.0, roughness: 0.4, ...opts });
}

export function box(parent, sx, sy, sz, material, x = 0, y = 0, z = 0, opts = {}) {
  const g = new THREE.BoxGeometry(sx, sy, sz, opts.seg || 1, opts.seg || 1, opts.seg || 1);
  const m = new THREE.Mesh(g, material);
  m.position.set(x, y, z);
  if (opts.rx) m.rotation.x = opts.rx;
  if (opts.ry) m.rotation.y = opts.ry;
  if (opts.rz) m.rotation.z = opts.rz;
  if (opts.shadow) m.castShadow = true;
  parent.add(m);
  return m;
}

export function cyl(parent, rTop, rBot, h, material, x = 0, y = 0, z = 0, opts = {}) {
  const g = new THREE.CylinderGeometry(rTop, rBot, h, opts.seg || 20, 1, opts.open || false);
  const m = new THREE.Mesh(g, material);
  m.position.set(x, y, z);
  if (opts.axis === 'x') m.rotation.z = Math.PI / 2;
  else if (opts.axis === 'z') m.rotation.x = Math.PI / 2;
  if (opts.rx) m.rotation.x += opts.rx;
  if (opts.ry) m.rotation.y += opts.ry;
  if (opts.rz) m.rotation.z += opts.rz;
  parent.add(m);
  return m;
}

// Plane in YZ facing +X (the glass side)
export function sidePlane(parent, w, h, material, x, y, z, rotX = 0) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), material);
  m.rotation.y = Math.PI / 2;
  if (rotX) m.rotateX(rotX);
  m.position.set(x, y, z);
  parent.add(m);
  return m;
}
// Plane in XY facing +Z (the front)
export function frontPlane(parent, w, h, material, x, y, z, rotZ = 0) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), material);
  if (rotZ) m.rotation.z = rotZ;
  m.position.set(x, y, z);
  parent.add(m);
  return m;
}
// Plane facing +X but with texture "up" pointing up, rotates texture 90 degrees via rotation.z? (for labels)
export function labelSide(parent, w, h, tex, x, y, z, opts = {}) {
  const mat = new THREE.MeshStandardMaterial({
    map: tex, transparent: true, roughness: 0.55, metalness: 0.0, polygonOffset: true, polygonOffsetFactor: -2,
    depthWrite: opts.depthWrite !== undefined ? opts.depthWrite : true, side: THREE.DoubleSide,
    opacity: opts.opacity !== undefined ? opts.opacity : 1,
  });
  if (opts.emissive) { mat.emissive = new THREE.Color(opts.emissive); mat.emissiveMap = tex; mat.emissiveIntensity = opts.emissiveIntensity || 0.5; }
  const m = sidePlane(parent, w, h, mat, x, y, z);
  if (opts.rotZ) m.rotateZ(opts.rotZ);
  return m;
}
export function labelFront(parent, w, h, tex, x, y, z, opts = {}) {
  const mat = new THREE.MeshStandardMaterial({
    map: tex, transparent: true, roughness: 0.55, metalness: 0.0, polygonOffset: true, polygonOffsetFactor: -2,
    depthWrite: opts.depthWrite !== undefined ? opts.depthWrite : true, side: THREE.DoubleSide,
    opacity: opts.opacity !== undefined ? opts.opacity : 1,
  });
  return frontPlane(parent, w, h, mat, x, y, z, opts.rotZ || 0);
}

export function glowSprite(parent, color, size, x, y, z, opacity = 0.5) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d'); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, color); gr.addColorStop(0.22, color); gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.SpriteMaterial({ map: t, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false });
  const s = new THREE.Sprite(mat); s.scale.set(size, size, 1); s.position.set(x, y, z); parent.add(s);
  return s;
}

// ------------------------------------------------------------------ fan
const bladeGeoCache = new Map();
function bladeGeometry(r0, r1, key) {
  if (bladeGeoCache.has(key)) return bladeGeoCache.get(key);
  const rows = 7, cols = 4, sweep = 0.62, pitch = Math.max(0.07, (r1 - r0) * 0.24), curve = 0.22;
  const pos = [], idx = [];
  for (let i = 0; i <= rows; i++) {
    const s = i / rows, r = r0 + (r1 - r0) * s;
    for (let j = 0; j <= cols; j++) {
      const b = j / cols;
      const th = sweep * (b - 0.5) * (0.55 + 0.45 * s) + curve * s;
      pos.push(pitch * (b - 0.5) * (0.35 + 0.65 * s) + 0.05 * s * s, r * Math.cos(th), r * Math.sin(th));
    }
  }
  for (let i = 0; i < rows; i++) for (let j = 0; j < cols; j++) {
    const a = i * (cols + 1) + j, b = a + 1, c = a + cols + 1, d = c + 1;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx); g.computeVertexNormals();
  bladeGeoCache.set(key, g);
  return g;
}

const fanStickerCache = new Map();
export function fanStickerTex(name = 'ARGB', color = '#ffffff') {
  const key = name + color;
  if (!fanStickerCache.has(key)) {
    fanStickerCache.set(key, labelTex({
      w: 256, h: 256, bg: '#0b0d11', border: color, radius: 128, pad: 0, transparent: false,
      lines: [
        { text: name, size: 58, color: color, align: 'center', weight: 900, gap: 62 },
        { text: 'PWM · 12V', size: 28, color: '#cfd5df', align: 'center', weight: 700, gap: 34 },
        { text: '∞', size: 54, color: color, align: 'center', weight: 900, gap: 20 },
      ],
    }));
  }
  return fanStickerCache.get(key);
}

/**
 * Fan with local axis +X. Front face points +X.
 * Returns { group, rotor, ringMats } and registers spin/RGB in ctx.
 */
export function makeFan(ctx, cfg) {
  const {
    r = 0.52, depth = 0.24, frameMat, bladeMat, hubMat, led = null, blades = 9,
    speed = 7.5, direction = 1, phase = 0, cheap = false, wobble = 0, sticker = 'ARGB',
    stickerColor = '#ffffff', glow = 0.0, rgbMode = 'cycle', hueOffset = 0.0, dust = false,
  } = cfg;
  const group = new THREE.Group();
  const frame = frameMat || std({ color: 0x16181d, roughness: 0.62, metalness: 0.15 });
  const bMat = bladeMat || std({ color: 0x2b2e35, roughness: 0.34, metalness: 0.05, side: THREE.DoubleSide });
  const hMat = hubMat || frame;
  // outer ring & corners
  const ringG = new THREE.TorusGeometry(r * 0.985, depth * 0.33, 7, 32);
  const ring = new THREE.Mesh(ringG, frame); ring.rotation.y = Math.PI / 2; group.add(ring);
  const innerLip = new THREE.TorusGeometry(r * 0.89, depth * 0.12, 6, 32);
  const lip = new THREE.Mesh(innerLip, frame); lip.rotation.y = Math.PI / 2; lip.position.x = depth * 0.32; group.add(lip);
  // corner mounts
  const cOff = r * 0.86, cs = r * 0.34;
  for (const sy of [-1, 1]) for (const sz of [-1, 1]) {
    box(group, depth, cs, cs, frame, 0, sy * cOff, sz * cOff);
    const screw = new THREE.Mesh(new THREE.CylinderGeometry(cs * 0.2, cs * 0.2, depth * 1.06, 10), std({ color: cheap ? 0x8a8578 : 0xbabfc8, metalness: 0.85, roughness: 0.32 }));
    screw.rotation.z = Math.PI / 2; screw.position.set(0, sy * cOff, sz * cOff); group.add(screw);
    // rubber corner pad
    box(group, depth * 0.82, cs * 0.62, cs * 0.62, std({ color: 0x090a0c, roughness: 0.95 }), 0, sy * (cOff + (cOff > 0 ? cs * 0.22 : -cs * 0.22)), sz * (cOff + (cOff > 0 ? cs * 0.22 : -cs * 0.22)));
  }
  // rear stator arms
  for (let k = 0; k < 4; k++) {
    const a = k * Math.PI / 2 + Math.PI / 4;
    const arm = box(group, depth * 0.3, r * 0.74, 0.055, frame, -depth * 0.26, Math.cos(a) * r * 0.45, Math.sin(a) * r * 0.45);
    arm.rotation.x = a - Math.PI / 2;
  }
  // rotor
  const rotor = new THREE.Group();
  rotor.userData.dynamic = true;
  rotor.position.x = depth * 0.05;
  group.add(rotor);
  const hubR = r * 0.37;
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(hubR, hubR * 0.94, depth * 0.82, 24), hMat);
  hub.rotation.z = Math.PI / 2; rotor.add(hub);
  const cap = new THREE.Mesh(new THREE.CircleGeometry(hubR * 0.9, 24), std({ color: 0x14171c, roughness: 0.42, metalness: 0.2 }));
  cap.rotation.y = Math.PI / 2; cap.position.x = depth * 0.42; rotor.add(cap);
  const stTex = fanStickerTex(sticker, stickerColor);
  const stMat = new THREE.MeshStandardMaterial({ map: stTex, roughness: 0.55, transparent: true, polygonOffset: true, polygonOffsetFactor: -1 });
  const st = new THREE.Mesh(new THREE.CircleGeometry(hubR * 0.84, 24), stMat);
  st.rotation.y = Math.PI / 2; st.position.x = depth * 0.427; rotor.add(st);
  // blade ring
  const r0 = hubR * 0.9, r1 = r * 0.9;
  const bg = bladeGeometry(r0, r1, r.toFixed(2));
  const bladeGeos = [];
  for (let k = 0; k < blades; k++) {
    const gc = bg.clone();
    const m4 = new THREE.Matrix4().makeRotationX((k / blades) * Math.PI * 2 + 0.14);
    m4.setPosition(depth * 0.05, 0, 0);
    gc.applyMatrix4(m4);
    bladeGeos.push(gc);
  }
  const bladeSet = mergeGeometries(bladeGeos, false);
  if (bladeSet) { const bm = new THREE.Mesh(bladeSet, bMat); rotor.add(bm); }
  else { for (let k = 0; k < blades; k++) { const b = new THREE.Mesh(bg, bMat); b.rotation.x = (k / blades) * Math.PI * 2 + 0.14; b.position.x = depth * 0.05; rotor.add(b); } }
  // LED rings (outer + hub)
  const ledMats = [];
  if (led) {
    const ledMat = std({ color: led, emissive: led, emissiveIntensity: 1.8, roughness: 0.25, metalness: 0.1 });
    const g1 = new THREE.TorusGeometry(r * 0.9, 0.032, 6, 40); g1.rotateY(Math.PI / 2); g1.translate(depth * 0.385, 0, 0);
    const g2 = new THREE.TorusGeometry(hubR * 1.02, 0.024, 6, 28); g2.rotateY(Math.PI / 2); g2.translate(depth * 0.40, 0, 0);
    const ledGeo = mergeGeometries([g1, g2], false);
    if (ledGeo) group.add(new THREE.Mesh(ledGeo, ledMat));
    else {
      const ringLed = new THREE.Mesh(g1, ledMat); group.add(ringLed);
      const hubLed = new THREE.Mesh(g2, ledMat); group.add(hubLed);
    }
    ledMats.push(ledMat);
    const base = new THREE.Color(led);
    ctx.rgb.push({ mat: ledMat, color: base, hueOffset, phase, mode: rgbMode, baseIntensity: 1.75 });
    if (glow > 0) {
      const sp = glowSprite(group, led, 0.7 + r * 1.7, depth * 0.52, 0, 0, glow);
      ctx.glows.push({ sprite: sp, base: glow, phase });
    }
  }
  // cable stub from frame + tiny connector (cheap fans have loose wire)
  if (r > 0.3) {
    const wireMat = std({ color: cheap ? 0x2b2114 : 0x0e0f12, roughness: 0.85 });
    const wg = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([
      V3(0.0, -r * 0.88, r * 0.72), V3(-0.06, -r * 1.02, r * 0.95), V3(-0.16, -r * 1.1, r * 1.08), V3(-0.25, -r * 1.04, r * 1.2),
    ]), 10, cheap ? 0.016 : 0.022, 5, false);
    group.add(new THREE.Mesh(wg, wireMat));
  }
  ctx.fans.push({ rotor, speed, direction, phase, wobble, wobbleBase: group.position.clone() });
  return { group, rotor, ledMats, hubR };
}

// ------------------------------------------------------------------ GPU
export function makeGPU(ctx, cfg) {
  const {
    L = 2.5, H = 1.0, fanN = 3, shroudMat, shroudRoughMat, railMat, backMat, pcbMat, finsMat,
    ledColors = null, used = false, dusty = false, brand = 'RTX 5090', sub = '32GB GDDR7', power = '12v',
    accent = '#ffd24a', accentMat = null, endLabel = null, fanR = null, sticker = null, lcdSmall = false,
    fanSpeed = 9, cheap = false, serial = true, glow = 0.0, sag = 0, brandColor = '#ffffff', fanSticker = 'AERO',
  } = cfg;
  const g = new THREE.Group();
  const accMat = accentMat || std({ color: accent, emissive: accent, emissiveIntensity: 0.55, roughness: 0.35, metalness: 0.4 });
  // PCB
  box(g, 0.045, H * 0.88, L * 0.95, pcbMat || std({ color: 0x0c1214, roughness: 0.7 }), -0.14, 0.0, L / 2);
  // backplate
  box(g, 0.035, H * 0.94, L * 0.99, backMat || std({ color: 0x17191e, metalness: 0.72, roughness: 0.42 }), -0.30, 0, L / 2);
  // backplate stiffening ribs
  for (let i = 0; i < 5; i++) box(g, 0.022, 0.035, L * 0.8, std({ color: 0x2b2f36, metalness: 0.8, roughness: 0.35 }), -0.325, -H * 0.34 + i * H * 0.17, L / 2);
  // I/O bracket (vertical plate at rear)
  const bracketMat = std({ color: 0xa7adb6, metalness: 0.9, roughness: 0.32 });
  box(g, 0.92, H + 0.16, 0.035, bracketMat, -0.10, 0, -0.025);
  box(g, 0.92, 0.06, 0.16, bracketMat, -0.10, H / 2 + 0.09, 0.03);
  box(g, 0.4, 0.05, 0.14, bracketMat, 0.28, H / 2 + 0.04, 0.03);
  for (let i = 0; i < 4; i++) box(g, 0.15, 0.18, 0.028, std({ color: 0x050607, roughness: 0.3, metalness: 0.4 }), -0.35 + i * 0.19, -0.05, -0.035);
  for (const yy of [H / 2 - 0.03, -H / 2 + 0.03]) {
    const sc = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.035, 12), std({ color: 0xd0d4da, metalness: 0.95, roughness: 0.22 }));
    sc.rotation.x = Math.PI / 2; sc.position.set(0.2, yy, -0.07); g.add(sc);
    box(g, 0.022, 0.022, 0.01, std({ color: 0x111 }), 0.2, yy, -0.09);
  }
  // heatsink fin stack (vertical fins along X, many thin plates along Z)
  const finMat = finsMat || std({ color: 0x9a9fa8, metalness: 0.88, roughness: 0.34 });
  const finN = Math.floor(L * 24);
  for (let i = 0; i < finN; i++) {
    const z = 0.15 + (i + 0.5) * (L - 0.26) / finN;
    box(g, 0.36, H * 0.78, 0.018, finMat, 0.035, 0.0, z);
  }
  // copper heatpipes along the card
  const pipeMat = std({ color: 0xb87345, metalness: 0.92, roughness: 0.3 });
  for (let k = 0; k < 4; k++) cyl(g, 0.027, 0.027, L * 0.88, pipeMat, 0.11, -H * 0.28 + k * H * 0.18, L * 0.52, { axis: 'z', seg: 10 });
  // shroud rails / cut-outs
  const sMat = shroudMat || std({ color: 0x1c1f26, roughness: 0.5, metalness: 0.35 });
  const rMat = railMat || sMat;
  box(g, 0.13, 0.13, L, sMat, 0.34, H / 2 - 0.02, L / 2);
  box(g, 0.13, 0.13, L, sMat, 0.34, -H / 2 + 0.02, L / 2);
  box(g, 0.40, H, 0.15, sMat, 0.15, 0, 0.09);
  box(g, 0.40, H * 0.86, 0.17, sMat, 0.17, 0, L - 0.08);
  // fan layout
  const margin = 0.20;
  const usable = L - margin * 2;
  const spacing = usable / fanN;
  const R = fanR || Math.min(H * 0.42, spacing * 0.455);
  // separators
  for (let i = 1; i < fanN; i++) {
    const z = margin + i * spacing;
    box(g, 0.20, H * 0.84, 0.075, sMat, 0.32, 0, z);
  }
  // angular accent fins on shroud rails (geometric shroud detail)
  for (let i = 0; i < fanN * 2 + 1; i++) {
    const z = 0.28 + i * (L - 0.55) / (fanN * 2);
    const a = box(g, 0.05, 0.11, 0.28, rMat, 0.415, H / 2 - 0.06, z, { rx: 0.55 });
    a.rotation.x = (i % 2 ? 1 : -1) * 0.32;
  }
  // fans
  const ledMats = [];
  for (let i = 0; i < fanN; i++) {
    const zc = margin + (i + 0.5) * spacing;
    const led = ledColors ? ledColors[i % ledColors.length] : null;
    const frameM = std({ color: sMat.color ? sMat.color.clone().multiplyScalar(0.72) : 0x111317, roughness: 0.52, metalness: 0.4 });
    const bladeM = std({ color: used ? 0x4b463d : (dusty ? 0x4a453b : 0x202329), roughness: used || dusty ? 0.68 : 0.28, metalness: 0.08, side: THREE.DoubleSide });
    const fan = makeFan(ctx, {
      r: R, depth: 0.13, frameMat: frameM, bladeMat: bladeM, hubMat: frameM, led,
      blades: fanN > 3 ? 11 : 9, speed: fanSpeed + i * 0.22, phase: i * 1.7, cheap,
      sticker: fanSticker, stickerColor: brandColor, glow: glow, rgbMode: 'cycle', hueOffset: i * 0.085 + (cfg.hueBase || 0),
      dust: dusty || used,
    });
    fan.group.position.set(0.40, 0, zc);
    g.add(fan.group);
    if (fan.ledMats.length) ledMats.push(...fan.ledMats);
  }
  // RGB accent strip on top rail / front end
  if (ledColors) {
    for (let i = 0; i < 3; i++) {
      const lm = std({ color: ledColors[i % ledColors.length], emissive: ledColors[i % ledColors.length], emissiveIntensity: 2.1, roughness: 0.25 });
      const bar = box(g, 0.035, 0.035, L * 0.22, lm, 0.435, H / 2 - 0.02, 0.32 + i * L * 0.24);
      ctx.rgb.push({ mat: lm, color: new THREE.Color(ledColors[i % ledColors.length]), hueOffset: 0.08 * i + (cfg.hueBase || 0), phase: i * 1.3, mode: 'cycle', baseIntensity: 2.0 });
    }
  }
  // top brand plate / label on rail facing glass
  const topLabel = labelTex({
    w: 1024, h: 128, transparent: true, pad: 8,
    lines: [{ text: brand, size: 74, color: accent, weight: 900, align: 'left', font: 'Arial Black, Arial, sans-serif', gap: 76 },
      { text: sub, size: 34, color: '#e6e9ee', weight: 700, align: 'left', gap: 40 }],
  });
  labelSide(g, 0.68, 0.085, topLabel, 0.407, H / 2 - 0.02, L * 0.5 - 0.03);
  // front end label / logo badge
  const frontLabel = labelTex({
    w: 512, h: 512, bg: '#0b0d11', border: accent, radius: 32, pad: 26, stripes: true,
    lines: [{ text: brand, size: 88, color: '#ffffff', weight: 900, align: 'center', gap: 94 },
      { text: sub, size: 42, color: accent, weight: 800, align: 'center', gap: 52 },
      { text: endLabel || (used ? 'PRE-OWNED · TESTED' : 'GDDR7 · PCIe 5.0'), size: 30, color: '#cfd5df', weight: 700, align: 'center', gap: 36 }],
  });
  labelSide(g, 0.32, 0.32, frontLabel, 0.392, 0.0, L - 0.08);
  // accent edge strip on the end cap
  box(g, 0.03, H * 0.72, 0.032, accMat, 0.40, 0, L - 0.175);
  // power connector(s) on top edge
  const powerPositions = [];
  const pMat = std({ color: 0x090a0c, roughness: 0.6 });
  if (power === '12v') {
    const pz = L * 0.72;
    box(g, 0.30, 0.14, 0.36, pMat, 0.15, H / 2 + 0.075, pz);
    box(g, 0.33, 0.04, 0.38, std({ color: 0xe0b84a, metalness: 0.75, roughness: 0.35 }), 0.15, H / 2 + 0.135, pz);
    powerPositions.push(V3(0.15, H / 2 + 0.17, pz));
  } else if (power === '8pin2' || power === '8pin') {
    const n = power === '8pin2' ? 2 : 1;
    for (let i = 0; i < n; i++) {
      const pz = L * (n === 2 ? (i === 0 ? 0.66 : 0.83) : 0.76);
      box(g, 0.24, 0.15, 0.33, pMat, 0.13, H / 2 + 0.08, pz);
      box(g, 0.27, 0.035, 0.35, std({ color: used ? 0x55524a : 0x2b2d31, roughness: 0.55 }), 0.13, H / 2 + 0.145, pz);
      powerPositions.push(V3(0.13, H / 2 + 0.17, pz));
    }
  }
  // serial / warranty sticker on the bottom edge or backplate rim
  if (serial) {
    const ser = barcodeTex();
    labelSide(g, 0.34, 0.115, ser, 0.412, -H / 2 + 0.065, L - 0.62);
  }
  // used stickers & grime
  if (sticker) {
    const st = smallTagTex(sticker.text, { bg: sticker.bg || '#d9d7c8', fg: sticker.fg || '#18140f', w: 420, h: 140, size: 46 });
    labelSide(g, 0.5, 0.17, st, 0.423, H * 0.14, L * 0.36, { rotZ: sticker.rot || -0.08 });
  }
  if (dusty || used) {
    const dustMat = new THREE.MeshStandardMaterial({ map: dustAlpha(31), transparent: true, opacity: used ? 0.55 : 0.75, roughness: 1, depthWrite: false, color: 0xa8926c });
    sidePlane(g, L * 0.9, H * 0.9, dustMat, 0.446, 0, L / 2);
    // flattened dust clumps on the bottom rail
    for (let i = 0; i < 16; i++) {
      const cl = new THREE.Mesh(new THREE.SphereGeometry(0.055 + (i % 4) * 0.02, 7, 5), std({ color: 0x9a8a6c, roughness: 1 }));
      cl.scale.set(0.7, 0.25, 1.4); cl.position.set(0.40 + (i % 3) * 0.02, -H / 2 - 0.01, 0.25 + (i / 16) * L * 0.75); g.add(cl);
    }
  }
  if (lcdSmall) {
    const t = lcdTex(['57°C', 'RTX 5090 · 4K 120'], { accent, w: 384, h: 160, mode: 'panel' });
    const xMat = new THREE.MeshBasicMaterial({ map: t, toneMapped: false });
    const sm = sidePlane(g, 0.26, 0.11, xMat, 0.433, -H / 2 + 0.085, L - 0.62);
    ctx.lcds.push(sm);
  }
  if (sag) g.rotation.x = sag;
  return { group: g, powerPositions, H, L };
}

// ------------------------------------------------------------------ RAM
function ramLabelVertTex(title, sub, cap, color) {
  return canvasTex(192, 768, (g, w, h) => {
    g.fillStyle = '#090b0f'; g.fillRect(0, 0, w, h);
    g.fillStyle = color; g.fillRect(0, 0, w, 14);
    g.save(); g.translate(w * 0.64, h - 24); g.rotate(-Math.PI / 2);
    g.fillStyle = '#ffffff'; g.font = '900 88px Arial, sans-serif'; g.fillText(title, 0, 0);
    g.fillStyle = color; g.font = '800 50px Arial, sans-serif'; g.fillText(sub, 0, 84);
    g.restore();
    g.save(); g.translate(w * 0.22, h - 24); g.rotate(-Math.PI / 2);
    g.fillStyle = '#d7dde7'; g.font = '800 58px Arial, sans-serif'; g.fillText(cap, 0, 0);
    g.restore();
    // micro decorative lines
    g.strokeStyle = 'rgba(255,255,255,0.18)'; g.lineWidth = 3;
    for (let y = 30; y < h; y += 46) { g.beginPath(); g.moveTo(12, y); g.lineTo(48, y); g.stroke(); }
  });
}

export function makeRAM(ctx, cfg) {
  const {
    old = false, bare = false, rgb = null, color = '#ffffff', title = 'FURY', sub = 'DDR5-6000 CL30', cap = '32GB',
    labelColor = '#ffd24a', dusty = false, hueOffset = 0, heatMat = null, rgbSpeed = 0.5,
  } = cfg;
  const g = new THREE.Group();
  const H = 1.12;
  if (bare) {
    const pcb = std({ color: old ? 0x1f4a26 : 0x14351e, roughness: 0.72, metalness: 0.1 });
    box(g, 0.035, H, 0.11, pcb, 0.11, H / 2, 0);
    // DRAM chips on the visible face
    for (let i = 0; i < 8; i++) {
      box(g, 0.022, 0.19, 0.085, std({ color: 0x0a0b0d, roughness: 0.5 }), 0.137, 0.17 + i * 0.105, 0);
    }
    // gold contact ridge at the bottom
    box(g, 0.05, 0.035, 0.115, std({ color: 0xc8a75c, metalness: 0.8, roughness: 0.3 }), 0.11, 0.02, 0);
    // tiny label
    const lab = ramLabelVertTex(old ? 'HYNX' : 'MICRON', old ? 'DDR3-1333' : 'DDR4-2666', old ? '4GB' : '8GB', old ? '#c9c2a4' : '#b8e04e');
    labelSide(g, 0.075, 0.46, lab, 0.152, 0.52, 0);
  } else {
    const bodyM = heatMat || std({ color: 0x191c22, roughness: 0.42, metalness: 0.62 });
    box(g, 0.32, H * 0.96, 0.12, bodyM, 0.24, H / 2, 0);
    // angular heatspreader shoulders
    box(g, 0.05, H * 0.96, 0.15, bodyM, 0.405, H / 2, 0, { rz: 0.0 });
    box(g, 0.36, 0.045, 0.15, bodyM, 0.23, H * 0.955, 0, { rz: 0.08 });
    box(g, 0.36, 0.045, 0.15, bodyM, 0.23, 0.03, 0, { rz: -0.08 });
    // ridged fins along the spine
    for (let i = 0; i < 8; i++) box(g, 0.025, 0.10, 0.125, bodyM, 0.422, 0.1 + i * 0.129, 0);
    // label
    const lab = ramLabelVertTex(title, sub, cap, labelColor);
    labelSide(g, 0.085, H * 0.68, lab, 0.433, H * 0.5, 0);
    // gold contacts
    box(g, 0.34, 0.028, 0.09, std({ color: 0xcba757, metalness: 0.82, roughness: 0.28 }), 0.24, 0.012, 0);
  }
  // RGB diffuser bar on top
  if (rgb) {
    const barMat = std({ color: rgb, emissive: rgb, emissiveIntensity: 1.8, roughness: 0.22, transparent: true, opacity: 0.96 });
    const bar = box(g, 0.085, 0.078, 0.135, barMat, 0.25, H + 0.032, 0);
    box(g, 0.20, 0.06, 0.15, std({ color: 0x15171b, roughness: 0.5, metalness: 0.3 }), 0.26, H + 0.01, 0);
    ctx.rgb.push({ mat: barMat, color: new THREE.Color(rgb), hueOffset, phase: 0.4, mode: 'ram', baseIntensity: 1.9 });
  }
  if (dusty) {
    const dm = new THREE.MeshStandardMaterial({ map: dustAlpha(44), transparent: true, opacity: 0.55, roughness: 1, depthWrite: false, color: 0xa3906e });
    sidePlane(g, 0.5, H, dm, 0.45, H / 2, 0);
  }
  return g;
}

// ------------------------------------------------------------------ Coolers
export function makeStockCooler(ctx, cfg = {}) {
  const { dusty = true, accent = '#a8b0bb' } = cfg;
  const g = new THREE.Group();
  const alu = std({ color: 0xaeb4bd, metalness: 0.82, roughness: 0.42 });
  const dark = std({ color: dusty ? 0x5c574c : 0x1a1c20, roughness: 0.7, metalness: 0.2 });
  // base plate & mounting
  box(g, 0.10, 0.9, 0.9, dark, 0.06, 0, 0);
  cyl(g, 0.34, 0.34, 0.24, alu, 0.22, 0, 0, { axis: 'x', seg: 24 });
  // radial fins (36 thin plates radiating out)
  for (let k = 0; k < 34; k++) {
    const a = (k / 34) * Math.PI * 2;
    const fin = box(g, 0.36, 0.33, 0.022, alu, 0.30, Math.cos(a) * 0.42, Math.sin(a) * 0.42);
    fin.rotation.x = a - Math.PI / 2;
  }
  // 4 push pins
  for (const sy of [-1, 1]) for (const sz of [-1, 1]) {
    cyl(g, 0.04, 0.04, 0.24, std({ color: 0x141518, roughness: 0.7 }), 0.05, sy * 0.52, sz * 0.52, { axis: 'x', seg: 10 });
  }
  // fan facing +X
  const fan = makeFan(ctx, {
    r: 0.48, depth: 0.20, frameMat: dark, bladeMat: std({ color: dusty ? 0x6f6a5d : 0x2a2c31, roughness: 0.7, side: THREE.DoubleSide }),
    hubMat: dark, blades: 7, speed: 5.2, phase: 0.2, cheap: true, wobble: 0.025, sticker: 'INTEL', stickerColor: accent, dust: dusty,
  });
  fan.group.position.x = 0.46; g.add(fan.group);
  // dust layer & clumps
  if (dusty) {
    for (let i = 0; i < 18; i++) {
      const d = new THREE.Mesh(new THREE.SphereGeometry(0.05 + (i % 3) * 0.025, 7, 5), std({ color: 0x9b8b6e, roughness: 1 }));
      d.scale.set(0.5, 0.9, 1.2);
      const a = i * 1.7; d.position.set(0.34 + (i % 4) * 0.035, Math.cos(a) * 0.36, Math.sin(a) * 0.36); g.add(d);
    }
  }
  return g;
}

export function makeTowerCooler(ctx, cfg = {}) {
  const { dual = false, rgb = null, rgb2 = null, white = false, used = false, fanSticker = 'CR-1200', brandColor = '#ffffff', speed = 6, topLabel = 'AIR', glow = 0 } = cfg;
  const g = new THREE.Group();
  const alu = std({ color: white ? 0xd9dde3 : (used ? 0x8e9195 : 0xb5bac2), metalness: 0.86, roughness: 0.33 });
  const copper = std({ color: 0xb4713f, metalness: 0.94, roughness: 0.28 });
  const frame = std({ color: white ? 0xe9ecf0 : 0x15171b, roughness: 0.55, metalness: 0.18 });
  const dark = std({ color: 0x17191d, roughness: 0.6, metalness: 0.3 });
  // base block
  box(g, 0.16, 0.62, 0.62, dark, 0.05, 0, 0);
  box(g, 0.045, 0.52, 0.52, std({ color: used ? 0x403d38 : 0x9ca1a8, metalness: 0.85, roughness: 0.28 }), 0.14, 0, 0);
  // mounting bar + spring screws
  box(g, 0.06, 0.12, 1.25, dark, 0.04, -0.05, 0);
  for (const sz of [-0.56, 0.56]) for (const sy of [-0.2, 0.2]) {
    const sc = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.14, 10), std({ color: 0xc8ccd3, metalness: 0.9, roughness: 0.26 }));
    sc.rotation.z = Math.PI / 2; sc.position.set(0.14, sy, sz); g.add(sc);
  }
  const towers = dual ? [0, 1] : [0];
  const fanPositions = [];
  let zc = 0.44;
  for (let ti = 0; ti < towers.length; ti++) {
    const z0 = zc;
    const z1 = z0 + 0.46;
    const finH = dual ? 1.22 : 1.16;
    const finTop = 0.1 + finH;
    // fin stack: plates normal Z, stacked along Z => visible edges face +X
    const n = 24;
    for (let i = 0; i < n; i++) {
      const z = z0 + (i / (n - 1)) * (z1 - z0);
      box(g, 0.52, finH, 0.014, alu, 0.34, 0.1 + finH / 2, z);
    }
    // top and bottom clamping plates
    box(g, 0.55, 0.035, 0.5, dark, 0.34, finTop + 0.02, (z0 + z1) / 2);
    box(g, 0.55, 0.035, 0.5, dark, 0.34, 0.10, (z0 + z1) / 2);
    // heat pipes through fins
    for (let k = 0; k < 4; k++) {
      cyl(g, 0.034, 0.034, (z1 - z0) + 0.12, copper, 0.16 + (k % 2) * 0.2, 0.28 + k * 0.27, (z0 + z1) / 2, { axis: 'z', seg: 10 });
      const cap = new THREE.Mesh(new THREE.SphereGeometry(0.036, 8, 6), copper); cap.position.set(0.16 + (k % 2) * 0.2, 0.28 + k * 0.27, z1 + 0.065); g.add(cap);
    }
    // tower accent plate / label on the +X edge (between fin ends)
    const tag = labelTex({ w: 512, h: 128, transparent: true, pad: 10, lines: [{ text: topLabel, size: 64, color: white ? '#1a1e26' : '#ffffff', weight: 900, align: 'center', gap: 70 }] });
    const tagM = new THREE.MeshBasicMaterial({ map: tag, transparent: true });
    frontPlane(g, 0.3, 0.075, tagM, 0.34, finTop - 0.07, (z0 + z1) / 2, 0);
    fanPositions.push(z1 + 0.07);
    zc = z1 + 0.24; // room for fan before second tower
  }
  // fans facing +Z (front of fin stack)
  fanPositions.forEach((fz, i) => {
    const led = i === 0 ? rgb : rgb2 || rgb;
    const fan = makeFan(ctx, {
      r: 0.50, depth: 0.22, frameMat: frame,
      bladeMat: std({ color: white ? 0xe8ebef : (used ? 0x4b4944 : 0x26292f), roughness: used ? 0.7 : 0.35, side: THREE.DoubleSide }),
      hubMat: frame, led, blades: 9, speed: speed + i * 0.3, phase: i * 1.9, cheap: used, sticker: fanSticker, stickerColor: brandColor, rgbMode: 'cycle', hueOffset: 0.12 * i, glow,
    });
    // rotate local +X to +Z (front)
    fan.group.rotation.y = -Math.PI / 2;
    fan.group.position.set(0.30, 0.68, fz + 0.06 + (dual ? i * 0.02 : 0));
    g.add(fan.group);
  });
  return g;
}

export function makeAIO(ctx, cfg = {}) {
  const {
    white = false, coolant = '#38e8ff', accent = '#38e8ff', lcdText = null, lcdMode = 'circle', fanColors = ['#38e8ff', '#ff4fd8', '#ffd24a'],
    radZ = [-1.28, -0.42, 0.44], pumpLabel = 'AIO', radLabel = '360 MM', glow = 0.25, lcdAccent = null, gold = false,
  } = cfg;
  const g = new THREE.Group();
  const shell = std({ color: white ? 0xe8ebef : 0x17191e, roughness: 0.46, metalness: 0.32 });
  const metal = std({ color: gold ? 0xd1a84d : 0xb9bfc8, metalness: 0.92, roughness: 0.26 });
  const dark = std({ color: 0x0c0d10, roughness: 0.55, metalness: 0.2 });
  // pump block at CPU (world y=4.02, z=-0.42)
  const px = 0.10, py = 4.02, pz = -0.42;
  cyl(g, 0.33, 0.36, 0.24, dark, px - 0.04, py, pz, { axis: 'x', seg: 28 });
  cyl(g, 0.43, 0.43, 0.25, shell, px + 0.20, py, pz, { axis: 'x', seg: 36 });
  cyl(g, 0.46, 0.46, 0.035, metal, px + 0.335, py, pz, { axis: 'x', seg: 36 });
  // front face: LCD or glossy cap
  const faceMat = lcdText
    ? new THREE.MeshBasicMaterial({ map: lcdTex(lcdText, { accent: lcdAccent || accent, mode: lcdMode, w: 512, h: 512 }), toneMapped: false })
    : std({ color: 0x050607, roughness: 0.12, metalness: 0.5 });
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.415, 36), faceMat);
  face.rotation.y = Math.PI / 2; face.position.set(px + 0.356, py, pz); g.add(face);
  if (lcdText) ctx.lcds.push(face);
  // outer RGB ring
  const ringMat = std({ color: accent, emissive: accent, emissiveIntensity: 2.0, roughness: 0.25 });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.445, 0.03, 8, 48), ringMat); ring.rotation.y = Math.PI / 2; ring.position.set(px + 0.352, py, pz); g.add(ring);
  ctx.rgb.push({ mat: ringMat, color: new THREE.Color(accent), hueOffset: 0.2, phase: 0.6, mode: 'cycle', baseIntensity: 1.9 });
  if (!lcdText) {
    const cap = labelTex({ w: 512, h: 512, bg: '#080a0e', border: accent, radius: 256, pad: 0, transparent: false, lines: [{ text: pumpLabel, size: 92, color: '#ffffff', weight: 900, align: 'center', gap: 130 }, { text: 'LIQUID COOLED', size: 32, color: accent, weight: 800, align: 'center', gap: 40 }] });
    labelSide(g, 0.50, 0.50, cap, px + 0.36, py - 0.02, pz, { depthWrite: false });
  }
  // radiator at top
  const ry = 5.46, rx = 0.16, rz = (radZ[0] + radZ[radZ.length - 1]) / 2, rl = (radZ[radZ.length - 1] - radZ[0]) + 1.0;
  box(g, 1.72, 0.26, rl, shell, rx, ry, rz);
  // radiator fin core visible from side: thin plates
  const rfinMat = std({ color: 0x8f959e, metalness: 0.82, roughness: 0.4 });
  for (let i = 0; i < 54; i++) {
    const z = rz - rl / 2 + 0.12 + (i / 53) * (rl - 0.24);
    box(g, 1.55, 0.17, 0.012, rfinMat, rx, ry - 0.035, z);
  }
  box(g, 1.76, 0.09, 0.20, shell, rx, ry - 0.15, rz - rl / 2 + 0.05);
  box(g, 1.76, 0.09, 0.20, shell, rx, ry - 0.15, rz + rl / 2 - 0.05);
  // radiator end tank + label
  box(g, 1.78, 0.30, 0.18, shell, rx, ry, radZ[0] - 0.52);
  const rlbl = labelTex({ w: 768, h: 128, bg: '#0a0c10', border: accent, radius: 8, pad: 14, lines: [{ text: radLabel, size: 62, color: '#fff', weight: 900, align: 'left', gap: 72 }, { text: 'ARCTIC LIQUID FREEZER · 3200 RPM', size: 26, color: accent, weight: 700, align: 'left', gap: 34 }] });
  labelSide(g, 0.62, 0.115, rlbl, 1.045, ry, radZ[0] - 0.52);
  // top radiator fans, facing DOWN (axis -Y)
  fanColors.slice(0, 3).forEach((c, i) => {
    const fan = makeFan(ctx, {
      r: 0.52, depth: 0.23, frameMat: shell,
      bladeMat: std({ color: white ? 0xe9edf2 : 0x23262d, roughness: 0.34, side: THREE.DoubleSide }),
      hubMat: shell, led: c, blades: 9, speed: 6.2 + i * 0.25, phase: i * 1.4, sticker: 'P12', stickerColor: '#ffffff',
      rgbMode: 'cycle', hueOffset: i * 0.09, glow,
    });
    fan.group.rotation.z = -Math.PI / 2; // local +X -> -Y (blowing down)
    fan.group.position.set(0.20, 5.06, radZ[i]);
    g.add(fan.group);
  });
  // two coolant tubes: translucent outer, glowing inner coolant, braided cuffs, metal clamps
  const tubePaths = [
    [V3(px + 0.20, py + 0.36, pz - 0.20), V3(px + 0.55, py + 0.72, pz - 0.62), V3(px + 0.55, 5.15, radZ[0] - 0.36), V3(0.12, 5.29, radZ[0] - 0.46)],
    [V3(px + 0.20, py + 0.34, pz + 0.22), V3(px + 0.62, py + 0.76, pz + 0.05), V3(px + 0.68, 5.14, radZ[0] - 0.78), V3(0.12, 5.29, radZ[0] - 0.72)],
  ];
  const outerMat = phys({ color: white ? 0xf0f4fa : 0x1b1f27, roughness: 0.16, metalness: 0.05, transparent: true, opacity: 0.42, clearcoat: 1.0, clearcoatRoughness: 0.1, depthWrite: false });
  const innerMat = std({ color: coolant, emissive: coolant, emissiveIntensity: 0.85, roughness: 0.3 });
  const cuffMat = std({ color: white ? 0xd9dde4 : 0x24272e, roughness: 0.85, metalness: 0.05 });
  tubePaths.forEach((pts, ti) => {
    const curve = new THREE.CatmullRomCurve3(pts);
    const outer = new THREE.Mesh(new THREE.TubeGeometry(curve, 56, 0.095, 14, false), outerMat);
    const inner = new THREE.Mesh(new THREE.TubeGeometry(curve, 56, 0.058, 12, false), innerMat);
    g.add(outer, inner);
    // braided cuffs near pump and radiator
    for (const [t0, t1] of [[0.02, 0.13], [0.80, 0.93]]) {
      const seg = new THREE.CatmullRomCurve3(curve.getPoints(60).slice(Math.floor(t0 * 60), Math.floor(t1 * 60) + 1));
      g.add(new THREE.Mesh(new THREE.TubeGeometry(seg, 14, 0.108, 12, false), cuffMat));
      const p = curve.getPointAt(t1 < 0.5 ? 0.15 : 0.78);
      const clamp = new THREE.Mesh(new THREE.TorusGeometry(0.106, 0.024, 8, 22), metal); clamp.position.copy(p); clamp.rotation.y = Math.PI / 2; g.add(clamp);
      const clamp2 = clamp.clone(); clamp2.position.copy(curve.getPointAt(t1 < 0.5 ? 0.09 : 0.86)); g.add(clamp2);
    }
    // coolant bubbles (tiny spheres inside the transparent section)
    for (let k = 0; k < 4; k++) {
      const bp = curve.getPointAt(0.22 + k * 0.14 + ti * 0.03);
      const bub = new THREE.Mesh(new THREE.SphereGeometry(0.028, 8, 6), std({ color: 0xffffff, roughness: 0.1, transparent: true, opacity: 0.55 }));
      bub.position.copy(bp); g.add(bub);
      ctx.updaters.push((t) => { const tt = (0.22 + k * 0.14 + ti * 0.03 + t * 0.035) % 0.55; bub.position.copy(curve.getPointAt(0.18 + tt)); });
    }
  });
  // pump tube fittings
  for (const dz of [-0.2, 0.22]) {
    const fit = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.16, 14), metal);
    fit.rotation.z = Math.PI / 2; fit.rotation.y = dz * 1.2; fit.position.set(px + 0.22, py + 0.35, pz + dz); g.add(fit);
  }
  return g;
}

// ------------------------------------------------------------------ Cables
export function tubeMesh(points, radius, material, tubular = 40, radial = 8) {
  const curve = new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(...p)));
  const geo = new THREE.TubeGeometry(curve, tubular, radius, radial, false);
  const mesh = new THREE.Mesh(geo, material);
  mesh.userData.curve = curve;
  return mesh;
}

export function makeCableBundle(parent, points, cfg = {}) {
  const { count = 5, radius = 0.026, spread = 0.03, material, radiusJitter = 0.15, seed = 3, combMat = null, combs = [], tubular = 52 } = cfg;
  const rnd = mulberry(seed), g = new THREE.Group();
  for (let i = 0; i < count; i++) {
    const ox = ((i / Math.max(1, count - 1)) - 0.5) * spread, oz = ((i * 3 % Math.max(1, count)) / Math.max(1, count) - 0.5) * spread;
    const pts = points.map((p, k) => [p[0] + ox + (rnd() - 0.5) * 0.025, p[1] + oz + (rnd() - 0.5) * 0.02, p[2] + (rnd() - 0.5) * 0.03]);
    const rr = radius * (1 + (rnd() - 0.5) * radiusJitter);
    g.add(tubeMesh(pts, rr, material, tubular, 7));
  }
  if (combMat && combs.length) {
    for (const c of combs) {
      // approximate comb as small ribbed block near the point
      const [x, y, z] = c;
      box(g, 0.12, 0.095, 0.055, combMat, x, y, z);
      box(g, 0.135, 0.02, 0.065, combMat, x, y, z);
    }
  }
  parent.add(g);
  return g;
}

export function makeLooseWires(parent, wires, cfg = {}) {
  // wires: [{points, color, radius}]
  const mats = new Map();
  for (const w of wires) {
    if (!mats.has(w.color)) mats.set(w.color, std({ color: w.color, roughness: 0.62, metalness: 0.05 }));
    const m = tubeMesh(w.points, w.radius || 0.021, mats.get(w.color), 34, 6);
    parent.add(m);
  }
}

export function cableMat(hex = '#16181d', hi = '#3e434f', seed = 8) {
  return std({ color: 0xffffff, map: sleeveTex(hex, hi, seed), roughness: 0.82, metalness: 0.02 });
}

export function ribbonCable(parent, pts1, pts2, mat, width = 0.36, steps = 26) {
  // flat ribbon (front-panel / PCIe style) built as a thin extruded strip between two curves
  const c1 = new THREE.CatmullRomCurve3(pts1.map(p => new THREE.Vector3(...p)));
  const c2 = new THREE.CatmullRomCurve3(pts2.map(p => new THREE.Vector3(...p)));
  const positions = [], indices = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps, a = c1.getPointAt(t), b = c2.getPointAt(t);
    positions.push(a.x, a.y, a.z, b.x, b.y, b.z);
    if (i < steps) { const k = i * 2; indices.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, mat); m.material.side = THREE.DoubleSide; parent.add(m); return m;
}
