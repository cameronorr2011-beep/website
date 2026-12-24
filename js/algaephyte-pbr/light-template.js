// Five-channel daily light template, drawn on a 2D canvas.
// The functions below mirror the executed Kaggle notebook exactly:
// photoperiod 06:00-20:00 with 90-minute smoothstep ramps; channel shares
// interpolate from SHOULDER at dawn/dusk to MIDDAY between 07:30 and 18:30.
// The output is a template hypothesis, not a validated circadian protocol.

const BANDS = ["450", "525", "660", "730", "warm_white"];
const META = {
  "450": { label: "450 nm", sub: "royal blue", color: "#7D9BFF" },
  "525": { label: "525 nm", sub: "green", color: "#5ED7A0" },
  "660": { label: "660 nm", sub: "deep red", color: "#FF6B5F" },
  "730": { label: "730 nm", sub: "far-red · optional", color: "#D7896F" },
  warm_white: { label: "Warm white", sub: "2700–3000 K", color: "#FFC989" },
};
const MIDDAY = { "450": 0.24, "525": 0.05, "660": 0.52, "730": 0.03, warm_white: 0.16 };
const SHOULDER = { "450": 0.17, "525": 0.05, "660": 0.48, "730": 0.03, warm_white: 0.27 };

// Light ceilings copied from algaephyte/pbr/data/model/weights-pbr1-v1.json.
const SPECIES = {
  nannochloropsis_oculata: { label: "Nannochloropsis oculata", group: "marine", lightMax: 550, darkMin: 8 },
  tisochrysis_lutea: { label: "Tisochrysis lutea (T-Iso)", group: "marine", lightMax: 500, darkMin: 8 },
  arthrospira_platensis: { label: "Arthrospira platensis", group: "freshwater", lightMax: 450, darkMin: 8 },
  haematococcus_pluvialis: { label: "Haematococcus pluvialis", group: "freshwater", lightMax: 600, darkMin: 8 },
};

const clamp01 = (x) => Math.min(1, Math.max(0, x));
const smoothstep = (x) => {
  const v = clamp01(x);
  return v * v * (3 - 2 * v);
};

export function photoperiodEnvelope(hour) {
  const h = ((hour % 24) + 24) % 24;
  if (h >= 6 && h < 20) {
    if (h < 7.5) return smoothstep((h - 6) / 1.5);
    if (h < 18.5) return 1;
    return 1 - smoothstep((h - 18.5) / 1.5);
  }
  return 0;
}

export function spectralTemplate(hour, peakPar = 550) {
  const env = photoperiodEnvelope(hour);
  const h = ((hour % 24) + 24) % 24;
  let w = 0;
  if (h >= 7.5 && h <= 18.5) w = 1;
  else if (h >= 6 && h < 7.5) w = (h - 6) / 1.5;
  else if (h > 18.5 && h < 20) w = 1 - (h - 18.5) / 1.5;
  const bands = {};
  let total = 0;
  for (const k of BANDS) {
    const share = (1 - w) * SHOULDER[k] + w * MIDDAY[k];
    bands[k] = env * peakPar * share;
    total += bands[k];
  }
  bands.total = total;
  return bands;
}

const fmtHour = (h) => {
  const t = Math.round(h * 60);
  const hh = Math.floor(t / 60) % 24;
  const mm = t % 60;
  return `${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")}`;
};

export function initLightTemplate() {
  const canvas = document.getElementById("lightCanvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  const state = {
    species: "nannochloropsis_oculata",
    peak: 550,
    hour: 12,
    visible: Object.fromEntries(BANDS.map((k) => [k, true])),
  };
  const speciesSel = document.getElementById("lightSpecies");
  const peakRange = document.getElementById("lightPeak");
  const peakOut = document.getElementById("lightPeakOut");
  const hourRange = document.getElementById("lightHour");
  const hourOut = document.getElementById("lightHourOut");
  const totalOut = document.getElementById("lightTotal");
  const ceilingOut = document.getElementById("lightCeilingOut");
  const buttons = Array.from(document.querySelectorAll(".pbr-channel[data-band]"));

  function applySpecies(key, setPeak = true) {
    const sp = SPECIES[key] || SPECIES.nannochloropsis_oculata;
    state.species = key in SPECIES ? key : "nannochloropsis_oculata";
    if (peakRange) {
      peakRange.max = String(sp.lightMax);
      if (setPeak || Number(peakRange.value) > sp.lightMax) peakRange.value = String(sp.lightMax);
      peakRange.setAttribute("aria-valuetext", `${state.peak} micromol per square metre per second ceiling for ${sp.label}`);
    }
    state.peak = Number(peakRange ? peakRange.value : sp.lightMax);
    if (ceilingOut) ceilingOut.textContent = `${sp.lightMax} µmol m⁻² s⁻¹ ceiling`;
  }

  function syncDom() {
    if (peakOut) peakOut.textContent = `${state.peak} µmol m⁻² s⁻¹`;
    if (hourOut) hourOut.textContent = fmtHour(state.hour);
    if (hourRange && Number(hourRange.value) !== state.hour) hourRange.value = String(state.hour);
    if (peakRange && Number(peakRange.value) !== state.peak) peakRange.value = String(state.peak);
    const vals = spectralTemplate(state.hour, state.peak);
    for (const b of BANDS) {
      const el = document.querySelector(`[data-value="${b}"]`);
      if (el) el.textContent = `${Math.round(vals[b])}`;
    }
    if (totalOut) totalOut.textContent = `${Math.round(vals.total)} µmol m⁻² s⁻¹`;
    buttons.forEach((btn) => {
      const b = btn.dataset.band;
      btn.setAttribute("aria-pressed", state.visible[b] ? "true" : "false");
    });
    const sp = SPECIES[state.species];
    const split = BANDS.filter((b) => state.visible[b])
      .map((b) => `${META[b].label} ${Math.round(vals[b])}`)
      .join(", ");
    canvas.setAttribute(
      "aria-label",
      `Five-channel light template over 24 hours for ${sp.label}. Light from 06:00 to 20:00 with 90-minute sunrise and sunset ramps and 10 hours dark. ` +
        `At ${fmtHour(state.hour)}, peak set to ${state.peak} micromol per square metre per second: ${split}. Template only, not a validated circadian protocol.`
    );
  }

  function resize() {
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2.5);
    const w = Math.max(280, Math.round(rect.width));
    const h = Math.max(240, Math.round(rect.height || 320));
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    return { w, h, dpr };
  }

  function draw() {
    const { w, h, dpr } = resize();
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    const L = 40, R = 12, T = 26, B = 28;
    const pw = w - L - R, ph = h - T - B;
    const xOf = (hour) => L + (hour / 24) * pw;
    const yOf = (pct) => T + (1 - pct / 100) * ph;
    const mono = '"IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, monospace';
    const sans = '"Archivo", "Avenir Next", "Segoe UI", Arial, sans-serif';

    // Dark and ramp windows
    ctx.fillStyle = "rgba(255,255,255,0.022)";
    ctx.fillRect(xOf(0), T, xOf(6) - xOf(0), ph);
    ctx.fillRect(xOf(20), T, xOf(24) - xOf(20), ph);
    ctx.fillStyle = "rgba(255,201,137,0.07)";
    ctx.fillRect(xOf(6), T, xOf(7.5) - xOf(6), ph);
    ctx.fillRect(xOf(18.5), T, xOf(20) - xOf(18.5), ph);

    // Gridlines
    ctx.lineWidth = 1;
    ctx.font = `500 10px ${mono}`;
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    for (const pct of [0, 25, 50, 75, 100]) {
      const y = Math.round(yOf(pct)) + 0.5;
      ctx.strokeStyle = pct === 0 ? "rgba(214,225,214,0.26)" : "rgba(214,225,214,0.09)";
      ctx.beginPath();
      ctx.moveTo(L, y);
      ctx.lineTo(L + pw, y);
      ctx.stroke();
      ctx.fillStyle = "rgba(203,216,204,0.58)";
      ctx.fillText(`${pct}%`, L - 8, y);
    }
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    for (let hr = 0; hr <= 24; hr += 3) {
      const x = xOf(hr);
      ctx.strokeStyle = "rgba(214,225,214,0.07)";
      ctx.beginPath();
      ctx.moveTo(Math.round(x) + 0.5, T);
      ctx.lineTo(Math.round(x) + 0.5, T + ph);
      ctx.stroke();
      ctx.fillStyle = "rgba(203,216,204,0.62)";
      ctx.fillText(String(hr).padStart(2, "0"), x, T + ph + 9);
    }

    // Zone labels
    ctx.font = `600 9.5px ${mono}`;
    ctx.fillStyle = "rgba(203,216,204,0.5)";
    ctx.textAlign = "left";
    ctx.fillText("DARK · 10 h", L + 6, 8);
    ctx.textAlign = "center";
    ctx.fillText("LIGHT · 14 h template · 90 min ramps", xOf(13), 8);
    ctx.textAlign = "right";
    ctx.fillStyle = "rgba(203,216,204,0.45)";
    ctx.fillText("DARK", L + pw - 6, 8);

    // Channel curves (% of peak PAR)
    const samples = 288;
    ctx.lineJoin = "round";
    ctx.lineCap = "round";
    for (const b of BANDS) {
      if (!state.visible[b]) continue;
      ctx.beginPath();
      for (let i = 0; i <= samples; i++) {
        const hr = (i / samples) * 24;
        const val = photoperiodEnvelope(hr) * 100 * ((1 - rampWeight(hr)) * SHOULDER[b] + rampWeight(hr) * MIDDAY[b]);
        const x = xOf(hr);
        const y = yOf(val);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      // Soft fill under the dominant 660 nm channel only
      if (b === "660") {
        ctx.save();
        ctx.lineTo(xOf(24), yOf(0));
        ctx.lineTo(xOf(0), yOf(0));
        ctx.closePath();
        ctx.fillStyle = "rgba(255,107,95,0.075)";
        ctx.fill();
        ctx.restore();
        ctx.beginPath();
        for (let i = 0; i <= samples; i++) {
          const hr = (i / samples) * 24;
          const val = photoperiodEnvelope(hr) * 100 * ((1 - rampWeight(hr)) * SHOULDER[b] + rampWeight(hr) * MIDDAY[b]);
          if (i === 0) ctx.moveTo(xOf(hr), yOf(val));
          else ctx.lineTo(xOf(hr), yOf(val));
        }
      }
      ctx.strokeStyle = META[b].color;
      ctx.lineWidth = b === "730" ? 1.5 : 2;
      if (b === "730") ctx.setLineDash([4, 4]);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    // Total PAR envelope
    ctx.beginPath();
    for (let i = 0; i <= samples; i++) {
      const hr = (i / samples) * 24;
      const y = yOf(photoperiodEnvelope(hr) * 100);
      if (i === 0) ctx.moveTo(xOf(hr), y);
      else ctx.lineTo(xOf(hr), y);
    }
    ctx.strokeStyle = "rgba(244,239,228,0.55)";
    ctx.lineWidth = 1.3;
    ctx.setLineDash([2, 4]);
    ctx.stroke();
    ctx.setLineDash([]);

    // Selected hour
    const sx = xOf(state.hour);
    ctx.strokeStyle = "rgba(244,239,228,0.75)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(Math.round(sx) + 0.5, T);
    ctx.lineTo(Math.round(sx) + 0.5, T + ph);
    ctx.stroke();
    const vals = spectralTemplate(state.hour, state.peak);
    for (const b of BANDS) {
      if (!state.visible[b]) continue;
      const share = vals.total > 0 ? vals[b] / state.peak * 100 : 0;
      const y = yOf(share);
      ctx.beginPath();
      ctx.arc(sx, y, 3.4, 0, Math.PI * 2);
      ctx.fillStyle = "#0C1712";
      ctx.fill();
      ctx.lineWidth = 1.8;
      ctx.strokeStyle = META[b].color;
      ctx.stroke();
    }
    // Hour tag
    const tag = fmtHour(state.hour);
    ctx.font = `600 10px ${mono}`;
    const tw = ctx.measureText(tag).width + 12;
    const tx = Math.min(L + pw - tw, Math.max(L, sx - tw / 2));
    ctx.fillStyle = "rgba(9,16,12,0.92)";
    ctx.strokeStyle = "rgba(214,225,214,0.28)";
    ctx.lineWidth = 1;
    roundRect(ctx, tx, T + ph - 22, tw, 18, 4);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#F4EFE4";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(tag, tx + tw / 2, T + ph - 13);

    // Y axis caption
    ctx.save();
    ctx.translate(11, T + ph / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.font = `500 9.5px ${mono}`;
    ctx.fillStyle = "rgba(203,216,204,0.5)";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("SHARE OF PEAK PAR", 0, 0);
    ctx.restore();
    // Silence unused font var lint in some minifiers
    void sans;
  }

  function rampWeight(hour) {
    const h = ((hour % 24) + 24) % 24;
    if (h >= 7.5 && h <= 18.5) return 1;
    if (h >= 6 && h < 7.5) return (h - 6) / 1.5;
    if (h > 18.5 && h < 20) return 1 - (h - 18.5) / 1.5;
    return 0;
  }

  function roundRect(c, x, y, w, h, r) {
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + w, y, x + w, y + h, r);
    c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + w, y, r);
    c.closePath();
  }

  function setHourFromPointer(ev) {
    const rect = canvas.getBoundingClientRect();
    const L = 40, R = 12;
    const pw = Math.max(1, rect.width - L - R);
    const px = ev.clientX - rect.left;
    const hr = clamp01((px - L) / pw) * 24;
    state.hour = Math.min(23.5, Math.max(0, Math.round(hr * 2) / 2));
    syncDom();
    draw();
  }

  let dragging = false;
  canvas.addEventListener("pointerdown", (ev) => {
    dragging = true;
    try { canvas.setPointerCapture(ev.pointerId); } catch {}
    setHourFromPointer(ev);
  });
  canvas.addEventListener("pointermove", (ev) => {
    if (dragging) setHourFromPointer(ev);
  });
  const stop = (ev) => {
    dragging = false;
    try { canvas.releasePointerCapture(ev.pointerId); } catch {}
  };
  canvas.addEventListener("pointerup", stop);
  canvas.addEventListener("pointercancel", stop);

  buttons.forEach((btn) =>
    btn.addEventListener("click", () => {
      const b = btn.dataset.band;
      if (!(b in state.visible)) return;
      state.visible[b] = !state.visible[b];
      syncDom();
      draw();
    })
  );
  if (speciesSel) {
    speciesSel.value = state.species;
    speciesSel.addEventListener("change", () => {
      applySpecies(speciesSel.value, true);
      syncDom();
      draw();
    });
  }
  if (peakRange) {
    peakRange.addEventListener("input", () => {
      const sp = SPECIES[state.species];
      state.peak = Math.min(sp.lightMax, Math.max(100, Number(peakRange.value) || 550));
      syncDom();
      draw();
    });
  }
  if (hourRange) {
    hourRange.addEventListener("input", () => {
      state.hour = Math.min(23.5, Math.max(0, Number(hourRange.value) || 0));
      syncDom();
      draw();
    });
  }

  applySpecies(state.species, false);
  syncDom();
  draw();
  if ("ResizeObserver" in window) {
    const ro = new ResizeObserver(() => draw());
    ro.observe(canvas);
  } else {
    window.addEventListener("resize", draw);
  }
}
