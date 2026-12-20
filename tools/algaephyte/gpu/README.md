# Algaephyte A-01: GPU render notebook (Kaggle / Google Colab)

`algaephyte_gpu_render.ipynb` re-renders the same concept visualisation as
`assets/algaephyte/` (eight stills and the 72-frame hero loop) with Blender
Cycles on a free cloud GPU. `render_gpu.py` is the small wrapper it calls: it
reuses `../blender/render_shots.py` unchanged and only switches Cycles from CPU
to OptiX/CUDA.

Everything rendered here is still a **design-study visualisation**, not a
photograph of a built machine.

## Run it

- **Kaggle:** create a notebook from *File → Import Notebook* (upload the
  `.ipynb`), set *Settings → Accelerator* to `GPU T4 x2` or `GPU P100`, then
  *Run all*. Outputs land in `/kaggle/working/algaephyte-render`. Use *Save
  Version* to keep the rendered files (or download the assets folder).
- **Google Colab:** *File → Upload notebook*, *Runtime → Change runtime type →
  T4 GPU*, then *Run all*. Outputs land in `/content/algaephyte-render`.

Cells 2–3 point at `https://github.com/cameronorr2011-beep/website.git` on
`main` and clone it when the render scripts are not already present. Change
`REPO_REF` in cell 2 if you want a different branch or tag.

## What the notebook does

1. Clones the repository and installs Pillow, numpy, Blender 4.2 LTS and
   ffmpeg if they are missing.
2. Builds the display texture with `tools/algaephyte/blender/make_textures.py`.
3. Runs `render_gpu.py` for the eight stills and the 72-frame loop at
   1024×768. The anatomy and exploded renders also rewrite the two hotspot JSON
   files, as in the CPU run.
4. Converts the stills to WebP/JPG (plus `hero-poster.jpg`) and encodes
   `hero-loop.mp4` with x264, matching the settings in `../blender/README.md`.
5. Shows a contact sheet of the renders inline.

## Status in this repository

- The notebook was written for the Algaephyte page work, but it **has not been
  run end to end here**. The saved Kaggle API token (`KGAT_…`, stored only in
  the local `.env.local`, never in git) was rejected: `curl` with
  `Authorization: Bearer …` returned HTTP 401, the token introspection
  endpoint returned an error, and `kaggle` 2.2.5 reported that authentication
  was required. No Kaggle GPU session could be started from this environment.
- The final assets in `assets/algaephyte/` were rendered on 4 CPU cores with
  Blender 4.2 Cycles; see `../blender/README.md` for measured CPU timings.
- GPU timings are therefore not measured. Expect the eight stills plus the
  loop to finish in minutes on a T4-class GPU rather than the roughly 42
  minutes of CPU rendering (1613 s stills + 898 s loop, per
  `../blender/README.md`), but a GPU render is not pixel-identical to the CPU
  master renders.
- To run it from here you need a fresh Kaggle API token saved as `KAGGLE` in
  Freebuff project secrets (or a browser session: `kaggle` and `convex`
  browser logins are not available to the agent).
