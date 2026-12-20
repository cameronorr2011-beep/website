"""Assemble the full Algaephyte A-01 Blender scene."""
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from math import radians
from a01_lib import Builder, build_materials
import a01_parts_base
import a01_parts_vessel
import a01_parts_misc
import a01_studio

EMPTY_NAMES = ["VesselGroup", "LidGroup", "LightLGroup", "LightRGroup"]

EXPLODE = {
    "LidGroup": (0.0, 0.0, 0.33),
    "VesselGroup": (0.0, 0.0, 0.14),
    "LightLGroup": (-0.16, 0.0, 0.025),
    "LightRGroup": (0.16, 0.0, 0.025),
    "BottleGroup": (0.0, 0.0, 0.05),
}

# World-space anchors for the clickable hotspots (projected to 2-D by the renderer).
ANATOMY_ANCHORS = {
    "vessel": {"name": "Borosilicate vessel", "p": (0.010, -0.088, 0.205)},
    "lights": {"name": "Light columns", "p": (0.133, 0.030, 0.300)},
    "lid": {"name": "Stainless lid and probes", "p": (0.032, -0.082, 0.372)},
    "imager": {"name": "Downward imager", "p": (0.0, 0.0, 0.404)},
    "pump": {"name": "Peristaltic pump", "p": (0.100, -0.147, 0.115)},
    "panel": {"name": "Front control panel", "p": (-0.120, -0.154, 0.045)},
    "base": {"name": "Anodised base", "p": (0.142, -0.140, 0.022)},
}

EXPLODED_ANCHORS = {
    1: {"name": "Lid, probes and cables", "p": (-0.040, -0.078, 0.369 + 0.33)},
    2: {"name": "Downward imager pod", "p": (0.0, 0.0, 0.404 + 0.33)},
    3: {"name": "Glass vessel and culture", "p": (-0.020, -0.088, 0.200 + 0.14)},
    4: {"name": "Light column (right)", "p": (0.121 + 0.16, 0.0334, 0.260 + 0.025)},
    5: {"name": "Peristaltic pump", "p": (0.100, -0.146, 0.115)},
    6: {"name": "Controller, ADC and relay", "p": (0.050, 0.045, 0.060 + 0.072)},
    7: {"name": "Anodised base shell", "p": (-0.132, -0.132, 0.045)},
}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    return scene


def set_exploded(b, on):
    """Toggle exploded presentation: internals shown, deck hidden, groups separated."""
    b.hide_group("internals", not on)
    b.hide_group("deck", on)
    b.hide_group("cables", on)
    for name, delta in EXPLODE.items():
        b.empties[name].location = delta if on else (0.0, 0.0, 0.0)
    # in the exploded view the electronics tray lifts clear of the base rim
    b.empties["InternalsGroup"].location = (0.0, 0.0, 0.072) if on else (0.0, 0.0, 0.0)


def build_all():
    scene = reset_scene()
    M = build_materials()
    b = Builder()
    for name in EMPTY_NAMES:
        b.empty(name)
    # flank the vessel toward the front so both diffusers catch the camera
    b.empties["LightLGroup"].rotation_euler = (0.0, 0.0, radians(-14))
    b.empties["LightRGroup"].rotation_euler = (0.0, 0.0, radians(14))
    a01_parts_base.build_base(b, M)
    a01_parts_vessel.build_vessel(b, M)
    a01_parts_vessel.build_lid(b, M)
    a01_parts_vessel.build_columns(b, M)
    a01_parts_misc.build_pump(b, M)
    a01_parts_misc.build_bottle(b, M)
    a01_parts_misc.build_rear(b, M)
    a01_parts_misc.build_internals(b, M)
    a01_studio.build_studio(b, M)
    cams = a01_studio.build_cameras()
    set_exploded(b, False)
    scene.camera = cams["hero"]
    a01_studio.configure_render(scene, 1600, 1200, 48)
    return b, M, cams, scene


if __name__ == "__main__":
    b, M, cams, scene = build_all()
    out = Path(sys.argv[-1]) if sys.argv[-1].endswith(".blend") else HERE / "algaephyte_a01.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    print("saved", out, "objects:", len(bpy.data.objects))
