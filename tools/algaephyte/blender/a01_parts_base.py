"""Base enclosure, front fascia and display for the Algaephyte A-01."""
import bpy
from math import pi, radians, sin, cos
from a01_lib import F_HEAD, F_BOLD, F_MED, F_MONO, TEX


def apply_mod(obj, name):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=name)


def display_material():
    m = bpy.data.materials.new("DisplayUI")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(TEX / "display.png"), check_existing=True)
    tex.interpolation = "Cubic"
    em.inputs["Strength"].default_value = 2.4
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def build_base(b, M):
    # Hollow anodised unibody: 300 x 300 x 78 mm, top open for the internals.
    shell = b.box("BaseShell", (0.300, 0.300, 0.078), (0, 0, 0.045), M["anodized"], bevel=0.004, segs=4, group="base")
    apply_mod(shell, "Bevel")
    cutter = b.box("BaseCutter", (0.284, 0.284, 0.080), (0, 0, 0.018 + 0.040), M["anodized"], raw=True)
    md = shell.modifiers.new("Cut", "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.solver = "EXACT"
    md.object = cutter
    apply_mod(shell, "Cut")
    bpy.data.objects.remove(cutter, do_unlink=True)

    # Rubber feet
    for i, (fx, fy) in enumerate([(-0.122, -0.122), (0.122, -0.122), (-0.122, 0.122), (0.122, 0.122)]):
        b.cyl(f"Foot{i}", 0.015, 0.007, (fx, fy, 0.0035), M["rubber"], vertices=40, bevel=0.0015, group="base")

    # Removable deck plate (hidden in the exploded view so the internals show)
    b.box("DeckPlate", (0.287, 0.287, 0.004), (0, 0, 0.0815), M["anodized_deck"], bevel=0.0015, group="deck")
    # Four deck screws
    for i, (fx, fy) in enumerate([(-0.132, -0.132), (0.132, -0.132), (-0.132, 0.132), (0.132, 0.132)]):
        b.cyl(f"DeckScrew{i}", 0.0035, 0.0018, (fx, fy, 0.0842), M["steel"], vertices=24, group="deck")

    # Vessel seat collar, raised 12 mm above the deck
    b.cyl("VesselCollar", 0.106, 0.012, (0, 0, 0.090), M["anodized"], vertices=96, bevel=0.002, group="base")
    b.torus("CollarSeat", 0.0925, 0.0028, (0, 0, 0.0965), M["silicone"], group="base")
    for i, ang in enumerate((30, 150, 270)):
        a = radians(ang)
        b.cyl(f"CollarBolt{i}", 0.0032, 0.0022, (0.0995 * cos(a), 0.0995 * sin(a), 0.0966), M["steel"], vertices=20, group="base")

    # Lower plinth trim line: thin brushed strip near the base bottom
    b.box("PlinthTrim", (0.301, 0.301, 0.0022), (0, 0, 0.0125), M["steel_brushed"], bevel=0.0008, group="base")

    build_fascia(b, M)


def build_fascia(b, M):
    y_f = -0.1525  # front face of the fascia
    b.box("Fascia", (0.287, 0.003, 0.062), (0, -0.151, 0.045), M["fascia"], bevel=0.002, segs=4, group="panel")

    # --- display window ---
    dm = display_material()
    b.plane_uv("DisplayUI", 0.032, 0.0426, (-0.120, y_f - 0.0002, 0.045), dm, rot=(pi / 2, 0, 0), group="panel")
    bz = M["anodized_dark"]
    b.box("BezelTop", (0.037, 0.0012, 0.0026), (-0.120, y_f - 0.0005, 0.045 + 0.0228), bz, group="panel")
    b.box("BezelBot", (0.037, 0.0012, 0.0026), (-0.120, y_f - 0.0005, 0.045 - 0.0228), bz, group="panel")
    b.box("BezelL", (0.0026, 0.0012, 0.0482), (-0.120 - 0.0176, y_f - 0.0005, 0.045), bz, group="panel")
    b.box("BezelR", (0.0026, 0.0012, 0.0482), (-0.120 + 0.0176, y_f - 0.0005, 0.045), bz, group="panel")

    # --- wordmark and etched lines ---
    rot = (pi / 2, 0, 0)
    y_t = y_f - 0.0004
    b.text("Wordmark", "ALGAEPHYTE", F_HEAD, 0.0215, (-0.096, y_t, 0.0455), M["etched"], rot=rot, spacing=1.04, group="panel")
    b.text("Model", "A-01", F_HEAD, 0.015, (-0.0115, y_t, 0.0455), M["etched"], rot=rot, spacing=1.04, group="panel")
    b.text("Sub1", "ORR BIOLOGICALS  ·  LOS ANGELES", F_MED, 0.0047, (-0.0955, y_t, 0.0355), M["etched"], rot=rot, spacing=1.16, group="panel")
    b.text("Sub2", "BENCH CULTURE INSTRUMENT  ·  DESIGN STUDY  ·  REV A", F_MED, 0.0037, (-0.0955, y_t, 0.0265), M["etched_dim"], rot=rot, spacing=1.12, group="panel")

    # vertical separators
    b.box("Sep1", (0.0006, 0.0012, 0.052), (0.0115, y_f - 0.0004, 0.046), M["etched_dim"], group="panel")
    b.box("Sep2", (0.0006, 0.0012, 0.052), (0.090, y_f - 0.0004, 0.046), M["etched_dim"], group="panel")

    # --- rotary encoder knob ---
    kx, kz = 0.036, 0.046
    b.cyl("KnobWasher", 0.0155, 0.002, (kx, y_f - 0.001, kz), M["anodized_dark"], axis="Y", vertices=64, bevel=0.0006, group="panel")
    b.cyl("KnobBody", 0.0125, 0.013, (kx, y_f - 0.0075, kz), M["anodized"], axis="Y", vertices=64, bevel=0.0012, group="panel")
    for i in range(36):
        a = 2 * pi * i / 36
        b.box(f"KnobRib{i}", (0.0011, 0.0120, 0.0016), (kx + 0.0127 * cos(a), y_f - 0.0075, kz + 0.0127 * sin(a)),
              M["anodized_dark"], rot=(0, -a, 0), group="panel", raw=True)
    b.cyl("KnobCap", 0.0112, 0.0016, (kx, y_f - 0.0148, kz), M["steel_brushed"], axis="Y", vertices=64, bevel=0.0005, group="panel")
    b.sphere("KnobDot", 0.0012, (kx, y_f - 0.0158, kz + 0.0068), M["amber_led"], group="panel", subdiv=2)
    # tick marks around the top arc of the knob
    for i, deg in enumerate((-60, -30, 0, 30, 60)):
        a = radians(deg)
        rr = 0.0195
        b.box(f"KnobTick{i}", (0.0008, 0.0006, 0.0028), (kx + rr * sin(a), y_f - 0.0005, kz + rr * cos(a)),
              M["etched_dim"], rot=(0, a, 0), group="panel", raw=True)

    # --- illuminated run button ---
    bx, bz_ = 0.070, 0.046
    b.torus("RunRing", 0.0108, 0.0017, (bx, y_f - 0.0012, bz_), M["emerald_led"], rot=(pi / 2, 0, 0), group="panel", mseg=64, sseg=14)
    b.cyl("RunBezel", 0.0128, 0.0022, (bx, y_f - 0.0011, bz_), M["anodized_dark"], axis="Y", vertices=64, bevel=0.0006, group="panel")
    b.cyl("RunCap", 0.0082, 0.0052, (bx, y_f - 0.0035, bz_), M["steel_brushed"], axis="Y", vertices=64, bevel=0.0012, group="panel")
    b.torus("RunCapRing", 0.0082, 0.0007, (bx, y_f - 0.0062, bz_), M["anodized_dark"], rot=(pi / 2, 0, 0), group="panel")

    # labels under controls
    b.text("KnobLabel", "MENU", F_MED, 0.0042, (kx, y_t, 0.0225), M["etched_dim"], rot=rot, align="CENTER", spacing=1.25, group="panel")
    b.text("RunLabel", "RUN / STOP", F_MED, 0.0042, (bx, y_t, 0.0225), M["etched_dim"], rot=rot, align="CENTER", spacing=1.25, group="panel")

    # --- etched roundel at the right end ---
    rx, rz = 0.111, 0.050
    b.torus("RoundelRing", 0.0125, 0.00055, (rx, y_f - 0.0005, rz), M["etched"], rot=(pi / 2, 0, 0), group="panel", mseg=72, sseg=8)
    b.text("RoundelTxt", "A-01", F_HEAD, 0.0105, (rx, y_t, rz - 0.0035), M["etched"], rot=rot, align="CENTER", spacing=1.05, group="panel")
    b.text("RoundelSub1", "5 L  ·  6 CH  ·  12 V", F_MED, 0.0034, (rx, y_t, 0.0315), M["etched_dim"], rot=rot, align="CENTER", spacing=1.15, group="panel")
    b.text("RoundelSub2", "DESIGN STUDY", F_MED, 0.0032, (rx, y_t, 0.0255), M["etched_dim"], rot=rot, align="CENTER", spacing=1.2, group="panel")

    # small status LEDs left of the roundel
    for i, (m, nm) in enumerate(((M["emerald_led"], "StatLedPwr"), (M["amber_led"], "StatLedBusy"), (M["black_plastic"], "StatLedFault"))):
        b.sphere(nm, 0.0012, (0.0965 + i * 0.0042, y_f - 0.0003, 0.069), m, group="panel", subdiv=2)
