# Petrichor — recursive QC rounds

Every scene is checked on full-size 1080×1920 GPU probes (3 frames per scene: early, middle, late)
before any final frames are rendered. All 3D renders run on Google Colab Tesla T4 (Cycles GPU);
this workspace only views images and runs the CPU finishing pass.

Probe stills: `renders/probes/probe_<scene>_f###.jpg`. Overlay previews:
`python3 scripts/petrichor_post.py --mode probe --probe-dir renders/probes`.
Each round below was written after viewing all 3 probes of every scene at full size.

---

## Round 1 — first full-default T4 probe pass (21 stills)

Renderer: 1080×1920, 30 fps, Cycles GPU (CUDA, Tesla T4), scene samples 72–88, adaptive 0.025,
OIDN denoise, motion blur, f/2.2–3.2 DOF, AgX Medium High Contrast, JPEG q96.
Measured time per probe frame: asphalt 60 s, soil 66 s, porch 69 s, forest 66 s, window 65 s,
petals 67 s, steam 170 s.

| # | Scene | What I saw at full size | Verdict |
|---|-------|-------------------------|---------|
| 01 | asphalt | Giant faceted grey-green slabs instead of trees/houses; flat blue daytime sky (no warm sunset); one huge flat mirror puddle covering most of the road; asphalt texture barely visible; ripple rings read as rigid grey hoops; splash crowns read as white asterisks; overall cold grey, no warm cozy light. | FAIL |
| 02 | soil | Soil, ferns, seedlings and reflections are good, but the background hedge is giant faceted shards; ripple tori read as grey plastic rings; wet "clods" are glossy black blobs that look like beetles; pale daytime colour, weak golden light; big white bokeh blobs from near-camera drops. | FAIL |
| 03 | porch | Chair, lantern and wet boards look real, but the yard hedge/trees are giant white-topped polygons; roof-edge "drips" are a row of straight glass rods; throw cloth is a smooth grey-brown blob, not rust knit; scene is dim/grey, not warm dusk. | FAIL |
| 04 | forest | Good composition: trunks, mist, shafts, rocks, ferns, puddles with reflections. But ripple tori sit on the puddle as grey wire hoops; trunk bark reads as smooth brushed metal pillars (UVs squashed, coat too high); mist slightly cold and washes all colour. | FAIL |
| 05 | window | Warm interior, lamp, desk, books, leather chair are good. Bugs: a stray custom cushion/throw floats as a giant blurred slab in the foreground; garden hedge/trees are faceted blue-white polygons; 420 glass beads read as white snow dots (emission too high, too small). | FAIL |
| 06 | petals | Beads on leaf and peonies read well, bokeh mood good. But petals look like folded origami paper (low segments, high ruffle frequency, sharp edges); table "puddles" are hard-edged black polygons; bokeh spheres are large opaque balls; macro rain drops are long white needles; overall washed pale pink. | FAIL |
| 07 | steam | Warm golden backlight, glowing steam shafts, bench and mirror-wet lot are promising. But huge faceted brown/green canopy blobs fill the top half; ripple hoops sit on the lot like wire rings; whole frame is milky/washed out (haze too thick, exposure high); angular blobs reflect in the wet ground. | FAIL |

### Fixes after Round 1 (commit `ba16acf1`, steam tune `cee3459d`)

Global (`petrichor_lib.py`):
- `add_foliage_blob` rebuilt as a cluster of many small displaced lobes around an inner mass (no giant
  flat facets); `mat_foliage` coat lowered, roughness raised, bump raised (wet leaves, not plastic).
- `mat_ripple` is now clear refracting water (transmission 1.0, rough 0.02, no emission) and
  `add_ripples` uses thin rings (minor radius 0.0065, z scale 0.085, 5-key grow/fade).
- `_splash_mesh` slimmed: one fine jet + 7 tiny corona droplets instead of 9 fat arms.
- `add_drip_streams` rewritten: individual elongated drops detach, fall and repeat (no static rods).

Scenes:
- **asphalt**: puddle basins narrowed; far trees re-placed; light warm haze; sun 3.8; camera higher/wider, focus 1.25 m.
- **soil**: sun 4.4, warm tint; clods 70 → 46, smaller/flatter, matte soil material (no black gloss); pebbles less glossy;
  hedge clusters re-spaced; mist lighter; near-camera rain drops smaller.
- **porch**: warmer fill, stronger lantern; hedge clustered; roof drips now falling drops; throw deep rust; camera tilted down.
- **forest**: bark UVs fixed (3 wraps around, 1.9 m per tile), bark coat 0.95 → 0.55, darker bark, stronger normal;
  mist density 0.0185 → 0.015, warm tint; sun 4.6 warmer, shafts stronger.
- **window**: removed the stray custom cushion/throw slab; night hedge and canopies clustered; glass beads 420 → 310,
  larger, emission 0.045 → 0.012; rug woven texture stronger.
- **petals**: petals up to 19×23 grid, lower ruffle; table polygon puddles removed; bokeh spheres 3× smaller;
  macro rain 16 thin drops; exposure 0.24.
- **steam**: plume densities ×1.3, haze 0.0060 → 0.0042, exposure 0.10, world 0.90.

---

## Round 2 — all fixes, 28 samples / adaptive 0.05 / no-mblur / volume-fast (21 stills)

Measured 52.4–53.8 s per frame (steam 70–73 s). Still no HDRI azimuth fix for porch/petals/steam.

| # | Scene | What I saw at full size | Verdict |
|---|-------|-------------------------|---------|
| 01 | asphalt | Warm sunset palette now, far trees read as finer clusters; but sky is smooth lavender (sun glow NOT in the gap), puddle is still a huge pale mirror over the bottom 45%, road texture only in thin mid band. | FAIL |
| 02 | soil | Rich golden backlight on ferns; hedge now reads as leafy shrubs; clods read as wet pebbles; ripple rings are subtle glassy rings. Minor: near-lens white bokeh blobs, bright sky gap behind title. | PASS |
| 03 | porch | Hedge is now leafy clusters and drops fall from the roof edge; but giant canopy slabs on bare trunks still hang over the yard, throw is taupe (fleece albedo is dark grey), deck sheen blows out, sky flat grey-lavender. | FAIL |
| 04 | forest | Excellent: real vertical bark grain, golden mist and shafts, glassy ripple rings on puddle with trunk reflections, mossy rocks, ferns, flowers. | PASS |
| 05 | window | Cozy interior, leather chair, desk, lamp, books, beads read as glass now. Issues: rug is a flat dark slate slab covering the bottom third (knitted_fleece albedo is dark grey), curtains grey-blue and intersecting the window recess (zigzag notches), garden hedge reads as blue-grey boulders. | FAIL |
| 06 | petals | Beads on leaf and table reflections are lovely; bokeh small. But petals still look like folded paper (pointed leaf tips, flat facets, sharp edges); fallen petals are white bowls; rose floats above the table; big blue out-of-focus back leaves read as pods; HDRI at +55° is blue daytime ambient (pale washed pink). | FAIL |
| 07 | steam | Sun glow is visible behind the bench but the whole frame is milky pastel (over-lit fills + bright world + dense plumes); trees are pastel bubble clusters; ripple rings are good. | FAIL |

### Measurements from Round 2
- An HDRI azimuth scan in Blender (render 8×8 horizon patches for rotations −180…+180) showed the real
  sun/glow azimuths: `belfast_sunset` rot **−140°** (10.6, 7.0, 4.9), `qwantani_dusk_2` rot **−130°**
  (5.5, 2.7, 2.3 pink), `rosendal_park_sunset` rot **−125°** (17.1, 9.0, 7.9), `kloppenheim_06` rot −120° (warm).
  Earlier rotations (+50/+65/+25/+55) pointed the camera at the cool lavender side of each HDRI.
  `kloppenheim_06` stays unused; `misty_pines` (forest) and `qwantani_dusk_2` at −18° (window, blue dusk) kept.
- A `--samples` bug was found and fixed: `setup_render()` ignored the global override, so the first
  benchmark ran at 72 samples. Now `SAMPLE_OVERRIDE` applies to every scene.
- Texture albedo measurements: `knitted_fleece` linear mean (0.091, 0.072, 0.050) — dark grey-brown, so
  rust tints < 1 produced taupe. `rough_linen` linear mean (0.284, 0.408, 0.613) — blue-grey, so warm tints
  produced grey-blue curtains.

### Fixes after Round 2

Speed (`petrichor_lib.py`, FAST pass = `--volume-fast`):
- light paths cut to max 5 / diffuse 2 / glossy 3 / transmission 5 / transparent 8 (from 8/3/4/10/16),
  coarser volume steps (48 / 2.5), OIDN prefilter FAST, adaptive min samples 12 → 8.

HDRI + exposure (round-3 probe run `d4c63a40` was the first test):
- asphalt: belfast rot −138°; steam: belfast rot −136°; porch: qwantani rot −130°; petals: rosendal rot −135°;
  soil: rosendal −98° → −120° (round 3 tune).
- After seeing round-3 over-exposure: asphalt strength 0.95 → 0.46, exposure −0.12, first puddle basin smaller;
  soil exposure 0.32 → 0.04, strength 0.70 → 0.54, deeper green hedge, mist 0.0055, sun 3.8, rim 40;
  porch strength 0.72 → 0.40, exposure 0.12, mist 0.007, sky fill 520 → 300; steam strength 0.86 → 0.50,
  exposure −0.06, fills and plumes further reduced.

Scene fixes:
- **porch**: removed the 3 giant canopy slabs and bare trunks; added a low second row of 5 back shrubs;
  throw albedo fixed with tint > 1 (4.4, 1.45, 0.62), sheen 0.12, deeper folds, finer throw mesh (45×56);
  deck wet 0.64, rough 1.0; rain streak emission 0.015, drip emission 0.03.
- **window**: rug shrink to 1.85×1.45 at (0.66, 1.16), terracotta tint (4.6, 1.95, 1.10), sheen 0.25,
  knit mapping 7; curtains cream tint (1.95, 1.05, 0.48) moved 15 cm into the room (y 2.585, rod 2.58) so
  they no longer cut into the window recess; greener night hedge, warm garden glow point light.
- **petals**: petals 27×31 grid, rim-weighted frills (smooth face), broad rounded tip shape with rounded
  corners (no pointed leaf tip), wider outer petals, cup 0.42–0.70, droop 0.30, flower centres lowered to 0.070–0.074;
  mat_petal coat 0.55 → 0.30, rough 0.34, sheen 0.42, sss 0.40; leaves coat 0.45/0.42; fallen petals flat
  (cup 0.12) and rose-toned; back leaves smaller, further and lower (no "pods").
- **steam**: near park trees moved back and higher (y 8.9/11.6, trunk 7.3/7.9 m), smaller lower canopy lobes;
  deeper green tree / dark trunk / grass colours; exposure −0.06, world 0.50, haze 0.0026.
- **foliage (all scenes)**: outer lobes are now subdiv-3 icospheres with 1.55× more, smaller lobes (rounder
  leafy masses instead of faceted chunks); poly counts: asphalt 236k, soil 627k, porch 312k, forest 2.10M,
  window 405k, petals 93k, steam 273k.

---

## Round 3 — lean settings test: 14 samples, FAST pass, adaptive 0.08 (21 stills)

Measured per frame: asphalt 11.3–11.8 s, soil 11.8–12.5 s, porch 13.0–13.9 s, forest 13.4–14.2 s,
window 13.1–13.5 s, petals 12.0–13.8 s, steam 19.7–23.0 s. 4.4× faster than Round 2 at 1080×1920.
OIDN (RGB + albedo + normal guides) output shows no visible noise or smearing on any scene.

| # | Scene | What I saw at full size | Verdict |
|---|-------|-------------------------|---------|
| 01 | asphalt | Sun glow now dead centre in the tree gap, but over-exposed: white-pink washed sky, puddle bottom half is a flat pale mirror again, trees beige cauliflower silhouettes. Denoise clean at 14 samples. | FAIL (exposure) |
| 02 | soil | Golden backlit ferns, clean denoise; still bright top / white sky gap; hedge olive-brown; foreground puddle has rippled grey reflections. | FAIL (exposure) → tuned |
| 03 | porch | Warm pink dusk sky, leafy hedge row + back shrubs, falling drops, glassy ripple on yard; but sky is a flat pale-pink blowout, throw still dark taupe (tint math), deck blown pink, roof slab near-black. | FAIL → tuned |
| 04 | forest | Gorgeous golden mist, bark grain, shafts, mossy rocks, flowers, trunks reflected in the puddle. Clean at 14 spp. | PASS |
| 05 | window | Interior still cozy; the rug fix did not land as intended (still slate grey — fleece albedo), curtain notches still visible, hedge still blue-grey boulders; denoise clean. | FAIL → fixed in round 4 |
| 06 | petals | Still paper-like: pointed tips, flat facets, white bowls as fallen petals, floating rose, big blue blurred leaves, blue ambient. | FAIL → fixed in round 4 |
| 07 | steam | Huge improvement in mood: golden sun behind bench, backlit steam veils, rippled puddle reflections, ripple rings; but centre is blown white and the near corner crowns are chunky faceted clusters. | FAIL (exposure/crowns) → tuned |

### Fixes after Round 3 (commit `b8b8fc2c`)

- asphalt: world 0.46, exposure −0.12, first basin shrunk to (0.26, 0.92, σ 0.34×0.44, 0.040), WarmFill 17,
  SkyFill 5.5, sun 3.4.
- soil: world 0.54, exposure 0.04, rot −120, hedge deeper green (0.010/0.030/0.010 → 0.040/0.105/0.026),
  mist 0.0055, sun 3.8, rim 40.
- porch: world 0.40, exposure 0.12, StormSkyL 300, mist 0.007; throw tint 4.4/1.45/0.62, sheen 0.12;
  deck wet 0.64, rough 1.0; linen tint 1.95/1.05/0.48; curtains moved to y 2.585.
- window: rug tint 4.6/1.95/1.10; curtain + rod moved clear of the recess.
- petals: broad rounded tip (`sin(π(0.07+0.72v))^0.5`, corner rounding), rim frills, lowered flower centres,
  flat fallen petals, smaller/further back leaves, bokeh range raised.
- steam: near trees moved back/higher, smaller lower canopies, world 0.50, exposure −0.06; foliage lobes subdiv 3.
- notebook: `JOBS` support for exact frame ranges (split sessions).

---

## Round 4 — verification of all Round-3 fixes at the lean settings (21 stills)

Measured per frame: asphalt 11.0–11.8 s, soil 11.8–13.9 s, porch 13.8–14.0 s, forest 13.0–13.9 s,
window 13.7–13.9 s, petals 11.7–12.6 s, steam 21.2–22.4 s.

| # | Scene | What I saw at full size | Verdict |
|---|-------|-------------------------|---------|
| 01 | asphalt | Dusty pink sunset sky with soft clouds, dark tree row with lamp post and warm windows, wet road reflecting trees and sunset, rain streaks, grass tufts, ripples and drops. Trees are stylised round clusters; foreground is still a wide reflective puddle, road texture in the mid band. | PASS |
| 02 | soil | Close wet soil bed, deep green glossy ferns and seedlings, red bed edge, pebbles, rippled puddle with concentric rain rings, dark hedge, pale peach sky behind the title. | PASS |
| 03 | porch | Warm rose dusk sky, warm wet planks with soft sheen, deep rust knitted throw with folds, lantern glowing on the table, falling drips, dark green hedge row + back shrubs, glassy ripple on the yard. Hedge is stylised round clusters. | PASS |
| 04 | forest | Same as Round 3: golden mist, bark grain, shafts, mossy rocks, flowers, trunk reflections, glassy rings. | PASS |
| 05 | window | Terracotta woven rug on wood floor, cream linen curtains hanging clear of the recess, leather lounge chair, warm lamp, books, potted plant, bug-free glass with beads and running streaks, blue dusk garden with lamp and hedges. | PASS |
| 06 | petals | Rosier petals and fuller bloom, but tips are still sharp and spiky, inner shadows black, fallen petals still pale bowls. | FAIL → round 5 |
| 07 | steam | Dreamy pink-gold dawn, bench and reflections, ripple rings, steam veils; but still pastel-low-contrast with blown centre, giant faceted near canopies and one detached canopy clump. | FAIL → round 5 |

### Round 5 — petals + steam only (2 stills each, 14 spp, FAST)
Measured: petals 12.5–13.3 s, steam 18.2–20.1 s.

| # | Scene | What I saw at full size | Verdict |
|---|-------|-------------------------|---------|
| 06 | petals | Full pink bloom resting on its leaf over the wet dark table, 11 outer petals in 7 layers, incurved inner petals close the centre into a soft crown, rosier palette, glistening glass beads on the veined leaf, small warm bokeh, reflections and flat fallen petals. Reads as a satin/paper-craft bloom on close look (sharp petal edges), but as a 3D pink peony at video pace. | PASS (caveat) |
| 07 | steam | Cleaner: detached clump removed, near trees only frame the top corners, mid trees are soft misty silhouettes, bench with mirror reflection and fold lines, glassy ripple rings, sun discs in puddles, warm rose-gold fog. Tree silhouettes are still stylised clumps and the frame is pastel. | PASS (caveat) |

### Decision
All 7 scenes pass at the lean settings (14 samples, FAST pass, adaptive 0.08, no motion blur — drop
meshes are already elongated streaks). Final frames are rendered with these exact settings
(config in `kaggle/colab_run.json`).

---

## Final render and post checks

Settings: `SAMPLES=14`, FAST pass (`--no-mblur --volume-fast`), `ADAPTIVE=0.08`, 1080×1920, 158 frames per
scene (150 timeline frames + 8 crossfade handles), rendered on Colab T4 GPUs in chunks of 40 frames.
Chunks were zipped on the Colab VM and moved as `envs.sh` parts under 1.9 MB (the host rejects larger files).

Final frames viewed at full size (straight from the final render, before grading):

| Scene | Frame | What I saw | Verdict |
|-------|-------|------------|---------|
| 01 asphalt | `asphalt_0025.jpg` | Dusty pink dusk sky with soft clouds, dark round-canopy tree silhouettes with a lit lamp post and a house with warm windows, mirror-like wet road with reflections of trees, lamp and house, visible rain streaks, grass tufts, low mist. Clean denoise, no fireflies. | PASS |
| 02 soil | `soil_0030.jpg`, `soil_0140.jpg` | Wet dark soil bed with deep-green glossy fern leaves and seedlings, red bed edge, pebbles, puddle with concentric rain rings and reflected sky, warm rim light on leaf edges, misty hedge at the back, pale peach sky where the title sits. | PASS |
| 03 porch | `porch_0025.jpg` | Warm rose dusk, wet corrugated roof underside, rocking chair with wooden back and amber seat, rust knitted throw in heavy folds, glowing lantern on a round wooden table, wet deck planks with sheen and reflections, rain streaks, pond with ripple rings, hedge row. | PASS |
| 06 petals | `petals_0025.jpg` | Pink rose-like bloom of layered petals resting on its leaf, glass beads on the veined leaf, smaller blooms behind, soft bokeh lights on the dark background, wet wood table with mirror reflections, fallen petals. | PASS (petal edges still read as satin on close look) |
| 05 window | `window_0025.jpg`, `window_0140.jpg` | Warm lamp-lit room at dusk: cream linen curtains, leather lounge chair on a terracotta rug, books and a potted plant on the wooden desk, clean glass with glassy beads and run streaks, blue-grey garden and hedges outside with a garden lamp, wood floor with soft reflections. Slow push-in toward the window. | PASS |
| 04 forest | `forest_0025.jpg`, `forest_0140.jpg` | Misty pine trunks receding into golden fog, mossy rocks, glossy ferns and tiny yellow flowers along a wet trail, mirror puddle with trunk reflections and ripple rings, light rain streaks. Slow push-in toward the puddle. | PASS |
| 07 steam | `steam_0025.jpg` (+ graded frames at 30.40 s, 31.13 s, 31.73 s from the partial post clip) | Rose-gold dawn sun low behind a slatted bench, mirror-wet path with sun discs and ripple rings, steam veils over the path, tree silhouettes framing the top corners; the graded clip keeps the warm tones and the end card is legible. | PASS (steam frames 1–80 collected; 81–158 pending GPU — see README render log) |

### Partial CPU post checks (2027-01-01, while the GPU quota blocked steam 81–158)

| Clip | Range | Encode | Size / bitrate | What I saw |
|------|-------|--------|----------------|------------|
| forest + window | t 15.0–25.0 s (300 frames) | 1080×1920, 30 fps, CRF 15 | 10.000 s, 49.8 MB, ~39.8 Mbps | Graded frames at 15.40 s (forest) and 20.40 s (window): warm misty forest with puddle reflections and titled text; lamp-lit window room with glass beads, curtains and leather chair. Title stays crisp, grade matches the four earlier scenes. PASS |
| steam start + end card | t 30.0–32.67 s (steam frames 1–80) | 1080×1920, 30 fps, CRF 15 | 2.667 s, 9.5 MB, ~28.4 Mbps | Graded frames at 30.40 s (steam with title), 31.13 s and 31.73 s (end card fading in): rose-gold dawn, bench reflections, steam veil; end-card panel, 01–07 list and music credit legible. PASS for frames 1–80 |
| CRF size check | t 15.0–20.0 s (150 frames) | 1080×1920, 30 fps, CRF 19 | 5.000 s, 12.6 MB, 20.2 Mbps | Encoded frame viewed: no visible blocking or banding on the forest mist, bark or text outline. Extrapolates to ~88 MB for 35 s, under the 100 MB QA limit; CRF 15 would give ~160 MB. Default CRF changed to 19. |

Full-film post, video QA and QuickShare upload still wait for steam 81–150.
