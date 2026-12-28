# Cameron's free asset library

A curated starter set of free, properly licensed assets for image generation
references, video editing, video generation and 3D work in Blender. Everything
downloads into one folder tree on CameronPC:

```
C:\Assets\
  hdri\polyhaven\                    sky, golden hour, studio softbox HDRIs (.hdr)
  textures\polyhaven\<id>\<res>\     PBR maps: diff, nor_gl, rough, ao, disp (.jpg)
  textures\ambientcg\<id>\<res>\     PBR material zips, unpacked next to the zip
  models\polyhaven\<id>\<res>\       glTF models with their .bin and textures
  models\ambientcg\<id>\<res>\       3D model zips, unpacked next to the zip
  video\pexels\                      MP4 b-roll clips (nature, water, tech, city)
  sfx\freesound\                     MP3 whooshes, impacts, ambience, foley (CC0)
  music\incompetech\                 MP3 music beds, calm and epic (CC BY 4.0)
  images\nasa\                       public domain space and Earth stills (.jpg)
  _download-manifest.json            what landed, with sizes, SHA-256 and licenses
  LICENSES.txt                       license summary and the credit lines to publish
```

## How to run it on CameronPC

Open PowerShell in this `tools\asset-library` folder (it needs `manifest.json`
and `download.ps1` together).

```powershell
# Starter set (default, 5 GB budget)
powershell -ExecutionPolicy Bypass -File .\download.ps1

# Bigger options (same manifest, higher resolution variants)
powershell -ExecutionPolicy Bypass -File .\download.ps1 -BudgetGB 15
powershell -ExecutionPolicy Bypass -File .\download.ps1 -BudgetGB 25

# Pick categories only, or another drive
powershell -ExecutionPolicy Bypass -File .\download.ps1 -Only hdri,sfx -BudgetGB 5
powershell -ExecutionPolicy Bypass -File .\download.ps1 -Destination "D:\Assets" -BudgetGB 25

# See the file list and size without downloading
powershell -ExecutionPolicy Bypass -File .\download.ps1 -BudgetGB 5 -DryRun

# Re-check files already on disk
powershell -ExecutionPolicy Bypass -File .\download.ps1 -VerifyOnly
```

Options:

| Flag | What it does |
| --- | --- |
| `-Destination` | Target folder. Default `C:\Assets`. |
| `-BudgetGB` | Size budget and tier picker. `1-5` = starter (level 1), `6-15` = standard (level 2), `16-25` = full (level 3). Default `5`. |
| `-Only` | Comma list of categories: `hdri`, `textures`, `models`, `video`, `sfx`, `music`, `images`. |
| `-DryRun` | List files and total size only. |
| `-VerifyOnly` | Check files already present, download nothing. |
| `-Force` | Re-download and pass the budget check. |
| `-NoExtract` | Keep ambientCG zips packed. |
| `-Manifest` | Path to another `manifest.json`. |

Downloads are resumable: each file goes to `<name>.part` first, and a re-run
continues from the bytes already on disk with an HTTP Range request. Every file
is checked by exact byte size; Poly Haven files are also checked by MD5 (they
publish one). ambientCG zips are unpacked into a folder with the same name.
Interrupted runs are safe: just run the same command again.

## What the tiers cost

Sizes are real, measured when the manifest was built (December 2026).

| Level | Name | Budget cap | 2K/1K/1K setting | Actual size | Files |
| --- | --- | --- | --- | --- | --- |
| 1 | starter | 5 GB | 2K HDRIs, 1K Poly Haven maps/models, 1K ambientCG | 1.10 GB | 237 |
| 2 | standard | 15 GB | 4K HDRIs, 2K Poly Haven maps/models, 2K ambientCG | 1.81 GB | 237 |
| 3 | full | 25 GB | 8K HDRIs, 4K Poly Haven maps/models, 4K ambientCG | 4.47 GB | 237 |

Video, music, SFX and NASA stills are the same in every tier. The starter set
lands at 1.10 GB, well inside the 5 GB cap. The larger tiers only increase
resolution of the 3D assets; they do not add new items.

## Loading in Blender

**Poly Haven HDRIs (lighting and reflections)**

1. Open `World Properties` -> `Color` and click the yellow dot on `Background`.
2. Pick `Environment Texture`, then open `C:\Assets\hdri\polyhaven\<name>_2k.hdr`.
3. Switch viewport shading to `Rendered` or `Material Preview` to see it.
4. Use `Mapping` + `Texture Coordinate (Generated)` to turn the sky. Raise
   `Strength` for bright sun; studio HDRIs work for softbox product renders.

**Poly Haven PBR materials (map files)**

Each folder `textures\polyhaven\<id>\1k\` has up to five JPG maps:
`diff` (Base Color), `nor_gl` (Normal, OpenGL), `rough` (Roughness), `ao`
(Ambient Occlusion, multiply into Base Color with a Mix Color node) and `disp`
(Displacement, optional, add a Displacement node + material settings
`Displacement: Displacement and Bump`). In the Shader Editor: add `Image
Texture` for each map, set `nor_gl` to `Non-Color`, and plug `nor_gl` into a
`Normal Map` node -> Principled BSDF `Normal`.

**ambientCG material libraries**

The zip for each ambientCG material unpacks to a folder that holds the JPG
maps plus a ready-made `.blend` material. In Blender: `File -> Append`,
browse to `textures\ambientcg\<id>\1K-JPG\<id>_1K-JPG.blend`, open `Material`,
and append it. Or link the whole folder as a material library with
`File -> Link`. The same folder also has `.mtlx`, `.usdc` and `.tres` files
for other tools.

**Poly Haven 3D models**

Use `File -> Import -> glTF 2.0` and pick
`models\polyhaven\<id>\1k\<id>_1k.gltf`. Keep the model folder together: the
`.gltf` points at the `.bin` and the `textures\` subfolder beside it.

**ambientCG 3D models**

Each zip unpacks to a folder with the model in several formats (`.blend`,
`.obj` + `.mtl`, `.usdc` and texture maps). Open the `.blend` directly, or
import the `.obj` with `File -> Import -> Wavefront (.obj)`.

**Video, audio, stills**

Use the MP4 clips in any editor (DaVinci Resolve, Premiere, CapCut), the MP3
SFX and music in a timeline, and the NASA stills as image-prompt or mood-board
references.

## Licenses

| Source | Folder | License | Commercial use | Attribution | Notes |
| --- | --- | --- | --- | --- | --- |
| Poly Haven | `hdri`, `textures`, `models` | CC0 1.0 | Yes | Not required | All HDRIs, textures and models in the list are CC0. Credit "Poly Haven" is nice but optional. |
| ambientCG | `textures`, `models` | CC0 1.0 | Yes | Not required | All listed materials and 3D models are CC0. Credit "ambientCG" is optional. |
| Pexels | `video` | Pexels License | Yes, with rules | Not required | Do not sell unaltered clips. Do not imply endorsement by people or brands shown. Do not redistribute as stock. |
| Freesound (CC0 items) | `sfx` | CC0 1.0 | Yes | Not required | Only sounds whose Freesound page says Creative Commons 0 are listed. The builder checks each page. |
| Kevin MacLeod / incompetech | `music` | CC BY 4.0 | Yes | **Required** | Add the credit line below to the video description or credits. |
| NASA | `images` | Public domain | Yes | Not required, "Credit: NASA" is good practice | Do not use NASA logos or imply NASA endorsement. |

Music credit lines (required, already written to `LICENSES.txt` in the asset
folder):

```
"Meditation Impromptu 01" by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0
"Frozen Star" by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0
"Carefree" by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0
"Heroic Age" by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0
"Rynos Theme" by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0
"The Descent" by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0
```

Everything except the music is safe for commercial work with no credit. The
only item that can cause trouble if credit is dropped is the incompetech music.

## Keeping the manifest fresh

`sources.json` is the curated list of asset ids. `build-manifest.mjs` looks up
each id through the public APIs (Poly Haven, ambientCG, Pexels, Freesound, NASA)
and probes every file URL with a 1-byte Range GET, then records the real URL and
byte size. Run it from the repo root:

```bash
node tools/asset-library/build-manifest.mjs            # rebuild + verify all, write manifest.json
node tools/asset-library/build-manifest.mjs --no-write # verify only
node tools/asset-library/build-manifest.mjs --sample 25 # spot-check committed manifest URLs
```

The last full build probed 609 unique URLs and all returned HTTP 200/206 with a
real size. `manifest.json` is committed; the assets themselves are not.

## Sources

- Poly Haven: https://polyhaven.com (API: https://api.polyhaven.com)
- ambientCG: https://ambientcg.com (license: https://docs.ambientcg.com/license/)
- Pexels: https://www.pexels.com (license: https://www.pexels.com/license/)
- Freesound: https://freesound.org
- incompetech (Kevin MacLeod): https://incompetech.com
- NASA Image and Video Library: https://images.nasa.gov
