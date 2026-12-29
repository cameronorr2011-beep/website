"""3D plate: Algaephyte PBR-1 photobioreactor hero, vertical crop (drop shot)."""
from __future__ import annotations

import math

import bpy
from mathutils import Vector
from s3d_common import *


def build(scene, ctx):
    # the PBR-1 .blend is opened by the harness; keep all its lights, materials and geometry
    scene.render.resolution_x = ctx["width"]
    scene.render.resolution_y = ctx["height"]
    scene.render.film_transparent = False
    cy = scene.cycles
    cy.samples = ctx["samples"]
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.03
    cy.use_denoising = True
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
        cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception as e:  # noqa
        log("denoise", e)
    cy.max_bounces = 6
    cy.glossy_bounces = 4
    cy.transmission_bounces = 6
    cy.transparent_max_bounces = 12
    cy.caustics_refractive = False
    cy.caustics_reflective = False
    scene.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "AgX - Base Contrast"):
        try:
            scene.view_settings.look = look
            break
        except Exception:
            pass
    scene.view_settings.exposure = 0.15

    # deepen the studio world behind the reactor
    world = scene.world
    if world:
        world.use_nodes = True
        for n in world.node_tree.nodes:
            if n.type == "BACKGROUND":
                n.inputs["Color"].default_value = (0.004, 0.022, 0.016, 1.0)
                n.inputs["Strength"].default_value = 0.75

    cam = scene.camera
    # vertical 9:16 framing: slightly wider lens than the 4:5 hero, low three-quarter angle
    cam.data.lens = 64.0
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 4.5
    cam.location = (0.92, -2.18, 1.34)
    tgt = Vector((-0.16, 0.0, 0.52))
    d = tgt - Vector(cam.location)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    # focus on the glass column
    cam.data.dof.focus_distance = (Vector((0.0, 0.0, 0.52)) - Vector(cam.location)).length

    # add a soft lime halo behind the unit and a few rising bokeh bubbles
    add_area("HaloBack", (0.2, 2.2, 1.0), (0.0, 0.0, 0.55), 170.0, (0.35, 1.0, 0.55), size=2.2)
    add_area("GoldEdge", (-2.0, 0.8, 1.2), (0.0, 0.0, 0.55), 75.0, (1.0, 0.70, 0.36), size=0.8)
    glass = principled("Bubble", (0.85, 0.98, 0.92, 1), rough=0.02, metal=0.0, **{"Transmission Weight": 1.0, "IOR": 1.33})
    glow, _ = emission_mat("Spore", (0.60, 1.0, 0.42), 3.5)
    import random
    rng = random.Random(8)
    for i in range(14):
        x = rng.uniform(0.35, 1.25); z = rng.uniform(0.15, 1.25); y = rng.uniform(0.1, 0.7)
        r = rng.uniform(0.012, 0.034)
        ob = add_sphere(f"Bubble{i}", r, (x, y, z), glass if i % 2 else glow, segs=16, rings=10)
        ob.visible_shadow = False

    scene.frame_set(1)
    scene.frame_start, scene.frame_end = 1, SHOT_FRAMES["reactor"]
    log("reactor built")
