"""Pump, media bottle, rear I/O and electronics internals for Algaephyte A-01."""
import bpy
from math import pi, radians, sin, cos
from a01_lib import F_HEAD, F_BOLD, F_MED, F_MONO, make_mat
from a01_parts_vessel import polar


def build_pump(b, M):
    G = "pump"
    b.empty("PumpGroup")
    px, py, pz = 0.100, -0.128, 0.115
    # mounting plate + screws
    b.box("PumpPlate", (0.074, 0.062, 0.004), (0.100, -0.112, 0.086), M["anodized"], bevel=0.0012, group=G, parent="PumpGroup")
    for i, (sx, sy) in enumerate(((0.070, -0.137), (0.130, -0.137), (0.070, -0.087), (0.130, -0.087))):
        b.cyl(f"PumpScrew{i}", 0.0028, 0.0018, (sx, sy, 0.0888), M["steel"], vertices=20, group=G, parent="PumpGroup")
    # motor + bracket
    b.cyl("PumpMotor", 0.021, 0.050, (px, -0.088, pz), M["anodized_dark"], axis="Y", vertices=48, bevel=0.0018, group=G, parent="PumpGroup")
    b.cyl("PumpMotorCap", 0.018, 0.004, (px, -0.062, pz), M["steel_brushed"], axis="Y", vertices=40, bevel=0.001, group=G, parent="PumpGroup")
    b.box("PumpPostL", (0.008, 0.030, 0.036), (0.073, -0.112, 0.104), M["anodized_dark"], bevel=0.0015, group=G, parent="PumpGroup")
    b.box("PumpPostR", (0.008, 0.030, 0.036), (0.127, -0.112, 0.104), M["anodized_dark"], bevel=0.0015, group=G, parent="PumpGroup")
    # white POM pump-head frame, open front
    b.box("PumpBack", (0.058, 0.008, 0.054), (px, -0.1165, pz), M["anodized_dark"], bevel=0.0015, group=G, parent="PumpGroup")
    b.box("PumpFrameT", (0.058, 0.026, 0.006), (px, -0.128, pz + 0.024), M["white_plastic"], bevel=0.0015, group=G, parent="PumpGroup")
    b.box("PumpFrameB", (0.058, 0.026, 0.006), (px, -0.128, pz - 0.024), M["white_plastic"], bevel=0.0015, group=G, parent="PumpGroup")
    b.box("PumpFrameL", (0.006, 0.026, 0.054), (px - 0.026, -0.128, pz), M["white_plastic"], bevel=0.0015, group=G, parent="PumpGroup")
    b.box("PumpFrameR", (0.006, 0.026, 0.054), (px + 0.026, -0.128, pz), M["white_plastic"], bevel=0.0015, group=G, parent="PumpGroup")
    # peristaltic tubing ring visible through the clear cover
    b.torus("PumpTubeRing", 0.0188, 0.0030, (px, -0.130, pz), M["tube"], rot=(pi / 2, 0, 0), group=G, parent="PumpGroup", mseg=72, sseg=12)
    # clear polycarbonate cover + 4 screws
    b.box("PumpCover", (0.060, 0.0030, 0.056), (px, -0.1426, pz), M["clear_pc"], bevel=0.0018, segs=3, group=G, parent="PumpGroup")
    for i, (sx, sz) in enumerate(((-0.024, 0.022), (0.024, 0.022), (-0.024, -0.022), (0.024, -0.022))):
        b.cyl(f"PumpCoverScrew{i}", 0.0026, 0.0026, (px + sx, -0.1460, pz + sz), M["steel"], axis="Y", vertices=16, group=G, parent="PumpGroup")
    # rotor: hub + 3 rollers on a rotating empty (animated in the hero loop)
    b.empty("RotorGroup", (px, -0.129, pz))
    b.cyl("RotorHub", 0.0105, 0.018, (0, 0, 0), M["steel_brushed"], axis="Y", vertices=40, bevel=0.001, group=G, parent="RotorGroup")
    for i, deg in enumerate((90, 210, 330)):
        a = radians(deg)
        rx, rz = 0.0148 * cos(a), 0.0148 * sin(a)
        b.cyl(f"RotorRoller{i}", 0.0082, 0.021, (rx, 0.0, rz), M["pom_white"], axis="Y", vertices=40, bevel=0.0014, group=G, parent="RotorGroup")
        b.cyl(f"RotorPin{i}", 0.0026, 0.024, (rx, -0.001, rz), M["anodized_dark"], axis="Y", vertices=16, group=G, parent="RotorGroup")
    # barbs: outlet top-left, inlet bottom-right
    b.cyl("PumpOutBarb", 0.0042, 0.014, (px - 0.012, py, pz + 0.030), M["steel"], vertices=20, group=G, parent="PumpGroup")
    b.cyl("PumpInBarb", 0.0042, 0.014, (px + 0.014, py, pz - 0.030), M["steel"], vertices=20, group=G, parent="PumpGroup")

    # Feed line: pump outlet -> lid feed port (72 mm, 245 deg)
    fx, fy = polar(0.072, 245)
    b.tube("FeedLine", [(px - 0.012, py, pz + 0.036), (0.090, -0.118, 0.172), (0.108, -0.078, 0.235),
                        (0.130, -0.028, 0.300), (0.112, -0.052, 0.348), (0.048, -0.074, 0.376),
                        (fx, fy, 0.401)], 0.0030, M["tube"], group="cables", parent="PumpGroup")
    b.box("FeedClip", (0.018, 0.010, 0.014), (0.130, -0.024, 0.300), M["anodized_dark"], bevel=0.002, group="cables", parent="PumpGroup")
    # Inlet line: pump inlet -> around the right rear -> media bottle cap
    b.tube("InletLine", [(px + 0.014, py, pz - 0.036), (0.132, -0.110, 0.092), (0.145, -0.030, 0.092),
                         (0.136, 0.060, 0.092), (0.080, 0.112, 0.094), (0.000, 0.127, 0.094),
                         (-0.070, 0.124, 0.104), (-0.104, 0.112, 0.150), (-0.112, 0.108, 0.212)],
            0.0030, M["tube"], group=G, parent="PumpGroup")


def build_bottle(b, M):
    G, P = "bottle", "BottleGroup"
    b.empty("BottleGroup")
    bx, by = -0.112, 0.108
    glass = b.cyl("BottleGlass", 0.030, 0.108, (bx, by, 0.084 + 0.054), M["glass"], vertices=64, bevel=0.010, segs=5, group=G, parent=P)
    md = glass.modifiers.new("Wall", "SOLIDIFY")
    md.thickness = 0.0026
    md.offset = -1.0
    medium = make_mat("Medium", (0.50, 0.70, 0.36), rough=0.05, transmission=0.72, ior=1.33, emission=(0.16, 0.34, 0.10), estr=0.18)
    b.cyl("BottleLiquid", 0.0272, 0.086, (bx, by, 0.090 + 0.043), medium, vertices=64, bevel=0.008, segs=4, group=G, parent=P)
    b.torus("BottleSurface", 0.0262, 0.0014, (bx, by, 0.1762), M["liquid_edge"], group=G, parent=P, mseg=64, sseg=8)
    # screw cap with ribs
    b.cyl("BottleCap", 0.0210, 0.020, (bx, by, 0.2015), M["black_plastic"], vertices=48, bevel=0.002, segs=3, group=G, parent=P)
    for i in range(20):
        a = 2 * pi * i / 20
        b.cyl(f"CapRib{i}", 0.0012, 0.016, (bx + 0.0210 * cos(a), by + 0.0210 * sin(a), 0.2015), M["anodized_dark"], vertices=8, group=G, parent=P)
    b.cyl("BottlePort", 0.0052, 0.010, (bx, by, 0.2155), M["steel"], vertices=24, bevel=0.0008, group=G, parent=P)
    b.text("BottleLabel1", "f/2 MEDIA", F_BOLD, 0.0060, (bx - 0.012, by - 0.0306, 0.140), M["etched"], rot=(pi / 2, 0, radians(-8)), align="CENTER", group=G, parent=P)
    b.text("BottleLabel2", "250 mL  ·  STERILE", F_MED, 0.0038, (bx - 0.012, by - 0.0306, 0.130), M["etched_dim"], rot=(pi / 2, 0, radians(-8)), align="CENTER", group=G, parent=P)


def build_rear(b, M):
    G, P = "rear", "RearGroup"
    b.empty("RearGroup")
    b.box("RearPlate", (0.264, 0.002, 0.058), (0, 0.1505, 0.045), M["anodized_dark"], bevel=0.001, group=G, parent=P)
    rot = (pi / 2, 0, pi)
    yt = 0.1532
    # 12 V DC jack
    b.cyl("BarrelJack", 0.0065, 0.014, (-0.096, 0.157, 0.052), M["black_plastic"], axis="Y", vertices=32, bevel=0.001, group=G, parent=P)
    b.cyl("BarrelPin", 0.0022, 0.003, (-0.096, 0.1635, 0.052), M["brass"], axis="Y", vertices=16, group=G, parent=P)
    b.text("Lbl12V", "12V 4A", F_MED, 0.0042, (-0.096, yt, 0.030), M["etched"], rot=rot, align="CENTER", group=G, parent=P)
    # USB-C service
    b.box("UsbcShell", (0.013, 0.008, 0.006), (-0.064, 0.154, 0.052), M["steel"], bevel=0.0015, group=G, parent=P)
    b.box("UsbcHole", (0.009, 0.002, 0.0028), (-0.064, 0.1582, 0.052), M["black_plastic"], group=G, parent=P, raw=True)
    b.text("LblService", "SERVICE", F_MED, 0.0042, (-0.064, yt, 0.030), M["etched"], rot=rot, align="CENTER", group=G, parent=P)
    # rocker switch
    b.box("RockerBezel", (0.028, 0.004, 0.020), (-0.028, 0.153, 0.052), M["black_plastic"], bevel=0.0015, group=G, parent=P)
    b.box("Rocker", (0.020, 0.012, 0.014), (-0.028, 0.158, 0.052), M["black_plastic"], bevel=0.0015, rot=(radians(8), 0, 0), group=G, parent=P)
    b.box("RockerMark", (0.006, 0.0008, 0.0012), (-0.028, 0.1642, 0.055), M["red_led"], group=G, parent=P, raw=True)
    b.text("LblPower", "POWER", F_MED, 0.0042, (-0.028, yt, 0.030), M["etched"], rot=rot, align="CENTER", group=G, parent=P)
    # fuse holder
    b.cyl("FuseCap", 0.0085, 0.011, (0.010, 0.156, 0.052), M["black_plastic"], axis="Y", vertices=32, bevel=0.0012, group=G, parent=P)
    b.box("FuseSlot", (0.010, 0.001, 0.0014), (0.010, 0.1618, 0.052), M["steel"], group=G, parent=P, raw=True)
    b.text("LblFuse", "FUSE 2A", F_MED, 0.0042, (0.010, yt, 0.030), M["etched"], rot=rot, align="CENTER", group=G, parent=P)
    # exhaust fan grille
    b.torus("FanRing", 0.030, 0.0022, (0.082, 0.1522, 0.049), M["steel_brushed"], rot=(pi / 2, 0, 0), group=G, parent=P, mseg=72, sseg=10)
    b.cyl("FanHole", 0.0285, 0.001, (0.082, 0.1512, 0.049), M["black_plastic"], axis="Y", vertices=64, group=G, parent=P)
    for i in range(7):
        z = 0.049 - 0.021 + i * 0.007
        ch = (0.0285 ** 2 - (z - 0.049) ** 2) ** 0.5
        b.box(f"FanBar{i}", (2 * ch, 0.0016, 0.0018), (0.082, 0.1535, z), M["steel_brushed"], group=G, parent=P, raw=True)
    b.box("FanSpoke", (0.0018, 0.0016, 0.058), (0.082, 0.1540, 0.049), M["steel_brushed"], group=G, parent=P, raw=True)
    b.text("LblExhaust", "EXHAUST", F_MED, 0.0042, (0.082, yt, 0.0125), M["etched"], rot=rot, align="CENTER", group=G, parent=P)
    # aeration and drain barbs
    for i, (x, nm) in enumerate(((-0.122, "AER"), (0.126, "DRAIN"))):
        b.cyl(f"Barb{i}Hex", 0.0070, 0.006, (x, 0.1535, 0.050), M["steel"], axis="Y", vertices=6, group=G, parent=P)
        b.cyl(f"Barb{i}", 0.0042, 0.018, (x, 0.163, 0.050), M["brass"], axis="Y", vertices=24, bevel=0.0006, group=G, parent=P)
        b.torus(f"Barb{i}Ridge", 0.0045, 0.0008, (x, 0.168, 0.050), M["brass"], rot=(pi / 2, 0, 0), group=G, parent=P, mseg=32, sseg=8)
        b.text(f"Lbl{nm}", nm, F_MED, 0.0042, (x, yt, 0.030), M["etched"], rot=rot, align="CENTER", group=G, parent=P)
    # short tube stubs on the barbs
    b.tube("AerStub", [(-0.122, 0.170, 0.050), (-0.138, 0.186, 0.040), (-0.160, 0.182, 0.018), (-0.172, 0.160, 0.008)], 0.0030, M["tube"], group=G, parent=P)
    b.tube("DrainStub", [(0.126, 0.170, 0.050), (0.142, 0.184, 0.038), (0.162, 0.176, 0.016), (0.172, 0.152, 0.007)], 0.0030, M["tube"], group=G, parent=P)
    b.text("RearTitle", "ALGAEPHYTE A-01  ·  REAR I/O  ·  12 V DC", F_MED, 0.0038, (0.0, yt, 0.0705), M["etched_dim"], rot=rot, align="CENTER", group=G, parent=P)


def build_internals(b, M):
    G, P = "internals", "InternalsGroup"
    b.empty("InternalsGroup")

    # electronics carrier tray (lifts out as one module in the exploded view)
    b.box("ElecTray", (0.262, 0.170, 0.004), (0.0, 0.010, 0.020), M["anodized_dark"], bevel=0.0015, group=G, parent=P)
    for i, (tx, ty) in enumerate(((-0.122, -0.066), (0.122, -0.066), (-0.122, 0.086), (0.122, 0.086))):
        b.cyl(f"TrayScrew{i}", 0.0035, 0.0018, (tx, ty, 0.0228), M["steel"], vertices=20, group=G, parent=P)
    # --- Raspberry Pi 5 on brass standoffs ---
    b.box("PiPCB", (0.086, 0.058, 0.0018), (-0.050, 0.045, 0.036), M["pcb_green"], bevel=0.0006, group=G, parent=P)
    for i, (dx, dy) in enumerate(((-0.077, 0.021), (-0.023, 0.021), (-0.077, 0.069), (-0.023, 0.069))):
        b.cyl(f"PiStandoff{i}", 0.0030, 0.016, (dx, dy, 0.027), M["brass"], vertices=16, group=G, parent=P)
    b.box("PiHeatsink", (0.034, 0.034, 0.006), (-0.048, 0.040, 0.041), M["anodized_dark"], bevel=0.001, group=G, parent=P)
    for i in range(7):
        b.box(f"PiFin{i}", (0.032, 0.0016, 0.013), (-0.048, 0.025 + i * 0.005, 0.050), M["anodized_dark"], group=G, parent=P, raw=True)
    b.box("PiEth", (0.018, 0.016, 0.011), (-0.081, 0.066, 0.043), M["steel"], bevel=0.0008, group=G, parent=P)
    b.box("PiUsbA", (0.015, 0.016, 0.008), (-0.058, 0.066, 0.041), M["steel"], bevel=0.0008, group=G, parent=P)
    b.box("PiUsbB", (0.015, 0.016, 0.008), (-0.040, 0.066, 0.041), M["steel"], bevel=0.0008, group=G, parent=P)
    b.box("PiGpio", (0.050, 0.005, 0.009), (-0.038, 0.070, 0.041), M["chip"], group=G, parent=P, raw=True)
    b.text("PiSilk", "ORR A-01  ·  CONTROLLER", F_MED, 0.0042, (-0.086, 0.038, 0.0371), M["chip_text"], rot=(0, 0, 0), group=G, parent=P)

    # --- MCP3008 sensor carrier ---
    b.box("AdcPCB", (0.076, 0.050, 0.0018), (0.052, 0.050, 0.036), M["pcb_green"], bevel=0.0006, group=G, parent=P)
    for i, (dx, dy) in enumerate(((0.020, 0.030), (0.084, 0.030), (0.020, 0.070), (0.084, 0.070))):
        b.cyl(f"AdcStandoff{i}", 0.0026, 0.016, (dx, dy, 0.027), M["brass"], vertices=16, group=G, parent=P)
    b.box("McpChip", (0.024, 0.010, 0.0055), (0.046, 0.058, 0.0395), M["chip"], bevel=0.0008, group=G, parent=P)
    for i in range(8):
        b.box(f"McpPin{i}", (0.0012, 0.004, 0.006), (0.0355 + i * 0.0030, 0.0645, 0.0392), M["steel"], group=G, parent=P, raw=True)
    for i, x in enumerate((0.026, 0.044, 0.062, 0.080)):
        b.box(f"AdcTerm{i}", (0.016, 0.011, 0.011), (x, 0.031, 0.0425), M["terminal_blue"], bevel=0.001, group=G, parent=P)
    b.box("AdcHeader", (0.014, 0.005, 0.008), (0.083, 0.058, 0.041), M["chip"], group=G, parent=P, raw=True)
    b.text("AdcSilk", "SENSE  ·  pH / OD / EC / DO", F_MED, 0.0038, (0.052, 0.067, 0.0371), M["chip_text"], rot=(0, 0, 0), align="CENTER", group=G, parent=P)

    # --- relay module ---
    b.box("RelayPCB", (0.054, 0.036, 0.0018), (0.098, -0.024, 0.034), M["pcb_blue"], bevel=0.0006, group=G, parent=P)
    b.box("RelayBlock", (0.024, 0.020, 0.017), (0.100, -0.020, 0.044), M["terminal_blue"], bevel=0.0015, group=G, parent=P)
    for i, x in enumerate((0.076, 0.092, 0.108)):
        b.box(f"RelayTerm{i}", (0.013, 0.010, 0.010), (x, -0.036, 0.040), M["terminal_green"], bevel=0.001, group=G, parent=P)
    b.box("RelayLed", (0.003, 0.002, 0.002), (0.118, -0.012, 0.0365), M["red_led"], group=G, parent=P, raw=True)
    b.text("RelaySilk", "ACTUATOR ENABLE", F_MED, 0.0034, (0.098, -0.011, 0.0352), M["chip_text"], rot=(0, 0, 0), align="CENTER", group=G, parent=P)

    # --- buck converter ---
    b.box("BuckPCB", (0.050, 0.032, 0.0018), (-0.100, -0.050, 0.032), M["pcb_green"], bevel=0.0006, group=G, parent=P)
    b.torus("BuckInductor", 0.0075, 0.0038, (-0.112, -0.054, 0.038), M["anodized_dark"], group=G, parent=P, mseg=40, sseg=10)
    b.cyl("BuckCap", 0.0060, 0.018, (-0.091, -0.046, 0.042), M["steel"], vertices=32, bevel=0.001, group=G, parent=P)
    b.box("BuckLed", (0.003, 0.002, 0.002), (-0.079, -0.050, 0.0345), M["emerald_led"], group=G, parent=P, raw=True)

    # --- 12 V diaphragm pump + pump head (aeration) ---
    b.cyl("DiaphragmPump", 0.023, 0.052, (0.040, -0.100, 0.046), M["anodized_dark"], axis="X", vertices=40, bevel=0.002, group=G, parent=P)
    b.cyl("DiaphragmCap", 0.019, 0.010, (0.070, -0.100, 0.046), M["steel_brushed"], axis="X", vertices=32, bevel=0.0015, group=G, parent=P)
    b.box("DiaphragmBracket", (0.050, 0.052, 0.004), (0.040, -0.100, 0.023), M["anodized_dark"], bevel=0.001, group=G, parent=P)
    b.cyl("DiaphragmBarbA", 0.0045, 0.014, (0.014, -0.100, 0.046), M["brass"], axis="X", vertices=20, group=G, parent=P)
    b.cyl("DiaphragmBarbB", 0.0045, 0.014, (0.011, -0.088, 0.056), M["brass"], axis="X", vertices=20, group=G, parent=P)

    # --- wiring looms ---
    b.tube("LoomRed", [(-0.060, -0.000, 0.040), (0.000, -0.030, 0.030), (0.060, -0.026, 0.032), (0.086, -0.026, 0.036)], 0.0013, M["wire_red"], group=G, parent=P)
    b.tube("LoomBlack", [(-0.054, -0.002, 0.038), (0.006, -0.036, 0.027), (0.062, -0.034, 0.029), (0.090, -0.038, 0.038)], 0.0013, M["wire_black"], group=G, parent=P)
    b.tube("LoomYellow", [(-0.020, 0.070, 0.038), (0.000, 0.086, 0.046), (0.028, 0.078, 0.044), (0.036, 0.062, 0.039)], 0.0011, M["wire_yellow"], group=G, parent=P)
    b.tube("LoomRibbon", [(-0.022, 0.0705, 0.043), (0.002, 0.082, 0.052), (0.030, 0.076, 0.047), (0.048, 0.064, 0.041)], 0.0036, M["ribbon"], group=G, parent=P)
    b.tube("LoomDisplay", [(-0.080, 0.016, 0.040), (-0.104, 0.000, 0.030), (-0.122, -0.060, 0.028), (-0.122, -0.120, 0.030), (-0.120, -0.140, 0.050)], 0.0016, M["wire_emerald"], group=G, parent=P)
    b.tube("LoomSensorA", [(0.016, 0.030, 0.044), (-0.005, 0.010, 0.030), (-0.030, 0.010, 0.028), (0.060, 0.092, 0.034), (0.080, 0.120, 0.050)], 0.0014, M["wire_black"], group=G, parent=P)
