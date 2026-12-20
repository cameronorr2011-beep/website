/* Algaephyte A-01 page behaviours: hero motion control, anatomy and exploded
   selectors, the synthetic control-desk console and scroll reveals.
   No dependencies. Everything degrades to readable static content without JS. */
(() => {
  const root = document.querySelector('.algaephyte-page');
  if (!root) return;
  const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.body.classList.add('ap-js');

  /* ---------- reveal on scroll ---------- */
  const revealEls = [...root.querySelectorAll('.ap-reveal')];
  if (reduce || !('IntersectionObserver' in window)) {
    revealEls.forEach((el) => el.classList.add('is-in'));
  } else {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-in');
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -7% 0px', threshold: 0.06 });
    revealEls.forEach((el) => io.observe(el));
  }

  /* ---------- hero loop: pause / play, respect reduced motion ---------- */
  const video = root.querySelector('#apHeroVideo');
  const toggle = root.querySelector('#apMotionToggle');
  if (video && toggle) {
    const label = toggle.querySelector('.ap-motion-label');
    let userPaused = reduce;
    const sync = () => {
      const paused = video.paused;
      toggle.setAttribute('aria-pressed', String(paused));
      if (label) label.textContent = paused ? 'Play motion' : 'Pause motion';
    };
    if (reduce) {
      video.removeAttribute('autoplay');
      try { video.pause(); } catch {}
    }
    toggle.addEventListener('click', () => {
      if (video.paused) {
        userPaused = false;
        const p = video.play();
        if (p && p.catch) p.catch(() => {});
      } else {
        userPaused = true;
        video.pause();
      }
    });
    video.addEventListener('play', sync);
    video.addEventListener('pause', sync);
    if ('IntersectionObserver' in window) {
      const vio = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            if (!userPaused && video.paused) {
              const p = video.play();
              if (p && p.catch) p.catch(() => {});
            }
          } else if (!video.paused) {
            video.pause();
          }
        });
      }, { threshold: 0.12 });
      vio.observe(video);
    }
    sync();
  }

  /* ---------- part selectors (anatomy + exploded) ---------- */
  const detail = root.querySelector('#apPartDetail');
  const setPressed = (nodes, part) => nodes.forEach((n) => {
    const on = n.dataset.part === part;
    n.classList.toggle('is-active', on);
    n.setAttribute('aria-pressed', String(on));
  });

  const anatomyPins = [...root.querySelectorAll('[data-ap-anatomy] .ap-pin')];
  const anatomyRows = [...root.querySelectorAll('#apPartList [data-part]')];
  let currentPart = '';
  const selectPart = (part) => {
    if (part === currentPart) return;
    currentPart = part;
    setPressed(anatomyPins, part);
    setPressed(anatomyRows, part);
    if (detail) {
      const tpl = root.querySelector(`template[data-part-detail="${part}"]`);
      if (tpl) detail.innerHTML = tpl.innerHTML;
    }
  };
  [...anatomyPins, ...anatomyRows].forEach((btn) => {
    btn.addEventListener('click', () => selectPart(btn.dataset.part));
  });

  const explodedPins = [...root.querySelectorAll('[data-ap-exploded] .ap-pin')];
  const bomRows = [...root.querySelectorAll('.ap-bom [data-part]')];
  const selectExploded = (part) => {
    setPressed(explodedPins, part);
    setPressed(bomRows, part);
  };
  [...explodedPins, ...bomRows].forEach((btn) => {
    btn.addEventListener('click', () => selectExploded(btn.dataset.part));
  });

  /* ---------- synthetic control desk ---------- */
  const controls = ['light', 'mixing', 'carbon'].map((name) => ({
    name,
    input: root.querySelector(`[data-control="${name}"]`),
    output: root.querySelector(`#${name}Output`),
  })).filter((c) => c.input);
  const canvas = root.querySelector('#algaephyteInstrumentCanvas');
  const announce = root.querySelector('#chamberAnnounce');
  const clock = root.querySelector('[data-model-clock]');
  const stateEl = root.querySelector('[data-chamber-state]');
  const readings = Object.fromEntries([...root.querySelectorAll('[data-reading]')].map((n) => [n.dataset.reading, n]));
  const base = { light: 58, mixing: 66, carbon: 44 };
  let hours = 0;
  let displayHours = 0;
  let anim = null;
  let rafId = 0;

  const values = () => {
    const v = {};
    controls.forEach(({ name, input, output }) => {
      const n = Number(input.value);
      v[name] = Number.isFinite(n) ? n : base[name];
      if (output) { output.textContent = `${v[name]}%`; output.value = `${v[name]}%`; }
      const min = Number(input.min || 0), max = Number(input.max || 100);
      input.style.setProperty('--ap-fill', `${((v[name] - min) / (max - min)) * 100}%`);
    });
    return v;
  };

  const model = (v, t) => {
    const signal = (v.light * 0.34 + v.mixing * 0.24 + v.carbon * 0.18) / 100;
    return {
      temperature: 23.1 + v.light * 0.017 + t * 0.03,
      ph: 8.95 + v.carbon * 0.004 - v.mixing * 0.001 + t * 0.006,
      oxygen: Math.round(58 + v.mixing * 0.24 + v.light * 0.08),
      density: 0.34 + signal * 0.34 + t * 0.004,
    };
  };

  const drawChart = (v, markerHours) => {
    if (!canvas || !canvas.getContext) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    // Draw in CSS pixels so labels stay legible at every width; the backing store is scaled by DPR.
    const W = Math.max(240, Math.round(canvas.clientWidth || 640));
    const H = Math.max(170, Math.round(canvas.clientHeight || 293));
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const bw = Math.round(W * dpr), bh = Math.round(H * dpr);
    if (canvas.width !== bw || canvas.height !== bh) { canvas.width = bw; canvas.height = bh; }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const narrow = W < 480;
    const x0 = narrow ? 36 : 54, x1 = W - (narrow ? 14 : 38);
    const y0 = narrow ? 88 : 58, y1 = H - (narrow ? 30 : 36);
    const mono = '"IBM Plex Mono", ui-monospace, Menlo, monospace';
    const X = (t) => x0 + (t / 240) * (x1 - x0);
    const Y = (val, lo, hi) => y1 - ((Math.min(hi, Math.max(lo, val)) - lo) / (hi - lo)) * (y1 - y0);
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#06100A';
    ctx.fillRect(0, 0, W, H);

    // glow behind plot
    const gx = X(120), gy = Y(0.8, 0.3, 1.9), gr = Math.min(W, H) * 1.15;
    const glow = ctx.createRadialGradient(gx, gy, 10, gx, gy, gr);
    glow.addColorStop(0, 'rgba(201,255,74,.08)');
    glow.addColorStop(1, 'rgba(201,255,74,0)');
    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, W, H);

    // horizontal grid
    ctx.lineWidth = 1;
    ctx.strokeStyle = 'rgba(226,232,218,.06)';
    for (let i = 0; i <= 4; i++) {
      const y = Math.round(y0 + (i / 4) * (y1 - y0)) + 0.5;
      ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke();
    }
    // vertical grid + time ticks
    ctx.strokeStyle = 'rgba(226,232,218,.1)';
    ctx.fillStyle = 'rgba(226,232,218,.46)';
    ctx.font = `500 10px ${mono}`;
    ctx.textAlign = 'center';
    const tickStep = narrow ? 120 : 60;
    for (let t = 0; t <= 240; t += tickStep) {
      const x = Math.round(X(t)) + 0.5;
      ctx.beginPath(); ctx.moveTo(x, y0 - 4); ctx.lineTo(x, y1 + 1); ctx.stroke();
      ctx.fillText(`T+${String(t).padStart(2, '0')} h`, Math.min(Math.max(x, x0 + 22), x1 - 22), H - 10);
    }

    // headings
    ctx.textAlign = 'left';
    ctx.fillStyle = 'rgba(201,255,74,.92)';
    ctx.font = `600 10px ${mono}`;
    ctx.fillText('SYNTHETIC TREND', narrow ? 12 : 20, narrow ? 20 : 22);
    ctx.textAlign = 'right';
    ctx.fillStyle = 'rgba(226,232,218,.42)';
    ctx.font = `500 9.5px ${mono}`;
    ctx.fillText('NOT TANK DATA', W - (narrow ? 12 : 20), narrow ? 20 : 22);

    const series = [
      { key: 'density', lo: 0.3, hi: 1.9, color: '#C9FF4A', label: 'OD PROXY', fill: true },
      { key: 'ph', lo: 8.8, hi: 10.9, color: '#E2A85C', label: 'pH' },
      { key: 'temperature', lo: 22, hi: 33, color: '#9CC8E8', label: 'TEMP' },
    ];
    // legend (second row on narrow screens)
    ctx.textAlign = 'left';
    ctx.font = `500 9.5px ${mono}`;
    let lx = narrow ? 12 : 146;
    const ly = narrow ? 40 : 22;
    series.forEach((s) => {
      ctx.fillStyle = s.color;
      ctx.beginPath(); ctx.arc(lx + 3, ly - 3.5, 3, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(226,232,218,.66)';
      ctx.fillText(s.label, lx + 11, ly);
      lx += 22 + ctx.measureText(s.label).width + 12;
    });

    // curves
    series.forEach((s) => {
      const pts = [];
      for (let t = 0; t <= 240; t += 6) {
        const m = model(v, t);
        pts.push([X(t), Y(m[s.key], s.lo, s.hi)]);
      }
      if (s.fill) {
        const grad = ctx.createLinearGradient(0, y0, 0, y1);
        grad.addColorStop(0, 'rgba(201,255,74,.2)');
        grad.addColorStop(1, 'rgba(201,255,74,0)');
        ctx.beginPath();
        ctx.moveTo(pts[0][0], y1);
        pts.forEach(([x, y]) => ctx.lineTo(x, y));
        ctx.lineTo(pts[pts.length - 1][0], y1);
        ctx.closePath();
        ctx.fillStyle = grad;
        ctx.fill();
      }
      ctx.beginPath();
      pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
      ctx.strokeStyle = s.color;
      ctx.lineWidth = narrow ? 1.8 : 2;
      ctx.lineJoin = 'round';
      ctx.lineCap = 'round';
      ctx.stroke();
    });

    // marker line + points at current time
    const mx = X(markerHours);
    ctx.setLineDash([3, 5]);
    ctx.lineWidth = 1;
    ctx.strokeStyle = 'rgba(241,238,227,.45)';
    ctx.beginPath(); ctx.moveTo(mx, y0 - 4); ctx.lineTo(mx, y1 + 1); ctx.stroke();
    ctx.setLineDash([]);
    const now = model(v, markerHours);
    series.forEach((s) => {
      const py = Y(now[s.key], s.lo, s.hi);
      ctx.beginPath(); ctx.arc(mx, py, 5, 0, Math.PI * 2);
      ctx.fillStyle = '#06100A'; ctx.fill();
      ctx.beginPath(); ctx.arc(mx, py, 3.2, 0, Math.PI * 2);
      ctx.fillStyle = s.color; ctx.fill();
    });
    // marker tag
    const tag = `T+${String(Math.round(markerHours)).padStart(2, '0')} h`;
    ctx.font = `600 9.5px ${mono}`;
    const tw = ctx.measureText(tag).width + 12;
    const th = 18;
    const tx = Math.min(Math.max(mx - tw / 2, x0), x1 - tw);
    ctx.fillStyle = 'rgba(201,255,74,.95)';
    ctx.beginPath();
    ctx.roundRect(tx, y0 - th - 5, tw, th, 5);
    ctx.fill();
    ctx.fillStyle = '#07100A';
    ctx.textAlign = 'center';
    ctx.fillText(tag, tx + tw / 2, y0 - 8);
  };

  const updateReadouts = (v) => {
    const m = model(v, hours);
    if (clock) clock.textContent = `T+${String(hours).padStart(2, '0')} h`;
    if (readings.temperature) readings.temperature.textContent = `${m.temperature.toFixed(1)} °C`;
    if (readings.ph) readings.ph.textContent = m.ph.toFixed(2);
    if (readings.oxygen) readings.oxygen.textContent = `${m.oxygen}%`;
    if (readings.density) readings.density.textContent = m.density.toFixed(2);
    if (stateEl) stateEl.textContent = hours ? 'PULSE REVIEW' : 'OBSERVING';
  };

  const stopAnim = () => {
    if (rafId) cancelAnimationFrame(rafId);
    rafId = 0;
    anim = null;
  };

  const drawStatic = () => {
    const v = values();
    updateReadouts(v);
    displayHours = hours;
    drawChart(v, displayHours);
  };

  const tick = (now) => {
    if (!anim) return;
    const p = Math.min(1, (now - anim.start) / 560);
    const eased = 1 - Math.pow(1 - p, 3);
    displayHours = anim.from + (anim.to - anim.from) * eased;
    drawChart(values(), displayHours);
    if (p < 1) {
      rafId = requestAnimationFrame(tick);
    } else {
      displayHours = anim.final;
      drawChart(values(), displayHours);
      anim = null;
      rafId = 0;
    }
  };

  const startAnim = (from, to, final) => {
    if (reduce) {
      displayHours = final;
      drawChart(values(), displayHours);
      return;
    }
    anim = { from, to, final, start: performance.now() };
    cancelAnimationFrame(rafId);
    rafId = requestAnimationFrame(tick);
  };

  controls.forEach(({ input }) => input.addEventListener('input', () => {
    stopAnim();
    const v = values();
    updateReadouts(v);
    displayHours = hours;
    drawChart(v, displayHours);
  }));

  root.querySelector('#pulseModel')?.addEventListener('click', () => {
    const prev = hours;
    const target = prev + 24; // prev is a multiple of 24 in [0, 216], so target <= 240
    hours = target % 240;
    const v = values();
    updateReadouts(v);
    if (announce) announce.textContent = `Synthetic console advanced to T+${hours} h · no live system connected.`;
    stopAnim();
    if (prev === 216) startAnim(216, 240, 0); // wrap the marker; hours is already 0
    else startAnim(prev, target, hours);
  });

  root.querySelector('#resetModel')?.addEventListener('click', () => {
    stopAnim();
    hours = 0;
    controls.forEach(({ name, input }) => { input.value = base[name]; });
    const v = values();
    updateReadouts(v);
    displayHours = 0;
    drawChart(v, 0);
    if (announce) announce.textContent = 'Console reset · showing the initial synthetic state.';
  });

  let resizeTimer = 0;
  window.addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => { if (!rafId) drawChart(values(), displayHours); }, 120);
  });

  drawStatic();
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(() => {
      if (!rafId) drawChart(values(), displayHours);
    }).catch(() => {});
  }
  if ('IntersectionObserver' in window && canvas) {
    const cio = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting && !rafId) drawChart(values(), displayHours);
      });
    }, { threshold: 0.1 });
    cio.observe(canvas);
  }
})();
