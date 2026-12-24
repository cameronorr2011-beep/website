"""Build the Algaephyte PBR-1 24-second concept-film scene from the saved stills scene.

Usage:
  blender -b --python tools/blender/build_film_scene.py

Reads:
  assets/algaephyte-pbr/algaephyte-pbr-1.blend
  algaephyte/pbr/data/film/film-timeline-pbr1-v1.json   (Kaggle timeline notebook output)

Writes:
  assets/algaephyte-pbr/algaephyte-pbr-1-film.blend

Everything animated here comes from the timeline JSON (light core, studio dimming, cutaway window,
clock/frames) plus procedural camera poses, bubbles, rotors and ring-flash defined in this script.
The film is a synthetic visualisation of a research concept, not a built device.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
BASE_BLEND = ROOT / "assets" / "algaephyte-pbr" / "algaephyte-pbr-1.blend"
TIMELINE = ROOT / "algaephyte" / "pbr" / "data" / "film" / "film-timeline-pbr1-v1.json"
OUT_BLEND = ROOT / "assets" / "algaephyte-pbr" / "algaephyte-pbr-1-film.blend"


def clamp01(x: float) -> float:
    return max(0.0, min(1.0, float(x)))


def smooth(x: float) -> float:
    x = clamp01(x)
    return x * x * (3.0 - 2.0 * x)


def lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def mix3(a, b, u: float):
    return (lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u))


def rgba(c, a=1.0):
    return (float(c[0]), float(c[1]), float(c[2]), a)


def open_base():
    bpy.ops.wm.open_mainfile(filepath=str(BASE_BLEND))


def clear_animation():
    for coll in (bpy.data.objects, bpy.data.cameras, bpy.data.lights, bpy.data.materials,
                 bpy.data.worlds, bpy.data.meshes, bpy.data.curves):
        for block in coll:
            try:
                if block.animation_data:
                    block.animation_data_clear()
            except Exception:
                pass
    for mat in bpy.data.materials:
        nt = getattr(mat, "node_tree", None)
        if nt and nt.animation_data:
            nt.animation_data_clear()


def find_light(name):
    return bpy.data.objects.get(name)


def principled(mat_name):
    mat = bpy.data.materials.get(mat_name)
    if not mat or not mat.node_tree:
        raise KeyError(f"material {mat_name} missing")
    node = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not node:
        raise KeyError(f"Principled BSDF missing in {mat_name}")
    return mat, node


def emission_socket(node):
    for key in ("Emission Color", "Emission"):
        if key in node.inputs:
            return node.inputs[key]
    raise KeyError("no emission colour socket")


def camera_pose(t: float):
    """Return (az_deg, radius, height, target_z, lens_mm, shift_left_m, fstop) for film time t (s)."""
    if t < 8.0:
        # 01 Hero orbit: front three-quarter, swing around the process-tube side toward the rear-right.
        e = smooth(t / 8.0)
        az = lerp(24.0, 150.0, e)
        r = lerp(2.52, 2.36, e)
        h = lerp(1.30, 1.12, e)
        tz = lerp(0.455, 0.445, e)
        shift = lerp(0.24, 0.0, smooth((t - 2.8) / 3.2))
        lens = lerp(52.0, 54.5, e)
        fstop = 9.0
    elif t < 12.5:
        # 02 Cutaway: glass/liquid/diffuser hidden; front-left sweep across the exposed spine and sparger.
        e = smooth((t - 8.0) / 4.5)
        az = lerp(30.0, -16.0, e)
        r = lerp(2.56, 2.42, e)
        h = lerp(0.96, 0.92, e)
        tz = lerp(0.445, 0.435, e)
        shift = 0.0
        lens = lerp(51.0, 54.5, e)
        fstop = 8.5
    elif t < 20.0:
        # 03 Night shift: low front-left frame on the OLED base, pumps and bubbles, then rise toward front-right.
        e = smooth((t - 12.5) / 7.5)
        az = lerp(-28.0, 22.0, e)
        r = lerp(2.10, 2.44, e)
        h = lerp(0.66, 1.06, e)
        tz = lerp(0.350, 0.445, e)
        shift = 0.0
        lens = lerp(52.0, 56.0, e)
        fstop = 8.5
    else:
        # 04 Dawn return: cut to a wide dawn frame, then settle into the exact opening pose (loop).
        e = smooth((t - 20.0) / 4.0)
        az = lerp(44.0, 24.0, e)
        r = lerp(2.64, 2.52, e)
        h = lerp(1.00, 1.30, e)
        tz = lerp(0.460, 0.455, e)
        shift = lerp(0.0, 0.24, smooth((t - 21.2) / 2.8))
        lens = lerp(50.0, 52.0, e)
        fstop = 9.0
    return az, r, h, tz, lens, shift, fstop


def setup_camera(scene, frames):
    cam = bpy.data.objects["PBR1_Camera"]
    cam.name = "Film_Camera"
    for c in list(cam.constraints):
        cam.constraints.remove(c)
    target = bpy.data.objects.get("Film_Target")
    if target is None:
        target = bpy.data.objects.new("Film_Target", None)
        scene.collection.objects.link(target)
    target.empty_display_size = 0.08
    con = cam.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    cam.data.dof.use_dof = True
    cam.data.sensor_width = 36.0
    cam.data.dof.aperture_blades = 7
    for fr in frames:
        f = fr["frame"]
        t = fr["t_s"]
        az, r, h, tz, lens, shift, fstop = camera_pose(t)
        a = math.radians(az)
        pos = Vector((r * math.sin(a), -r * math.cos(a), h))
        right = Vector((math.cos(a), math.sin(a), 0.0))
        tgt = Vector((0.0, 0.0, tz)) - right * shift
        cam.location = pos
        target.location = tgt
        cam.data.lens = lens
        cam.data.dof.focus_distance = (pos - Vector((0.0, -0.02, tz))).length
        cam.data.dof.aperture_fstop = fstop
        cam.keyframe_insert("location", frame=f)
        target.keyframe_insert("location", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
        cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    return cam, target


def setup_cutaway(scene, frames):
    hide_names = ["Glass_Vessel", "Liquid_Culture", "Liquid_Meniscus", "Foam_Surface", "Core_Diffuser"]
    cut_objs = []
    for name in hide_names:
        obj = bpy.data.objects.get(name)
        if not obj:
            print("WARN cutaway object missing:", name)
            continue
        cut_objs.append(obj)
        for fr in frames:
            obj.hide_render = bool(fr["cutaway"])
            obj.keyframe_insert("hide_render", frame=fr["frame"])
        obj.hide_render = False
    # extra soft fill for the open cutaway (0 W outside the window)
    data = bpy.data.lights.new("Film_Cutaway_Fill", "AREA")
    data.shape = "RECTANGLE"
    data.size = 1.0
    data.size_y = 1.15
    data.color = (1.0, 0.89, 0.76)
    light = bpy.data.objects.new("Film_Cutaway_Fill", data)
    studio = bpy.data.collections.get("Studio") or scene.collection
    studio.objects.link(light)
    light.location = (-0.28, -1.72, 0.64)
    direction = Vector((0.0, 0.0, 0.42)) - light.location
    light.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    for fr in frames:
        data.energy = 82.0 if fr["cutaway"] else 0.0
        data.keyframe_insert("energy", frame=fr["frame"])
    data.energy = 0.0
    return cut_objs, light


def setup_studio_animation(scene, frames):
    names = ["Key_Softbox", "Fill_Strip", "Rim_Strip", "Top_Softbox", "Front_LowFill", "Glass_Card", "Back_Softbox"]
    lights = {n: find_light(n) for n in names if find_light(n)}
    for n, o in lights.items():
        if o is None:
            print("WARN studio light missing:", n)

    world = scene.world
    bg = world.node_tree.nodes.get("Background") if world and world.use_nodes else None

    cores = []
    for k in range(4):
        o = find_light(f"Core_Glow_{k}")
        if o:
            cores.append((o, o.data.energy if k == 0 else 0.0))
    # stored base energies from the source stills scene (10.0, 10.0, 8.0, 7.5)
    core_bases = [10.0, 10.0, 8.0, 7.5][: len(cores)]

    for fr in frames:
        f = fr["frame"]
        t = fr["t_s"]
        env = fr["envelope"]
        warm = fr["studio_warm"]
        g = fr["studio_gain"]
        cp = fr["core_power"]
        core_rgb = fr["core_rgb"]
        if max(core_rgb) < 1e-6:
            core_rgb = [1.0, 0.42, 0.18]

        # ----- studio softboxes: dim and cool at night, neutral by day, warmer on the ramps -----
        night_key = (0.56, 0.74, 1.0)
        day_key = (1.0, 0.92, 0.84)
        key_col = mix3(night_key, day_key, env)
        key_col = mix3(key_col, (1.0, 0.76, 0.52), warm * 0.55)
        settings = {
            "Key_Softbox": (420.0 * g * (1.0 + 0.08 * warm), key_col),
            "Fill_Strip": (130.0 * g, mix3(mix3((0.58, 0.76, 1.0), (1.0, 0.82, 0.64), env), (1.0, 0.72, 0.46), warm * 0.6)),
            "Rim_Strip": (560.0 * (0.55 + 0.45 * env), mix3(mix3((0.60, 0.80, 1.0), (0.80, 0.90, 1.0), env), (1.0, 0.82, 0.68), warm * 0.6)),
            "Top_Softbox": (200.0 * g, mix3((0.58, 0.77, 1.0), (0.92, 0.97, 1.0), env)),
            "Front_LowFill": (40.0 * g, mix3((0.62, 0.78, 1.0), (1.0, 0.86, 0.72), env)),
            "Glass_Card": (68.0 * g, mix3((0.66, 0.82, 1.0), (0.84, 0.94, 1.0), env)),
            "Back_Softbox": (265.0 * (0.50 + 0.50 * env), mix3((0.54, 0.78, 1.0), (0.80, 0.95, 0.92), env)),
        }
        for n, (energy, color) in settings.items():
            o = lights.get(n)
            if not o:
                continue
            o.data.energy = energy
            o.data.color = color
            o.data.keyframe_insert("energy", frame=f)
            o.data.keyframe_insert("color", frame=f)

        if bg:
            bg.inputs["Strength"].default_value = 0.58 * (0.45 + 0.55 * env)
            bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
            bg.inputs["Color"].default_value = rgba(mix3((0.055, 0.15, 0.22), (0.086, 0.208, 0.165), env))
            bg.inputs["Color"].keyframe_insert("default_value", frame=f)

        # ----- light core: 4 point lights + diffuser material -----
        for (o, _), base in zip(cores, core_bases):
            o.data.energy = base * (0.012 + 1.22 * (cp ** 1.08))
            o.data.color = (core_rgb[0], core_rgb[1], core_rgb[2])
            o.data.keyframe_insert("energy", frame=f)
            o.data.keyframe_insert("color", frame=f)

        _mat, diff = principled("Core_Diffuser")
        em = emission_socket(diff)
        em.default_value = rgba(core_rgb)
        em.keyframe_insert("default_value", frame=f)
        diff.inputs["Emission Strength"].default_value = 0.03 + 2.62 * (cp ** 1.05)
        diff.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)

        # LEDs visible in cutaway (strips): follow the day power and warm-shift
        _, led_w = principled("LED_WarmWhite")
        emw = emission_socket(led_w)
        emw.default_value = rgba(mix3((1.0, 0.62, 0.30), core_rgb, 0.45))
        emw.keyframe_insert("default_value", frame=f)
        led_w.inputs["Emission Strength"].default_value = 0.06 + 4.4 * cp
        led_w.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        _, led_r = principled("LED_660nm")
        emr = emission_socket(led_r)
        emr.default_value = rgba(mix3((1.0, 0.28, 0.10), core_rgb, 0.28))
        emr.keyframe_insert("default_value", frame=f)
        led_r.inputs["Emission Strength"].default_value = 0.05 + 3.2 * cp
        led_r.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)

        # status LED gentle breath (4 cycles / 24 s), camera ring flash near t = 6.4 s and gentle at 16.8 s
        _, st = principled("Status_Moss")
        st.inputs["Emission Strength"].default_value = 3.8 + 1.4 * math.sin(2.0 * math.pi * 4.0 * t / 24.0)
        st.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)

        _, ring = principled("Camera_RingLight")
        flash = math.exp(-((t - 6.4) / 0.22) ** 2) + 0.55 * math.exp(-((t - 16.8) / 0.26) ** 2)
        ring.inputs["Emission Strength"].default_value = 3.8 + 5.0 * flash
        ring.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)

        # bubbles and foam glow with the light programme
        _, bub = principled("Bubbles")
        bub.inputs["Emission Strength"].default_value = fr["bubble_glow"]
        bub.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        _, foam = principled("Foam")
        foam.inputs["Emission Strength"].default_value = 0.08 + 0.24 * env
        foam.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)


def setup_liquid_animation(frames):
    mat = bpy.data.materials["Culture_Liquid"]
    nt = mat.node_tree
    absorb = next(n for n in nt.nodes if n.type == "VOLUME_ABSORPTION")
    scatter = next(n for n in nt.nodes if n.type == "VOLUME_SCATTER")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    volume_link = out.inputs["Volume"].links[0].from_socket if out.inputs["Volume"].links else None
    glow = nt.nodes.get("Culture_Volume_Glow")
    if glow is None:
        glow = nt.nodes.new("ShaderNodeEmission")
        glow.name = "Culture_Volume_Glow"
        glow.inputs["Color"].default_value = (0.16, 0.46, 0.10, 1.0)
        add2 = nt.nodes.new("ShaderNodeAddShader")
        add2.name = "Culture_Volume_Add_Glow"
        if volume_link is not None:
            nt.links.new(volume_link, add2.inputs[0])
        nt.links.new(glow.outputs[0], add2.inputs[1])
        nt.links.new(add2.outputs[0], out.inputs["Volume"])
    for fr in frames:
        f = fr["frame"]
        ratio = fr["culture_density"] / 2.5
        absorb.inputs["Density"].default_value = 2.5 * ratio
        absorb.inputs["Density"].keyframe_insert("default_value", frame=f)
        scatter.inputs["Density"].default_value = 1.55 * ratio
        scatter.inputs["Density"].keyframe_insert("default_value", frame=f)
        env = fr["envelope"]
        glow.inputs["Strength"].default_value = 0.018 + 0.050 * env
        glow.inputs["Strength"].keyframe_insert("default_value", frame=f)


def setup_rotors(scene):
    """Spin the top fan, the side radiator fan and the four peristaltic pump heads (looping drivers)."""
    rig = bpy.data.collections.get("Film_Rig")
    if rig is None:
        rig = bpy.data.collections.new("Film_Rig")
        scene.collection.children.link(rig)

    def make_rotor(name, location, axis_index, cycles):
        e = bpy.data.objects.new(name, None)
        e.empty_display_size = 0.04
        rig.objects.link(e)
        e.location = location
        fc = e.driver_add("rotation_euler", axis_index)
        d = fc.driver
        d.type = "SCRIPTED"
        d.expression = f"6.283185307179586*{cycles}*(frame-1)/576.0"
        return e

    def attach(obj, rotor):
        bpy.context.view_layer.update()
        inv = rotor.matrix_world.inverted()
        obj.parent = rotor
        obj.matrix_parent_inverse = inv

    # Top axial fan: blades orbit the hub at (0, 0, 0.8545), axis Z.
    rotor_top = make_rotor("Film_Rotor_TopFan", (0.0, 0.0, 0.8545), 2, 14)
    for i in range(7):
        o = bpy.data.objects.get(f"Fan_TopBlade_{i}")
        if o:
            attach(o, rotor_top)

    # Side radiator fan: hub at (0.2055, 0.02, 0.064), axis X.
    rotor_side = make_rotor("Film_Rotor_SideFan", (0.2055, 0.02, 0.064), 0, 18)
    for i in range(7):
        o = bpy.data.objects.get(f"Fan_Blade_{i}")
        if o:
            attach(o, rotor_side)

    # Peristaltic pump rollers: spin around each hub's Y axis, slowly.
    for pname, cycles in (("Nutrient", 3), ("Acid", 2), ("Base", 2), ("Harvest", 2)):
        hub = bpy.data.objects.get(f"Pump_{pname}_Hub")
        if not hub:
            continue
        loc = hub.matrix_world.translation.copy()
        rotor = make_rotor(f"Film_Rotor_Pump_{pname}", loc, 1, cycles)
        for k in range(3):
            o = bpy.data.objects.get(f"Pump_{pname}_Roller{k}")
            if o:
                attach(o, rotor)


def setup_bubbles(scene, seed=20261223):
    """Replace the static bubble curtain with looping, driven bubbles (180 low-poly ico spheres)."""
    static_bub = bpy.data.objects.get("Bubble_Curtain")
    if static_bub:
        static_bub.hide_render = True

    coll = bpy.data.collections.get("Film_Bubbles")
    if coll is None:
        coll = bpy.data.collections.new("Film_Bubbles")
        scene.collection.children.link(coll)

    mesh = bpy.data.meshes.get("Film_Bubble_Mesh")
    if mesh is None:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(0.0, 0.0, -5.0))
        tmp = bpy.context.active_object
        mesh = tmp.data
        mesh.name = "Film_Bubble_Mesh"
        bpy.data.objects.remove(tmp, do_unlink=True)
        for p in mesh.polygons:
            p.use_smooth = True
        mat = bpy.data.materials.get("Bubbles")
        if mat:
            mesh.materials.append(mat)

    rng = random.Random(seed)
    n_bubbles = 180
    z0, span = 0.176, 0.432
    made = 0
    for i in range(n_bubbles):
        if rng.random() < 0.72:
            r0 = rng.uniform(0.039, 0.060)
            size = rng.uniform(0.00115, 0.0026)
        else:
            r0 = rng.uniform(0.064, 0.099)
            size = rng.uniform(0.0015, 0.0035)
        theta = rng.uniform(0.0, 2.0 * math.pi)
        phase = rng.random()
        cycles = rng.randint(6, 10)
        nw = rng.randint(4, 8)
        phw = rng.uniform(0.0, 2.0 * math.pi)
        wob = rng.uniform(0.0008, 0.0032)
        grow = rng.uniform(0.003, 0.009)
        obj = bpy.data.objects.new(f"Film_Bubble_{i:03d}", mesh)
        coll.objects.link(obj)
        k = cycles / 576.0
        u = f"(((frame-1)*{k:.8f}+{phase:.5f})%1.0)"
        wobble = f"({wob:.5f}*sin(6.283185307179586*{nw}*(frame-1)/576.0+{phw:.4f}))"
        x_expr = f"(({r0:.5f})+{grow:.5f}*{u}+{wobble})*{math.cos(theta):.6f}"
        y_expr = f"(({r0:.5f})+{grow:.5f}*{u}+{wobble})*{math.sin(theta):.6f}"
        z_expr = f"({z0:.4f})+{span:.4f}*{u}"
        s_expr = f"({size:.5f})*(1.0+0.25*{u})*(1.0 if {u}<0.955 else (1.0-{u})*22.2222)"
        for idx, expr in ((0, x_expr), (1, y_expr), (2, z_expr)):
            fc = obj.driver_add("location", idx)
            fc.driver.type = "SCRIPTED"
            fc.driver.expression = expr
        for idx in range(3):
            fc = obj.driver_add("scale", idx)
            fc.driver.type = "SCRIPTED"
            fc.driver.expression = s_expr
        made += 1
    print("Film bubbles created:", made)
    return coll


def setup_render(scene, frames):
    scene.render.fps = 24
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = len(frames)
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 36
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception as exc:
        print("Denoiser note:", exc)
    scene.cycles.max_bounces = 8
    scene.cycles.transmission_bounces = 8
    scene.cycles.glossy_bounces = 4
    scene.cycles.diffuse_bounces = 3
    scene.cycles.volume_bounces = 2
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.sample_clamp_indirect = 10.0
    scene.cycles.filter_width = 1.5
    scene.render.use_persistent_data = True
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 20
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.25
    scene.use_nodes = True  # keep the saved glare compositor if present


def verify(scene):
    print("=== FILM SCENE VERIFY ===")
    print("frames", scene.frame_start, "..", scene.frame_end, "fps", scene.render.fps, "res", scene.render.resolution_x, scene.render.resolution_y)
    for f in (1, 100, 192, 193, 250, 300, 301, 400, 480, 576):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        cam = bpy.data.objects["Film_Camera"]
        tgt = bpy.data.objects["Film_Target"]
        glass = bpy.data.objects["Glass_Vessel"]
        diff = principled("Core_Diffuser")[1]
        b0 = bpy.data.objects.get("Film_Bubble_000")
        ring = principled("Camera_RingLight")[1]
        print(
            f"f={f:3d} cam=({cam.location.x:+.2f},{cam.location.y:+.2f},{cam.location.z:.2f}) lens={cam.data.lens:.1f} "
            f"tgt=({tgt.location.x:+.2f},{tgt.location.z:.2f}) glass_hidden={glass.hide_render} "
            f"core_emit={diff.inputs['Emission Strength'].default_value:.2f} ring={ring.inputs['Emission Strength'].default_value:.2f} "
            f"bub0=({b0.location.x:+.3f},{b0.location.y:+.3f},{b0.location.z:.3f}) s={b0.scale.x:.4f}"
        )
    scene.frame_set(1)


def main():
    open_base()
    tl = json.loads(TIMELINE.read_text(encoding="utf-8"))
    frames = tl["frames"]
    scene = bpy.context.scene
    clear_animation()
    setup_render(scene, frames)
    setup_camera(scene, frames)
    setup_cutaway(scene, frames)
    setup_studio_animation(scene, frames)
    setup_liquid_animation(frames)
    setup_rotors(scene)
    setup_bubbles(scene)
    verify(scene)
    scene.frame_set(1)
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print("Saved film scene:", OUT_BLEND, f"({OUT_BLEND.stat().st_size / 1048576:.1f} MB)")


if __name__ == "__main__":
    main()
