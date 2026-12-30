// Eight unique procedural PC towers. Each tier has its own case, board, GPU,
// cooling, fans, storage, PSU, cabling, stickers and grime.
import * as THREE from 'three';
import {
  std, phys, box, cyl, sidePlane, frontPlane, labelSide, labelFront, glowSprite, makeFan, makeGPU, makeRAM,
  makeStockCooler, makeTowerCooler, makeAIO, tubeMesh, makeCableBundle, makeLooseWires, cableMat, ribbonCable, V3,
} from './parts.js';
import {
  canvasTex, brushedTex, grungeTex, pcbTex, labelTex, linuxStickerTex, lcdTex, dustAlpha, smudgeAlpha,
  scratchAlpha, meshAlpha, shadowTex, smallTagTex, barcodeTex, mulberry, makeCanvas,
} from './tex.js';

// ------------------------------------------------------------------ shared materials
let S = null;
function shared() {
  if (S) return S;
  S = {};
  S.darkSteel = std({ map: brushedTex('#24272d', '#5d636d', 3, [2, 3]), color: 0xffffff, metalness: 0.58, roughness: 0.46 });
  S.blackPaint = std({ color: 0x121419, roughness: 0.58, metalness: 0.28 });
  S.blackMatte = std({ color: 0x0b0d11, roughness: 0.82, metalness: 0.12 });
  S.whitePaint = std({ map: brushedTex('#c6ccd4', '#e8ecf0', 5, [2, 2]), color: 0xffffff, roughness: 0.52, metalness: 0.2 });
  S.whiteMatte = std({ color: 0xccd1d8, roughness: 0.68, metalness: 0.08 });
  S.goldPaint = std({ map: brushedTex('#b48a3e', '#ffe09a', 13, [2, 2]), color: 0xffffff, metalness: 0.78, roughness: 0.34 });
  S.goldMatte = std({ color: 0xcaa14c, metalness: 0.8, roughness: 0.3 });
  S.steel = std({ color: 0x8d939d, metalness: 0.9, roughness: 0.3 });
  S.darkAlu = std({ color: 0x3b3f47, metalness: 0.85, roughness: 0.36 });
  S.silver = std({ color: 0xbfc5cd, metalness: 0.85, roughness: 0.32 });
  S.copper = std({ color: 0xb87345, metalness: 0.92, roughness: 0.3 });
  S.rubber = std({ color: 0x08090b, roughness: 0.96 });
  S.beige = std({ map: grungeTex('#c8b587', 11, '#5b4626'), roughness: 0.84, metalness: 0.04 });
  S.beigeDark = std({ map: grungeTex('#7b6a4b', 12, '#332716'), roughness: 0.9, metalness: 0.05 });
  S.rust = std({ color: 0x4b3423, roughness: 0.95, metalness: 0.1 });
  S.dustMat = new THREE.MeshStandardMaterial({ map: dustAlpha(9), transparent: true, opacity: 0.66, roughness: 1, depthWrite: false, color: 0xa58f68 });
  S.dustMatLight = new THREE.MeshStandardMaterial({ map: dustAlpha(18), transparent: true, opacity: 0.34, roughness: 1, depthWrite: false, color: 0xa89472 });
  S.shadowMat = new THREE.MeshBasicMaterial({ map: shadowTex(), transparent: true, depthWrite: false, opacity: 0.85, color: 0x000000 });
  S.meshBlack = new THREE.MeshStandardMaterial({ map: meshAlpha('#12151a', 0.78, 15), alphaMap: meshAlpha('#12151a', 0.78, 15), transparent: true, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.6, metalness: 0.4 });
  S.meshWhite = new THREE.MeshStandardMaterial({ map: meshAlpha('#dfe3e8', 0.8, 15), alphaMap: meshAlpha('#dfe3e8', 0.8, 15), transparent: true, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.5, metalness: 0.3 });
  S.meshOld = new THREE.MeshStandardMaterial({ map: meshAlpha('#3b3831', 0.78, 13), alphaMap: meshAlpha('#3b3831', 0.78, 13), transparent: true, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.78, metalness: 0.2 });
  S.scratchGlass = scratchAlpha(7, 1.0);
  S.smudge = smudgeAlpha(21, 1.0);
  S.smudgeHeavy = smudgeAlpha(33, 1.8);
  S.dustOverlay = dustAlpha(29);
  S.streakTex = canvasTex(256, 512, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    for (let i = 0; i < 5; i++) {
      const x = 20 + i * 46;
      const gr = g.createLinearGradient(x, 0, x + 70, h);
      gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.45, `rgba(210,230,255,${0.10 + i * 0.015})`); gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 22, 0); g.lineTo(x - 34, h); g.lineTo(x - 58, h); g.closePath(); g.fill();
    }
  });
  return S;
}

function glassPanel(g, ctx, cfg) {
  const S = shared();
  const {
    x = 1.055, y = 3.12, z = 0.0, len = 4.06, h = 5.42, tint = 0x8fb6e6, opacity = 0.095,
    smudge = 0.55, heavy = false, scratch = 0.32, dust = 0, trim = S.blackPaint, gold = false, trimW = 0.045,
  } = cfg || {};
  const glassMat = phys({
    color: tint, metalness: 0.0, roughness: 0.05, transparent: true, opacity: opacity * 0.5, clearcoat: 0.8, clearcoatRoughness: 0.05,
    envMapIntensity: 0.75, side: THREE.DoubleSide, depthWrite: false, specularIntensity: 0.8, reflectivity: 0.85,
  });
  const pane = box(g, 0.022, h, len, glassMat, x, y, z);
  pane.renderOrder = 15;
  // edge strips
  for (const yy of [y - h / 2 - trimW / 2, y + h / 2 + trimW / 2]) box(g, 0.075, trimW, len + trimW * 2, trim, x - 0.02, yy, z);
  for (const zz of [z - len / 2 - trimW / 2, z + len / 2 + trimW / 2]) box(g, 0.075, h + trimW * 2, trimW, trim, x - 0.02, y, zz);
  // glass reflections / smudges / scratches
  if (heavy) {
    const smMat = new THREE.MeshBasicMaterial({ map: S.smudgeHeavy, transparent: true, opacity: 0.42, depthWrite: false, color: 0xcfe0ff, blending: THREE.NormalBlending });
    const sm = sidePlane(g, len * 0.96, h * 0.95, smMat, x + 0.014, y, z); sm.renderOrder = 16;
    const sm2 = mode => { };
    // extra hand wipes near the lower corner
    const smMat2 = new THREE.MeshBasicMaterial({ map: S.smudge, transparent: true, opacity: 0.42, depthWrite: false, color: 0xdfe9ff });
    const smB = sidePlane(g, len * 0.5, h * 0.42, smMat2, x + 0.015, y - h * 0.28, z + len * 0.25); smB.renderOrder = 16;
  } else if (smudge > 0) {
    const smMat = new THREE.MeshBasicMaterial({ map: S.smudge, transparent: true, opacity: smudge * 0.5, depthWrite: false, color: 0xd4e4ff });
    const sm = sidePlane(g, len * 0.94, h * 0.94, smMat, x + 0.014, y, z); sm.renderOrder = 16;
  }
  if (scratch > 0) {
    const scMat = new THREE.MeshBasicMaterial({ map: S.scratchGlass, transparent: true, opacity: scratch * 0.5, depthWrite: false, color: 0xe8f2ff, blending: THREE.AdditiveBlending });
    const sc = sidePlane(g, len * 0.9, h * 0.88, scMat, x + 0.016, y, z); sc.renderOrder = 17;
  }
  // diagonal sheen
  const sheenMat = new THREE.MeshBasicMaterial({ map: S.streakTex, transparent: true, opacity: 0.11, depthWrite: false, blending: THREE.AdditiveBlending });
  const sheen = sidePlane(g, len * 0.8, h * 0.9, sheenMat, x + 0.018, y, z); sheen.renderOrder = 18;
  if (dust > 0) {
    const dm = new THREE.MeshStandardMaterial({ map: S.dustOverlay, transparent: true, opacity: dust, roughness: 1, depthWrite: false, color: 0xb7a27e });
    const d = sidePlane(g, len * 0.96, h * 0.95, dm, x + 0.02, y, z); d.renderOrder = 19;
  }
  // thumbscrews at rear corners
  const screwMat = gold ? S.goldMatte : S.steel;
  for (const yy of [y - h / 2 + 0.28, y + h / 2 - 0.28]) {
    const sc = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.06, 14), screwMat); sc.rotation.z = Math.PI / 2; sc.position.set(x + 0.04, yy, z - len / 2 + 0.09); g.add(sc);
    box(g, 0.02, 0.02, 0.11, S.blackMatte, x + 0.075, yy, z - len / 2 + 0.09);
    box(g, 0.02, 0.11, 0.02, S.blackMatte, x + 0.075, yy, z - len / 2 + 0.09);
  }
}

function frontIO(g, { x = 0.35, y = 5.94, z = 1.84, trimMat, accent = '#36E0C2', width = 1.2 } = {}) {
  const S = shared();
  const tm = trimMat || S.blackPaint;
  box(g, width, 0.055, 0.34, tm, x, y + 0.02, z);
  // power button with glowing ring
  const pm = std({ color: 0x202329, metalness: 0.6, roughness: 0.3 });
  const btn = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.085, 0.06, 18), pm); btn.position.set(x - width / 2 + 0.18, y + 0.06, z + 0.02); g.add(btn);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.017, 6, 22), std({ color: accent, emissive: accent, emissiveIntensity: 1.7 }));
  ring.rotation.x = Math.PI / 2; ring.position.set(x - width / 2 + 0.18, y + 0.092, z + 0.02); g.add(ring);
  // USB ports
  for (let i = 0; i < 2; i++) {
    box(g, 0.16, 0.035, 0.075, std({ color: 0x07080a, roughness: 0.5 }), x - width / 2 + 0.44 + i * 0.23, y + 0.06, z + 0.035);
    box(g, 0.135, 0.022, 0.08, std({ color: 0x2c66c9, roughness: 0.5 }), x - width / 2 + 0.44 + i * 0.23, y + 0.06, z + 0.036);
  }
  // USB-C
  box(g, 0.13, 0.035, 0.085, std({ color: 0x08090b, roughness: 0.4 }), x + 0.18, y + 0.06, z + 0.035);
  // audio jacks
  for (let i = 0; i < 2; i++) {
    const j = new THREE.Mesh(new THREE.TorusGeometry(0.036, 0.012, 6, 14), std({ color: i === 0 ? 0x9fe762 : 0xff7aa8, roughness: 0.5 }));
    j.rotation.x = Math.PI / 2; j.position.set(x + width / 2 - 0.09 - i * 0.11, y + 0.095, z + 0.02); g.add(j);
  }
}

function feet(g, mat, xs = [-0.82, 0.82], zs = [-1.85, 1.85]) {
  for (const x of xs) for (const z of zs) {
    cyl(g, 0.15, 0.17, 0.30, mat, x, 0.15, z, { seg: 16 });
    cyl(g, 0.16, 0.16, 0.05, std({ color: 0x050607, roughness: 0.95 }), x, 0.025, z, { seg: 16 });
  }
}

// Basic chassis. Returns nothing; adds to g.
function chassis(g, cfg) {
  const S = shared();
  const {
    sideMat = S.darkSteel, topMat = S.blackPaint, frontFrameMat = S.blackPaint, trayMat = S.blackMatte, floorMat = S.blackPaint,
    accent = '#ffffff', feetMat = S.rubber, glass = null, open = false, rearMat = S.blackPaint, innerMat = null, tall = 5.92, width = 2.08,
  } = cfg;
  feet(g, feetMat);
  // base, top, back, left, tray
  box(g, width, 0.10, 4.36, floorMat, 0, 0.335, 0);
  box(g, width, 0.085, 4.36, topMat, 0, tall, 0);
  box(g, width, tall - 0.42, 0.065, rearMat, 0, (tall + 0.38) / 2, -2.18);
  box(g, 0.075, tall - 0.34, 4.36, sideMat, -1.00, (tall + 0.38) / 2, 0);
  box(g, 0.05, tall - 0.42, 4.32, trayMat, -0.355, (tall + 0.38) / 2, 0);
  // tray cut lines & grommets (black rubber frames near board right edge)
  const gromMat = std({ color: 0x050607, roughness: 0.95 });
  for (const yy of [2.05, 4.45]) box(g, 0.016, 0.34, 0.13, gromMat, -0.322, yy, 1.10);
  // glass or open side lip
  if (glass) glassPanel(g, null, { ...glass, trim: glass.trim || topMat, gold: glass.gold || false });
  else {
    box(g, 0.055, 0.08, 4.36, topMat, 1.01, tall - 0.08, 0);
    box(g, 0.055, 0.08, 4.36, topMat, 1.01, 0.40, 0);
    box(g, 0.055, tall - 0.45, 0.08, topMat, 1.01, (tall + 0.38) / 2, -2.16);
    box(g, 0.04, tall - 0.45, 0.07, topMat, 1.01, (tall + 0.38) / 2, 2.15);
    // exposed chassis lip with screw holes
    for (let i = 0; i < 5; i++) {
      const sc = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.03, 10), i % 2 ? S.rust : S.steel);
      sc.rotation.z = Math.PI / 2; sc.position.set(1.04, 0.7 + i * 1.1, -2.12); g.add(sc);
    }
  }
  // rear panel details: PSU cutout edge + expansion slot brackets (mostly hidden, visible at angle)
  for (let i = 0; i < 6; i++) box(g, 0.02, 0.11, 0.55, i % 2 ? S.steel : S.darkAlu, -0.98, 2.25 + i * 0.17, -2.22);
  // PSU rear socket + switch
  if (!open) {
    box(g, 0.06, 0.16, 0.28, S.blackMatte, -1.045, 0.88, -1.78);
    box(g, 0.02, 0.07, 0.05, std({ color: 0x15171a }), -1.08, 0.88, -1.72);
  }
}

// Motherboard + visible components. Returns connector positions.
function motherboard(g, ctx, cfg) {
  const S = shared();
  const {
    pcb, mat = std({ color: 0x10161a, roughness: 0.62, metalness: 0.22 }), hsMat = S.darkAlu, accent = '#ffffff',
    accentMat = null, ram = [], ramMat = null, old = false, dusty = false, title = 'B850', pcbSeed = 31,
    vrmText = 'VRM 12+2+1', chipText = 'B850', pcbOpts = {}, m2Labels = ['NVMe PCIe 4.0 · 1TB', 'NVMe PCIe 4.0 · 512GB'],
    wifi = true, gold = false, white = false, m2Count = 2, audio = true,
  } = cfg;
  const accMat = accentMat || std({ color: accent, emissive: accent, emissiveIntensity: 0.45, roughness: 0.35, metalness: 0.4 });
  // PCB itself
  box(g, 0.032, 2.84, 2.82, std({ color: pcbOpts.base || 0x0c1215, roughness: 0.66, metalness: 0.2 }), -0.30, 3.38, -0.28);
  const tex = pcbTex({ base: pcbOpts.base || '#0e1519', trace: pcbOpts.trace || '#1d3432', title, sub: pcbOpts.sub || 'REV 1.1 · DEC 2026', seed: pcbSeed, old: pcbOpts.old || old, gold });
  const pcbMat = std({ map: tex, color: 0xffffff, roughness: 0.56, metalness: 0.26 });
  sidePlane(g, 2.82, 2.84, pcbMat, -0.282, 3.38, -0.28);
  // brass standoffs + screws on top of board
  for (const [sy, sz] of [[1.15, -1.55], [1.15, 0.98], [2.25, -1.55], [2.25, 0.98], [1.15, -0.28], [3.95, -1.55], [4.48, 0.2], [3.95, 0.96]]) {
    const sc = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.025, 10), gold ? S.goldMatte : S.steel);
    sc.rotation.z = Math.PI / 2; sc.position.set(-0.258, sy + 1.0, sz); g.add(sc);
  }
  // VRM heatsinks (rear + top)
  const hsTop = hsMat;
  const hsAcc = accentMat || accMat;
  // rear VRM block
  box(g, 0.26, 0.82, 0.30, hsTop, -0.05, 4.18, -1.28);
  for (let i = 0; i < 8; i++) box(g, 0.12, 0.06, 0.06, hsMat, 0.09, 3.86 + i * 0.09, -1.28);
  box(g, 0.05, 0.11, 0.31, hsAcc, 0.085, 4.54, -1.28);
  // top VRM block
  box(g, 0.22, 0.26, 1.10, hsTop, -0.04, 4.64, -0.42);
  for (let i = 0; i < 9; i++) box(g, 0.16, 0.06, 0.075, hsMat, 0.08, 4.64, -0.91 + i * 0.122);
  box(g, 0.035, 0.05, 0.98, hsAcc, 0.07, 4.785, -0.42);
  const vrmTag = labelTex({ w: 768, h: 96, transparent: true, pad: 6, lines: [{ text: vrmText, size: 58, color: '#f2f5f9', weight: 900, align: 'left', gap: 62 }] });
  labelSide(g, 0.72, 0.08, vrmTag, 0.135, 4.64, -0.42);
  // rear I/O shroud with RGB logo strip
  box(g, 0.32, 0.40, 0.42, white ? S.whiteMatte : hsTop, 0.0, 4.32, -1.68);
  box(g, 0.025, 0.055, 0.34, hsAcc, 0.17, 4.42, -1.68);
  if (wifi) for (const dz of [-0.11, 0.11]) {
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.08, 10), S.goldMatte); post.rotation.z = Math.PI / 2; post.position.set(0.18, 4.22, -1.68 + dz); g.add(post);
  }
  // CPU socket + retention frame
  box(g, 0.07, 0.62, 0.62, std({ color: 0x23272d, roughness: 0.5, metalness: 0.5 }), -0.24, 4.02, -0.42);
  box(g, 0.095, 0.12, 0.70, S.silver, -0.20, 3.69, -0.42);
  box(g, 0.095, 0.12, 0.70, S.silver, -0.20, 4.35, -0.42);
  box(g, 0.095, 0.72, 0.11, S.silver, -0.20, 4.02, -0.79);
  box(g, 0.095, 0.72, 0.11, S.silver, -0.20, 4.02, -0.05);
  const lever = tubeMesh([[-0.14, 3.72, -0.82], [-0.09, 3.6, -0.93], [-0.05, 3.58, -0.80], [-0.06, 4.05, -0.87]], 0.018, S.silver, 18, 6); g.add(lever);
  // VRM capacitors & chokes
  const capBody = std({ color: old ? 0x2a2723 : 0x22252b, metalness: 0.35, roughness: 0.42 });
  const capTop = std({ color: 0x9ba1aa, metalness: 0.75, roughness: 0.35 });
  for (let i = 0; i < 7; i++) {
    const z = -1.05 + i * 0.155, y = 4.46 + (i % 2) * 0.03;
    cyl(g, 0.05, 0.052, 0.24, capBody, -0.13, y, z, { axis: 'x', seg: 12 });
    cyl(g, 0.048, 0.048, 0.02, capTop, -0.005, y, z, { axis: 'x', seg: 12 });
  }
  for (let i = 0; i < 4; i++) {
    cyl(g, 0.05, 0.052, 0.24, capBody, -0.13, 3.78 + i * 0.14, -1.12, { axis: 'x', seg: 12 });
    cyl(g, 0.048, 0.048, 0.02, capTop, -0.005, 3.78 + i * 0.14, -1.12, { axis: 'x', seg: 12 });
  }
  // chokes around VRM
  const chokeMat = std({ color: 0x30343b, roughness: 0.55, metalness: 0.35 });
  for (let i = 0; i < 5; i++) {
    box(g, 0.16, 0.15, 0.15, chokeMat, -0.08, 4.39, -1.00 + i * 0.16);
  }
  for (let i = 0; i < 4; i++) box(g, 0.15, 0.14, 0.14, chokeMat, -0.09, 3.86 + i * 0.14, -1.02);
  // RAM slots
  const slotMat = std({ color: white ? 0xd0d5dc : 0x14171c, roughness: 0.48, metalness: 0.22 });
  const slotZ = [0.36, 0.54, 0.72, 0.90];
  const latchMat = std({ color: white ? 0xf2f3f5 : 0x9ba1aa, roughness: 0.45 });
  slotZ.forEach((z, i) => {
    box(g, 0.11, 0.94, 0.072, (i === 1 || i === 3) ? accentMat || slotMat : slotMat, -0.235, 4.11, z);
    box(g, 0.12, 0.055, 0.06, latchMat, -0.235, 3.62, z);
    box(g, 0.12, 0.055, 0.06, latchMat, -0.235, 4.60, z);
    // pins inside slot
    box(g, 0.03, 0.83, 0.012, std({ color: gold ? 0xd9b968 : 0xc9a85a, metalness: 0.8, roughness: 0.3 }), -0.185, 4.11, z);
  });
  // RAM sticks
  ram.forEach((r, i) => {
    const stick = makeRAM(ctx, { ...r, ...(ramMat || {}) });
    const z = slotZ[r.slot != null ? r.slot : (ram.length === 2 ? [1, 3][i] : [0, 1, 2, 3][i])];
    stick.position.set(-0.20, 3.59, z);
    g.add(stick);
  });
  // PCIe slots
  const pcieMat = std({ color: 0x15181d, roughness: 0.5 });
  box(g, 0.13, 0.095, 1.95, pcieMat, -0.215, 3.32, -0.42);
  box(g, 0.07, 0.045, 1.95, S.silver, -0.17, 3.376, -0.42);
  box(g, 0.13, 0.08, 1.30, pcieMat, -0.215, 2.86, -0.55);
  box(g, 0.13, 0.08, 0.52, pcieMat, -0.215, 2.60, -0.92);
  // M.2 drives & shields (visible below the GPU)
  for (let i = 0; i < m2Count; i++) {
    const y = 2.405 - i * 0.33;
    const stick = box(g, 0.035, 0.105, 0.72, std({ color: i === 0 ? 0x1e2c4e : 0x2a1d3c, roughness: 0.55 }), -0.20, y, 0.52);
    // controller + NAND chips
    box(g, 0.035, 0.085, 0.14, std({ color: 0x0d0f13, roughness: 0.45 }), -0.176, y, 0.27);
    box(g, 0.035, 0.085, 0.16, std({ color: 0x0d0f13, roughness: 0.45 }), -0.176, y, 0.47);
    box(g, 0.035, 0.085, 0.16, std({ color: 0x0d0f13, roughness: 0.45 }), -0.176, y, 0.66);
    // slim heatsink plate with label
    const mLbl = labelTex({ w: 768, h: 96, bg: white ? '#e6e8ec' : '#0b0d11', border: accent, radius: 6, pad: 8, lines: [{ text: m2Labels[i] || 'NVMe SSD', size: 54, color: white ? '#14171c' : '#ffffff', weight: 900, align: 'left', gap: 60 }] });
    labelSide(g, 0.82, 0.095, mLbl, -0.135, y - 0.00, 0.56);
    box(g, 0.035, 0.13, 0.90, i === 0 ? (white ? S.whiteMatte : S.darkAlu) : (white ? S.whiteMatte : S.blackPaint), -0.158, y, 0.55);
  }
  // chipset heatsink with accent
  box(g, 0.15, 0.32, 0.62, hsMat, -0.15, 2.32, -0.92);
  for (let i = 0; i < 5; i++) box(g, 0.14, 0.035, 0.07, hsMat, -0.06, 2.20 + i * 0.06, -0.92);
  const chipTag = labelTex({ w: 512, h: 160, bg: '#0a0c10', border: accent, radius: 12, pad: 14, lines: [{ text: chipText, size: 76, color: '#ffffff', weight: 900, align: 'center', gap: 82 }, { text: 'PRO SERIES', size: 28, color: accent, weight: 800, align: 'center', gap: 34 }] });
  labelSide(g, 0.46, 0.20, chipTag, -0.068, 2.32, -0.92);
  // audio caps + tiny components
  if (audio) {
    for (let i = 0; i < 4; i++) {
      cyl(g, 0.042, 0.042, 0.18, std({ color: 0x1a1c20, roughness: 0.4, metalness: 0.3 }), -0.16, 2.12, 0.24 + i * 0.085, { axis: 'x', seg: 12 });
      cyl(g, 0.04, 0.04, 0.02, gold ? S.goldMatte : std({ color: 0xc6a15c, metalness: 0.8, roughness: 0.3 }), -0.06, 2.12, 0.24 + i * 0.085, { axis: 'x', seg: 12 });
    }
  }
  for (let i = 0; i < 18; i++) {
    const r = mulberry(seeded(7, i));
    box(g, 0.04, 0.04 + r() * 0.05, 0.06 + r() * 0.05, std({ color: 0x1b1e23, roughness: 0.6 }), -0.24, 2.12 + r() * 0.45, 0.15 + r() * 0.95);
  }
  // 24-pin ATX connector (side-facing) with pin grid
  const connMat = std({ color: white ? 0xe9ecf0 : 0x0e1014, roughness: 0.55 });
  box(g, 0.20, 0.86, 0.20, connMat, -0.13, 3.95, 1.00);
  for (let r = 0; r < 12; r++) for (let c = 0; c < 2; c++) box(g, 0.025, 0.038, 0.038, std({ color: 0xc9a55a, metalness: 0.7, roughness: 0.35 }), -0.018, 3.57 + r * 0.069, 0.96 + c * 0.075);
  // EPS 8-pin at top rear
  box(g, 0.18, 0.22, 0.42, connMat, -0.14, 4.67, -1.18);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 2; r++) box(g, 0.025, 0.036, 0.038, std({ color: 0xc9a55a, metalness: 0.7, roughness: 0.35 }), -0.025, 4.60 + c * 0.05, -1.31 + r * 0.075);
  // fan headers, front panel header, USB3 header
  for (const [yy, zz] of [[4.84, -0.62], [4.84, -0.22], [2.02, 0.82], [2.02, 0.45]]) box(g, 0.08, 0.055, 0.15, std({ color: 0xdadde2, roughness: 0.5 }), -0.24, yy, zz);
  box(g, 0.10, 0.11, 0.42, std({ color: 0x25334c, roughness: 0.5 }), -0.23, 2.24, -0.25);
  // debug LEDs
  for (let i = 0; i < 4; i++) box(g, 0.02, 0.035, 0.035, std({ color: i === 0 ? 0xff3b3b : 0x2b2f36, emissive: i === 0 ? 0xff2020 : 0x000000, emissiveIntensity: 2 }), -0.262, 4.78, 0.84 + i * 0.055);
  // dust layer on board for old builds
  if (dusty) {
    const dm = new THREE.MeshStandardMaterial({ map: dustAlpha(43), transparent: true, opacity: 0.62, roughness: 1, depthWrite: false, color: 0xa89570 });
    const d = sidePlane(g, 2.72, 2.7, dm, -0.25, 3.38, -0.28); d.renderOrder = 8;
  }
  return { atx: V3(-0.01, 3.95, 1.0), eps: V3(-0.03, 4.67, -1.18) };
}

function seeded(a, b) { return (a * 7349 + b * 1931 + 17) >>> 0; }

// PSU shroud (high tiers) or exposed PSU
function psuShroud(g, ctx, cfg) {
  const S = shared();
  const { mat = S.blackMatte, accent = '#ffffff', accentMat = null, label = '850W · 80+ GOLD', sub = 'FULLY MODULAR · ATX 3.1', white = false, gold = false, lcd = null, rgbBar = false, y = 1.02, topY = 1.47, zFront = 1.72, zBack = -1.92, xFront = 0.955, xBack = -0.32 } = cfg;
  const cx = (xFront + xBack) / 2, w = xFront - xBack, cy = (topY + 0.37) / 2, h = topY - 0.37, cz = (zFront + zBack) / 2, len = zFront - zBack;
  box(g, w, h, len, mat, cx - 0.06, cy, cz); // main body
  // front lip (glass-facing wall)
  box(g, 0.06, h + 0.02, len + 0.02, mat, xFront - 0.03, cy, cz);
  // top plate with slight bevel lip
  box(g, w + 0.04, 0.055, len + 0.02, mat, cx, topY, cz);
  // accent edge strip on the front lip
  const stripMat = accentMat || std({ color: accent, emissive: accent, emissiveIntensity: rgbBar ? 1.6 : 0.45, roughness: 0.32, metalness: 0.5 });
  box(g, 0.025, 0.035, len * 0.94, stripMat, xFront + 0.012, topY - 0.035, cz);
  // vent slots near rear
  for (let i = 0; i < 9; i++) box(g, 0.018, 0.045, 0.28, std({ color: 0x050607, roughness: 0.9 }), xFront + 0.006, 0.62 + i * 0.065, zBack + 0.42);
  // label
  const lbl = labelTex({ w: 900, h: 220, bg: white ? '#e6e9ed' : '#0a0c10', border: accent, radius: 10, pad: 22, lines: [{ text: label, size: 76, color: white ? '#10141a' : '#ffffff', weight: 900, align: 'left', gap: 86 }, { text: sub, size: 32, color: white ? '#39414d' : accent, weight: 700, align: 'left', gap: 38 }] });
  labelSide(g, 1.22, 0.30, lbl, xFront + 0.024, 0.92, zBack + 1.22);
  // warning triangle sticker
  const warn = labelTex({ w: 220, h: 220, bg: '#e8c22f', border: '#111', radius: 12, pad: 14, lines: [{ text: 'CAUTION', size: 40, color: '#111', weight: 900, align: 'center', gap: 48 }, { text: 'HOT SURFACE', size: 28, color: '#111', weight: 900, align: 'center', gap: 32 }, { text: '⚡ HIGH VOLTAGE', size: 24, color: '#111', weight: 800, align: 'center', gap: 28 }] });
  labelSide(g, 0.20, 0.20, warn, xFront + 0.025, 1.29, zBack + 1.95, { rotZ: 0.04 });
  if (lcd) {
    const t = lcd ? lcdTex(lcd, { accent, w: 640, h: 300 }) : null;
    const m = new THREE.MeshBasicMaterial({ map: t, toneMapped: false });
    const scr = sidePlane(g, 0.78, 0.36, m, xFront + 0.032, 1.13, zFront - 0.62);
    box(g, 0.04, 0.44, 0.86, gold ? S.goldPaint : S.blackPaint, xFront + 0.02, 1.13, zFront - 0.62);
    ctx.lcds.push(scr);
    glowSprite(g, accent, 1.2, xFront + 0.12, 1.13, zFront - 0.62, 0.28);
  }
  if (gold) {
    box(g, 0.045, 0.035, len * 0.96, S.goldMatte, xFront + 0.018, 0.52, cz);
    box(g, 0.045, 0.02, len * 0.96, S.goldMatte, xFront + 0.018, 1.39, cz);
  }
}

function exposedPSU(g, ctx, cfg) {
  const S = shared();
  const { label, sub = '', mat = S.darkAlu, accent = '#ffcf40', psuW = 500, old = false, bodyColor = 0x8d9096, fanR = 0.31, z = -1.12, y = 0.86, labelRot = 0, dusty = false } = cfg;
  const bodyMat = old ? std({ map: grungeTex('#9a927c', 23, '#40351f'), roughness: 0.8, metalness: 0.22 }) : mat;
  box(g, 1.42, 0.96, 1.62, bodyMat, -0.14, y, z);
  // rear honeycomb/fan grille
  const grilleMat = accent;
  const gr = new THREE.Mesh(new THREE.TorusGeometry(fanR + 0.05, 0.022, 6, 28), S.steel); gr.rotation.y = Math.PI / 2; gr.position.set(0.58, y, z - 0.1); g.add(gr);
  for (let k = 0; k < 5; k++) {
    const rr = fanR * (1 - k * 0.19);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(rr, 0.012, 5, 24), S.darkAlu); ring.rotation.y = Math.PI / 2; ring.position.set(0.585, y, z - 0.1); g.add(ring);
  }
  for (let k = 0; k < 4; k++) {
    const sp = box(g, 0.018, fanR * 2.05, 0.025, S.darkAlu, 0.59, y, z - 0.1, {});
    sp.rotation.x = k * Math.PI / 4;
  }
  // spinning PSU fan behind grille
  const fan = makeFan(ctx, {
    r: fanR, depth: 0.12, frameMat: S.blackMatte, bladeMat: std({ color: 0x2a2c31, roughness: 0.6, side: THREE.DoubleSide }),
    hubMat: S.blackMatte, blades: 7, speed: 3.1, phase: 0.4, cheap: true, sticker: old ? 'DELL' : 'PSU', stickerColor: accent, dust: dusty,
  });
  fan.group.position.set(0.49, y, z - 0.1); g.add(fan.group);
  // label sticker on the glass-facing side
  const lbl = labelTex({ w: 1024, h: 320, bg: old ? '#d6cfb8' : '#111419', border: accent, radius: 12, pad: 22, stripes: true, wear: old ? 3 : 1,
    lines: [
      { text: label, size: 88, color: old ? '#2c271d' : '#ffffff', weight: 900, align: 'left', gap: 96 },
      { text: sub || `${psuW}W · 80 PLUS`, size: 42, color: old ? '#4b402a' : accent, weight: 800, align: 'left', gap: 50 },
      { text: 'MODEL ' + (old ? 'H300NM-00' : 'BN' + psuW + '-26') + '   AC 100-240V', size: 26, color: old ? '#514632' : '#9aa2ad', weight: 700, align: 'left', gap: 30 },
    ] });
  labelSide(g, 1.22, 0.38, lbl, 0.596, y + 0.03, z + 0.14, { rotZ: labelRot });
  // barcode tag & warranty seal
  labelSide(g, 0.34, 0.12, barcodeTex(), 0.599, y - 0.31, z - 0.33);
  // ketchup-and-mustard nozzle sockets at top
  const sides = [[-0.2, -0.45], [0.2, -0.35], [-0.1, -0.62], [0.3, -0.58]];
  sides.forEach(([sx, sz], i) => box(g, 0.26, 0.06, 0.20, std({ color: i % 2 ? 0x2f2f2a : 0x16171a, roughness: 0.6 }), sx, y + 0.51, z + sz));
  if (dusty) {
    const dMat = new THREE.MeshStandardMaterial({ map: dustAlpha(52), transparent: true, opacity: 0.8, roughness: 1, depthWrite: false, color: 0xa9936a });
    const d = sidePlane(g, 1.5, 1.0, dMat, 0.602, y, z - 0.02); d.renderOrder = 9;
  }
  return { topY: y + 0.5, z, xCable: 0.24 };
}

// 2.5" SSD & 3.5" HDD props
function drive25(g, cfg) {
  const { x = 0.52, y = 0.62, z = 0.6, rotZ = 0, title = '256GB SSD', sub = 'SATA III · 2.5 INCH', color = '#5ad06a', bg = '#12161b', used = false } = cfg;
  const grp = new THREE.Group();
  box(grp, 0.13, 0.72, 1.02, std({ color: used ? 0x77746a : 0x1b1e23, roughness: 0.5, metalness: 0.55 }), 0, 0, 0);
  const lbl = labelTex({ w: 768, h: 512, bg, border: color, radius: 18, pad: 28, stripes: true, wear: used ? 2 : 0,
    lines: [{ text: title, size: 96, color: '#ffffff', weight: 900, align: 'left', gap: 110 }, { text: sub, size: 40, color, weight: 800, align: 'left', gap: 56 }, { text: used ? 'SPARE · HEALTH 94%' : 'SATA 6Gb/s · 7mm', size: 30, color: '#b7c0cb', weight: 700, align: 'left', gap: 34 }] });
  labelSide(grp, 0.66, 0.92, lbl, 0.069, 0, 0);
  labelSide(grp, 0.36, 0.12, barcodeTex(), 0.071, -0.28, 0.2);
  grp.position.set(x, y, z); grp.rotation.z = rotZ; g.add(grp); return grp;
}
function drive35(g, cfg) {
  const { x = 0.15, y = 0.95, z = 0.95, rotZ = 0, title = '500GB HDD', sub = '7200 RPM · REFURB', used = true } = cfg;
  const grp = new THREE.Group();
  box(grp, 0.20, 1.0, 0.72, std({ color: used ? 0x5e5a50 : 0x23262d, roughness: 0.55, metalness: 0.5 }), 0, 0, 0);
  const lbl = labelTex({ w: 512, h: 640, bg: '#d7d0b9', border: '#51452f', radius: 12, pad: 22, wear: 4,
    lines: [{ text: title, size: 70, color: '#1c1810', weight: 900, align: 'center', gap: 84 }, { text: sub, size: 34, color: '#443724', weight: 800, align: 'center', gap: 42 }, { text: 'SEAGATE · PULLED', size: 26, color: '#5d5038', weight: 700, align: 'center', gap: 34 }], barcode: true });
  labelSide(grp, 0.62, 0.92, lbl, 0.103, 0, 0);
  grp.position.set(x, y, z); grp.rotation.z = rotZ; g.add(grp); return grp;
}

// Dust blobs, cobweb lines, air clumps
function addDust(g, ctx, cfg = {}) {
  const S = shared();
  const { level = 1, seed = 5, cobweb = true, topY = 5.86 } = cfg;
  const r = mulberry(seed);
  // floating dust clumps on the floor and shroud
  for (let i = 0; i < 26 * level; i++) {
    const cl = new THREE.Mesh(new THREE.SphereGeometry(0.055 + r() * 0.075, 7, 5), std({ color: new THREE.Color().setHSL(0.10, 0.22, 0.42 + r() * 0.14), roughness: 1 }));
    cl.scale.set(0.5 + r() * 0.9, 0.22 + r() * 0.3, 0.6 + r() * 1.1);
    cl.position.set(-0.2 + r() * 1.05, 0.41 + (r() > 0.6 ? r() * 0.9 : 0), -1.8 + r() * 3.4);
    g.add(cl);
  }
  // dust blankets on the PSU/top of shroud/drive cage
  for (let i = 0; i < 4; i++) {
    const cl = new THREE.Mesh(new THREE.SphereGeometry(0.25 + r() * 0.22, 8, 5), std({ color: 0x93856c, roughness: 1 }));
    cl.scale.set(0.7, 0.14, 1.5); cl.position.set(0.32 + r() * 0.3, 0.43 + r() * 0.6, -1.5 + r() * 2.8); g.add(cl);
  }
  // cobweb strands in the top front corner
  if (cobweb) {
    const webMat = new THREE.LineBasicMaterial({ color: 0xc8c2b2, transparent: true, opacity: 0.34 });
    const pts = [[0.95, topY - 0.05, 1.7], [0.5, topY - 0.45, 2.1], [0.92, topY - 0.75, 2.12], [0.55, topY - 0.2, 2.12], [0.98, topY - 0.6, 1.95]];
    for (let i = 0; i < pts.length; i++) for (let j = i + 1; j < pts.length; j++) {
      if ((i + j) % 2 === 0 || j === i + 1) {
        const geo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(...pts[i]), new THREE.Vector3(...pts[j])]);
        g.add(new THREE.Line(geo, webMat));
      }
    }
  }
  // warm dusty glow
  glowSprite(g, '#d9b06a', 2.2, 0.55, 3.6, 0.6, 0.16);
}

// helper for zip ties
function zipTie(g, x, y, z, rot = 0, len = 0.5, mat = null) {
  const m = mat || std({ color: 0x0c0d10, roughness: 0.6 });
  const t = box(g, 0.028, 0.022, len, m, x, y, z); t.rotation.x = rot;
  const head = box(g, 0.06, 0.05, 0.07, m, x, y, z - len / 2 + 0.02); head.rotation.x = rot;
}

// route 24-pin cable clean or messy
function routeCables(g, ctx, cfg) {
  const S = shared();
  const {
    conn, mode = 'clean', psu = null, white = false, gold = false, braidColor = '#16181d', gpuPowers = [], gpuBundles = 1,
    style = 'sleeved', accent = '#ffffff', zip = true, fpWires = true,
  } = cfg;
  const atx = [conn.atx.x, conn.atx.y, conn.atx.z], eps = [conn.eps.x, conn.eps.y, conn.eps.z];
  const startY = psu ? psu.topY : 1.49;
  const cleanMat = cableMat(braidColor, gold ? '#c9a35a' : (white ? '#ffffff' : '#4a505e'), 8);
  const combMat = gold ? S.goldMatte : (white ? S.whiteMatte : S.blackPaint);
  if (mode === 'messy') {
    const colors = ['#d8b026', '#b83a2e', '#1a1a1a', '#d86a28', '#c9c2a8'];
    const wires = [];
    const ps = psu || { xCable: 0.2, topY: 1.32, z: -1.0 };
    // 24-pin: individual ketchup/mustard wires looping wildly
    for (let i = 0; i < 10; i++) {
      const zEnd = atx[2] - 0.075 + (i % 2) * 0.15, yEnd = atx[1] + 0.36 - Math.floor(i / 2) * 0.095;
      const loop = (i % 3 - 1) * 0.28;
      const sx = ps.xCable - 0.2 + (i % 4) * 0.1, sz = ps.z + 0.9 - (i % 3) * 0.15;
      wires.push({ color: colors[i % colors.length], radius: 0.021, points: [
        [sx, startY, sz], [sx + 0.28, startY + 0.25 + (i % 4) * 0.08, sz + 0.28], [0.55 + loop, 2.25 + (i % 5) * 0.24, 0.55 + (i % 3) * 0.22],
        [0.28 - loop * 0.4, 3.35 + (i % 4) * 0.13, 0.92 + (i % 2) * 0.16], [atx[0] - 0.04, yEnd, zEnd],
      ] });
    }
    // extra slack loops
    for (let i = 0; i < 3; i++) wires.push({ color: colors[(i + 1) % 3], radius: 0.024, points: [
      [0.2, startY, ps.z + 0.8], [0.78, 1.7 + i * 0.15, 0.65 - i * 0.3], [0.84, 2.6 + i * 0.2, 0.82 - i * 0.25], [0.62, 3.0 + i * 0.1, 0.86], [atx[0], atx[1] - 0.2 + i * 0.2, atx[2] + 0.05],
    ] });
    // EPS wires up the rear
    for (let i = 0; i < 4; i++) wires.push({ color: i % 2 ? '#d8b026' : '#1b1b1b', radius: 0.021, points: [
      [ps.xCable - 0.2, startY, ps.z - 0.3], [-0.12, 2.2 + i * 0.15, -1.68 + i * 0.07], [0.12 + (i % 2) * 0.1, 3.6 + i * 0.18, -1.58], [0.1, 4.55, -1.38], [eps[0], eps[1] + 0.15 - i * 0.09, eps[2] - 0.14 + (i % 2) * 0.2],
    ] });
    // GPU wires
    gpuPowers.forEach((pw, gi) => {
      const n = gi === 0 ? 4 : 3;
      for (let i = 0; i < n; i++) {
        const off = (i - (n - 1) / 2) * 0.055;
        wires.push({ color: i % 2 ? '#d8b026' : '#181818', radius: 0.022, points: [
          [ps.xCable - 0.1 + gi * 0.15, startY, ps.z + 0.95 + gi * 0.12], [0.82, 1.85 + i * 0.07 + gi * 0.2, 0.4 - gi * 0.2], [0.86, 2.7 + i * 0.05, 0.34 - gi * 0.25],
          [0.62, pw.y - 0.45, pw.z + 0.05], [pw.x + 0.02, pw.y - 0.02, pw.z + off],
        ] });
      }
    });
    makeLooseWires(g, wires);
    // a slack loop of orange/red SATA power
    makeLooseWires(g, [0, 1, 2].map(i => ({ color: ['#c8422f', '#e0b02e', '#1a1a1a'][i], radius: 0.024, points: [
      [0.22, startY, ps.z + 0.8], [0.82, 1.25, 1.5], [0.86, 1.0, 0.8 - i * 0.1], [0.64, 0.72, 0.84],
    ] })));
    // zip ties
    zipTie(g, 0.6, 2.72, 0.62, 0.8, 0.65);
    zipTie(g, 0.52, 3.2, 0.82, 1.35, 0.42);
    // front panel ribbon
    const ribMat = std({ color: 0x1a1a1d, roughness: 0.8, side: THREE.DoubleSide });
    ribbonCable(g, [[0.8, 5.45, 1.95], [0.85, 4.6, 1.68], [0.74, 2.6, 1.2], [0.25, 2.22, 0.55]], [[0.8, 5.3, 1.95], [0.7, 4.55, 1.58], [0.62, 2.55, 1.12], [0.2, 2.15, 0.5]], ribMat, 0.3, 22);
    return;
  }
  // CLEAN / TIDY ROUTING
  const axSleeve = style === 'zip' ? std({ color: 0x17191e, roughness: 0.72, metalness: 0.05 }) : cleanMat;
  if (style === 'zip') {
    // tidy zip-tied bundle of four black cables
    makeCableBundle(g, [[psu ? 0.30 : 0.42, startY, psu ? psu.z + 0.95 : 0.95], [0.16, 1.82, 1.04], [0.10, 2.62, 1.04], [0.12, 3.34, 1.02], [atx[0] + 0.04, atx[1] - 0.12, atx[2] - 0.02]], { count: 4, radius: 0.036, spread: 0.075, material: axSleeve, combs: [[0.11, 2.35, 1.05], [0.11, 3.12, 1.04]], combMat: std({ color: 0x0a0b0d, roughness: 0.7 }) });
  } else {
    makeCableBundle(g, [[psu ? 0.45 : 0.55, startY, psu ? psu.z + 1.0 : 0.98], [0.30, 1.80, 1.08], [0.20, 2.55, 1.08], [0.20, 3.32, 1.05], [atx[0] + 0.04, atx[1] - 0.12, atx[2] - 0.02]], { count: 7, radius: 0.036, spread: 0.10, material: axSleeve, combs: [[0.20, 2.05, 1.08], [0.20, 2.62, 1.08], [0.20, 3.2, 1.06]], combMat });
  }
  // EPS 8-pin bundle - rises at rear edge
  const epsMat = style === 'zip' ? std({ color: 0x17191e, roughness: 0.72 }) : cleanMat;
  makeCableBundle(g, [[psu ? 0.1 : 0.05, startY, psu ? -1.55 : -1.8], [0.05, 2.15, -1.66], [-0.05, 3.25, -1.62], [0.03, 4.28, -1.5], [eps[0] + 0.02, eps[1] + 0.04, eps[2] - 0.12]], { count: 4, radius: 0.03, spread: 0.075, material: epsMat, combs: [[-0.02, 3.28, -1.62], [0.0, 4.08, -1.52]], combMat });
  // GPU power bundles
  gpuPowers.forEach((pw, gi) => {
    const zBase = psu ? (psu.z + 1.28 + gi * 0.05) : (0.55 + gi * 0.15);
    const zTop = pw.z + 0.12;
    const mat = cleanMat;
    const pts = [[0.5, startY, zBase], [0.66, 1.78, zBase + 0.08], [0.62, 2.36, zTop - 0.16], [0.58, pw.y - 0.62, zTop], [0.54, pw.y - 0.24, pw.z + 0.04], [pw.x + 0.02, pw.y + 0.02, pw.z]];
    makeCableBundle(g, pts, { count: 6, radius: 0.034, spread: 0.085, material: mat, combs: [[0.61, 2.3, zTop - 0.22], [0.55, pw.y - 0.42, pw.z + 0.1]], combMat });
  });
  // front-panel thin wires tucked along the front frame
  if (fpWires) {
    const fpMat = std({ color: gold ? 0xb09055 : (white ? 0xd9dde3 : 0x121418), roughness: 0.8 });
    makeCableBundle(g, [[0.6, 5.88, 1.94], [1.0, 5.1, 1.96], [0.96, 3.2, 1.86], [0.72, 2.22, 1.3], [0.2, 2.12, 0.72]], { count: 3, radius: 0.014, spread: 0.035, material: fpMat, tubular: 42 });
  }
}

// ================================================================== TIER BUILDERS
function buildT0(ctx) {
  const S = shared(); const g = new THREE.Group();
  const accent = '#E8B85A';
  chassis(g, {
    sideMat: S.beigeDark, topMat: S.beige, frontFrameMat: S.beige, trayMat: S.beigeDark, floorMat: S.beigeDark, rearMat: S.darkSteel, feetMat: S.rubber, open: true, glass: null,
  });
  // beige front bezel with drive bays
  box(g, 2.08, 5.56, 0.15, S.beige, 0, 3.12, 2.215);
  // aged drive bay plates
  for (let i = 0; i < 3; i++) {
    const y = 4.92 - i * 0.53;
    box(g, 1.66, 0.42, 0.06, std({ map: grungeTex(i % 2 ? '#c4b183' : '#b8a576', 40 + i, '#574324'), roughness: 0.82 }), -0.08, y, 2.30);
    box(g, 1.42, 0.045, 0.02, std({ color: 0x2b2418, roughness: 0.9 }), -0.08, y - 0.17, 2.335);
    box(g, 1.55, 0.03, 0.03, S.beigeDark, -0.08, y + 0.17, 2.335);
    // eject button
    box(g, 0.12, 0.055, 0.03, S.beigeDark, 0.60, y - 0.09, 2.34);
    box(g, 0.04, 0.02, 0.022, std({ color: 0x6adb68, emissive: 0x3dbb3a, emissiveIntensity: 0.7 }), 0.48, y - 0.09, 2.342);
  }
  // floppy bay
  box(g, 1.46, 0.15, 0.045, S.beigeDark, -0.08, 3.23, 2.30);
  box(g, 0.98, 0.035, 0.02, std({ color: 0x15120c, roughness: 0.9 }), -0.15, 3.23, 2.33);
  // power button & LEDs
  const pwr = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.125, 0.075, 20), std({ map: grungeTex('#bbaa7d', 31, '#58472b'), roughness: 0.8 })); pwr.rotation.x = Math.PI / 2; pwr.position.set(0.78, 5.46, 2.325); g.add(pwr);
  cyl(g, 0.045, 0.045, 0.03, std({ color: 0x63ff6a, emissive: 0x37ff42, emissiveIntensity: 1.6 }), 0.56, 5.42, 2.30, { axis: 'z', seg: 14 });
  // DELL badge
  const badge = labelTex({ w: 512, h: 128, transparent: true, pad: 4, lines: [{ text: 'DELL', size: 92, color: '#d9d7cc', weight: 900, align: 'center', gap: 96 }] });
  labelFront(g, 0.62, 0.155, badge, 0.05, 5.46, 2.335);
  // lower vent grille
  const grille = frontPlane(g, 1.45, 0.86, new THREE.MeshStandardMaterial({ map: meshAlpha('#2a2318', 0.8, 14), alphaMap: meshAlpha('#2a2318', 0.8, 14), transparent: true, alphaTest: 0.4, roughness: 0.85, side: THREE.DoubleSide }), -0.06, 1.82, 2.305);
  for (let i = 0; i < 9; i++) box(g, 1.52, 0.035, 0.03, S.beigeDark, -0.06, 1.46 + i * 0.09, 2.325);
  // Linux sticker, refurb tag, asset label
  labelFront(g, 0.78, 0.39, linuxStickerTex(), 0.2, 2.72, 2.345, { rotZ: -0.035 });
  labelFront(g, 0.56, 0.24, smallTagTex('REFURB · GRADE B', { bg: '#d9ff43', fg: '#131608', w: 640, h: 190, size: 62 }), -0.26, 3.35, 2.34, { rotZ: 0.05 });
  labelFront(g, 0.36, 0.13, barcodeTex(), -0.26, 2.36, 2.34);
  // dusty smears all over the front
  const grime = new THREE.MeshStandardMaterial({ map: dustAlpha(61), transparent: true, opacity: 0.72, roughness: 1, depthWrite: false, color: 0xa18b63 });
  frontPlane(g, 1.95, 4.2, grime, 0, 2.45, 2.325);
  // board
  const conn = motherboard(g, ctx, {
    pcb: { base: '#17361f', trace: '#2c5c33', old: true, sub: 'REV A00 · 2012', seed: 11 }, title: 'Q77 EXPRESS', hsMat: S.darkAlu, accent,
    old: true, dusty: true, vrmText: 'VRM 4+1 PHASE', chipText: 'Q77', wifi: false, m2Count: 0, m2Labels: [],
    ram: [{ bare: true, old: true }, { bare: true, old: true, slot: 2 }],
  });
  // hide M2 nonexistent: m2Count 0 works; stock cooler + dust
  const cooler = makeStockCooler(ctx, { dusty: true }); cooler.position.set(-0.10, 4.02, -0.42); g.add(cooler);
  // no GPU — a bent slot cover with "VGA" label on rear; add onboard port block
  box(g, 0.4, 0.52, 0.06, S.steel, -0.22, 3.32, -1.74);
  // old beige PSU exposed, dusty
  const psu = exposedPSU(g, ctx, { label: 'DELL 300W', sub: 'MODEL H300NM-00 · 80 PLUS', psuW: 300, old: true, accent: '#d6b65a', y: 0.86, z: -1.22, dusty: true, fanR: 0.30 });
  drive25(g, { x: 0.56, y: 0.77, z: 0.74, title: '256GB SSD', sub: 'SPARE · LINUX MINT', color: '#8fe36a', used: true });
  drive35(g, { x: 0.22, y: 1.28, z: -0.1, title: '500GB HDD', sub: '7200 RPM · 2011', used: true });
  // SATA cables: red data + black power
  makeLooseWires(g, [
    { color: '#b5342b', radius: 0.022, points: [[0.58, 0.55, 0.27], [0.78, 0.8, -0.1], [0.62, 1.9, -0.4], [0.1, 2.25, -0.3], [-0.05, 2.1, 0.25]] },
    { color: '#171717', radius: 0.022, points: [[0.58, 0.98, 0.27], [0.84, 1.34, 0.0], [0.7, 1.42, 0.5], [0.45, 1.35, 0.78]] },
  ]);
  // rear 80mm beige old fan (axis Z exhaust)
  const rfan = makeFan(ctx, { r: 0.33, depth: 0.19, frameMat: S.beigeDark, bladeMat: std({ color: 0x8f856d, roughness: 0.85, side: THREE.DoubleSide }), hubMat: S.beigeDark, blades: 7, speed: 2.1, phase: 0.3, cheap: true, wobble: 0.04, sticker: '80MM', stickerColor: '#c5bda9', dust: true });
  rfan.group.rotation.y = Math.PI / 2; rfan.group.position.set(0.22, 4.22, -2.05); g.add(rfan.group);
  // messy cables
  routeCables(g, ctx, { conn, mode: 'messy', psu, white: false, gpuPowers: [], accent });
  addDust(g, ctx, { level: 2, seed: 5, cobweb: true });
  // fan cable from stock cooler draped over board
  makeLooseWires(g, [{ color: '#222', radius: 0.016, points: [[-0.05, 4.4, -0.1], [0.1, 4.78, 0.15], [-0.02, 4.84, -0.22], [-0.2, 4.82, -0.3]] }]);
  g.userData.tier = 't0';
  return g;
}

function buildT200(ctx) {
  const S = shared(); const g = new THREE.Group();
  const accent = '#FF7A45';
  const scrMetal = std({ map: brushedTex('#34343a', '#6f6d68', 18, [2, 3]), color: 0xffffff, metalness: 0.5, roughness: 0.58 });
  chassis(g, { sideMat: scrMetal, topMat: scrMetal, frontFrameMat: S.blackPaint, trayMat: std({ color: 0x3b3830, roughness: 0.72, metalness: 0.38 }), floorMat: S.blackPaint, open: true, rearMat: S.darkAlu, feetMat: S.rubber });
  // mesh front (old, dented) + wedge frame
  box(g, 2.08, 0.16, 0.13, S.blackPaint, 0, 5.72, 2.2);
  box(g, 2.08, 0.14, 0.13, S.blackPaint, 0, 0.48, 2.2);
  box(g, 0.12, 5.4, 0.13, S.blackPaint, -0.98, 3.1, 2.2);
  box(g, 0.12, 5.4, 0.13, S.blackPaint, 0.98, 3.1, 2.2);
  frontPlane(g, 1.86, 5.12, S.meshOld, 0, 3.1, 2.235);
  // bent bay cover + missing panel gap
  const bay = box(g, 0.72, 0.42, 0.045, scrMetal, -0.56, 5.05, 2.28); bay.rotation.z = 0.08;
  box(g, 0.66, 0.42, 0.04, S.blackPaint, 0.24, 5.05, 2.27);
  const dent = box(g, 0.42, 1.45, 0.035, scrMetal, 0.72, 2.15, 2.285); dent.rotation.z = -0.06;
  // old stickers
  labelFront(g, 0.64, 0.32, smallTagTex('SCAVENGED', { bg: '#ff7a45', fg: '#1b0903', w: 640, h: 300, size: 96 }), -0.48, 2.92, 2.31, { rotZ: -0.06 });
  labelFront(g, 0.38, 0.19, linuxStickerTex(), 0.42, 4.25, 2.31, { rotZ: 0.04 });
  labelFront(g, 0.34, 0.12, barcodeTex(), 0.34, 3.2, 2.31, { rotZ: -0.02 });
  // top I/O + dangling power button
  frontIO(g, { x: 0.3, y: 5.95, z: 1.5, trimMat: S.blackPaint, accent, width: 1.0 });
  // board (older B450-ish, black/green, dusty)
  const conn = motherboard(g, ctx, {
    pcb: { base: '#141c18', trace: '#2b3a31', old: false, seed: 22, sub: 'REV 1.0 · B450' }, title: 'B450M PRO', hsMat: S.darkAlu, accent, old: true, dusty: true, vrmText: 'VRM 4+2 PHASE', chipText: 'B450', wifi: false, m2Count: 1, m2Labels: ['NVMe · 256GB'],
    ram: [{ bare: true }, { bare: true, slot: 2 }],
  });
  const cooler = makeStockCooler(ctx, { dusty: true, accent: '#ffb38e' }); cooler.position.set(-0.08, 4.02, -0.42); g.add(cooler);
  // GPU: used GTX 1050 Ti, single fan, scuffed, sagging
  const gpu = makeGPU(ctx, {
    L: 1.58, H: 0.86, fanN: 1, power: 'none', brand: 'GTX 1050 Ti', sub: '4GB GDDR5 · USED', accent: '#ffb38e', brandColor: '#ffb38e',
    shroudMat: std({ map: grungeTex('#55514a', 27, '#28231c'), roughness: 0.74, metalness: 0.2 }), backMat: std({ color: 0x3a3631, metalness: 0.5, roughness: 0.66 }), finsMat: std({ color: 0x807e78, metalness: 0.7, roughness: 0.48 }),
    fanSticker: 'DUAL', used: true, dusty: true, serial: true, sag: -0.035, fanSpeed: 5.0, cheap: true,
    sticker: { text: 'USED · $71', bg: '#e8dfc8', fg: '#2a2115', rot: -0.1 },
  });
  gpu.group.position.set(0.18, 3.34, -1.22); g.add(gpu.group);
  // PSU: no-name 500W, exposed, messy
  const psu = exposedPSU(g, ctx, { label: '500W PSU', sub: 'NO NAME · 80+ ????', psuW: 500, old: false, accent: '#ffb04a', y: 0.86, z: -1.2, dusty: true, fanR: 0.3 });
  drive35(g, { x: 0.16, y: 1.22, z: 0.05, title: '500GB HDD', sub: 'PULLED · 2016', used: true });
  drive25(g, { x: 0.60, y: 0.73, z: 0.72, title: '256GB SSD', sub: 'NEW · $33', color: '#ff9d6b', used: false });
  // mismatched fans: rear beige 80mm, front black 120mm, zip-tied red 92mm
  const f1 = makeFan(ctx, { r: 0.33, depth: 0.19, frameMat: S.beigeDark, bladeMat: std({ color: 0x8d826a, roughness: 0.86, side: THREE.DoubleSide }), hubMat: S.beigeDark, blades: 7, speed: 2.6, phase: 0.2, cheap: true, wobble: 0.05, sticker: '80MM', stickerColor: '#d8d0bc', dust: true });
  f1.group.rotation.y = Math.PI / 2; f1.group.position.set(0.22, 4.22, -2.04); g.add(f1.group);
  const f2 = makeFan(ctx, { r: 0.50, depth: 0.23, frameMat: S.blackMatte, bladeMat: std({ color: 0x25272c, roughness: 0.56, side: THREE.DoubleSide }), hubMat: S.blackMatte, blades: 9, speed: 4.4, phase: 1.2, cheap: true, wobble: 0.01, sticker: '120', stickerColor: '#ff7a45' });
  f2.group.rotation.y = -Math.PI / 2; f2.group.position.set(0.10, 2.34, 1.78); g.add(f2.group);
  // red LED fan zip-tied sideways near the GPU
  const f3 = makeFan(ctx, { r: 0.38, depth: 0.21, frameMat: std({ color: 0x7d1f1b, roughness: 0.6, metalness: 0.2 }), bladeMat: std({ color: 0x5c1b19, roughness: 0.5, side: THREE.DoubleSide, transparent: true, opacity: 0.92 }), hubMat: S.blackPaint, led: '#ff3b2e', blades: 9, speed: 5.6, phase: 0.6, cheap: true, wobble: 0.03, sticker: 'RED', stickerColor: '#ff6f61', rgbMode: 'static', glow: 0.28 });
  f3.group.position.set(0.72, 2.02, 0.52); f3.group.rotation.z = 0.18; f3.group.rotation.y = 0.35; g.add(f3.group);
  zipTie(g, 0.74, 2.34, 0.42, 1.2, 0.5); zipTie(g, 0.72, 1.76, 0.64, 2.2, 0.55);
  // dangling fan cable
  makeLooseWires(g, [{ color: '#b52f2a', radius: 0.016, points: [[0.72, 1.68, 0.6], [0.84, 1.2, 0.82], [0.62, 1.0, 0.4], [0.52, 1.42, 0.3]] }]);
  routeCables(g, ctx, { conn, mode: 'messy', psu, gpuPowers: [], accent });
  // some dust but less than t0
  addDust(g, ctx, { level: 1, seed: 12, cobweb: false });
  // slight lean/sag of front panel sticker? none
  g.userData.tier = 't200';
  return g;
}

function buildT400(ctx) {
  const S = shared(); const g = new THREE.Group();
  const accent = '#FFC447';
  chassis(g, { sideMat: S.darkSteel, topMat: S.blackPaint, frontFrameMat: S.blackPaint, trayMat: S.blackPaint, floorMat: S.blackPaint, glass: { opacity: 0.11, tint: 0xa7c2cb, smudge: 0.38, scratch: 0.55, dust: 0.16, trim: S.blackPaint } });
  // mesh front, clean but basic
  box(g, 2.08, 0.17, 0.15, S.blackPaint, 0, 5.7, 2.19);
  box(g, 2.08, 0.15, 0.15, S.blackPaint, 0, 0.46, 2.19);
  box(g, 0.13, 5.45, 0.15, S.blackPaint, -0.97, 3.08, 2.19);
  box(g, 0.13, 5.45, 0.15, S.blackPaint, 0.97, 3.08, 2.19);
  frontPlane(g, 1.84, 5.16, S.meshBlack, 0, 3.08, 2.235);
  // brand strip
  const bs = labelTex({ w: 512, h: 96, transparent: true, pad: 2, lines: [{ text: 'NZXT', size: 68, color: '#e6e8ec', weight: 900, align: 'center', gap: 74 }] });
  labelFront(g, 0.34, 0.085, bs, 0, 0.6, 2.30);
  frontIO(g, { x: 0.3, y: 5.95, z: 1.5, trimMat: S.blackPaint, accent, width: 1.0 });
  // front fans (2 x 120 black, no RGB) behind mesh, facing +Z
  [2.2, 3.42].forEach((y, i) => {
    const f = makeFan(ctx, { r: 0.50, depth: 0.23, frameMat: S.blackMatte, bladeMat: std({ color: 0x24262b, roughness: 0.5, side: THREE.DoubleSide }), hubMat: S.blackMatte, blades: 9, speed: 5.4, phase: i * 1.3, sticker: '120', stickerColor: '#ffc447' });
    f.group.rotation.y = -Math.PI / 2; f.group.position.set(0.08, y, 1.79); g.add(f.group);
  });
  const conn = motherboard(g, ctx, {
    pcb: { base: '#0f1518', trace: '#27322f', seed: 33, sub: 'REV 1.2 · B450' }, title: 'B450 TOMAHAWK', hsMat: S.darkAlu, accent, dusty: false, vrmText: 'VRM 10+2', chipText: 'B450', wifi: false, m2Count: 2, m2Labels: ['NVMe PCIe 3.0 · 512GB', 'NVMe PCIe 3.0 · 256GB'],
    ram: [{ bare: true, labelColor: '#ffc447' }, { bare: true, slot: 2, labelColor: '#ffc447' }],
  });
  // basic tower air cooler, no RGB, single fan
  const cooler = makeTowerCooler(ctx, { dual: false, rgb: null, speed: 4.6, fanSticker: 'HYPER', brandColor: '#ffc447', topLabel: 'H212' }); cooler.position.set(-0.06, 4.02, -0.42); g.add(cooler);
  // used RX 5700 XT dual fan, scuffed, slight sag, two 8-pin
  const gpu = makeGPU(ctx, {
    L: 2.38, H: 1.0, fanN: 2, power: '8pin2', brand: 'RX 5700 XT', sub: '8GB GDDR6 · SAPPHIRE', accent, brandColor: '#ffc447',
    shroudMat: std({ color: 0x5a1b1c, roughness: 0.55, metalness: 0.3, map: brushedTex('#5d1e1e', '#a9453f', 21, [1, 1]) }), railMat: S.blackPaint, backMat: std({ color: 0x27292e, metalness: 0.62, roughness: 0.52 }),
    finsMat: std({ color: 0x8b8e92, metalness: 0.8, roughness: 0.45 }), fanSticker: 'NITRO', used: true, dusty: true, serial: true, sag: -0.012, fanSpeed: 7.2,
    sticker: { text: 'PRE-OWNED · $192', bg: '#f2e7c9', fg: '#3b1e1e', rot: 0.06 }, glow: 0,
  });
  gpu.group.position.set(0.17, 3.34, -1.42); g.add(gpu.group);
  const gp = gpu.powerPositions.map(p => V3(p.x + 0.17, p.y + 3.34, p.z - 1.42));
  // exposed PSU: ASRock 750W Gold
  const psu = exposedPSU(g, ctx, { label: '750W 80+ GOLD', sub: 'ASROCK CHALLENGER · ATX 3.1', psuW: 750, accent, y: 0.86, z: -1.16, dusty: false, fanR: 0.30 });
  drive25(g, { x: 0.56, y: 0.75, z: 0.78, title: '256GB SSD', sub: 'REUSED · SATA III', color: '#ffc447', used: true });
  // zip-tied clean-ish cables
  routeCables(g, ctx, { conn, mode: 'clean', style: 'zip', psu, gpuPowers: gp, gpuBundles: 2, accent });
  // rear 120mm black fan
  const rf = makeFan(ctx, { r: 0.48, depth: 0.22, frameMat: S.blackMatte, bladeMat: std({ color: 0x25272c, roughness: 0.5, side: THREE.DoubleSide }), hubMat: S.blackMatte, blades: 9, speed: 5.2, phase: 0.7, sticker: '120', stickerColor: '#ffc447' });
  rf.group.rotation.y = Math.PI / 2; rf.group.position.set(0.22, 4.2, -2.04); g.add(rf.group);
  // zip tie on rear fan bracket
  zipTie(g, 0.62, 4.42, -1.98, 0.3, 0.42); zipTie(g, 0.06, 4.0, -1.9, 1.0, 0.3);
  // small "first build" tag on front bottom
  labelFront(g, 0.34, 0.11, smallTagTex('FIRST BUILD · 2026', { bg: '#ffc447', fg: '#130d00', w: 900, h: 240, size: 74 }), 0, 1.08, 2.30);
  g.userData.tier = 't400';
  return g;
}

function buildT700(ctx) {
  const S = shared(); const g = new THREE.Group();
  const accent = '#7CE04F';
  const whiteFrame = S.whitePaint, innerDark = std({ color: 0x15181d, roughness: 0.62, metalness: 0.22 });
  chassis(g, { sideMat: whiteFrame, topMat: whiteFrame, frontFrameMat: whiteFrame, trayMat: innerDark, floorMat: S.blackPaint, glass: { opacity: 0.115, tint: 0xb7d9cc, smudge: 0.42, scratch: 0.25, dust: 0.04, trim: whiteFrame }, feetMat: S.blackPaint });
  // mesh front in white frame
  box(g, 2.08, 0.18, 0.16, whiteFrame, 0, 5.69, 2.18);
  box(g, 2.08, 0.16, 0.16, whiteFrame, 0, 0.46, 2.18);
  box(g, 0.14, 5.42, 0.16, whiteFrame, -0.96, 3.08, 2.18);
  box(g, 0.14, 5.42, 0.16, whiteFrame, 0.96, 3.08, 2.18);
  frontPlane(g, 1.80, 5.14, S.meshWhite, 0, 3.08, 2.25);
  // front fans: 2 x 120 with soft green glow, visible through mesh
  [2.25, 3.48].forEach((y, i) => {
    const f = makeFan(ctx, { r: 0.50, depth: 0.23, frameMat: S.blackMatte, bladeMat: std({ color: 0xe2e6ea, roughness: 0.42, side: THREE.DoubleSide }), hubMat: S.blackMatte, led: i === 0 ? '#7CE04F' : '#b6ff8a', blades: 9, speed: 5.4, phase: i * 1.2, sticker: '120 PWM', stickerColor: '#b6ff8a', rgbMode: 'static', glow: 0.16 });
    f.group.rotation.y = -Math.PI / 2; f.group.position.set(0.08, y, 1.8); g.add(f.group);
  });
  frontIO(g, { x: 0.32, y: 5.95, z: 1.5, trimMat: S.blackPaint, accent, width: 1.05 });
  const conn = motherboard(g, ctx, {
    pcb: { base: '#0e1417', trace: '#1f342c', seed: 44, sub: 'REV 1.0 · A520M' }, title: 'A520M-A PRO', hsMat: S.darkAlu, accent, dusty: false, vrmText: 'VRM 4+2', chipText: 'A520', wifi: false, m2Count: 2, m2Labels: ['NVMe PCIe 3.0 · 256GB', 'M.2 SLOT · EMPTY'],
    ram: [{ title: 'SILICON POWER', sub: 'DDR4-3200 CL22', cap: '16GB KIT', labelColor: '#c8ff9f', heatMat: std({ color: 0x202329, roughness: 0.45, metalness: 0.55 }) }, { title: 'SILICON POWER', sub: '8GB · DDR4-3200', cap: '8GB', labelColor: '#c8ff9f', slot: 2, heatMat: std({ color: 0x202329, roughness: 0.45, metalness: 0.55 }) }],
  });
  // Wraith Stealth stock cooler, clean
  const cooler = makeStockCooler(ctx, { dusty: false, accent: '#d5dbe3' }); cooler.position.set(-0.09, 4.02, -0.42); g.add(cooler);
  // RTX 3050 low profile, clean, grey + green
  const gpu = makeGPU(ctx, {
    L: 1.66, H: 0.74, fanN: 2, power: '8pin', brand: 'RTX 3050', sub: '6GB GDDR6 · MSI LP OC', accent, brandColor: '#c9ff9d',
    shroudMat: std({ color: 0x2a2e35, roughness: 0.46, metalness: 0.45, map: brushedTex('#2b3038', '#69707c', 42, [1, 1]) }), railMat: S.blackPaint, backMat: std({ color: 0x1e2126, metalness: 0.6, roughness: 0.45 }),
    fanSticker: 'TORX', fanSpeed: 6.2, serial: true, glow: 0, endLabel: 'LOW PROFILE · OC', cheap: false,
  });
  gpu.group.position.set(0.16, 3.39, -1.30); g.add(gpu.group);
  const gp = gpu.powerPositions.map(p => V3(p.x + 0.16, p.y + 3.39, p.z - 1.30));
  // PSU shroud (clean look) + white/black cables
  psuShroud(g, ctx, { mat: S.blackMatte, accent, label: '550W 80+ BRONZE', sub: 'MSI MAG A550BN · NON-MODULAR', white: false });
  routeCables(g, ctx, { conn, mode: 'clean', style: 'sleeved', white: false, gold: false, braidColor: '#17191e', psu: null, gpuPowers: gp, accent });
  // rear 120mm black/green fan
  const rf = makeFan(ctx, { r: 0.48, depth: 0.22, frameMat: S.blackMatte, bladeMat: std({ color: 0xe0e4e8, roughness: 0.42, side: THREE.DoubleSide }), hubMat: S.blackMatte, led: '#9bf06e', blades: 9, speed: 5.0, phase: 0.6, sticker: '120 PWM', stickerColor: '#c8ff9f', rgbMode: 'static', glow: 0.15 });
  rf.group.rotation.y = Math.PI / 2; rf.group.position.set(0.22, 4.2, -2.04); g.add(rf.group);
  // badges
  labelSide(g, 0.5, 0.13, labelTex({ w: 640, h: 160, bg: '#0b0d11', border: accent, radius: 8, pad: 14, lines: [{ text: 'CLEAN. QUIET. MINE.', size: 52, color: '#ffffff', weight: 900, align: 'center', gap: 58 }] }), 1.075, 2.3, 1.45, { rotZ: 0.0 });
  g.userData.tier = 't700';
  return g;
}

function buildT1000(ctx) {
  const S = shared(); const g = new THREE.Group();
  const accent = '#36E0C2';
  chassis(g, { sideMat: S.whitePaint, topMat: S.whitePaint, frontFrameMat: S.whitePaint, trayMat: S.whiteMatte, floorMat: S.blackPaint, glass: { opacity: 0.12, tint: 0x9fe3da, smudge: 0.5, scratch: 0.22, dust: 0.0, trim: S.whitePaint } });
  // wrap glass front with white pillars
  box(g, 2.02, 5.42, 0.03, phys({ color: 0x9fe3da, roughness: 0.055, transparent: true, opacity: 0.12, clearcoat: 1, envMapIntensity: 1.8, depthWrite: false }), 0, 3.12, 2.16);
  box(g, 0.075, 5.64, 0.12, S.whitePaint, -0.99, 3.12, 2.12);
  box(g, 0.075, 5.64, 0.12, S.whitePaint, 0.99, 3.12, 2.12);
  box(g, 1.98, 0.10, 0.14, S.whitePaint, 0, 5.88, 2.12);
  box(g, 1.98, 0.10, 0.14, S.whitePaint, 0, 0.38, 2.12);
  const fgMat = new THREE.MeshBasicMaterial({ map: S.smudge, transparent: true, opacity: 0.5, depthWrite: false, color: 0xd6f4ff });
  frontPlane(g, 1.86, 5.15, fgMat, 0, 3.12, 2.18).renderOrder = 16;
  frontIO(g, { x: 0.3, y: 5.95, z: 1.55, trimMat: S.blackPaint, accent, width: 1.0 });
  // front 3 x 120 RGB (distinct hues) behind glass front, facing +Z
  const fcols = ['#36E0C2', '#FF58B3', '#B6FF3B'];
  [1.96, 3.08, 4.2].forEach((y, i) => {
    // top fan sits under front I/O, okay
    const f = makeFan(ctx, { r: 0.49, depth: 0.23, frameMat: S.whiteMatte, bladeMat: std({ color: 0xd6dbe1, roughness: 0.38, side: THREE.DoubleSide }), hubMat: S.whiteMatte, led: fcols[i], blades: 9, speed: 5.2 + i * 0.3, phase: i * 1.4, sticker: 'ARGB', stickerColor: '#ffffff', rgbMode: 'cycle', hueOffset: i * 0.13, glow: 0.3 });
    f.group.rotation.y = -Math.PI / 2; f.group.position.set(0.06, y, 1.8); g.add(f.group);
  });
  const conn = motherboard(g, ctx, {
    pcb: { base: '#0f1719', trace: '#1f4041', seed: 55, sub: 'REV 1.1 · B550M' }, title: 'B550M PRO-VDH', hsMat: S.silver, accent, dusty: false, vrmText: 'VRM 8+2+1', chipText: 'B550', white: false, m2Count: 2, m2Labels: ['NVMe PCIe 4.0 · 1TB', 'M.2 SLOT · EMPTY'],
    ram: [
      { title: 'G.SKILL', sub: 'RIPJAWS V · 3600', cap: '16GB (2×8)', labelColor: '#36E0C2', heatMat: std({ color: 0xcfd5db, roughness: 0.34, metalness: 0.72 }), labelColor2: '#0e1114' },
      { title: 'G.SKILL', sub: 'RIPJAWS V · 3600', cap: '8GB', labelColor: '#36E0C2', slot: 2, heatMat: std({ color: 0xcfd5db, roughness: 0.34, metalness: 0.72 }) },
    ],
  });
  // dual-tower air cooler with two RGB fans (teal + pink)
  const cooler = makeTowerCooler(ctx, { dual: true, rgb: '#36E0C2', rgb2: '#FF58B3', speed: 5.8, fanSticker: 'TL-C12', brandColor: '#36E0C2', topLabel: 'PA120 SE', glow: 0.22 });
  cooler.position.set(-0.10, 3.98, -0.62); g.add(cooler);
  // RTX 5060 dual fan, dark + teal accents
  const gpu = makeGPU(ctx, {
    L: 2.06, H: 0.94, fanN: 2, power: '8pin', brand: 'RTX 5060', sub: '8GB GDDR7 · WINDFORCE OC', accent, brandColor: '#7ff7e7',
    shroudMat: std({ color: 0x23272e, roughness: 0.42, metalness: 0.42, map: brushedTex('#23272f', '#5c6470', 55, [1, 1]) }), railMat: std({ color: 0x30353d, roughness: 0.38, metalness: 0.5 }),
    backMat: std({ color: 0x2a2e35, metalness: 0.65, roughness: 0.42 }), ledColors: ['#36E0C2', '#FF58B3'], fanSticker: 'WINDFORCE', fanSpeed: 7.8, glow: 0.3,
    sticker: null, endLabel: 'WINDFORCE · OC', hueBase: 0.08,
  });
  gpu.group.position.set(0.17, 3.33, -1.36); g.add(gpu.group);
  const gp = gpu.powerPositions.map(p => V3(p.x + 0.17, p.y + 3.33, p.z - 1.36));
  // white shroud, white braided cables + combs
  psuShroud(g, ctx, { mat: S.whiteMatte, accent, label: '750W 80+ GOLD', sub: 'ASROCK PRO · ATX 3.1', white: true, rgbBar: true });
  routeCables(g, ctx, { conn, mode: 'clean', style: 'sleeved', white: true, psu: null, gpuPowers: gp, accent });
  // rear 120mm RGB
  const rf = makeFan(ctx, { r: 0.49, depth: 0.22, frameMat: S.whiteMatte, bladeMat: std({ color: 0xd6dbe1, roughness: 0.38, side: THREE.DoubleSide }), hubMat: S.whiteMatte, led: '#36E0C2', blades: 9, speed: 5.2, phase: 0.4, sticker: 'ARGB', stickerColor: '#ffffff', rgbMode: 'cycle', hueOffset: 0.02, glow: 0.3 });
  rf.group.rotation.y = Math.PI / 2; rf.group.position.set(0.22, 4.15, -2.02); g.add(rf.group);
  // glass badge + case feet labels
  labelSide(g, 0.62, 0.115, labelTex({ w: 900, h: 160, bg: '#071412', border: accent, radius: 10, pad: 14, lines: [{ text: 'SWEET SPOT · 1440p', size: 64, color: '#ffffff', weight: 900, align: 'center', gap: 70 }] }), 1.085, 2.0, 1.35, { mid: true });
  g.userData.tier = 't1000';
  return g;
}

function buildT2000(ctx) {
  const S = shared(); const g = new THREE.Group();
  const accent = '#FF4D8D';
  const inner = std({ color: 0x111419, roughness: 0.55, metalness: 0.3 });
  chassis(g, { sideMat: S.blackPaint, topMat: S.blackPaint, frontFrameMat: S.blackPaint, trayMat: inner, floorMat: S.blackPaint, glass: { opacity: 0.13, tint: 0xa7b3d9, smudge: 0.58, scratch: 0.2, dust: 0.0, trim: std({ color: 0x353a42, metalness: 0.75, roughness: 0.34 }) } });
  // dual-chamber glass front
  box(g, 2.02, 5.42, 0.03, phys({ color: 0xa7b3d9, roughness: 0.055, transparent: true, opacity: 0.12, clearcoat: 1, envMapIntensity: 1.9, depthWrite: false }), 0, 3.12, 2.17);
  box(g, 0.085, 5.66, 0.13, std({ color: 0x2e323a, metalness: 0.75, roughness: 0.34 }), -0.98, 3.12, 2.13);
  box(g, 0.085, 5.66, 0.13, std({ color: 0x2e323a, metalness: 0.75, roughness: 0.34 }), 0.98, 3.12, 2.13);
  box(g, 1.98, 0.10, 0.15, S.blackPaint, 0, 5.88, 2.13);
  box(g, 1.98, 0.10, 0.15, S.blackPaint, 0, 0.38, 2.13);
  // front glass sheen + smudges
  const fsm = new THREE.MeshBasicMaterial({ map: S.smudge, transparent: true, opacity: 0.62, depthWrite: false, color: 0xd9e2ff });
  frontPlane(g, 1.86, 5.15, fsm, 0, 3.12, 2.19).renderOrder = 16;
  frontIO(g, { x: 0.3, y: 5.95, z: 1.55, trimMat: S.blackPaint, accent, width: 1.0 });
  // 3 front fans visible through glass front (pink, cyan, amber)
  const fcols = ['#FF4D8D', '#39E6FF', '#FFC24A'];
  [1.96, 3.08, 4.2].forEach((y, i) => {
    const f = makeFan(ctx, { r: 0.49, depth: 0.23, frameMat: S.blackMatte, bladeMat: std({ color: 0x1c1f26, roughness: 0.3, side: THREE.DoubleSide }), hubMat: S.blackMatte, led: fcols[i], blades: 9, speed: 5.6 + i * 0.35, phase: i * 1.15, sticker: 'UNI FAN', stickerColor: '#ffffff', rgbMode: 'cycle', hueOffset: i * 0.12, glow: 0.42 });
    f.group.rotation.y = -Math.PI / 2; f.group.position.set(0.08, y, 1.82); g.add(f.group);
  });
  // top strip light inside case near roof
  const topGlow = std({ color: accent, emissive: accent, emissiveIntensity: 1.9, roughness: 0.3 });
  box(g, 0.03, 0.04, 2.6, topGlow, 0.9, 5.82, 0.2);
  ctx.rgb.push({ mat: topGlow, color: new THREE.Color(accent), hueOffset: 0.25, phase: 0.2, mode: 'cycle', baseIntensity: 1.8 });
  const conn = motherboard(g, ctx, {
    pcb: { base: '#0b1115', trace: '#2e2132', seed: 66, sub: 'REV 1.0 · B850' }, title: 'B850 WIFI6E', hsMat: std({ color: 0x2f343c, metalness: 0.72, roughness: 0.36 }), accent, dusty: false, vrmText: 'VRM 14+2+1 · 80A', chipText: 'B850', m2Count: 2, m2Labels: ['NVMe Gen5 · 2TB', 'M.2 SLOT · EMPTY'], wifi: true,
    ram: [
      { title: 'G.SKILL', sub: 'RIPJAWS S5 · CL36', cap: '32GB DDR5', labelColor: accent, rgb: '#FF4D8D', heatMat: std({ color: 0x191c22, roughness: 0.38, metalness: 0.68 }), hueOffset: 0.02 },
      { title: 'G.SKILL', sub: 'RIPJAWS S5 · CL36', cap: '16GB', labelColor: '#39E6FF', slot: 2, rgb: '#39E6FF', heatMat: std({ color: 0x191c22, roughness: 0.38, metalness: 0.68 }), hueOffset: 0.15 },
    ],
  });
  // PA120 SE dual tower with pink + cyan RGB fans
  const cooler = makeTowerCooler(ctx, { dual: true, rgb: '#FF4D8D', rgb2: '#39E6FF', speed: 6.0, fanSticker: 'TL-C12C', brandColor: '#FF4D8D', topLabel: 'PA120 SE', glow: 0.32 });
  cooler.position.set(-0.10, 3.96, -0.65); g.add(cooler);
  // RX 9070 XT triple fan, big, black + pink accent
  const gpu = makeGPU(ctx, {
    L: 2.66, H: 1.18, fanN: 3, power: '8pin2', brand: 'RX 9070 XT', sub: '16GB GDDR6 · ASUS PRIME OC', accent, brandColor: '#ff9cc2',
    shroudMat: std({ color: 0x16191f, roughness: 0.38, metalness: 0.52, map: brushedTex('#16191f', '#4c5260', 67, [1, 1]) }), railMat: std({ color: 0x2a2e36, roughness: 0.34, metalness: 0.58 }),
    backMat: std({ color: 0x1e2229, metalness: 0.7, roughness: 0.38 }), finsMat: std({ color: 0x777d86, metalness: 0.86, roughness: 0.34 }),
    ledColors: ['#FF4D8D', '#39E6FF', '#FFC24A'], fanSticker: 'AXIAL', fanSpeed: 8.6, glow: 0.4, serial: true, endLabel: 'PRIME · OC EDITION', hueBase: 0.04,
  });
  gpu.group.position.set(0.16, 3.28, -1.60); g.add(gpu.group);
  const gp = gpu.powerPositions.map(p => V3(p.x + 0.16, p.y + 3.28, p.z - 1.60));
  // GPU support bracket (black pillar + foot) under card front
  box(g, 0.10, 1.05, 0.12, S.blackPaint, 0.50, 1.99, 1.14);
  box(g, 0.42, 0.07, 0.36, S.blackPaint, 0.44, 1.50, 1.14);
  box(g, 0.12, 0.08, 0.9, S.blackPaint, 0.50, 2.50, 1.14);
  // PSU shroud with pink RGB edge + lcd-less label
  psuShroud(g, ctx, { mat: S.blackMatte, accent, label: '850W 80+ GOLD', sub: 'MSI MAG A850GL · PCIE 5 · ATX 3.1', rgbBar: true });
  // small pink LCD/label plate on shroud side
  routeCables(g, ctx, { conn, mode: 'clean', style: 'sleeved', braidColor: '#14161b', psu: null, gpuPowers: gp, accent });
  // rear 120mm RGB fan
  const rf = makeFan(ctx, { r: 0.49, depth: 0.22, frameMat: S.blackMatte, bladeMat: std({ color: 0x1c1f26, roughness: 0.3, side: THREE.DoubleSide }), hubMat: S.blackMatte, led: '#FF4D8D', blades: 9, speed: 5.8, phase: 0.5, sticker: 'UNI FAN', stickerColor: '#ffffff', rgbMode: 'cycle', hueOffset: 0.05, glow: 0.4 });
  rf.group.rotation.y = Math.PI / 2; rf.group.position.set(0.22, 4.15, -2.00); g.add(rf.group);
  // glass badges / stickers
  labelSide(g, 0.56, 0.15, smallTagTex('X3D INSIDE', { bg: '#ff4d8d', fg: '#1c020d', w: 640, h: 170, size: 78 }), 1.075, 2.02, 1.35, { rotZ: 0.02 });
  g.userData.tier = 't2000';
  return g;
}

function buildT3000(ctx) {
  const S = shared(); const g = new THREE.Group();
  const accent = '#7AB8FF';
  const cream = std({ color: 0xe9ecef, roughness: 0.5, metalness: 0.18 });
  chassis(g, { sideMat: S.whitePaint, topMat: S.whitePaint, frontFrameMat: S.whitePaint, trayMat: S.whiteMatte, floorMat: S.whiteMatte, glass: { opacity: 0.125, tint: 0xb8d4ff, smudge: 0.62, scratch: 0.2, dust: 0.0, trim: S.silver } });
  // wrap glass front with white frame + warm walnut top trim (creator choice)
  box(g, 2.02, 5.42, 0.03, phys({ color: 0xb8d4ff, roughness: 0.055, transparent: true, opacity: 0.12, clearcoat: 1, envMapIntensity: 1.9, depthWrite: false }), 0, 3.12, 2.17);
  const wood = std({ color: 0x8a5a32, roughness: 0.62, metalness: 0.05, map: brushedTex('#7c4c27', '#c58a5a', 77, [1, 2]) });
  box(g, 0.09, 5.66, 0.14, S.whitePaint, -0.98, 3.12, 2.13);
  box(g, 0.09, 5.66, 0.14, S.whitePaint, 0.98, 3.12, 2.13);
  box(g, 1.98, 0.12, 0.16, wood, 0, 5.88, 2.10);
  box(g, 1.98, 0.11, 0.15, S.whitePaint, 0, 0.38, 2.13);
  // wood slat accent on front lower corner? vertical trim stripe
  box(g, 0.055, 5.2, 0.05, wood, -0.90, 3.12, 2.21);
  const fsm = new THREE.MeshBasicMaterial({ map: S.smudge, transparent: true, opacity: 0.58, depthWrite: false, color: 0xdde9ff });
  frontPlane(g, 1.84, 5.15, fsm, 0, 3.12, 2.19).renderOrder = 16;
  frontIO(g, { x: 0.25, y: 5.95, z: 1.5, trimMat: S.whiteMatte, accent, width: 1.1 });
  // front 3 x 120 white RGB fans, cool hues
  const fcols = ['#7AB8FF', '#D6ECFF', '#FF8ADF'];
  [1.96, 3.08, 4.2].forEach((y, i) => {
    const f = makeFan(ctx, { r: 0.49, depth: 0.23, frameMat: S.whiteMatte, bladeMat: std({ color: 0xdfe4e9, roughness: 0.36, side: THREE.DoubleSide, transparent: true, opacity: 0.96 }), hubMat: S.whiteMatte, led: fcols[i], blades: 9, speed: 5.2 + i * 0.28, phase: i * 1.21, sticker: 'AL120', stickerColor: '#ffffff', rgbMode: 'cycle', hueOffset: i * 0.07, glow: 0.45 });
    f.group.rotation.y = -Math.PI / 2; f.group.position.set(0.08, y, 1.82); g.add(f.group);
  });
  const conn = motherboard(g, ctx, {
    pcb: { base: '#0e151b', trace: '#273d59', seed: 77, sub: 'REV 1.2 · X870E' }, title: 'X870E-P PRO WIFI', hsMat: std({ color: 0xd7dce3, metalness: 0.72, roughness: 0.33 }), accent, white: true, dusty: false, vrmText: 'VRM 16+2+1 · 110A', chipText: 'X870E', m2Count: 2, m2Labels: ['Samsung 990 PRO · 2TB', 'M.2 SLOT · EMPTY'], wifi: true, audio: true,
    ram: [
      { title: 'CORSAIR', sub: 'VENGEANCE · DDR5-6000', cap: '64GB (2×32)', labelColor: accent, rgb: '#7AB8FF', heatMat: std({ color: 0xe2e6eb, roughness: 0.35, metalness: 0.55 }), hueOffset: 0.45 },
      { title: 'CORSAIR', sub: 'VENGEANCE · 32GB', cap: '32GB', labelColor: '#FF8ADF', slot: 2, rgb: '#FF8ADF', heatMat: std({ color: 0xe2e6eb, roughness: 0.35, metalness: 0.55 }), hueOffset: 0.85 },
    ],
  });
  // 360 AIO white, LCD pump, blue coolant
  const aio = makeAIO(ctx, {
    white: true, coolant: '#7fd4ff', accent, lcdText: ['51°', 'CPU PACKAGE · 16C/32T'], lcdMode: 'circle', lcdAccent: '#9ed6ff', pumpLabel: 'LIQUID FREEZER III', radLabel: 'ARCTIC LIQUID FREEZER III PRO · 360', fanColors: ['#7AB8FF', '#D6ECFF', '#FF8ADF'], radZ: [-1.36, -0.42, 0.52], glow: 0.42,
  });
  g.add(aio);
  // RTX 5070 Ti triple fan, white/silver
  const gpu = makeGPU(ctx, {
    L: 2.66, H: 1.18, fanN: 3, power: '12v', brand: 'RTX 5070 Ti', sub: '16GB GDDR7 · VENTUS 3X PZ', accent, brandColor: '#dfe9f8',
    shroudMat: std({ color: 0xdadfe5, roughness: 0.42, metalness: 0.45, map: brushedTex('#d8dde4', '#ffffff', 78, [1, 1]) }), railMat: std({ color: 0xeef1f4, roughness: 0.36, metalness: 0.45 }),
    backMat: std({ color: 0xcfd5dd, metalness: 0.68, roughness: 0.38 }), finsMat: std({ color: 0xb3bac4, metalness: 0.88, roughness: 0.32 }),
    ledColors: ['#7AB8FF', '#FFFFFF', '#FF8ADF'], fanSticker: 'TORX 5.0', fanSpeed: 8.0, glow: 0.4, serial: true, endLabel: 'VENTUS 3X · PZ', hueBase: 0.55,
  });
  gpu.group.position.set(0.16, 3.28, -1.60); g.add(gpu.group);
  const gp = gpu.powerPositions.map(p => V3(p.x + 0.16, p.y + 3.28, p.z - 1.60));
  // white GPU support bracket
  box(g, 0.10, 1.02, 0.12, S.whiteMatte, 0.50, 1.99, 1.14);
  box(g, 0.42, 0.07, 0.36, S.whiteMatte, 0.44, 1.50, 1.14);
  box(g, 0.12, 0.08, 0.9, S.whiteMatte, 0.50, 2.50, 1.14);
  // white PSU shroud with blue strip and LCD-ish creator readout
  psuShroud(g, ctx, { mat: S.whiteMatte, accent, label: '1000W 80+ GOLD', sub: 'SEASONIC FOCUS GX · ATX 3.1 · PCIE 5', white: true, rgbBar: true, lcd: ['16C/32T', '990 PRO 2TB · 64GB', 'RENDER · 4K TIMELINE', '51°'] });
  routeCables(g, ctx, { conn, mode: 'clean', style: 'sleeved', white: true, psu: null, gpuPowers: gp, accent });
  // rear 120mm white RGB
  const rf = makeFan(ctx, { r: 0.49, depth: 0.22, frameMat: S.whiteMatte, bladeMat: std({ color: 0xdfe4e9, roughness: 0.36, side: THREE.DoubleSide }), hubMat: S.whiteMatte, led: '#D6ECFF', blades: 9, speed: 5.4, phase: 0.5, sticker: 'AL120', stickerColor: '#ffffff', rgbMode: 'cycle', hueOffset: 0.55, glow: 0.42 });
  rf.group.rotation.y = Math.PI / 2; rf.group.position.set(0.22, 4.15, -2.02); g.add(rf.group);
  // 2 extra white bottom/front fans on shroud top facing up
  [-0.35, 0.55].forEach((z, i) => {
    const f = makeFan(ctx, { r: 0.42, depth: 0.19, frameMat: S.whiteMatte, bladeMat: std({ color: 0xdfe4e9, roughness: 0.36, side: THREE.DoubleSide }), hubMat: S.whiteMatte, led: i ? '#FF8ADF' : '#7AB8FF', blades: 9, speed: 5.2 + i * 0.3, phase: i * 1.7, sticker: 'AL120', stickerColor: '#ffffff', rgbMode: 'cycle', hueOffset: 0.6 + i * 0.06, glow: 0.3 });
    f.group.rotation.z = Math.PI / 2; // face up (+Y)
    f.group.position.set(0.24, 1.57, z); g.add(f.group);
  });
  // creator badge on glass & front
  labelSide(g, 0.66, 0.17, labelTex({ w: 900, h: 220, bg: '#f2f5f8', border: '#2a5fb8', radius: 12, pad: 16, lines: [{ text: 'CREATOR', size: 86, color: '#132a52', weight: 900, align: 'left', gap: 92 }, { text: '16 CORES · 64GB · 4K', size: 34, color: '#2a5fb8', weight: 800, align: 'left', gap: 38 }] }), 1.085, 2.04, 1.22, { rotZ: 0.0 });
  g.userData.tier = 't3000';
  return g;
}

function verticalLcdTex(seed = 4) {
  return canvasTex(360, 900, (g, w, h) => {
    g.fillStyle = '#04070d'; g.fillRect(0, 0, w, h);
    const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, 'rgba(20,44,80,0.8)'); gr.addColorStop(0.5, 'rgba(4,8,16,0.4)'); gr.addColorStop(1, 'rgba(90,62,8,0.5)');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 4) { g.fillStyle = 'rgba(0,0,0,0.16)'; g.fillRect(0, y, w, 1); }
    g.strokeStyle = '#ffd84a'; g.lineWidth = 5; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = '#ffd84a'; g.font = '900 62px Arial, sans-serif'; g.textAlign = 'center'; g.fillText('RTX 5090', w / 2, 94);
    g.fillStyle = '#ffffff'; g.font = '800 28px "Courier New", monospace'; g.fillText('GAMING OC · 32GB', w / 2, 134);
    g.strokeStyle = 'rgba(255,216,74,0.4)'; g.beginPath(); g.moveTo(30, 154); g.lineTo(w - 30, 154); g.stroke();
    // giant temp
    g.fillStyle = '#ffffff'; g.font = '900 136px Arial, sans-serif'; g.fillText('57°', w / 2, 300);
    g.fillStyle = '#9ad9ff'; g.font = '800 28px "Courier New", monospace'; g.fillText('GPU CORE · 780 W', w / 2, 342);
    // bar graph
    for (let i = 0; i < 10; i++) {
      const bh = 60 + Math.abs(Math.sin(i * 1.3 + seed)) * 150;
      g.fillStyle = i > 7 ? '#ff8a3d' : '#ffd84a'; g.fillRect(34 + i * 30, 640 - bh, 20, bh);
    }
    g.fillStyle = '#ffffff'; g.font = '900 76px Arial, sans-serif'; g.fillText('99 FPS', w / 2, 714);
    g.fillStyle = '#ffd84a'; g.font = '800 28px "Courier New", monospace'; g.fillText('CYBERPUNK 4K ULTRA', w / 2, 750);
    g.strokeStyle = 'rgba(255,216,74,0.4)'; g.beginPath(); g.moveTo(30, 774); g.lineTo(w - 30, 774); g.stroke();
    g.fillStyle = '#dfe6f0'; g.font = '700 26px "Courier New", monospace'; g.fillText('CPU 61°  ·  VRM 52°', w / 2, 814);
    g.fillText('FAN 1–13 · 1140 RPM', w / 2, 850);
    g.fillStyle = '#ffd84a'; g.font = '800 22px "Courier New", monospace'; g.fillText('YOU WILL NEVER LOOK AT IT', w / 2, 880);
  }, { aniso: 8 });
}

function buildT5000(ctx) {
  const S = shared(); const g = new THREE.Group();
  const accent = '#FFD84A';
  const inner = std({ color: 0x0e1015, roughness: 0.5, metalness: 0.34 });
  chassis(g, { sideMat: S.blackPaint, topMat: S.blackPaint, frontFrameMat: S.blackPaint, trayMat: inner, floorMat: S.blackPaint, glass: { opacity: 0.15, tint: 0xcfc39a, smudge: 0.7, heavy: true, scratch: 0.42, dust: 0.0, trim: S.goldPaint, gold: true }, feetMat: S.goldMatte });
  // wrap glass front with gold-trim pillar
  box(g, 2.02, 5.42, 0.03, phys({ color: 0xd5c89f, roughness: 0.05, transparent: true, opacity: 0.13, clearcoat: 1, envMapIntensity: 2.0, depthWrite: false }), 0, 3.12, 2.17);
  box(g, 0.10, 5.68, 0.15, S.goldPaint, -0.98, 3.12, 2.12);
  box(g, 0.115, 5.68, 0.16, S.goldPaint, 0.98, 3.12, 2.12);
  box(g, 1.98, 0.12, 0.16, S.goldPaint, 0, 5.88, 2.11);
  box(g, 1.98, 0.12, 0.16, S.goldPaint, 0, 0.38, 2.11);
  frontIO(g, { x: 0.26, y: 5.96, z: 1.5, trimMat: S.blackPaint, accent, width: 1.1 });
  // front smoke glass smudges
  const fsm = new THREE.MeshBasicMaterial({ map: S.smudgeHeavy, transparent: true, opacity: 0.85, depthWrite: false, color: 0xe8ddc0 });
  frontPlane(g, 1.84, 5.15, fsm, 0, 3.12, 2.19).renderOrder = 16;
  // front 3 x 120 luxe RGB fans
  const fcols = ['#FFD84A', '#FF4D8D', '#39E6FF'];
  [1.96, 3.08, 4.2].forEach((y, i) => {
    const f = makeFan(ctx, { r: 0.49, depth: 0.24, frameMat: std({ color: 0x16171b, roughness: 0.42, metalness: 0.5 }), bladeMat: std({ color: 0x1b1d22, roughness: 0.26, side: THREE.DoubleSide, transparent: true, opacity: 0.95 }), hubMat: S.goldMatte, led: fcols[i], blades: 11, speed: 5.4 + i * 0.3, phase: i * 1.4, sticker: 'TL LCD', stickerColor: '#ffe08a', rgbMode: 'cycle', hueOffset: i * 0.11, glow: 0.48 });
    f.group.rotation.y = -Math.PI / 2; f.group.position.set(0.08, y, 1.82); g.add(f.group);
  });
  // LCD SIDE PANEL — vertical screen inside the glass at the front edge
  const lcdMat = new THREE.MeshBasicMaterial({ map: verticalLcdTex(4), toneMapped: false });
  const lcdPanel = sidePlane(g, 0.74, 2.56, lcdMat, 1.085, 3.20, 1.49);
  box(g, 0.055, 2.68, 0.86, S.blackPaint, 1.055, 3.20, 1.49);
  box(g, 0.075, 2.74, 0.055, S.goldMatte, 1.07, 3.20, 1.90);
  box(g, 0.075, 2.74, 0.055, S.goldMatte, 1.07, 3.20, 1.08);
  box(g, 0.075, 0.055, 0.86, S.goldMatte, 1.07, 4.53, 1.49);
  box(g, 0.075, 0.055, 0.86, S.goldMatte, 1.07, 1.87, 1.49);
  lcdPanel.renderOrder = 19;
  ctx.lcds.push(lcdPanel);
  glowSprite(g, '#ffd84a', 2.3, 1.16, 3.2, 1.49, 0.24);
  // "nobody needed this" little caption on LCD bezel
  labelSide(g, 0.56, 0.10, labelTex({ w: 768, h: 140, transparent: true, pad: 2, lines: [{ text: '4K · 120 HZ · 32GB', size: 64, color: '#ffe08a', weight: 900, align: 'center', gap: 70 }] }), 1.095, 1.73, 1.49);
  // board
  const conn = motherboard(g, ctx, {
    pcb: { base: '#0c1014', trace: '#3a3020', seed: 88, sub: 'REV 1.0 · X870' }, title: 'TUF GAMING X870-PLUS', hsMat: std({ color: 0x24272e, roughness: 0.38, metalness: 0.68, map: brushedTex('#24272e', '#6a6250', 89, [1, 1]) }), accent, accentMat: std({ color: accent, emissive: accent, emissiveIntensity: 0.8, roughness: 0.3, metalness: 0.55 }), gold: true, dusty: false, vrmText: 'VRM 16+2+1 · 110A', chipText: 'X870', m2Count: 2, m2Labels: ['WD Green SN3000 · 2TB', 'M.2 SLOT · EMPTY'], wifi: true, audio: true,
    ram: [
      { title: 'G.SKILL', sub: 'TRIDENT Z5 ROYAL · CL30', cap: '32GB DDR5', labelColor: '#ffd84a', rgb: '#FFD84A', heatMat: S.goldMatte, hueOffset: 0.55, titleColor: '#ffd84a' },
      { title: 'G.SKILL', sub: 'TRIDENT Z5 ROYAL · CL30', cap: '16GB', labelColor: '#ffe9a3', slot: 2, rgb: '#FFE9A3', heatMat: S.goldMatte, hueOffset: 0.63 },
    ],
  });
  // 360 AIO, gold coolant, LCD pump
  const aio = makeAIO(ctx, {
    white: false, gold: true, coolant: '#ffd15a', accent: '#FFD84A', lcdText: ['54°', 'RYZEN 7 9800X3D · 8C/16T'], lcdMode: 'circle', lcdAccent: '#ffe08a', pumpLabel: 'RYUJIN III', radLabel: 'RYUJIN III 360 ARGB · LCD', fanColors: ['#FFD84A', '#FF4D8D', '#39E6FF'], radZ: [-1.36, -0.42, 0.52], glow: 0.48,
  });
  g.add(aio);
  // RTX 5090 — giant 3-fan black/gold, LCD strip, 12V-2x6
  const gpu = makeGPU(ctx, {
    L: 2.98, H: 1.38, fanN: 3, power: '12v', brand: 'RTX 5090', sub: '32GB GDDR7 · GIGABYTE GAMING OC', accent, brandColor: '#ffe391',
    shroudMat: std({ color: 0x17191e, roughness: 0.34, metalness: 0.6, map: brushedTex('#17191e', '#5f5742', 90, [1, 1]) }), railMat: std({ color: 0x2a2b2d, roughness: 0.3, metalness: 0.68 }),
    backMat: std({ color: 0x22201b, metalness: 0.76, roughness: 0.32 }), finsMat: std({ color: 0x8d8671, metalness: 0.9, roughness: 0.28 }),
    ledColors: ['#FFD84A', '#FF4D8D', '#39E6FF'], fanSticker: 'AORUS', fanSpeed: 8.8, glow: 0.5, serial: true, endLabel: 'GAMING OC · 32G', lcdSmall: true, fanR: 0.47, hueBase: 0.32,
  });
  gpu.group.position.set(0.16, 3.27, -1.72); g.add(gpu.group);
  const gp = gpu.powerPositions.map(p => V3(p.x + 0.16, p.y + 3.27, p.z - 1.72));
  // gold heavy support bracket under GPU
  box(g, 0.12, 1.14, 0.14, S.goldMatte, 0.52, 1.99, 1.12);
  box(g, 0.46, 0.085, 0.40, S.goldPaint, 0.44, 1.50, 1.12);
  box(g, 0.14, 0.10, 1.15, S.goldMatte, 0.52, 2.52, 1.12);
  // PSU shroud: black, gold trim, LCD readout
  psuShroud(g, ctx, { mat: S.blackMatte, accent, gold: true, label: '1200W 80+ PLATINUM', sub: 'ATX 3.1 · 12V-2×6 · ZERO CABLE MESS', rgbBar: true, lcd: ['RTX 5090', '4K · 99 FPS · 57°C', '9800X3D · 61°C', '57°'], });
  // bottom 3 luxe intake fans sitting on the shroud, facing up (+Y)
  ['#FFD84A', '#FF4D8D', '#39E6FF'].forEach((c, i) => {
    const f = makeFan(ctx, { r: 0.43, depth: 0.20, frameMat: std({ color: 0x17181c, roughness: 0.42, metalness: 0.5 }), bladeMat: std({ color: 0x1a1c21, roughness: 0.27, side: THREE.DoubleSide }), hubMat: S.goldMatte, led: c, blades: 11, speed: 5.8 + i * 0.25, phase: i * 1.5, sticker: 'TL LCD', stickerColor: '#ffe08a', rgbMode: 'cycle', hueOffset: 0.35 + i * 0.1, glow: 0.4 });
    f.group.rotation.z = Math.PI / 2; f.group.position.set(0.26, 1.58, -0.7 + i * 0.8); g.add(f.group);
  });
  // rear 1 luxe fan
  const rf = makeFan(ctx, { r: 0.49, depth: 0.22, frameMat: std({ color: 0x16171c, roughness: 0.42, metalness: 0.5 }), bladeMat: std({ color: 0x1b1d22, roughness: 0.26, side: THREE.DoubleSide }), hubMat: S.goldMatte, led: '#FFD84A', blades: 11, speed: 5.6, phase: 0.3, sticker: 'TL LCD', stickerColor: '#ffe08a', rgbMode: 'cycle', hueOffset: 0.31, glow: 0.48 });
  rf.group.rotation.y = Math.PI / 2; rf.group.position.set(0.22, 4.15, -2.02); g.add(rf.group);
  // cable routing — the cleanest of all, black/gold sleeved 12V-2x6 with gold combs
  routeCables(g, ctx, { conn, mode: 'clean', style: 'sleeved', gold: true, braidColor: '#15161a', psu: null, gpuPowers: gp, accent });
  // extra 12V-2x6 thick single cable highlight from shroud LCD area to GPU connector
  const p0 = gp[0];
  makeCableBundle(g, [[0.64, 1.52, 0.9], [0.80, 1.86, 0.94], [0.78, 2.58, 0.96], [0.66, 3.36, 0.86], [0.58, p0.y - 0.42, p0.z + 0.2], [p0.x + 0.02, p0.y + 0.03, p0.z]], { count: 5, radius: 0.036, spread: 0.09, material: cableMat('#131418', '#d3b25d', 91), combs: [[0.79, 2.45, 0.95], [0.66, 3.26, 0.86]], combMat: S.goldMatte });
  // glass decal: RTX 5090 · 32GB · "the LCD nobody needed"
  labelSide(g, 0.68, 0.12, labelTex({ w: 1024, h: 170, bg: '#0a0b0e', border: accent, radius: 10, pad: 12, lines: [{ text: 'RTX 5090 · 32GB · 575W', size: 62, color: '#ffe391', weight: 900, align: 'center', gap: 68 }] }), 1.085, 5.24, 0.4);
  // small gold plaque on front frame
  labelFront(g, 0.58, 0.16, labelTex({ w: 900, h: 240, bg: '#0b0c10', border: accent, radius: 10, pad: 16, lines: [{ text: 'NO CEILING', size: 96, color: '#ffe391', weight: 900, align: 'center', gap: 104 }, { text: 'TARGET $5,000 · REAL $8,877', size: 30, color: '#ffffff', weight: 800, align: 'center', gap: 36 }] }), 0, 0.72, 2.24);
  g.userData.tier = 't5000';
  return g;
}

export function buildPC(tierId, ctx) {
  switch (tierId) {
    case 't0': return buildT0(ctx);
    case 't200': return buildT200(ctx);
    case 't400': return buildT400(ctx);
    case 't700': return buildT700(ctx);
    case 't1000': return buildT1000(ctx);
    case 't2000': return buildT2000(ctx);
    case 't3000': return buildT3000(ctx);
    case 't5000': return buildT5000(ctx);
    default: throw new Error('unknown tier ' + tierId);
  }
}
