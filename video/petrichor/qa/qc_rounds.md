# Petrichor — recursive QC rounds

Every scene is checked on full-size 1080×1920 GPU probes (3 frames per scene: early, middle, late)
before any final frames are rendered. All 3D renders run on Google Colab Tesla T4 (Cycles GPU);
this workspace only views images and runs the CPU finishing pass.

Probe frames: `renders/probes/probe_<scene>_f###.jpg` (flat folder). Overlay previews:
`python3 scripts/petrichor_post.py --mode probe --probe-dir renders/probes`.
Round notes are written after viewing all 3 probes of every scene at full size.

---

## Round 1 — first full-default T4 probe pass (21 stills)

Renderer settings: 1080×1920, 30 fps, Cycles GPU (CUDA, Tesla T4), per-scene samples 72–88, adaptive
threshold 0.025, OIDN denoise, motion blur, f/2.2–3.2 DOF, AgX Medium High Contrast, JPEG q96.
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

### Fixes applied after Round 1 (commit `ba16acf1`)

Global (`petrichor_lib.py`):
- `add_foliage_blob` rebuilt as a cluster of ~20 small displaced lobes around an inner mass (no giant
  flat facets); `mat_foliage` coat lowered, roughness raised, bump raised (wet leaves, not plastic).
- `mat_ripple` is now clear refracting water (transmission 1.0, rough 0.02, no emission) and
  `add_ripples` uses thin rings (minor radius 0.0065, z scale 0.085, 5-key grow/fade).
- `_splash_mesh` slimmed: one fine jet + 7 tiny corona droplets instead of 9 fat arms.
- `add_drip_streams` rewritten: individual elongated drops detach, fall and repeat (no static rods).

Scenes:
- **asphalt**: HDRI → `belfast_sunset_puresky` (rot +50°) for a real golden sunset; sun 3.8, warmer fills;
  narrower puddle basins so wet asphalt shows between mirrors; far trees re-placed (25–30 m, clustered crowns);
  mist density 0.0075 → 0.0038 and warmed; camera slightly higher/wider, focus on wet road at 1.25 m, f/2.8.
- **soil**: HDRI `rosendal_park_sunset` rotated so the sun glow sits behind the bed, strength 0.70, warm tint;
  sun 4.4, exposure 0.32; clods 70 → 46, smaller/flatter, matte soil material (no black gloss); pebbles less glossy;
  hedge clusters re-spaced; mist warmed/lighter; near-camera rain drops smaller.
- **porch**: HDRI → `qwantani_dusk_2_puresky` (pink-blue dusk) + warmer fill and stronger lantern; hedge/trees
  clustered and smaller; roof drips now falling drops; throw colour deep rust; camera tilted down to show
  less roof underside and more porch/yard.
- **forest**: bark UVs fixed (3 wraps around, 1.9 m per tile), bark coat 0.95 → 0.55, warmer/darker bark, stronger
  normal; mist density 0.0185 → 0.015, warm tint; sun 4.6 warmer, shafts stronger, cold fill reduced.
- **window**: removed the stray custom cushion/throw that floated in front of the camera; night hedge and tree
  canopies clustered; glass beads 420 → 310, larger, emission 0.045 → 0.012; rug woven texture stronger.
- **petals**: petals up to 19×23 grid, ruffle amplitude lower and smoother, deeper droop; table polygon puddles
  removed; bokeh spheres 3× smaller and brighter (soft circles, not balls); macro rain 16 thin drops with
  emission 0.05; exposure 0.24 for richer colour.
- **steam**: HDRI → `belfast_sunset_puresky` (rot +52°) for low golden sun; park/far trees clustered (22–26 lobes);
  warm/cool fill rebalanced; haze density 0.0075 → 0.0042; plume densities raised ×1.3; exposure 0.10, world 0.90
  to remove the milky wash.

Round 2 probes re-render all 7 scenes with defaults to verify every fix.
