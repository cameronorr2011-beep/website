"""3D plate: deep-green spirulina powder in a dark dish with a wooden spoon (use section)."""
from __future__ import annotations

import math
import random

import bpy
from s3d_common import *


def build(scene, ctx):
    setup_cycles(scene, ctx["width"], ctx["height"], ctx["samples"], ctx["device"])
    make_world(scene, bg_color=(0.0018, 0.006, 0.0042), bg_strength=0.35)
    scene.view_settings.exposure = -0.15

    floor = noise_material("Floor", (0.003, 0.008, 0.006), (0.008, 0.018, 0.012), scale=1.5, rough=0.16, bump=0.0, coat=0.4, metal=0.25)
    add_plane("Floor", (40, 40), (0, 0, 0), floor)
    # backdrop wall far behind for a subtle green halo
    wall = principled("BackWall", (0.0025, 0.008, 0.0055, 1), rough=0.88, metal=0.0)
    add_plane("BackWall", (30, 24), (0, 5.5, 5.5), wall, rot=(math.radians(90), 0, 0))

    # dark stoneware dish
    dish = principled("Dish", (0.020, 0.026, 0.023, 1), rough=0.38, metal=0.0,
                      **{"Coat Weight": 0.35, "Coat Roughness": 0.12})
    add_cyl("Dish", 1.30, 0.12, (0, 0, 0.085), dish, verts=96, bevel=0.045)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.27, minor_radius=0.055, major_segments=96, minor_segments=20, location=(0, 0, 0.145))
    rim = bpy.context.object; rim.name = "DishRim"; rim.data.materials.append(dish)
    for p in rim.data.polygons:
        p.use_smooth = True
    add_cyl("DishFoot", 0.72, 0.05, (0, 0, 0.022), dish, verts=64, bevel=0.02)

    # powder mound (displaced high-res sphere, noise material with fine granular bump)
    powder = noise_material("Powder", (0.0012, 0.016, 0.0030), (0.006, 0.092, 0.016), scale=4.5, rough=0.96, bump=0.0,
                            detail=8.0, emission=(0.002, 0.012, 0.003), emission_strength=0.04)
    nt = powder.node_tree
    b = nt.nodes["Principled BSDF"]
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = 0.45
        b.inputs["Sheen Roughness"].default_value = 0.5
    # fine grain bump layered over the colour ramp
    tc = nt.nodes.new("ShaderNodeTexCoord")
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 70.0
    fine.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], fine.inputs["Vector"])
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.55
    bn.inputs["Distance"].default_value = 0.018
    nt.links.new(fine.outputs["Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.92, location=(0.02, 0.02, 0.14), segments=96, ring_count=48)
    mound = bpy.context.object; mound.name = "PowderMound"
    mound.scale = (1.04, 0.98, 0.50)
    for p in mound.data.polygons:
        p.use_smooth = True
    mound.data.materials.append(powder)
    tex = bpy.data.textures.new("PowderDisp", "CLOUDS")
    tex.noise_scale = 0.42
    tex.noise_depth = 3
    dm = mound.modifiers.new("Displace", "DISPLACE")
    dm.texture = tex
    dm.strength = 0.26
    dm.mid_level = 0.5
    sm = mound.modifiers.new("Subsurf", "SUBSURF")
    sm.levels = 1; sm.render_levels = 1
    # ridge / swirl peak at the top for a natural piled look

    # scattered crumbs and clumps on the dish and floor
    rng = random.Random(21)
    for i in range(46):
        a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(0.35, 1.16)
        z = 0.16 + 0.22 * max(0.0, 1.0 - rr / 0.95)
        r = rng.uniform(0.016, 0.052)
        ob = add_sphere(f"Crumb{i}", r, (0.02 + rr * math.cos(a), 0.02 + rr * math.sin(a) * 0.9, z + r * 0.35),
                        powder, scale=(1.0, rng.uniform(0.75, 1.2), rng.uniform(0.55, 0.9)), segs=10, rings=7)
        ob.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
    for i in range(28):
        a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(1.45, 1.95)
        r = rng.uniform(0.008, 0.024)
        add_sphere(f"Spill{i}", r, (rr * math.cos(a), rr * math.sin(a) * 0.85 - 0.25, r * 0.55), powder, segs=8, rings=6)

    # wooden spoon resting in the powder, handle up to the right
    wood = noise_material("Wood", (0.095, 0.042, 0.018), (0.30, 0.16, 0.075), scale=4.0, rough=0.42, bump=0.18, coat=0.25)
    # tapered handle from the bowl up to the right
    from mathutils import Vector
    p0 = Vector((0.44, 0.08, 0.72)); p1 = Vector((1.12, 0.48, 1.46))
    d = p1 - p0
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.062, radius2=0.040, depth=d.length, location=(p0 + p1) / 2)
    handle = bpy.context.object; handle.name = "SpoonHandle"
    handle.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    handle.data.materials.append(wood)
    for p in handle.data.polygons:
        p.use_smooth = True
    sb = handle.modifiers.new("Bevel", "BEVEL"); sb.width = 0.024; sb.segments = 3
    # spoon bowl: flattened ellipsoid, tilted into the powder
    bb = add_sphere("SpoonBowl", 0.28, (0.25, -0.06, 0.60), wood, scale=(0.90, 1.28, 0.16), segs=40, rings=20)
    bb.rotation_euler = d.to_track_quat("Y", "Z").to_euler()

    # small glass vial of water standing behind left for a clean highlight
    glass = principled("VialGlass", (0.92, 0.98, 0.95, 1), rough=0.02, metal=0.0, **{"Transmission Weight": 1.0, "IOR": 1.34, "Coat Weight": 0.6})
    add_cyl("Vial", 0.14, 0.72, (-1.15, 0.85, 0.44), glass, verts=32, bevel=0.03)
    add_cyl("VialCap", 0.15, 0.08, (-1.15, 0.85, 0.82), principled("Cap", (0.45, 0.34, 0.16, 1), rough=0.3, metal=0.8), verts=32, bevel=0.02)

    # floating dust for atmosphere and bokeh
    speck, _ = emission_mat("DustLime", (0.55, 1.0, 0.42), 2.2)
    gold, _ = emission_mat("DustGold", (1.0, 0.70, 0.35), 1.8)
    for i in range(42):
        x = rng.uniform(-2.2, 2.2); z = rng.uniform(0.25, 2.9); y = rng.uniform(-0.6, 2.6)
        ob = add_sphere(f"Dust{i}", rng.uniform(0.006, 0.016), (x, y, z), gold if i % 4 == 0 else speck, segs=6, rings=4)
        ob.visible_shadow = False

    # lighting: warm key, strong lime rim, gold kicker, soft cool fill
    add_area("Key", (-2.7, -2.2, 3.8), (0.1, 0.0, 0.35), 360.0, (1.0, 0.82, 0.62), size=2.6)
    add_area("RimLime", (2.7, 1.7, 2.3), (0.15, 0.0, 0.45), 520.0, (0.48, 1.0, 0.38), size=1.6)
    add_area("GoldKick", (-2.4, 1.8, 1.5), (-0.1, 0.0, 0.4), 280.0, (1.0, 0.66, 0.32), size=1.2)
    add_area("FillFront", (1.8, -3.6, 1.3), (0.0, 0.0, 0.45), 55.0, (0.70, 0.88, 1.0), size=2.4)
    add_spot("TopSpot", (0.0, -0.8, 5.2), (0.0, 0.0, 0.35), 420.0, (1.0, 0.93, 0.82), size=math.radians(46), blend=0.65, radius=0.5)
    # green halo on the backdrop
    add_glow_back = add_area("BackHalo", (0.0, 4.9, 1.4), (0.0, 5.45, 1.25), 95.0, (0.22, 1.0, 0.42), size=2.2)
    add_volume(scene, "Haze", (14, 12, 8), (0, 2.0, 2.2), 0.0035, color=(0.55, 0.95, 0.68), anisotropy=0.4)

    make_camera(scene, lens=64, fstop=5.0, focus_point=(0.05, -0.05, 0.46),
                loc=(0.0, -4.85, 3.20), target=(0.0, 0.05, 0.52))
    scene.frame_start, scene.frame_end = 1, SHOT_FRAMES["powder"]
    scene.frame_set(1)
    log("powder built")
