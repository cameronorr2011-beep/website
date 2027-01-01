// Shared edit timeline. All beats come from a kick-grid fit on the official
// "High Forever (Marlon Hoffstadt Remix)" upload: 154.99 BPM (0.3871 s/beat).
// The film starts at source 23.57 s, so Fix 01 (film 1.74 s) lands on the 25.324 s drop downbeat.

export const FPS = 30;
export const W = 1080;
export const H = 1920;
export const BEAT = 0.3871;
export const INTRO = 1.74;                 // 4.5 beats of pre-drop
export const FIX_DUR = 12 * BEAT;          // 4.6452 s
export const FIX_COUNT = 10;
export const FIX_START = INTRO;
export const FIX_END = INTRO + FIX_COUNT * FIX_DUR; // 48.192
export const SPLIT_BEATS = 7;              // split-screen before / after
export const WIPE_BEATS = 8;               // divider sweeps off on this beat
export const OUTRO_START = FIX_END;
export const OUTRO_SPLIT_IN = 4 * BEAT;    // 1.5484
export const OUTRO_SPLIT_OUT = 12 * BEAT;  // 4.6452
export const OUTRO_CTA = 13 * BEAT;        // 5.0323
export const OUTRO_DUR = 5.8084;           // 15 beats
export const TOTAL = OUTRO_START + OUTRO_DUR; // 54.0004 s
export const NFRAMES = Math.round(TOTAL * FPS); // 1620 frames

export const TRACK = {
  title: 'High Forever (Marlon Hoffstadt Remix)',
  artist: 'Petite Meller',
  source: 'Cyberpunk: Edgerunners 2 (Original Series Soundtrack)',
  label: 'Sony Music / Netflix',
  released: '2026-10-15',
  sourceUrl: 'https://soundcloud.com/marlonhoffstadt/highforever',
  appleUrl: 'https://music.apple.com/us/album/high-forever-marlon-hoffstadt-remix/6821164028?i=6821164032',
  sourceIn: 23.57,          // seconds in the official extended upload
  spliceSrc: 74.486,        // outro loop splice point (8-beat loop from 71.3892), see audio/edit.json
  loopBeats: 8,
  filmSec: 54.0004,
  bpm: 154.99,
  attribution: `Music: "High Forever (Marlon Hoffstadt Remix)" by Petite Meller, from Cyberpunk: Edgerunners 2 (Original Series Soundtrack). All rights belong to the rights holders. Edited (cut and faded) for this Short.`,
};

export const FIXES = [
  {
    n: 1, key: 'textures', name: 'PBR TEXTURES', sub: 'Procedural grime, decals and normal maps',
    chip: 'MATERIAL PASS', spec: 'Procedural albedo + normal + roughness maps · painted metal, rust, wood, card, glass · zero image files',
    hook: 'Grey clay gets grime, bricks, cracked paint, posters and stickers.',
  },
  {
    n: 2, key: 'neon', name: 'BLOOM + NEON', sub: 'HDR signs switch on, with soft bloom',
    chip: 'LIGHT PASS', spec: 'HDR neon signs · soft-knee bloom at 1.02 · ACES tone map',
    hook: 'Signs light up and spill colour into the night.',
  },
  {
    n: 3, key: 'lighting', name: 'RAY-TRACED LOOK', sub: 'Coloured bounce light, rim light and soft shadows',
    chip: 'LIGHTING PASS', spec: 'Key + rim + neon spill · 7 caged wall lamps · tinted wall washes · shadow map · contact AO',
    hook: 'Warm shop light, pink rim, cold blue moon fill, real contact shadows.',
  },
  {
    n: 4, key: 'wet', name: 'WET REFLECTIONS', sub: 'Mirror-wet puddles and a soaked asphalt sheen',
    chip: 'SURFACE PASS', spec: 'Planar reflection pass · 11 puddle mirrors · rain ripples bend the mirror · roughness 0.04 in water',
    hook: 'The street turns into a second skyline of mirrored neon.',
  },
  {
    n: 5, key: 'fog', name: 'VOLUMETRIC FOG', sub: 'Depth haze, light shafts and drifting steam',
    chip: 'ATMOSPHERE PASS', spec: 'Exponential fog 0.0225 · 6 additive light cones · 74 steam sprites · 320 dust motes',
    hook: 'Fog separates the layers and the signs cut through it.',
  },
  {
    n: 6, key: 'rain', name: 'RAIN + RIPPLES', sub: 'Wind-driven rain, splashes and puddle rings',
    chip: 'WEATHER PASS', spec: '1,500 billboard streaks · 220 ripple rings · 18 drip impacts · GPU animated',
    hook: 'Rain gives the frame motion, scale and weather.',
  },
  {
    n: 7, key: 'dof', name: 'DEPTH OF FIELD', sub: 'Focus on the runner, melt the background',
    chip: 'LENS PASS', spec: 'Depth-based circle of confusion · f/2.0 · focus follows the camera',
    hook: 'The runner stays sharp while the alley falls into bokeh.',
  },
  {
    n: 8, key: 'grade', name: 'COLOR GRADE', sub: 'Filmic contrast, teal shadows, warm highlights',
    chip: 'GRADE PASS', spec: 'ACES tonemap · split-tone · saturation 1.19 · contrast 1.15',
    hook: 'Flat grey becomes deep cyan night and hot amber highlights.',
  },
  {
    n: 9, key: 'ca', name: 'CHROMATIC ABERRATION', sub: 'A subtle lens split at the frame edges',
    chip: 'LENS PASS', spec: 'Radial RGB split 0.013 · centre stays clean · neon edges fringe',
    hook: 'A tiny red/blue fringe fakes a real fast lens.',
  },
  {
    n: 10, key: 'grain', name: 'FILM GRAIN + VIGNETTE', sub: 'Fine grain, soft corners, final polish',
    chip: 'FINISH PASS', spec: 'Animated 4.4% luma grain · elliptical vignette 0.31 · final master',
    hook: 'Grain and a dark vignette pull the eye straight to the runner.',
  },
];

export function stageAt(t) {
  if (t < INTRO) return 0;
  if (t < OUTRO_START) return Math.min(FIX_COUNT, Math.floor((t - INTRO) / FIX_DUR) + 1);
  return FIX_COUNT;
}

export function clamp01(x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
export function smoothstep(a, b, x) { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); }
export function easeInOutCubic(x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }
export function easeOutCubic(x) { return 1 - Math.pow(1 - clamp01(x), 3); }
export function easeOutQuint(x) { return 1 - Math.pow(1 - clamp01(x), 5); }

// Returns the edit state at film time t.
export function editStateAt(t) {
  const st = { t, phase: 'intro', fixIndex: -1, fix: null, local: t, stage: 0, split: 0, wipe: 0, beat: 0, outro: 0, flash: 0 };
  if (t < INTRO) {
    st.phase = 'intro';
    st.local = t;
    st.beat = t / BEAT;
    st.stage = 0;
    return st;
  }
  if (t < OUTRO_START) {
    const fi = Math.min(FIX_COUNT - 1, Math.floor((t - INTRO) / FIX_DUR));
    const lt = t - (INTRO + fi * FIX_DUR);
    const beat = lt / BEAT;
    let split = 0.5;
    let wipe = 0;
    if (beat >= WIPE_BEATS) {
      wipe = 1;
      const wf = clamp01((beat - WIPE_BEATS) / 1.0);
      split = 0.5 * (1 - easeInOutCubic(wf));
      if (wf >= 1) { split = 0; wipe = 2; }
    }
    st.phase = 'fix';
    st.fixIndex = fi;
    st.fix = FIXES[fi];
    st.local = lt;
    st.stage = fi + 1;
    st.beat = beat;
    st.split = split;
    st.wipe = wipe;
    st.flash = Math.max(0, 1 - lt / 0.24);
    return st;
  }
  const ot = t - OUTRO_START;
  st.phase = 'outro';
  st.local = ot;
  st.outro = ot;
  st.beat = ot / BEAT;
  st.stage = FIX_COUNT;
  let split = 0;
  if (ot >= OUTRO_SPLIT_IN && ot < OUTRO_SPLIT_OUT) {
    split = 0.5;
    const dur = (OUTRO_SPLIT_OUT - OUTRO_SPLIT_IN) / BEAT;
    st.beat = (ot - OUTRO_SPLIT_IN) / BEAT;
    st.sub = 'split';
    st.splitDurBeats = dur;
  } else if (ot >= OUTRO_SPLIT_OUT && ot < OUTRO_SPLIT_OUT + BEAT) {
    const wf = clamp01((ot - OUTRO_SPLIT_OUT) / BEAT);
    split = 0.5 * (1 - easeInOutCubic(wf));
    st.sub = 'wipe';
  } else if (ot >= OUTRO_CTA) {
    st.sub = 'cta';
  } else {
    st.sub = 'title';
  }
  st.split = split;
  return st;
}

export function fmtTC(t) {
  const s = Math.max(0, t);
  const m = Math.floor(s / 60);
  const sec = Math.floor(s % 60);
  const fr = Math.floor((s % 1) * FPS);
  return `${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')}:${String(fr).padStart(2, '0')}`;
}
