# PC Build Tiers Ranked — 3D vertical film

9:16, 1080×1920, 30 fps, 88.3 s. Eight procedural 3D PCs, ranked from a $0 curb-rescued beige tower to a $5,000-target (really $8,876.84) RTX 5090 showpiece. Every tier is built in code with Three.js: spinning fans, GPU shrouds and fin stacks, motherboard traces and capacitors, RAM heat spreaders, M.2 drives, sleeved cables, AIO coolant and clamps, screws, mesh, dust, fingerprints, scratches, per-fan RGB, messy cheap-tier wiring and clean high-tier routing.

## Deliverables

| File | What it is |
| --- | --- |
| `exports/pc-build-tiers-ranked-1080x1920.mp4` | Master: 1080×1920, 30 fps, H.264 + AAC, 88.3 s |
| `exports/pc-build-tiers-ranked-720x1280-review.mp4` | Smaller phone review copy |
| `exports/pc-build-tiers-ranked-cover.jpg` | 1080×1920 cover |
| `exports/pc-build-tiers-ranked.srt` | Captions |
| `exports/stills/` | Full-size stills per tier, hook, verdict, CTA, zoom crops |
| `exports/contact-sheet.jpg` | 16-frame QA contact sheet |
| `title-description-tags.md` | Title, description with music credit, tags |
| `sources.md` | Every part, price, date, URL, and where each FPS figure comes from |
| `exports/pc-build-tiers-ranked-audio-master.wav` | Final mix (on Drive; 16-bit WAV) |
| `audio/transcript.txt`, `timeline.json` | Transcript and timing data |

## Honest notes

- **No GPU in the build environment.** Rendering used headless Chrome 159 with SwiftShader (software WebGL) on 4 vCPU. To keep the render under an hour, the WebGL canvas in the video render ran internally at 810×1440 and was upscaled into the 1080×1920 frame; all titles, prices, panels and captions were rasterised at native 1080×1920. The stills in `exports/stills/` were rendered with `--res 1080` (native 1080×1920 WebGL) and are sharper than the video frames.
- **December 2026 prices are inflated.** RTX 5090 street price was about $6,899.99 and 32 GB DDR5 about $480. Tier labels stay $0–$5,000; every tier shows its real street total. Sources are dated and estimated prices are marked in `sources.md`.
- **FPS values are estimates, not live measurements.** Where no dated benchmark existed for a tier, the number is labelled as an estimate in `sources.md`.
- **Voice is synthetic** (edge-tts `en-US-AndrewNeural`, +30%). A human voice-over can replace it with the same script.
- **Music is real and cleared for reuse with credit:** “Neon Laser Horizon” by Kevin MacLeod (incompetech.com), CC BY 4.0. The credit line is in the video description file.

## Rebuild

Requirements: Node 20+, Python 3 with numpy, FFmpeg, Playwright/Puppeteer-core (already in repo `node_modules`), headless Chrome + sysroot under `.tools/` (see repo root).

```bash
cd video/pc-build-tiers

# 1. Bundle the film (Three.js scene + overlay UI)
../../node_modules/.bin/esbuild src/film.js --bundle --format=iife --target=chrome120 --outfile=src/bundle.js

# 2. Rebuild voice + timings (optional; audio/vo already contains the takes)
python3 src/tts.py
python3 src/build_timeline.py

# 3. Render frames (resumable; skips frames already on disk)
node src/render_frames.mjs --worker 0 --workers 1 --start 0 --end 2650 --fps 30 --out renders/frames --quality 95

# 4. Mix voice, music (ducked) and SFX, then loudness-normalise to -14 LUFS
python3 src/build_audio.py
#    (two-pass loudnorm details in src/build_audio.py / logs; output audio/mix_master.wav)

# 5. Encode master + review + cover + contact sheet + QA report
bash src/assemble.sh

# Optional: native-1080 stills (add --nocaptions for the clean cover)
node src/snap.mjs --res 1080 --out exports/stills/full --shots "10_t5000_hero@73.2,cover_clean@1.75"
node src/snap.mjs --res 1080 --nocaptions --out exports/stills/full --shots "cover_clean@1.75"
```

Key source files:

- `src/tiers.js` — tier data, parts, prices, FPS, burns, accents.
- `src/film.js` — Three.js stage, lights, camera moves, halo, dust, RGB, render loop.
- `src/pcs.js` — shared materials, chassis, glass, motherboard, PSU shroud, dust, cables, eight builders.
- `src/parts.js` — fan (curved blades, RGB rings), GPU, RAM, air/AIO coolers, cable bundles.
- `src/tex.js` — procedural canvas textures (PCB traces, brushed metal, labels, LCD, mesh, smudges, scratches).
- `src/optimize.js` — merges static meshes by material for software WebGL.
- `src/ui.js`, `src/style.css` — bold overlay: animated price tags, real-total tag, parts + FPS panels, burn ribbon, word-by-word captions, hook, ranked verdict, CTA.
- `src/render_frames.mjs`, `src/snap.mjs`, `src/assemble.sh` — capture and encode.

## Credits

- Music: “Neon Laser Horizon” — Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/
- Fonts (SIL OFL): Anton (The Anton Project Authors), Barlow Condensed (Jeremy Tribby), IBM Plex Mono (IBM Corp.).
- Voice: Microsoft Edge TTS `en-US-AndrewNeural`.
- Sound effects: original/previous in-repo generated SFX plus synthesised layers in `src/build_audio.py`.
