"""Glass vessel, live culture, lid, probes and light columns for Algaephyte A-01."""
import bpy
import bmesh
import random
from math import pi, radians, sin, cos, sqrt
from mathutils import Matrix, Vector
from a01_lib import F_HEAD, F_BOLD, F_MED, F_MONO


def polar(r, deg):
    a = radians(deg)
    return (r * cos(a), r * sin(a))


def _join_mesh(b, name, spheres, mat, group, parent):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for (x, y, z, r, sub) in spheres:
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r, matrix=Matrix.Translation((x, y, z)))
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return b._track(obj, group, parent)


def build_vessel(b, M):
    b.empty("VesselGroup")
    b.empty("BubbleRig")
    b.empties["BubbleRig"].parent = b.empties["VesselGroup"]

    # Borosilicate glass, 180 mm OD x 260 mm, 3 mm wall, rounded base
    glass = b.cyl("VesselGlass", 0.090, 0.260, (0, 0, 0.096 + 0.130), M["glass"], vertices=96,
                  bevel=0.014, segs=6, group="vessel", parent="VesselGroup")
    md = glass.modifiers.new("Wall", "SOLIDIFY")
    md.thickness = 0.003
    md.offset = -1.0
    md.use_rim = True

    # Culture: 4.2 L working volume, surface at z = 0.279
    b.cyl("Culture", 0.0862, 0.178, (0, 0, 0.100 + 0.089), M["liquid"], vertices=96, bevel=0.013, segs=5,
          group="vessel", parent="VesselGroup")
    b.torus("Meniscus", 0.0842, 0.0030, (0, 0, 0.2786), M["liquid_edge"], group="vessel", parent="VesselGroup", mseg=96, sseg=10)
    # thin film of foam/bubbles at the surface
    b.torus("SurfaceFoam", 0.070, 0.0016, (0, 0, 0.2798), M["bubble"], group="vessel", parent="VesselGroup", mseg=96, sseg=8)

    # Bubbles and suspended cells
    rng = random.Random(11)
    bubbles = []
    for i in range(150):
        rr = sqrt(rng.random()) * 0.079
        ang = rng.random() * 2 * pi
        z = 0.104 + rng.random() * 0.168
        r = rng.choice([0.0006, 0.0009, 0.0012, 0.0015, 0.0022, 0.0027])
        # keep bubbles inside glass and away from the very edge
        bubbles.append((rr * cos(ang), rr * sin(ang), z, r, 2 if r > 0.0016 else 1))
    # rising column near the aeration side (left back)
    for i in range(45):
        ang = radians(140 + rng.uniform(-22, 22))
        rr = rng.uniform(0.004, 0.034)
        z = 0.108 + rng.random() * 0.165
        r = rng.uniform(0.0009, 0.0024)
        bubbles.append((rr * cos(ang), rr * sin(ang), z, r, 1))
    _join_mesh(b, "Bubbles", bubbles, M["bubble"], "vessel", "BubbleRig")
    particles = []
    for i in range(180):
        rr = sqrt(rng.random()) * 0.082
        ang = rng.random() * 2 * pi
        z = 0.103 + rng.random() * 0.172
        particles.append((rr * cos(ang), rr * sin(ang), z, rng.uniform(0.00035, 0.0007), 1))
    _join_mesh(b, "Cells", particles, M["particle"], "vessel", "BubbleRig")

    # Etched graduations 1-4 L on the front-left of the glass
    R = 0.0905
    for i, litres in enumerate((1, 2, 3, 4)):
        z = 0.100 + 0.04264 * litres
        xt = -0.041
        yt = -sqrt(R * R - xt * xt) - 0.0012
        b.box(f"GradTick{litres}", (0.017, 0.0007, 0.0009), (xt, yt, z), M["etch_glass"], group="vessel", parent="VesselGroup", raw=True)
        xn = -0.060
        yn = -sqrt(R * R - xn * xn) - 0.0016
        b.text(f"GradNum{litres}", str(litres), F_BOLD, 0.0072, (xn, yn, z - 0.0024), M["etch_glass"],
               rot=(pi / 2, 0, 0), align="CENTER", group="vessel", parent="VesselGroup")
        # half-litre minor tick
        zm = z - 0.02132
        b.box(f"GradTick{litres}h", (0.009, 0.0007, 0.0008), (-0.045, -sqrt(R * R - 0.045 * 0.045) - 0.0012, zm),
              M["etch_glass"], group="vessel", parent="VesselGroup", raw=True)
    b.text("GradL", "L", F_MED, 0.0052, (-0.069, -sqrt(R * R - 0.069 * 0.069) - 0.0016, 0.277), M["etch_glass"],
           rot=(pi / 2, 0, 0), align="CENTER", group="vessel", parent="VesselGroup")


def _knurled_thumb(b, name, x, y, z, M, group, parent):
    b.cyl(name + "Washer", 0.0105, 0.0016, (x, y, z), M["steel_brushed"], vertices=32, bevel=0.0004, group=group, parent=parent)
    b.cyl(name + "Head", 0.0078, 0.0095, (x, y, z + 0.0055), M["steel"], vertices=32, bevel=0.0012, group=group, parent=parent)
    for i in range(14):
        a = 2 * pi * i / 14
        b.cyl(f"{name}Rib{i}", 0.0010, 0.0075, (x + 0.0078 * cos(a), y + 0.0078 * sin(a), z + 0.0055),
              M["anodized_dark"], vertices=8, group=group, parent=parent)
    b.box(name + "Slot", (0.011, 0.0012, 0.0008), (x, y, z + 0.0104), M["anodized_dark"], rot=(0, 0, radians(35)), group=group, parent=parent, raw=True)


def build_lid(b, M):
    b.empty("LidGroup")
    G, P = "lid", "LidGroup"
    # 316L lid disc
    b.cyl("LidDisc", 0.099, 0.013, (0, 0, 0.3625), M["steel"], vertices=96, bevel=0.0026, segs=4, group=G, parent=P)
    b.torus("LidGasket", 0.0925, 0.0028, (0, 0, 0.3562), M["silicone"], group=G, parent=P, mseg=96, sseg=10)
    b.torus("LidTopGroove", 0.085, 0.0007, (0, 0, 0.3691), M["anodized_dark"], group=G, parent=P, mseg=96, sseg=8)

    # Three knurled thumbscrews
    for i, ang in enumerate((90, 210, 330)):
        x, y = polar(0.088, ang)
        _knurled_thumb(b, f"Thumb{i}", x, y, 0.3692, M, G, P)

    # ---- downward imager pod in the lid centre ----
    b.cyl("ImagerPod", 0.024, 0.030, (0, 0, 0.369 + 0.015), M["anodized_dark"], vertices=64, bevel=0.002, segs=3, group=G, parent=P)
    b.cyl("ImagerBezel", 0.0185, 0.004, (0, 0, 0.400), M["anodized"], vertices=64, bevel=0.001, group=G, parent=P)
    b.cyl("ImagerLens", 0.0085, 0.0018, (0, 0, 0.4022), M["lens"], vertices=48, bevel=0.0004, group=G, parent=P)
    b.torus("ImagerRing", 0.0185, 0.0009, (0, 0, 0.4028), M["emerald_led"], group=G, parent=P, mseg=64, sseg=8)
    for i in range(8):
        x, y = polar(0.0268, i * 45 + 22.5)
        b.sphere(f"ImagerLed{i}", 0.0013, (x, y, 0.3702), M["warm_led"], group=G, parent=P, subdiv=1)
    b.text("ImagerLabel", "IMAGER", F_MED, 0.0040, (0, 0.0335, 0.3693), M["etched"], rot=(0, 0, 0), align="CENTER", group=G, parent=P, spacing=1.2)

    # ---- port fittings ----
    def fitting(name, r, deg, size=0.0105):
        x, y = polar(r, deg)
        b.cyl(name + "Hex", size, 0.008, (x, y, 0.369 + 0.004), M["steel"], vertices=6, bevel=0.0008, group=G, parent=P)
        b.cyl(name + "Nut", size * 0.72, 0.010, (x, y, 0.377 + 0.004), M["steel_brushed"], vertices=32, bevel=0.0008, group=G, parent=P)
        return x, y

    # pH probe (blue cap), r=62 mm, 335 deg
    x, y = fitting("PH", 0.062, 335, 0.0110)
    b.cyl("PHCap", 0.0086, 0.050, (x, y, 0.384 + 0.025), M["blue_plastic"], vertices=40, bevel=0.0012, group=G, parent=P)
    b.cyl("PHCapTop", 0.0098, 0.006, (x, y, 0.386 + 0.050), M["blue_plastic"], vertices=40, bevel=0.001, group=G, parent=P)
    b.cyl("PHBoot", 0.0052, 0.016, (x, y, 0.393 + 0.050), M["black_plastic"], r2=0.0030, vertices=24, group=G, parent=P)
    b.torus("PHBand", 0.0087, 0.0009, (x, y, 0.396), M["etched"], group=G, parent=P)
    b.cyl("PHShaft", 0.0042, 0.212, (x, y, 0.166 + 0.106), M["glass_lip"], vertices=28, bevel=0.0012, group=G, parent=P)
    b.sphere("PHShaftBulb", 0.0046, (x, y, 0.164), M["glass_lip"], group=G, parent=P, subdiv=2)
    b.tube("PHCable", [(x, y, 0.451), (x + 0.010, y + 0.020, 0.456), (0.066, 0.038, 0.428), (0.062, 0.072, 0.382),
                       (0.076, 0.094, 0.300), (0.092, 0.110, 0.170), (0.096, 0.120, 0.088)], 0.0021, M["black_plastic"], group="cables", parent=P)
    b.text("PHLabel", "pH", F_BOLD, 0.0055, (x + 0.012, y - 0.016, 0.3693), M["etched"], rot=(0, 0, 0), group=G, parent=P)

    # DO probe (amber cap), r=62 mm, 205 deg
    x, y = fitting("DO", 0.062, 205, 0.0110)
    b.cyl("DOCap", 0.0086, 0.052, (x, y, 0.384 + 0.026), M["amber_plastic"], vertices=40, bevel=0.0012, group=G, parent=P)
    b.cyl("DOCapTop", 0.0098, 0.006, (x, y, 0.386 + 0.052), M["amber_plastic"], vertices=40, bevel=0.001, group=G, parent=P)
    b.cyl("DOBoot", 0.0052, 0.016, (x, y, 0.393 + 0.052), M["black_plastic"], r2=0.0030, vertices=24, group=G, parent=P)
    b.torus("DOBand", 0.0087, 0.0009, (x, y, 0.396), M["etched"], group=G, parent=P)
    b.cyl("DOShaft", 0.0036, 0.206, (x, y, 0.168 + 0.103), M["anodized_dark"], vertices=28, bevel=0.001, group=G, parent=P)
    b.tube("DOCable", [(x, y, 0.453), (x - 0.010, y + 0.020, 0.458), (-0.074, 0.040, 0.428), (-0.068, 0.074, 0.382),
                       (-0.080, 0.096, 0.300), (-0.092, 0.112, 0.170), (-0.096, 0.122, 0.088)], 0.0021, M["black_plastic"], group="cables", parent=P)
    b.text("DOLabel", "DO", F_BOLD, 0.0055, (x - 0.014, y - 0.014, 0.3693), M["etched"], rot=(0, 0, 0), group=G, parent=P)

    # Temperature well, r=60 mm, 285 deg
    x, y = fitting("Temp", 0.060, 285, 0.0075)
    b.cyl("TempSheath", 0.0030, 0.062, (x, y, 0.378 + 0.031), M["steel"], vertices=24, bevel=0.0008, group=G, parent=P)
    b.cyl("TempBoot", 0.0042, 0.013, (x, y, 0.443), M["black_plastic"], r2=0.0022, vertices=24, group=G, parent=P)
    b.tube("TempCable", [(x, y, 0.449), (x + 0.012, y + 0.020, 0.446), (0.050, 0.050, 0.412), (0.060, 0.076, 0.380),
                         (0.080, 0.096, 0.300), (0.092, 0.112, 0.170), (0.096, 0.120, 0.084)], 0.0016, M["black_plastic"], group="cables", parent=P)
    b.cyl("TempShaftIn", 0.0024, 0.186, (x, y, 0.168 + 0.093), M["steel_brushed"], vertices=20, group=G, parent=P)
    b.text("TempLabel", "TEMP", F_BOLD, 0.0042, (x + 0.010, y - 0.018, 0.3693), M["etched"], rot=(0, 0, 0), group=G, parent=P)

    # 0.22 um PTFE vent filter, r=72 mm, 155 deg
    x, y = fitting("Vent", 0.072, 155, 0.0085)
    b.cyl("VentStalk", 0.0036, 0.018, (x, y, 0.386 + 0.009), M["steel"], vertices=24, group=G, parent=P)
    b.cyl("VentBody", 0.0190, 0.010, (x, y, 0.404 + 0.003), M["white_plastic"], vertices=64, bevel=0.0016, segs=3, group=G, parent=P)
    b.cyl("VentTop", 0.0140, 0.002, (x, y, 0.410 + 0.0025), M["pom_white"], vertices=48, bevel=0.0006, group=G, parent=P)
    for i, rr in enumerate((0.0165, 0.0125, 0.0085)):
        b.torus(f"VentRib{i}", rr, 0.0007, (x, y, 0.4120), M["pom_white"], group=G, parent=P, mseg=48, sseg=8)
    b.cyl("VentCore", 0.0042, 0.0015, (x, y, 0.4126), M["anodized_dark"], vertices=24, group=G, parent=P)
    b.text("VentLabel", "VENT 0.22 µm", F_MED, 0.0036, (x - 0.006, y - 0.027, 0.3693), M["etched"], rot=(0, 0, 0), align="CENTER", group=G, parent=P)

    # Feed line port, r=72 mm, 245 deg (tube connects to pump in the pump builder)
    x, y = fitting("FeedPort", 0.072, 245, 0.0090)
    b.cyl("FeedStem", 0.0038, 0.018, (x, y, 0.386 + 0.009), M["steel"], vertices=24, bevel=0.0008, group=G, parent=P)
    b.torus("FeedBarb", 0.0042, 0.0009, (x, y, 0.396), M["steel"], group=G, parent=P, mseg=32, sseg=8)
    b.text("FeedLabel", "FEED", F_MED, 0.0040, (x - 0.004, y - 0.028, 0.3693), M["etched"], rot=(0, 0, 0), align="CENTER", group=G, parent=P)

    # Imager cable, lid rear
    b.cyl("ImagerGland", 0.0045, 0.016, (0, 0.030, 0.382), M["anodized_dark"], axis="Y", vertices=24, group=G, parent=P)
    b.tube("ImagerCable", [(0, 0.038, 0.382), (0.006, 0.062, 0.380), (0.030, 0.086, 0.360), (0.040, 0.104, 0.300),
                           (0.045, 0.118, 0.160), (0.045, 0.128, 0.088)], 0.0024, M["black_plastic"], group="cables", parent=P)


def build_columns(b, M):
    b.empty("LightLGroup")
    b.empty("LightRGroup")
    for side, sign, grp, par in (("L", -1, "light_l", "LightLGroup"), ("R", 1, "light_r", "LightRGroup")):
        cx = sign * 0.138
        cy = 0.0
        zc = 0.084 + 0.150
        # anodised body 22 x 62 x 300 mm
        b.box(f"Col{side}Body", (0.022, 0.062, 0.300), (cx, cy, zc), M["anodized"], bevel=0.007, segs=5, group=grp, parent=par)
        # heat-sink fins on the outer face
        for i in range(9):
            fy = -0.024 + i * 0.006
            b.box(f"Col{side}Fin{i}", (0.013, 0.0028, 0.250), (cx + sign * 0.0165, fy, zc), M["anodized_dark"], bevel=0.0007, segs=2, group=grp, parent=par)
        # top cap and foot bracket
        b.box(f"Col{side}Top", (0.026, 0.066, 0.008), (cx, cy, 0.388), M["anodized_dark"], bevel=0.002, segs=3, group=grp, parent=par)
        b.box(f"Col{side}Foot", (0.036, 0.072, 0.010), (cx, cy, 0.089), M["anodized_dark"], bevel=0.002, segs=3, group=grp, parent=par)
        # frosted diffuser facing the vessel
        dx = cx - sign * 0.0118
        b.box(f"Col{side}Diffuser", (0.003, 0.050, 0.280), (dx, cy, zc), M["diffuser"], bevel=0.0015, segs=2, group=grp, parent=par)
        # dark bezel around the window
        bx = cx - sign * 0.0124
        b.box(f"Col{side}BezelT", (0.005, 0.054, 0.005), (bx, cy, zc + 0.1415), M["anodized_dark"], group=grp, parent=par)
        b.box(f"Col{side}BezelB", (0.005, 0.054, 0.005), (bx, cy, zc - 0.1415), M["anodized_dark"], group=grp, parent=par)
        b.box(f"Col{side}BezelF", (0.005, 0.005, 0.286), (bx, cy - 0.0255, zc), M["anodized_dark"], group=grp, parent=par)
        b.box(f"Col{side}BezelK", (0.005, 0.005, 0.286), (bx, cy + 0.0255, zc), M["anodized_dark"], group=grp, parent=par)
        # deep-red accent strips at both edges of the window
        for k, sy in enumerate((-0.018, 0.018)):
            b.box(f"Col{side}Red{k}", (0.0015, 0.0040, 0.262), (dx - sign * 0.0018, cy + sy, zc), M["red_led"], group=grp, parent=par)
        # cable gland and power lead into the base
        b.cyl(f"Col{side}Gland", 0.0052, 0.014, (cx + sign * 0.020, 0.020, 0.108), M["black_plastic"], axis="X", vertices=24, group=grp, parent=par)
        b.tube(f"Col{side}Cable", [(cx + sign * 0.026, 0.020, 0.108), (cx + sign * 0.028, 0.040, 0.104),
                                    (sign * 0.115, 0.060, 0.094), (sign * 0.100, 0.070, 0.086)], 0.0028, M["black_plastic"], group="cables", parent=par)
        # tiny laser-etched label at the bottom of the column
        rot = (0, 0, 0)
        b.text(f"Col{side}Label", "ALGAEPHYTE 660 / 450 / 5700 K", F_MED, 0.0034, (cx, cy - 0.014, 0.3905), M["etched_dim"],
               rot=rot, align="CENTER", group=grp, parent=par, spacing=1.05)
