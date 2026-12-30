// Procedural textures, labels and material helpers. Everything is drawn at runtime:
// no image assets, no paid models. Deterministic seeds keep renders repeatable.
import * as THREE from 'three';

export function mulberry(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function makeCanvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return c;
}

export function canvasTex(w, h, draw, { srgb = true, repeat = null, aniso = 4 } = {}) {
  const c = makeCanvas(w, h);
  const g = c.getContext('2d');
  draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = aniso;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat[0], repeat[1]); }
  t.needsUpdate = true;
  return t;
}

export function noiseDataTex(size, seed, base = 128, amp = 60, chroma = 0, repeat = [1, 1]) {
  return canvasTex(size, size, (g, w, h) => {
    const r = mulberry(seed), img = g.createImageData(w, h);
    for (let i = 0; i < w * h; i++) {
      const v = base + (r() - 0.5) * 2 * amp;
      img.data[i * 4] = Math.max(0, Math.min(255, v + (chroma ? (r() - 0.5) * chroma : 0)));
      img.data[i * 4 + 1] = Math.max(0, Math.min(255, v));
      img.data[i * 4 + 2] = Math.max(0, Math.min(255, v - (chroma ? (r() - 0.5) * chroma : 0)));
      img.data[i * 4 + 3] = 255;
    }
    g.putImageData(img, 0, 0);
  }, { srgb: false, repeat });
}

// horizontal brushed-metal map
export function brushedTex(base = '#4a4e55', light = '#8f949c', seed = 7, repeat = [2, 2], vertical = false) {
  return canvasTex(512, 512, (g, w, h) => {
    const r = mulberry(seed);
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 1500; i++) {
      const y = r() * h, x = r() * w, len = 30 + r() * 380, a = 0.03 + r() * 0.12;
      g.strokeStyle = r() > 0.45 ? light : '#111318';
      g.globalAlpha = a; g.lineWidth = 0.5 + r() * 1.6;
      g.beginPath();
      if (vertical) { g.moveTo(y, x); g.lineTo(y, x + len); } else { g.moveTo(x, y); g.lineTo(x + len, y); }
      g.stroke();
    }
    g.globalAlpha = 1;
    // soft worn patches
    for (let i = 0; i < 24; i++) {
      const x = r() * w, y = r() * h, rad = 20 + r() * 100;
      const gr = g.createRadialGradient(x, y, 0, x, y, rad);
      gr.addColorStop(0, r() > 0.5 ? 'rgba(255,255,255,0.07)' : 'rgba(0,0,0,0.10)');
      gr.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
    }
  }, { repeat });
}

export function grungeTex(base = '#b9a97c', seed = 11, dark = '#5c4a2c', repeat = [1, 1]) {
  return canvasTex(512, 512, (g, w, h) => {
    const r = mulberry(seed);
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) {
      const x = r() * w, y = r() * h, rad = 40 + r() * 140;
      const gr = g.createRadialGradient(x, y, 0, x, y, rad);
      gr.addColorStop(0, dark + (r() > 0.5 ? '55' : '33')); gr.addColorStop(1, dark + '00');
      g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
    }
    // grime toward bottom
    const lg = g.createLinearGradient(0, 0, 0, h);
    lg.addColorStop(0, 'rgba(0,0,0,0)'); lg.addColorStop(0.75, 'rgba(40,25,8,0.10)'); lg.addColorStop(1, 'rgba(35,20,5,0.42)');
    g.fillStyle = lg; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 4000; i++) {
      g.fillStyle = r() > 0.5 ? 'rgba(20,12,4,0.16)' : 'rgba(255,240,200,0.10)';
      const s = 0.5 + r() * 2.2; g.fillRect(r() * w, r() * h, s, s);
    }
  }, { repeat });
}

export function scratchAlpha(seed = 4, density = 1) {
  return canvasTex(512, 512, (g, w, h) => {
    const r = mulberry(seed);
    g.clearRect(0, 0, w, h);
    for (let i = 0; i < 70 * density; i++) {
      const x = r() * w, y = r() * h, a = r() * Math.PI, len = 20 + r() * 180;
      g.strokeStyle = `rgba(255,255,255,${0.08 + r() * 0.32})`;
      g.lineWidth = 0.5 + r() * 1.4;
      g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * len * 0.5 + (r() - 0.5) * 12, y + Math.sin(a) * len * 0.5 + (r() - 0.5) * 12, x + Math.cos(a) * len, y + Math.sin(a) * len); g.stroke();
    }
  }, { srgb: false });
}

export function dustAlpha(seed = 9) {
  return canvasTex(512, 512, (g, w, h) => {
    const r = mulberry(seed);
    g.clearRect(0, 0, w, h);
    // haze
    for (let i = 0; i < 20; i++) {
      const x = r() * w, y = r() * h, rad = 50 + r() * 120;
      const gr = g.createRadialGradient(x, y, 0, x, y, rad);
      gr.addColorStop(0, 'rgba(190,165,120,0.16)'); gr.addColorStop(1, 'rgba(190,165,120,0)');
      g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
    }
    for (let i = 0; i < 2200; i++) {
      const x = r() * w, y = r() * h, s = 0.5 + r() * 2.8;
      g.fillStyle = `rgba(${150 + r() * 60 | 0},${125 + r() * 45 | 0},${85 + r() * 35 | 0},${0.10 + r() * 0.4})`;
      g.beginPath(); g.arc(x, y, s, 0, 7); g.fill();
    }
  });
}

export function smudgeAlpha(seed = 21, level = 1) {
  return canvasTex(512, 512, (g, w, h) => {
    const r = mulberry(seed);
    g.clearRect(0, 0, w, h);
    // broad wipe streaks
    for (let i = 0; i < 12; i++) {
      const x = r() * w, y = r() * h, len = 80 + r() * 240, wd = 6 + r() * 26, a = (r() - 0.5) * 1.2;
      g.save(); g.translate(x, y); g.rotate(a);
      const gr = g.createLinearGradient(0, -wd, 0, wd);
      gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, `rgba(255,255,255,${0.045 * level})`); gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr; g.fillRect(-len / 2, -wd, len, wd * 2); g.restore();
    }
    // fingerprints: concentric whorls
    for (let f = 0; f < 4; f++) {
      const cx = 80 + r() * (w - 160), cy = 80 + r() * (h - 160), sc = 0.8 + r() * 0.7;
      g.save(); g.translate(cx, cy); g.rotate(r() * 6.28); g.scale(sc, sc * 1.25);
      for (let k = 0; k < 14; k++) {
        g.strokeStyle = `rgba(235,240,255,${(0.028 + r() * 0.03) * level})`;
        g.lineWidth = 1.4 + r() * 1.6; g.beginPath();
        g.ellipse(0, 0, 12 + k * 3.4, 18 + k * 4.2, (r() - 0.5) * 0.2, 0.2 + r() * 0.5, 4.6 + r() * 1.2); g.stroke();
      }
      g.restore();
    }
    // dust specks
    for (let i = 0; i < 180 * level; i++) {
      g.fillStyle = `rgba(230,230,235,${0.03 + r() * 0.12})`;
      g.beginPath(); g.arc(r() * w, r() * h, 0.5 + r() * 1.6, 0, 7); g.fill();
    }
  });
}

export function meshAlpha(color = '#0c0e12', hole = 0.72, cell = 16) {
  return canvasTex(256, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.fillStyle = color; g.fillRect(0, 0, w, h);
    g.globalCompositeOperation = 'destination-out';
    for (let y = 0; y < h + cell; y += cell) {
      for (let x = 0; x < w + cell; x += cell) {
        const ox = (Math.floor(y / cell) % 2) * cell * 0.5;
        g.beginPath(); g.arc(x + ox, y, cell * 0.34 * hole, 0, 7); g.fill();
      }
    }
    g.globalCompositeOperation = 'source-over';
  }, { repeat: [6, 10] });
}

export function radialGlow(color = '#ffffff', inner = 1.0) {
  return canvasTex(128, 128, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    gr.addColorStop(0, color); gr.addColorStop(0.25, color); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.globalAlpha = inner; g.fillStyle = gr; g.fillRect(0, 0, w, h);
  });
}

export function shadowTex() {
  return canvasTex(256, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const gr = g.createRadialGradient(w / 2, h / 2, 10, w / 2, h / 2, w / 2);
    gr.addColorStop(0, 'rgba(0,0,0,0.80)'); gr.addColorStop(0.55, 'rgba(0,0,0,0.42)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
  });
}

// PCB: canvas x = along Z (rear -> front), canvas y = from top (top -> bottom)
export function pcbTex({ base = '#0d1418', trace = '#1b3a35', accent = '#253037', title = 'B850', sub = 'REV 1.0', seed = 31, old = false, gold = false } = {}) {
  return canvasTex(1024, 896, (g, w, h) => {
    const r = mulberry(seed);
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    // subtle fiberglass weave and mottling
    for (let i = 0; i < 140; i++) {
      const x = r() * w, y = r() * h, rad = 30 + r() * 170;
      const gr = g.createRadialGradient(x, y, 0, x, y, rad);
      gr.addColorStop(0, r() > 0.5 ? 'rgba(255,255,255,0.035)' : 'rgba(0,0,0,0.18)');
      gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
    }
    // copper traces: bus groups
    for (let b = 0; b < 24; b++) {
      const n = 3 + Math.floor(r() * 7), x0 = r() * w, y0 = r() * h, dirH = r() > 0.5, len = 80 + r() * 320, pitch = 5 + r() * 5;
      g.strokeStyle = old ? `rgba(56,82,40,${0.5 + r() * 0.3})` : trace;
      g.lineWidth = 1.2 + r() * 1.4; g.globalAlpha = 0.55 + r() * 0.35;
      for (let k = 0; k < n; k++) {
        let x = x0 + (dirH ? 0 : k * pitch), y = y0 + (dirH ? k * pitch : 0);
        g.beginPath(); g.moveTo(x, y);
        const steps = 3 + Math.floor(r() * 4);
        for (let s = 0; s < steps; s++) {
          const seg = len / steps, d = r();
          if (d < 0.45) { if (dirH) x += seg; else y += seg; }
          else if (d < 0.8) { x += seg * 0.5; y += seg * 0.5 * (r() > 0.5 ? 1 : -1); }
          else { x += (dirH ? seg : 0) * 0.3; y += (dirH ? 0 : seg) * 0.3; }
          g.lineTo(x, y);
        }
        g.stroke();
        g.fillStyle = gold ? '#d7b56a' : '#c9a25a'; g.globalAlpha = 0.85;
        g.beginPath(); g.arc(x, y, 2.6, 0, 7); g.fill();
      }
    }
    g.globalAlpha = 1;
    // vias
    for (let i = 0; i < 320; i++) {
      const x = r() * w, y = r() * h;
      g.fillStyle = gold ? '#d8b970' : '#b89958'; g.beginPath(); g.arc(x, y, 1.4 + r() * 2, 0, 7); g.fill();
      g.fillStyle = '#06090b'; g.beginPath(); g.arc(x, y, 0.8 + r() * 1.1, 0, 7); g.fill();
    }
    // silkscreen outlines + labels
    g.strokeStyle = 'rgba(235,238,240,0.62)'; g.lineWidth = 2;
    g.strokeRect(24, 24, w - 48, h - 48);
    g.font = '700 26px Arial, sans-serif'; g.fillStyle = 'rgba(240,244,248,0.88)';
    g.fillText(title, 48, 72);
    g.font = '600 17px Arial, sans-serif'; g.fillStyle = 'rgba(230,235,240,0.62)';
    g.fillText(sub, 48, 98);
    const labels = ['PCIE_X16', 'DDR5_A2', 'M.2_1  PCIE 5.0', 'CPU_FAN', 'SYS_FAN_1', 'ATX_24PIN', 'AUDIO', 'VRM 14+2+1', 'WIFI 7', 'DEBUG LED'];
    g.font = '600 15px Arial, sans-serif';
    for (let i = 0; i < labels.length; i++) {
      const x = 80 + r() * (w - 260), y = 130 + r() * (h - 180);
      g.save(); g.translate(x, y); if (r() > 0.65) g.rotate(-Math.PI / 2);
      g.fillStyle = 'rgba(232,236,240,0.62)'; g.fillText(labels[i], 0, 0); g.restore();
    }
    // mounting holes
    for (const [x, y] of [[70, 70], [w - 70, 70], [70, h - 70], [w - 70, h - 70], [w * 0.5, 70], [w * 0.5, h - 70], [70, h * 0.5]]) {
      g.fillStyle = '#c8a85e'; g.beginPath(); g.arc(x, y, 14, 0, 7); g.fill();
      g.fillStyle = '#12161a'; g.beginPath(); g.arc(x, y, 7, 0, 7); g.fill();
    }
    // scuffs
    for (let i = 0; i < 30; i++) {
      g.strokeStyle = `rgba(220,220,210,${0.05 + r() * 0.08})`; g.lineWidth = 0.8 + r();
      const x = r() * w, y = r() * h, a = r() * 3.14, l = 12 + r() * 60;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
    }
  });
}

// generic label / text panel, drawn with crisp vector text
export function labelTex({
  w = 512, h = 256, bg = '#0d0f13', border = null, radius = 14, pad = 22,
  lines = [], stripes = false, barcode = false, transparent = false, wear = 0, seed = 5, logo = null,
} = {}) {
  return canvasTex(w, h, (g, cw, ch) => {
    const r = mulberry(seed);
    if (!transparent) {
      if (radius > 0) {
        g.fillStyle = bg; g.beginPath(); g.roundRect(0, 0, cw, ch, radius); g.fill();
      } else { g.fillStyle = bg; g.fillRect(0, 0, cw, ch); }
    }
    if (stripes) {
      for (let x = -ch; x < cw + ch; x += 36) {
        g.fillStyle = stripes === true ? 'rgba(255,255,255,0.055)' : stripes;
        g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 16, 0); g.lineTo(x + 16 - ch, ch); g.lineTo(x - ch, ch); g.closePath(); g.fill();
      }
    }
    if (border) {
      g.strokeStyle = border; g.lineWidth = Math.max(3, cw * 0.008);
      g.beginPath(); g.roundRect(6, 6, cw - 12, ch - 12, Math.max(4, radius - 4)); g.stroke();
    }
    if (logo) {
      g.save(); g.translate(cw - pad - (logo.r || 38), pad + (logo.r || 38));
      g.strokeStyle = logo.color || '#ffffff'; g.lineWidth = (logo.r || 38) * 0.16;
      g.beginPath(); g.arc(0, 0, logo.r || 38, 0.3, 6.0); g.stroke();
      if (logo.ring) { g.fillStyle = logo.ring; g.beginPath(); g.arc(0, 0, (logo.r || 38) * 0.42, 0, 7); g.fill(); }
      g.restore();
    }
    let y = pad;
    for (const ln of lines) {
      const size = ln.size || 42, weight = ln.weight || 800, fam = ln.font || 'Arial, "DejaVu Sans", sans-serif';
      g.font = `${ln.style || ''} ${weight} ${size}px ${fam}`.trim();
      g.fillStyle = ln.color || '#ffffff';
      g.textBaseline = 'top';
      let x = pad;
      if (ln.align === 'center') { g.textAlign = 'center'; x = cw / 2; }
      else if (ln.align === 'right') { g.textAlign = 'right'; x = cw - pad; }
      else g.textAlign = 'left';
      if (ln.rotate) { g.save(); g.translate(x, y + size / 2); g.rotate(ln.rotate); g.fillText(ln.text, 0, 0); g.restore(); }
      else g.fillText(ln.text, x, y);
      y += (ln.gap != null ? ln.gap : size * 1.22);
    }
    if (barcode) {
      const bw = cw - pad * 2, bh = Math.max(34, ch * 0.16), by = ch - pad - bh - 16;
      g.fillStyle = '#f2f2ee'; g.fillRect(pad - 6, by - 8, bw + 12, bh + 46);
      g.fillStyle = '#0a0a0a'; let x = pad;
      while (x < pad + bw) { const sw = 1 + Math.floor(r() * 5); g.fillRect(x, by, sw, bh); x += sw + 1 + Math.floor(r() * 4); }
      g.font = '700 15px "Courier New", monospace'; g.fillStyle = '#111'; g.textAlign = 'left';
      g.fillText('SN ' + Array.from({ length: 4 }, () => Math.floor(r() * 9000 + 1000)).join('-'), pad, by + bh + 6);
    }
    if (wear > 0) {
      for (let i = 0; i < wear * 26; i++) {
        g.fillStyle = r() > 0.5 ? `rgba(0,0,0,${0.10 + r() * 0.25})` : `rgba(235,225,200,${0.06 + r() * 0.15})`;
        const x = r() * cw, y2 = r() * ch, s = 1 + r() * 14;
        g.beginPath(); g.ellipse(x, y2, s, s * (0.2 + r() * 0.8), r() * 3, 0, 7); g.fill();
      }
      // peeled corner
      g.fillStyle = 'rgba(20,18,14,0.55)'; g.beginPath(); g.moveTo(cw, 0); g.lineTo(cw - 30 - r() * 30, 0); g.lineTo(cw, 26 + r() * 30); g.closePath(); g.fill();
    }
  }, { aniso: 8 });
}

export function linuxStickerTex() {
  return canvasTex(512, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.fillStyle = '#0d1b14'; g.beginPath(); g.roundRect(6, 6, w - 12, h - 12, 26); g.fill();
    g.strokeStyle = '#f4f8f2'; g.lineWidth = 7; g.beginPath(); g.roundRect(10, 10, w - 20, h - 20, 22); g.stroke();
    g.fillStyle = '#f4f8f2'; g.font = '900 100px Arial, sans-serif'; g.textAlign = 'center'; g.fillText('linux', w / 2, 118);
    g.fillStyle = '#8fe36a'; g.font = '900 52px Arial, sans-serif'; g.fillText('MINT 22', w / 2, 178);
    g.fillStyle = '#e8e8e2'; g.font = '700 24px Arial, sans-serif'; g.fillText('FREE · OPEN · RESCUED', w / 2, 220);
    // small leaf mark
    g.strokeStyle = '#8fe36a'; g.lineWidth = 10; g.beginPath(); g.ellipse(68, 72, 34, 18, -0.6, 0, 6.3); g.stroke();
    g.beginPath(); g.ellipse(w - 68, 72, 34, 18, 0.6, 0, 6.3); g.stroke();
  });
}

export function lcdTex(lines, { accent = '#62f6ff', bg = '#05070d', w = 640, h = 360, mode = 'panel' } = {}) {
  return canvasTex(w, h, (g, cw, ch) => {
    g.fillStyle = bg; g.fillRect(0, 0, cw, ch);
    const gr = g.createLinearGradient(0, 0, cw, ch);
    gr.addColorStop(0, 'rgba(20,40,70,0.65)'); gr.addColorStop(0.5, 'rgba(4,8,16,0.4)'); gr.addColorStop(1, 'rgba(55,22,70,0.45)');
    g.fillStyle = gr; g.fillRect(0, 0, cw, ch);
    // scanlines
    for (let y = 0; y < ch; y += 4) { g.fillStyle = 'rgba(0,0,0,0.16)'; g.fillRect(0, y, cw, 1); }
    g.strokeStyle = accent; g.lineWidth = 4; g.strokeRect(8, 8, cw - 16, ch - 16);
    if (mode === 'panel') {
      g.fillStyle = accent; g.font = '900 56px Arial, sans-serif'; g.fillText(lines[0] || 'RTX 5090', 30, 78);
      g.fillStyle = '#ffffff'; g.font = '800 34px "Courier New", monospace'; g.fillText(lines[1] || 'GPU 57°C   CPU 61°C', 30, 132);
      // live bars
      const bars = 14;
      for (let i = 0; i < bars; i++) {
        const bh = 18 + Math.abs(Math.sin(i * 1.7)) * 70 + (i % 3) * 12;
        g.fillStyle = i > 10 ? '#ffcf40' : accent; g.fillRect(32 + i * 41, 318 - bh, 26, bh);
      }
      g.fillStyle = 'rgba(255,255,255,0.7)'; g.font = '700 22px "Courier New", monospace';
      g.fillText(lines[2] || '4K · 120 HZ · 12V 54°C', 30, 344);
      g.strokeStyle = accent; g.lineWidth = 6; g.beginPath(); g.arc(cw - 86, 92, 46, 0, 4.8); g.stroke();
      g.fillStyle = '#ffffff'; g.font = '900 40px Arial, sans-serif'; g.textAlign = 'center'; g.fillText(lines[3] || '57°', cw - 86, 106);
    } else {
      g.fillStyle = accent; g.font = '900 110px Arial, sans-serif'; g.textAlign = 'center'; g.fillText(lines[0] || '54°', cw / 2, ch * 0.5);
      g.fillStyle = '#fff'; g.font = '800 34px Arial, sans-serif'; g.fillText(lines[1] || 'CPU PACKAGE', cw / 2, ch * 0.72);
      g.strokeStyle = accent; g.lineWidth = 8; g.beginPath(); g.arc(cw / 2, ch / 2 - 6, 142, Math.PI * 0.8, Math.PI * 2.25); g.stroke();
    }
  }, { aniso: 8 });
}

export function sleeveTex(hex = '#16181d', hi = '#3a3e48', seed = 8, diagonal = 1) {
  return canvasTex(128, 128, (g, w, h) => {
    g.fillStyle = hex; g.fillRect(0, 0, w, h);
    const r = mulberry(seed);
    g.lineWidth = 4;
    for (let i = -h * 2; i < w + h * 2; i += 9) {
      g.strokeStyle = r() > 0.5 ? hi : 'rgba(0,0,0,0.55)'; g.globalAlpha = 0.35 + r() * 0.4;
      g.beginPath();
      if (diagonal > 0) { g.moveTo(i, 0); g.lineTo(i + h, h); } else { g.moveTo(i + h, 0); g.lineTo(i, h); }
      g.stroke();
    }
    g.globalAlpha = 1;
  }, { repeat: [1, 1] });
}

export function stickerQr(seed = 3) {
  return canvasTex(256, 256, (g, w, h) => {
    const r = mulberry(seed); g.fillStyle = '#f4f4ef'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#0b0d10';
    for (let y = 0; y < 21; y++) for (let x = 0; x < 21; x++) if (r() > 0.48) g.fillRect(18 + x * 10, 18 + y * 10, 10, 10);
    for (const [x, y] of [[18, 18], [158, 18], [18, 158]]) {
      g.fillStyle = '#f4f4ef'; g.fillRect(x - 4, y - 4, 62, 62); g.fillStyle = '#0b0d10'; g.fillRect(x, y, 54, 54);
      g.fillStyle = '#f4f4ef'; g.fillRect(x + 9, y + 9, 36, 36); g.fillStyle = '#0b0d10'; g.fillRect(x + 17, y + 17, 20, 20);
    }
  });
}

export function barcodeTex() {
  return canvasTex(384, 128, (g, w, h) => {
    const r = mulberry(55); g.fillStyle = '#f1f0e6'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#0c0c0c'; let x = 14;
    while (x < w - 14) { const sw = 1 + Math.floor(r() * 6); g.fillRect(x, 10, sw, 74); x += sw + 1 + Math.floor(r() * 5); }
    g.font = '700 22px "Courier New", monospace'; g.fillText('5090-32G-OC · 1226-A7', 14, 114);
  });
}

export function memLabelTex(title = 'FURY', sub = 'DDR5-6000 CL30', cap = '32GB', color = '#ffd24a') {
  return canvasTex(512, 160, (g, w, h) => {
    g.fillStyle = '#0a0c10'; g.fillRect(0, 0, w, h);
    g.fillStyle = color; g.fillRect(0, 0, 18, h);
    g.fillStyle = '#fff'; g.font = '900 62px Arial, sans-serif'; g.fillText(title, 42, 70);
    g.fillStyle = color; g.font = '800 30px Arial, sans-serif'; g.fillText(sub, 42, 110);
    g.fillStyle = '#dfe5ee'; g.font = '700 34px Arial, sans-serif'; g.textAlign = 'right'; g.fillText(cap, w - 24, 82);
  });
}

export function smallTagTex(text, { bg = '#d7ff3f', fg = '#0a0c0a', w = 320, h = 96, size = 46, angle = 0 } = {}) {
  return canvasTex(w, h, (g, cw, ch) => {
    g.clearRect(0, 0, cw, ch);
    g.fillStyle = bg; g.beginPath(); g.roundRect(4, 4, cw - 8, ch - 8, 12); g.fill();
    g.strokeStyle = 'rgba(0,0,0,0.6)'; g.lineWidth = 4; g.beginPath(); g.roundRect(8, 8, cw - 16, ch - 16, 9); g.stroke();
    g.fillStyle = fg; g.font = `900 ${size}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.save(); g.translate(cw / 2, ch / 2 + 2); g.rotate(angle); g.fillText(text, 0, 0); g.restore();
  });
}

export function arrowStickerTex() {
  return canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = '#d7ff3f'; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 14); g.fill();
    g.fillStyle = '#0b0d0b'; g.font = '900 56px Arial, sans-serif'; g.textAlign = 'center'; g.fillText('REFURB', w / 2, 66);
    g.font = '800 26px Arial, sans-serif'; g.fillText('GRADE B · WORKS*', w / 2, 100);
  });
}
