"""Recompute anatomy/exploded hotspot JSON from anchors without rendering.

Usage: blender -b -P write_hotspots.py
"""
import json
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import a01_build


def dump(b, scene, cams, name, camname, exploded, anchors):
    a01_build.set_exploded(b, exploded)
    scene.camera = cams[camname]
    bpy.context.view_layer.update()
    data = {}
    for k, v in anchors.items():
        co = world_to_camera_view(scene, cams[camname], Vector(v["p"]))
        data[str(k)] = {"x": round(co.x * 100, 2), "y": round((1.0 - co.y) * 100, 2), "name": v["name"]}
    (HERE / f"{name}-hotspots.json").write_text(json.dumps(data, indent=1) + "\n")
    print(name.upper(), json.dumps(data))


def main():
    b, M, cams, scene = a01_build.build_all()
    dump(b, scene, cams, "anatomy", "anatomy", False, a01_build.ANATOMY_ANCHORS)
    dump(b, scene, cams, "exploded", "exploded", True, a01_build.EXPLODED_ANCHORS)


if __name__ == "__main__":
    main()
