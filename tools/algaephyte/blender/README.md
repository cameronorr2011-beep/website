# Algaephyte A-01: Blender concept renders

Everything here is a **design-study visualisation** of the instrument described in
`../A01-SPEC.md`. It is not a photograph of a built machine.

## Files

| File | Role |
| --- | --- |
| `a01_lib.py` | Materials and the small mesh/text/curve builder used by all parts |
| `a01_parts_base.py` | Anodised base, vessel collar, smoked fascia, display, knob, button, etched text |
| `a01_parts_vessel.py` | Glass vessel, culture, bubbles, graduations, stainless lid, probes, light columns |
| `a01_parts_misc.py` | Peristaltic pump, media bottle, rear I/O, electronics tray (Pi, ADC, relay, wiring) |
| `a01_studio.py` | Studio cyclorama, lights, cameras, render settings, loop light pulse |
| `a01_build.py` | Assembles the scene; exploded-view positions; hotspot anchors |
| `render_shots.py` | Renders stills, hotspot JSON files and the hero loop frames |
| `make_textures.py` | Draws the display UI texture with Pillow |
| `postprocess.py` | PNG -> WebP/JPG, previews, OG card, `renders.json`, optional loop encode |
| `algaephyte_a01.blend` | Saved scene (rebuildable from `a01_build.py`) |
| `render_stills.log` | Log of the final still render run |
| `preview/` | Downscaled JPEG previews and annotated hotspot checks |

## Rebuild

Blender is not in the repo. Install it once (no sudo, goes to `/tmp`):

```bash
bash studio/3d/install_blender.sh
export LD_LIBRARY_PATH=/tmp/deblibs/root/usr/lib/x86_64-linux-gnu:/tmp/blender/lib
```

Textures (display UI) need Pillow; any venv works:

```bash
python3 -m venv /tmp/bl-venv && /tmp/bl-venv/bin/pip -q install pillow numpy
/tmp/bl-venv/bin/python tools/algaephyte/blender/make_textures.py
```

Render previews (800x600, 12 samples, about 10-17 s each):

```bash
/tmp/blender/blender -b -P tools/algaephyte/blender/render_shots.py -- preview hero anatomy exploded
```

Render final stills (1600x1200 / 1400x1050, 40-56 samples, Cycles CPU + OIDN;
about 3 min per still on 4 cores):

```bash
/tmp/blender/blender -b -P tools/algaephyte/blender/render_shots.py -- \
    hero anatomy exploded detail_lid detail_panel detail_pump detail_light detail_rear \
    --out assets/algaephyte
```

Render the hero loop (see `postprocess.py` for the frame folder and ffmpeg encode):

```bash
/tmp/blender/blender -b -P tools/algaephyte/blender/render_shots.py -- loop \
    --out assets/algaephyte --frames 72 --res 1024x768 --samples 7
/tmp/bl-venv/bin/python tools/algaephyte/blender/postprocess.py
```

Hotspot JSON (`anatomy-hotspots.json`, `exploded-hotspots.json`) is written by
`render_shots.py` during the final anatomy/exploded renders, projected from
world-space anchors in `a01_build.py` through the shot camera.

## Outputs and measured timings (4 CPU cores, 15 GB RAM, no GPU)

Final stills in `assets/algaephyte/` (PNG masters are converted to WebP/JPG by
`postprocess.py`; the PNGs are intermediate and can be deleted):

| Shot | Size | Samples | Wall time | Web output |
| --- | --- | --- | --- | --- |
| hero-still | 1600x1200 | 48 | 199.5 s | `hero-still.webp` (83 KB), `hero-still.jpg` (163 KB) |
| anatomy | 1600x1200 | 48 | 200.0 s | `anatomy.webp` (79 KB) |
| exploded | 1600x1200 | 56 | 211.1 s | `exploded.webp` (71 KB) |
| detail-lid | 1400x1050 | 56 | 198.7 s | `detail-lid.webp` (62 KB) |
| detail-panel | 1400x1050 | 48 | 186.0 s | `detail-panel.webp` (70 KB) |
| detail-pump | 1400x1050 | 56 | 258.5 s | `detail-pump.webp` (67 KB) |
| detail-light | 1400x1050 | 48 | 253.6 s | `detail-light.webp` (60 KB) |
| detail-rear | 1400x1050 | 20 | 105.5 s | `detail-rear.webp` (75 KB) |
| hero loop | 1024x768 | 6 | 898 s total (72 frames, ~12.5 s/frame) | `hero-loop.mp4` (24 fps, 3.0 s, 466 KB, no audio) |
| og card | 1200x630 | - | - | `og-algaephyte.jpg` (101 KB) |

Hotspots: `anatomy-hotspots.json` (7 anchors: vessel, lights, lid, imager,
pump, panel, base) and `exploded-hotspots.json` (7 numbered parts). Both are
percent coordinates with origin at the top-left of the 1600x1200 image. The
annotated checks in `preview/*-hotspots-check.jpg` show where they land.
`write_hotspots.py` recomputes both JSON files without rendering.

The loop is a seamless 72-frame cycle: the camera drifts +/-3.4 degrees and
breathes up and down, the diffusers pulse, the pump rotor turns 120 degrees,
and the bubbles bob. Frame 72 to frame 1 has the same pixel delta as frame 1
to frame 2 (2.04 vs 2.02 mean abs diff on an 8-bit scale). The loop frame
sequence in `assets/algaephyte/frames/` was deleted after encoding; re-render
it with the command above. `hero-poster.jpg` (1200x900) is resized from the
hero still and used as the video `poster`.

## GPU re-render

`../gpu/algaephyte_gpu_render.ipynb` runs the same shots on a Kaggle or Google
Colab GPU through `../gpu/render_gpu.py`, which wraps `render_shots.py` and
switches Cycles to OptiX/CUDA. It was written but not run from this
environment (the saved Kaggle token was rejected with HTTP 401); see
`../gpu/README.md`.

## Notes

- Cycles CPU only: EEVEE and Workbench need a GL context, which this headless
  container does not have.
- The culture, window glow and instrument labels are illustrative. All values
  on the display are a rendered UI mock-up ("STANDBY", six synthetic rows).
- The display texture is generated by `make_textures.py`; edit the UI there.
