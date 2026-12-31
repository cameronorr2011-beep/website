# Cyberpunk Filters — 10 Fixes That Made My 3D Scene Look REAL

A 54-second, 1080×1920, 30 fps YouTube Short in the style of the reference video
"10 Fixes That Made My 3D Game Look REAL". One procedural cyberpunk alley, one
camera move, ten numbered fixes revealed one at a time with a before/after split
on the same shot.

Everything on screen is generated in code: Three.js geometry, procedural canvas
textures, custom GLSL post-processing, and DOM typography with open-licence
fonts. No models, textures, HDRI or sound effects are downloaded or loaded.

## What the video shows

| Time | Beat | What happens |
| --- | --- | --- |
| 0.00 – 1.74 s | intro | Raw grey clay street, character K-07, 3D title "10 FIXES…" |
| 1.74 s | drop | Fix 01 slams in on the drop downbeat; every fix starts on the beat grid |
| 1.74 – 48.19 s | 10 fixes × 4.645 s | Each fix: title + HUD, 7 beats split-screen BEFORE/AFTER, divider wipes off, 4 beats full-frame AFTER |
| 48.19 – 49.74 s | outro title | "SAME SCENE?!" over clay / final-master split |
| 49.74 – 52.84 s | outro split | Clay left, all ten fixes right, live wipe divider |
| 52.84 – 53.22 s | wipe | Divider sweeps off, full final master |
| 53.22 – 54.00 s | CTA | "BUILT IN CODE." + follow line + music credit |

The ten fixes, cumulative (each stage keeps the ones before it):

1. **PBR textures** — procedural albedo + normal + roughness maps for brick, concrete, painted metal (chips, rust, grime), corrugated card, wood, tarp, glass and rust; poster, sticker, flyer, graffiti, crack and oil decals.
2. **Bloom + neon** — HDR emissive signs and tubes, soft-knee bloom, ACES tone map.
3. **Ray-traced look** — key, rim, neon spill and fill lights, 7 caged wall lamps, tinted wall washes, shadow map, contact shading.
4. **Wet reflections** — planar reflection pass, wet-asphalt mask and 11 mirror puddle meshes that bend with the rain ripples.
5. **Volumetric fog** — exponential fog, additive light cones, 74 drifting steam sprites (two big plumes plus low manhole and gutter vents), 320 dust motes.
6. **Rain + ripples** — 1,500 GPU-animated streaks, 220 expanding puddle rings, 18 falling drips that strike puddles with splash rings.
7. **Depth of field** — depth-based circle of confusion, focus locked to the runner.
8. **Colour grade** — filmic split-tone, saturation 1.19, contrast 1.15.
9. **Chromatic aberration** — radial RGB split at the frame edges.
10. **Film grain + vignette** — animated 4.4 % luma grain, elliptical vignette 0.31.

## Detail pass (v2)

Cameron's note on v1 was that the film "lacks extreme detail". v2 keeps the same
length, the same 10 fixes in the same order, the same music edit and the same
hook. Only the scene and the surfaces got denser:

- **Street** — 11 puddle mirrors with rain ripples, cracks, oily sheen, two
  manholes with bolts and key slots, curb joints and rust chips, gutter grates
  and drain inlets, bollards, a bike rack with a parked bicycle, a tipped bin
  with spill, fish crates, leaning cardboard, a pallet, a hose coil, ground
  cables, moss and weeds, leaves, paper scraps, flyers, cans, bottle, butts and
  glass shards.
- **Walls and fixtures** — 1024 px brick and concrete maps with per-brick tone,
  chips, broken faces, moss, pour lines, tie holes and cracks; grime streaks,
  base grime, graffiti tags, torn poster underlays, taped flyers and about 25
  stickers; louver and round vents, fuse boxes, power meters, a breaker box,
  conduit runs; drainpipes with hoppers, brackets, shoes and a tap; caged
  bulkhead lamps; two service doors with handles, hinges, locks and a lit step;
  a dented roller shutter with padlock; AC units with fan blades and guards;
  a slatted fire escape with drop ladder; 10 lit windows with room interiors
  (warm, TV, blinds, green, neon, cool) and slight flicker.
- **Life** — three strings of bulbs that flicker and buzz, a swinging hanging
  sign at the arcade entrance, loose hanging cables, fluttering flyers, 18
  falling drips with splash rings, curling steam from the manhole and gutter
  grates, dust motes in the light, a far walker with an umbrella and blinking
  tower beacons.
- **Render** — the 3D scene is now rasterised at native 1080×1920
  (`RENDER_SCALE = 1.0`, no upscale), and the reflection target went from 0.36
  to 0.48 scale.

The v1 master and review copy are kept under `renders/v1/` (not committed);
four v1 frames for comparison are in `qa/v1_refs/`.

## Music

**"High Forever (Marlon Hoffstadt Remix)" — Petite Meller**, from
*Cyberpunk: Edgerunners 2 (Original Series Soundtrack)* (2026-10-15).

- Official upload: <https://soundcloud.com/marlonhoffstadt/highforever>
- Apple Music: <https://music.apple.com/us/album/high-forever-marlon-hoffstadt-remix/6821164028?i=6821164032>

How the edit was cut (numbers in `audio/edit.json`, script in `audio/build_mix.py`):

- Tempo fit from the kick band: **154.99 BPM**, beat = 0.3871 s, grid phase 0.162 s.
  The film's fix boundaries sit on the kick grid (25.324 s, 29.969 s, 34.614 s …).
- Cut starts at 23.57 s of the official upload, so film 0 s = source 23.57 s and
  Fix 01 lands on the drop downbeat.
- Source high-energy section runs to 74.486 s, then falls into a quiet breakdown.
  At film 50.916 s (= source 74.486 s) the edit loops the last 8 beats
  (source 71.389 → 74.486 s, two bars) with an 8 ms equal-power crossfade, so the
  outro keeps full energy. The loop ends exactly on the 54.0 s film end.
- 0.04 s fade-in, 1.1 s fade-out from 52.9 s, gain −7.34 dB.
- Measured (ffmpeg `ebur128`): integrated **−13.9 LUFS**, true peak **−6.8 dBFS**,
  duration 54.0004 s, 48 kHz stereo.

**Licence note:** the track and the mixed cut are copyrighted by their rights
holders. They are **not** committed to this repository. For a YouTube Short, use
the track through YouTube's Shorts audio library if it is available there (that
clears the music for Shorts), or clear it with the rights holder. The credit line
is also burned into the end card and is in `publish/youtube.md` for the
description. The edit is cut and faded; it is not the full song.

## Layout

```
video/cyberpunk-filters/
  src/
    timeline.mjs    edit timeline + beat grid + fix copy (single source of truth)
    textures.js     procedural canvas textures (albedo / normal / roughness / decals)
    textures_detail.js  paint, card, wood, tarp, rust, glass maps + decal canvases
    details.js      detail pass hub (ground, walls, fixtures, life)
    details_ground.js / details_walls.js / details_fixtures.js / details_life.js
    post.js         PostPipeline: scene RT, reflection RT, bloom, DOF, grade, CA, grain, vignette
    core.js         renderer, ground (wet look), lighting rig, env, camera, post wiring
    city.js         buildings, windows, cables, pipes, far skyline
    shops.js        ramen counter, arcade, vending, signage (procedural text textures)
    props.js        bike, crates, bins, cones, cat, plants, litter
    character.js    K-07: rig, armour, jacket, hair, sword, LEDs
    effects.js      holo koi, light cones, steam, rain, ripples, fog, pods
    neon.js         neon tube builder (shared emissive material + spill pools)
    main.js         boot, font loading, per-frame edit state, DOM overlay, debug API
    index.html / ui.css   overlay markup + styles (1080×1920 stage, scaled)
    render.mjs      static server + headless Chromium still/frame/bench CLI
  fonts/            Anton, Barlow Condensed, IBM Plex Mono + OFL licences
  audio/            edit.json, build_mix.py (the WAVs are git-ignored)
  publish/          title, description, tags, credit line, upload checklist
  qa/               finish_check.py + final QA contact sheets (contact_*.jpg)
  renders/          frames and MP4 output (git-ignored)
```

## Render pipeline

Requirements used here: Node 24, repo-root `node_modules` (`esbuild`, `puppeteer-core`,
`three`), `chrome-headless-shell` + SwiftShader libs under `.cache/` (see
`src/render.mjs` for the lookup), ffmpeg with libx264/aac, Python with
numpy/scipy/soundfile/pillow/librosa for the audio and QA scripts.

1. **Bundle** the page script (from the repo root):

   ```bash
   ./node_modules/.bin/esbuild video/cyberpunk-filters/src/main.js \
     --bundle --format=iife --target=chrome120 \
     --outfile=video/cyberpunk-filters/dist/main.bundle.js --log-level=error
   ```

2. **Preview / stills** (headless, software WebGL, deterministic time):

   ```bash
   cd video/cyberpunk-filters
   node src/render.mjs serve --port 8787                 # live page in a WebGL browser at /src/index.html
   node src/render.mjs stills --frames 53,160,192,1600 --out qa/stills
   node src/render.mjs stage --stage 10 --time 6.0 --out qa/stills/stage_10.jpg
   ```

3. **Frames** — 1620 JPEGs at 1080×1920 (`renders/frames/f_00000.jpg … f_01619.jpg`).
   The renderer is deterministic: frame `n` is the scene at `t = n / 30`.
   It resumes (skips existing files > 5 KB), so a stopped run can be restarted:

   ```bash
   node src/render.mjs frames --from 0 --to 1619 --out renders/frames --quality 95
   ```

   The 3D scene is rasterised at native 1080×1920 (`RENDER_SCALE = 1.0` in
   `src/main.js`; v1 used 0.8 and upscaled). DOM typography is laid out and
   captured at 1080×1920 too, so titles stay sharp. A single
   Chromium/SwiftShader process is used on purpose: parallel workers were slower
   on 4 cores.

4. **Audio mix** — rebuild `audio/mix.wav` from the official WAV (kept outside
   git, e.g. `.cache/cp-audio/highforever_official.wav`):

   ```bash
   ../../.venv/bin/python audio/build_mix.py ../../.cache/cp-audio/highforever_official.wav audio/mix.wav
   ```

5. **Encode** master + phone review copy and run the checks:

   ```bash
   ./encode.sh
   ```

   - `renders/cyberpunk-filters-short-master-1080x1920.mp4`: H.264 High, yuv420p
     BT.709, 1080×1920, 30 fps, 2-pass 12 Mbps VBR, AAC 320 kbps 48 kHz, `+faststart`.
   - `renders/cyberpunk-filters-short-review-720x1280.mp4`: H.264 High, yuv420p
     BT.709, 720×1280, 30 fps, CRF 25, AAC 160 kbps 48 kHz, `+faststart`, for phone review.

## QA done

- Clean stage sheets 0–10 at t = 6.0 s (`qa/stills/clean_stages.jpg`, `clean_s*.jpg`)
  reviewed for flat/fake/over-bright areas; signs readable; bloom threshold and
  wet-reflection strength retuned after those reviews.
- Transition boundary stills (intro→Fix 01, tag pop, split start, wipe, outro wipe,
  CTA) reviewed (`qa/stills/tmp_sheet5.jpg`).
- Final rendered frames reviewed as contact sheets (`qa/contact_*.jpg`).
- Audio checked with ffmpeg `ebur128` (loudness, true peak) and a per-section RMS
  profile around the splice and fade. This is measurement, **not** a human listen.
- Not checked by a person: full-speed audio playback and on-device playback of
  the MP4s. Do one watch-through on a phone before publishing.

### Detail pass (v2) QA

- Recursive still loop: 18 clean full-res stage stills (t = 6, 12, 30, 46 s) and
  100 % crops (walls, vending side panel, street / manhole / puddles, stall)
  reviewed; the loop fixed an over-bright first pass, stickers that sat behind
  the vending side panel, a hidden hanging sign and flat pale stage-1 puddles
  before the final render. Kept close-ups: `qa/closeups/` (built by
  `qa/make_closeups.py`).
- 1620 frames rendered at native 1080×1920 (no upscale): 817 KB median JPEG;
  frame-diff check clean (the quiet intro frames 16–34 are the static clay hook);
  mean luma 0.138–0.375 (mean 0.245), no dark frames, peak clipped area 2.9 % on
  the intro flash; every fix split reads (left/right luma delta 0.015–0.148 in
  the expected direction); contact sheets refreshed.
- Encode: master 84,388,041 bytes, H.264 High 1080×1920 30 fps 12.16 Mbps + AAC
  320k, 54.000 s, 1620 frames, decode ok; review 17,599,427 bytes, 720×1280
  2.43 Mbps + AAC 166k, decode ok. Master loudness from the unchanged
  `audio/mix.wav`: −13.9 LUFS, LRA 0.7 LU, true peak −6.3 dBFS after AAC; no
  silence gap over −50 dB.
- Decode vs source: 13 master frames extracted and compared with the rendered
  JPEGs: mean abs diff 1.34–4.86/255 (p99 ≤ 30).
- Delivered: Drive folder “Cyberpunk filters video” (new master + review, old
  v1 files trashed) and Quick Share transfer
  <https://quick-share.net/download/CmoLMszVPa2z> (both MP4s, ready,
  101,987,468 bytes, expires 2027-01-07; download links checked with ranged
  requests). Helpers: `publish/quick_share_upload.py`, `publish/tmpfiles_upload.py`.
- Still not checked by a person: full-speed sound playback, on-phone playback,
  YouTube upload.

## Honest limits

- "Ray-traced look" (Fix 03) is a real-time lighting rig (key/rim/spill/fill +
  shadow map + contact shading), not hardware ray tracing. Fix 04 uses a planar
  reflection pass, not screen-space ray marching.
- The scene renders through SwiftShader (software WebGL) in headless Chromium;
  there is no live WebGL viewer at 30 fps in this environment.
- The music edit keeps full energy by looping the last two high-energy bars before
  the source breakdown; the splice is on the beat grid, but it has not been
  ear-checked.
