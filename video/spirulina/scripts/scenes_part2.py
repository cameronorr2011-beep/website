#!/usr/bin/env python3
"""Scenes part 2: build, drop (reactor + montage), ask (powder), harvest, prelogo, logo."""
from __future__ import annotations

from film_common import *
from PIL import ImageChops


def roll(im: Image.Image, dx: float, dy: float) -> Image.Image:
    return ImageChops.offset(im, int(round(dx)), int(round(dy)))


# =========================================================================== F. BUILD (32.00-36.60)
def scene_build(t, f):
    lt = t - 32.00
    shake = (0.4 + 1.0 * prog(t, 32.0, 36.4)) * (0.35 + 0.65 * prog(t, 34.7, 36.3))

    if t < 32.85:
        # ---- c1: A LIVING CROP.
        im = radial_bg((W, H), (20, 60, 34), (5, 12, 9), 0.5, 0.4, 1.15).convert("RGBA")
        add_glow(im, 540, 700, 780, GREEN, 0.42, 2.2)
        add_glow(im, 880, 1500, 560, LIME, 0.20, 2.4)
        speed_lines(im, 540, 760, t, (190, 255, 170), 40, 0.22, 420, seed=5)
        p = prog(t, 32.0, 32.85)
        card = photo_card("spirulina-farm.jpg", 840, 42, 115, 50, 28)
        put(im, card, 540, lerp(1160, 1080, eo5(clamp(p * 2.2))), "mm", alpha=clamp(p * 6), scale=lerp(1.34, 1.02, eo5(clamp(p * 1.8))) * 0.82, angle=-3.2 + 0.9 * p)
        s1 = fit_size("A LIVING CROP.", "anton", 966, 204, 2)
        slam(im, "A LIVING CROP.", "anton", s1, (248, 250, 246), 540, 356, t, 32.03, tracking=2, rot=-1.5,
             shadow=dict(blur=22, off=(0, 12), opacity=0.8), from_scale=1.6)
        tw = text_w("A LIVING CROP.", "anton", s1, 2)
        highlight_bar(im, 540 - tw / 2, 356 + int(s1 * 0.5), int(tw) + 10, 16, LIME, prog(t, 32.08, 32.36))
        overlay(im, (255, 255, 255), 0.85 * (1 - eo3(prog(t, 32.0, 32.16))))
        return roll(im, shake * 5 * math.sin(t * 90), shake * 5 * math.cos(t * 77)), 4.6, 0.6

    if t < 33.475:
        # ---- c2: LIGHT.
        tt = t - 32.85
        p = clamp(tt / 0.625)
        im = bg_light(t, 0)
        put_ring(im, 540, 760, int(lerp(300, 1000, eo3(p))), 16, LIME, alpha=0.7 * (1 - p))
        ph = plate_card("pond", 310, 38, 100, 46, 26, border=5, border_color=(248, 251, 245))
        put(im, ph, lerp(820, 780, eo3(p)), 1260 + 30 * (1 - eo3(clamp(p * 1.6))), "mm", alpha=clamp(tt * 14), scale=lerp(0.8, 1.0, eo3(clamp(p * 2))), angle=8 - 5 * p)
        slam(im, "LIGHT.", "anton", 340, GREEN, 540, 660, t, 32.875, tracking=1, rot=-2.0,
             shadow=dict(blur=24, off=(0, 14), opacity=0.28, color=(16, 66, 42)), from_scale=1.7)
        if tt >= 0.1:
            put_pill_text(im, "THE ONLY FOOD IT NEEDS", "bar_b", 42, (248, 250, 246), INK, 540, 880, alpha=clamp(prog(tt, 0.1, 0.22)), tracking=4, pad_x=28, pad_y=12,
                          scale=lerp(0.7, 1.0, clamp(pop(tt, 0.1, 0.25, 2.0))))
        overlay(im, (255, 255, 255), 0.8 * (1 - eo3(clamp(tt / 0.1))))
        return im, 2.6, 0.26

    if t < 34.10:
        # ---- c3: WARM WATER.
        tt = t - 33.475
        p = clamp(tt / 0.625)
        im = bg_dark(t, 0.36, 0.16)
        overlay(im, INK, 0.7 * (1 - eo3(clamp(tt / 0.1))))
        speed_lines(im, 540, 1000, t, LIME, 36, 0.2, 360, seed=8)
        card = feature_card("warm", "Warm water", "30\u201337 \u00b0C for a healthy culture", 680, bg=(248, 251, 245), sub_fg=(62, 92, 74))
        put(im, card, 540, lerp(1010, 1040, eo3(p)), "mm", alpha=clamp(tt * 12), scale=lerp(1.0, 0.86, eo3(clamp(tt / 0.24))), angle=-5 + 4 * p)
        s = fit_size("WARM WATER.", "anton", 966, 196, 1)
        ww = text_w("WARM WATER.", "anton", s, 1)
        highlight_bar(im, 540 - ww / 2 - 6, 300, int(ww) + 16, int(s * 0.96), GOLD, prog(tt, 0.03, 0.24), radius=int(s * 0.14))
        slam(im, "WARM WATER.", "anton", s, INK if tt > 0.215 else (248, 250, 246), 540, 300, t, 33.49, tracking=1, rot=0, from_scale=1.5,
             shadow=dict(blur=16, off=(0, 8), opacity=0.28 if tt > 0.215 else 0.8, color=(0, 0, 0)))
        return im, 4.4, 0.6

    if t < 34.725:
        # ---- c4: MIX. OXYGEN. NUTRIENTS.
        tt = t - 34.10
        p = clamp(tt / 0.625)
        im = radial_bg((W, H), (18, 44, 26), (5, 10, 8), 0.5, 0.45, 1.1).convert("RGBA")
        add_glow(im, 540, 900, 720, GREEN, 0.35, 2.2)
        overlay(im, INK, 0.7 * (1 - eo3(clamp(tt / 0.08))))
        speed_lines(im, 540, 960, t, (210, 255, 190), 42, 0.24, 400, seed=12)
        # three mini cards fanning in
        c1 = feature_card("bubbles", "Mixing", "Paddle wheels keep it moving", 560, bg=(248, 251, 245), sub_fg=(62, 92, 74))
        c2 = feature_card("helix", "Oxygen", "Carbon in \u00b7 oxygen out", 560, bg=(248, 251, 245), sub_fg=(62, 92, 74))
        c3 = feature_card("drop", "Nutrients", "Bicarbonate \u00b7 nitrate \u00b7 minerals", 540, bg=(248, 251, 245), sub_fg=(62, 92, 74))
        e1 = eo5(prog(tt, 0.0, 0.26)); e2 = eo5(prog(tt, 0.07, 0.33)); e3 = eo5(prog(tt, 0.14, 0.42))
        put(im, c1, lerp(300, 360, e1), lerp(1420, 720, e1), "mm", alpha=clamp(prog(tt, 0.0, 0.06)), scale=lerp(1.05, 0.82, e1), angle=-8 + 3 * p)
        put(im, c2, lerp(800, 712, e2), lerp(1480, 930, e2), "mm", alpha=clamp(prog(tt, 0.07, 0.13)), scale=lerp(1.05, 0.82, e2), angle=8 - 4 * p)
        put(im, c3, 600, lerp(1560, 1250, e3), "mm", alpha=clamp(prog(tt, 0.14, 0.2)), scale=lerp(0.72, 0.82, e3), angle=4)
        s = 150
        pop_line(im, ["MIX."], [34.115], "anton", 168, GOLD, 62, 212, tracking=2, t=t, shadow=dict(blur=20, off=(0, 10), opacity=0.75), from_scale=1.45)
        pop_line(im, ["OXYGEN."], [34.24], "anton", 168, (248, 250, 246), 62, 366, tracking=2, t=t, shadow=dict(blur=20, off=(0, 10), opacity=0.75), from_scale=1.45)
        pop_line(im, ["NUTRIENTS."], [34.40], "anton", 150, LIME, 62, 516, tracking=2, t=t, shadow=dict(blur=20, off=(0, 10), opacity=0.75), from_scale=1.45)
        return im, 4.4, 0.6

    if t < 35.35:
        # ---- c5: HARVEST. (callback)
        tt = t - 34.725
        p = clamp(tt / 0.625)
        im = bg_light(t, 1)
        add_glow(im, 300, 520, 520, GOLD, 0.22, 2.4)
        add_glow(im, 840, 1400, 520, GREEN, 0.16, 2.4)
        overlay(im, (250, 252, 246), 0.75 * (1 - eo3(clamp(tt / 0.08))))
        card = photo_card("pbr-4000-igv.jpg", 780, 40, 112, 48, 28)
        put(im, card, 540, lerp(1170, 1090, eo3(clamp(p * 1.9))), "mm", alpha=clamp(tt * 12), scale=lerp(1.2, 0.94, eo3(clamp(tt / 0.26))), angle=-2.6 + 0.8 * p)
        s = fit_size("HARVEST.", "anton", 966, 240, 2)
        slam(im, "HARVEST.", "anton", s, GREEN_DK, 540, 300, t, 34.74, tracking=2, rot=-1.4, from_scale=1.55,
             shadow=dict(blur=18, off=(0, 9), opacity=0.24, color=(16, 66, 42)))
        tw = text_w("HARVEST.", "anton", s, 2)
        highlight_bar(im, 540 - tw / 2, 300 + int(s * 0.5), int(tw) + 12, 16, GOLD, prog(tt, 0.05, 0.28))
        return im, 4.6, 0.62

    if t < BURST_START:
        # ---- c6: DRY. MILL. POWDER.
        tt = t - 35.35
        p = clamp(tt / 0.55)
        im = bg_dark(t, 0.4, 0.18)
        overlay(im, INK, 0.65 * (1 - eo3(clamp(tt / 0.08))))
        speed_lines(im, 420, 760, t, LIME, 44, 0.3, 380, seed=17)
        ring_burst(im, 380, 760, t, 35.36, color=LIME, d0=160, d1=1300, life=0.5, width=16, alpha=0.8)
        pc = plate_card("powder", 300, 36, 100, 46, 26, border=4, border_color=(246, 249, 242), crop=(0, 190, 1080, 1780))
        put(im, pc, 830, 1290, "mm", alpha=clamp(tt * 12), scale=lerp(0.78, 0.98, clamp(pop(tt, 0.0, 0.35, 2.0))) * 0.92, angle=7 - 2 * p)
        s = fit_size("POWDER.", "anton", 930, 230, 2)
        slam(im, "DRY. MILL.", "anton", 138, (238, 255, 222), 540, 340, t, 35.36, tracking=2, rot=-1.5, shadow=dict(blur=20, off=(0, 10), opacity=0.8), from_scale=1.5)
        slam(im, "POWDER.", "anton", s, (176, 255, 104), 540, 572, t, 35.42, tracking=2, rot=-1.5,
             shadow=dict(blur=24, off=(0, 12), opacity=0.85, color=(10, 30, 0)), from_scale=1.62)
        highlight_bar(im, 540 - text_w("POWDER.", "anton", s, 2) / 2, 572 + int(s * 0.5), int(text_w("POWDER.", "anton", s, 2)) + 20, 18, LIME, prog(tt, 0.08, 0.3))
        return im, 4.6, 0.64

    # ---- c7: six rapid words, then blackout before the drop
    words = [("LIGHT", (246, 249, 242), (12, 22, 16), "dark"), ("CARBON", GREEN_DK, (246, 249, 242), "cream"), ("MIXING", (246, 249, 242), (62, 150, 86), "green"),
             ("WARMTH", INK, GOLD, "gold"), ("GROWTH", INK, LIME, "lime"), ("HARVEST", (246, 249, 242), (16, 66, 42), "deep")]
    k = int(clamp((t - BURST_START) / BURST_SLICE, 0, 5.999))
    tt = (t - BURST_START) - k * BURST_SLICE
    word, fg, bg, style = words[k]
    if style == "cream":
        im = radial_bg((W, H), (252, 254, 248), (226, 238, 222), 0.5, 0.5, 1.15).convert("RGBA")
    elif style == "green":
        im = radial_bg((W, H), (110, 190, 124), (46, 122, 62), 0.5, 0.5, 1.2).convert("RGBA")
    elif style == "gold":
        im = radial_bg((W, H), (248, 206, 136), (182, 122, 50), 0.5, 0.5, 1.2).convert("RGBA")
    elif style == "lime":
        im = radial_bg((W, H), (176, 255, 128), (92, 174, 66), 0.5, 0.5, 1.2).convert("RGBA")
    elif style == "deep":
        im = radial_bg((W, H), (30, 96, 58), (8, 26, 18), 0.5, 0.5, 1.2).convert("RGBA")
    else:
        im = radial_bg((W, H), (18, 30, 26), (5, 8, 8), 0.5, 0.5, 1.15).convert("RGBA")
        add_glow(im, 540, 900, 720, GREEN, 0.3, 2.3)
    light_bg = style in ("cream", "gold", "lime")
    speed_lines(im, 540, 920, t, (16, 66, 42) if style == "cream" else ((255, 255, 255) if not light_bg else (255, 250, 236)), 52, 0.32, 340, seed=20 + k)
    s = fit_size(word, "anton", 850, 250, 2)
    ang = [-2.0, 1.6, -1.2, 2.0, -1.6, 1.4][k]
    shd = dict(blur=20, off=(0, 12), opacity=0.70 if style == "dark" else (0.20 if light_bg else 0.75), color=(0, 0, 0) if style == "dark" else ((40, 84, 52) if style == "cream" else (0, 0, 0)))
    slam(im, word, "anton", s, fg, 540, 905 + [0, -30, 20, -10, 30, 0][k], t, BURST_START + k * BURST_SLICE, tracking=2, rot=ang,
         shadow=shd, from_scale=1.26, in_dur=0.12, fade=16.0)
    overlay(im, (255, 255, 255), 0.32 * (1 - eo3(clamp(tt / 0.035))))
    for i in range(6):
        on = i <= k
        col = (24, 48, 34) if light_bg else (fg if style in ("dark", "deep") else (110, 210, 130))
        put_pill(im, 540 + (i - 2.5) * 44, 1740, 28 if on else 24, 12, col, alpha=(0.95 if on else 0.32) if light_bg else (0.95 if on else 0.38))
    n = im
    if t > BLACKOUT_START:
        bk = eio(prog(t, BLACKOUT_START, BLACKOUT_END))
        overlay(n, (0, 0, 0), bk)
        if bk > 0.45:
            pulse_a = 0.55 + 0.45 * math.sin((t - BLACKOUT_START) * 60)
            add_glow(n, 540, 960, 170, LIME, 0.7 * pulse_a * bk, 2.2)
            add_glow(n, 540, 960, 54, (255, 255, 255), 0.9 * bk, 1.6)
    return roll(n, shake * 14 * math.sin(t * 80), shake * 14 * math.cos(t * 67)), 4.8, 0.62


# =========================================================================== G. DROP (36.60-45.40)
_DROP_WORDS = [
    ("LIGHT.", (246, 249, 242), 244, 396, -2.0, LIME, "sun"),
    ("CARBON.", GOLD, 288, 384, 1.6, GOLD, "drop"),
    ("MIXING.", (246, 249, 242), 218, 396, -1.0, GREEN_BR, "bubbles"),
    ("WARMTH.", (246, 249, 242), 282, 384, 2.0, LIME, "warm"),
    ("GROWTH.", (246, 249, 242), 250, 396, -1.6, GREEN_BR, "leaf"),
    ("HARVEST.", GOLD, 250, 390, 1.6, LIME, "mesh"),
    ("SPIRULINA.", LIME, 268, 386, 0.0, LIME, "helix"),
]


def drop_plate_part(t, f):
    lt = t - 36.60
    hit = math.exp(-lt * 6.5) if lt < 0.9 else 0.0
    z = (1.10 - 0.10 * eo5(prog(t, 36.60, 37.02))) * (1 + 0.060 * prog(t, 37.0, 41.8))
    dx = 20 * hit * math.sin(lt * 70)
    dy = 20 * hit * math.cos(lt * 61)
    cyb = lerp(0.50, 0.46, eio(prog(t, 36.6, 41.8)))
    im = plate("reactor", min(t, 41.79), zoom=z, cy=cyb, dx=dx, dy=dy)

    sparkles(im, t, 36.62, 540, 980, n=24, color=LIME, radius=660, seed=9, dur=0.95, size=38)
    ring_burst(im, 540, 980, t, 36.62, color=LIME, d0=200, d1=1350, life=0.65, width=16, alpha=0.75)
    ring_burst(im, 540, 980, t, 36.72, color=GOLD, d0=150, d1=1050, life=0.75, width=8, alpha=0.55)
    overlay(im, (255, 255, 255), 0.8 * math.exp(-lt * 16) if lt < 0.35 else 0)

    veil(im, (3, 9, 7, 200), (3, 9, 7, 0), 0, 780, 1.2)
    veil(im, (3, 9, 7, 0), (3, 9, 7, 110), 1350, H, 1.0)

    starts = [word_time("list", w[0].rstrip(".")) for w in _DROP_WORDS]
    shd = dict(blur=24, off=(0, 14), opacity=0.85, color=(0, 5, 3))
    for i, (text, fill, size, cy, rot, accent, icn) in enumerate(_DROP_WORDS):
        tin = starts[i]
        tout = starts[i + 1] if i + 1 < len(starts) else None
        if t < tin - 0.01:
            continue
        if tout is not None and t > tout + 0.2:
            continue
        s = fit_size(text, "anton", 984, size, tracking=2)
        tw = text_w(text, "anton", s, tracking=2)
        a_out = 1 - prog(t, tout, tout + 0.16) if tout else 1.0
        ww = prog(t, tin + 0.03, tin + 0.26) * a_out
        highlight_bar(im, 540 - tw / 2 - 4, cy + int(s * 0.50), int(tw) + 12, 16, accent, ww, alpha=0.95)
        slam(im, text, "anton", s, fill, 540, cy, t, tin, t_out=tout, tracking=2, rot=rot, shadow=shd, from_scale=1.62)
        cnt = f"{i + 1:02d}"
        put_pill(im, 176, 186, 236, 62, (8, 14, 11), alpha=0.60 * a_out, radius=31)
        text_with_shadow(im, cnt, "bar_b", 46, accent, 176 - 8, 185, "rm", alpha=a_out, tracking=2, blur=6, off=(0, 3), opacity=0.4)
        text_with_shadow(im, "/ 07", "bar_b", 40, (248, 250, 246), 176 + 8, 186, "lm", alpha=0.75 * a_out, tracking=2, blur=6, off=(0, 3), opacity=0.4)
        p_ic = clamp(pop(t, tin + 0.10, 0.28, 2.4))
        if p_ic > 0.01 and a_out > 0.02:
            bx = 540 + tw / 2 + 4
            if bx > 996:
                bx = 996
            by = cy - int(s * 0.42)
            put(im, pill_sprite(84, 84, accent, 255, radius=42), bx, by, "mm", alpha=clamp(p_ic * 2) * a_out, scale=p_ic)
            icon(im, icn, bx, by, 48, INK, alpha=a_out, scale=p_ic)
        if i == 6:
            yb = cy + int(s * 0.50)
            ring_burst(im, 540, yb, t, tin + 0.12, color=LIME, d0=120, d1=1100, life=0.6, width=12, alpha=0.6)
            ring_burst(im, 540, yb, t, tin + 0.72, color=LIME, d0=120, d1=900, life=0.6, width=8, alpha=0.45)
            pa = prog(t, tin + 0.18, tin + 0.40)
            if pa > 0:
                put_pill_text(im, "GROWN BY LIGHT", "bar_b", 46, INK, LIME, 540, yb + 78, alpha=pa, tracking=5, pad_x=34, pad_y=12,
                              scale=lerp(0.6, 1.0, clamp(pop(t, tin + 0.18, 0.32, 2.0))), shadow_opacity=0.3)

    xq = eio(prog(t, 41.42, 41.60))
    if xq > 0:
        overlay(im, (255, 255, 255), 0.85 * xq ** 1.4)
    return im, 4.4, 0.62


_MONTAGE = [
    dict(kind="light", a=41.60),
    dict(kind="carbon", a=42.225),
    dict(kind="mixing", a=42.85),
    dict(kind="warmth", a=43.475),
    dict(kind="growth", a=44.10),
    dict(kind="harvest", a=44.725),
]


def drop_montage(t, f):
    idx = 0
    for i, m in enumerate(_MONTAGE):
        if t >= m["a"]:
            idx = i
    m = _MONTAGE[idx]
    lt = t - m["a"]
    dur = (_MONTAGE[idx + 1]["a"] if idx + 1 < len(_MONTAGE) else 45.40) - m["a"]
    p = clamp(lt / dur)
    kind = m["kind"]

    if kind == "light":
        im = bg_light(t, 0)
        card = photo_card("spirulina-farm.jpg", 800, 40, 112, 48, 26)
        put(im, card, 540, lerp(1170, 1090, eo5(p)), "mm", alpha=clamp(lt * 20), scale=lerp(1.16, 0.96, eo3(clamp(lt / 0.24))), angle=3.5 - 1.2 * p)
        add_flare(im, 800, 620, 300, (255, 214, 150), 0.38 * (1 - p))
        word, fg, size, accent, icn = "LIGHT", GREEN_DK, fit_size("LIGHT", "anton", 960, 250, 2), LIME, "sun"
        hl_bar = True
    elif kind == "carbon":
        im = bg_dark(t, 0.36, 0.16)
        speed_lines(im, 540, 1020, t, (200, 255, 180), 36, 0.2, 400, seed=31)
        card = feature_card("drop", "Carbon in", "Bicarbonate feeds the culture", 660, bg=(248, 251, 245), sub_fg=(62, 92, 74))
        put(im, card, 540, lerp(1090, 1020, eo5(p)), "mm", alpha=clamp(lt * 20), scale=lerp(0.96, 0.84, eo3(clamp(lt / 0.24))), angle=-4.5 + 1.2 * p)
        word, fg, size, accent, icn = "CARBON", LIME, fit_size("CARBON", "anton", 960, 232, 2), LIME, "drop"
        hl_bar = False
    elif kind == "mixing":
        im = radial_bg((W, H), (106, 174, 94), (46, 110, 54), 0.5, 0.42, 1.15).convert("RGBA")
        add_glow(im, 540, 1080, 620, (190, 255, 170), 0.22, 2.3)
        card = plate_card("reactor", 300, 38, 112, 48, 28, border=6, border_color=(248, 250, 246))
        put(im, card, 540, lerp(1140, 1070, eo5(p)), "mm", alpha=clamp(lt * 20), scale=lerp(1.1, 0.94, eo3(clamp(lt / 0.24))), angle=-4 + 1.5 * p)
        word, fg, size, accent, icn = "MIXING", (248, 250, 246), fit_size("MIXING", "anton", 960, 228, 2), (248, 250, 246), "bubbles"
        hl_bar = False
    elif kind == "warmth":
        im = radial_bg((W, H), (54, 40, 18), (9, 8, 7), 0.5, 0.4, 1.15).convert("RGBA")
        add_glow(im, 540, 800, 700, GOLD, 0.26, 2.3)
        card = plate_card("pond", 330, 42, 112, 50, 28, border=5, border_color=(242, 190, 112))
        put(im, card, 540, lerp(1120, 1050, eo5(p)), "mm", alpha=clamp(lt * 20), scale=lerp(1.12, 0.94, eo3(clamp(lt / 0.24))), angle=-3.5 + 1.2 * p)
        word, fg, size, accent, icn = "WARMTH", GOLD, fit_size("WARMTH", "anton", 960, 236, 2), GOLD, "warm"
        hl_bar = False
        # 30-35 C chip
        pc = clamp(pop(lt, 0.18, 0.3, 2.2))
        if pc > 0.01:
            put_pill_text(im, "30\u201337 \u00b0C", "bar_b", 44, INK, GOLD, 860, 650, alpha=clamp(pc * 2), tracking=3, pad_x=28, pad_y=12, scale=lerp(0.65, 1.0, clamp(pc)), shadow_opacity=0.3, rot=7)
    elif kind == "growth":
        im = bg_light(t, 1)
        card = photo_card("tubular-pbr.jpg", 800, 40, 112, 48, 26)
        put(im, card, 540, lerp(1170, 1090, eo5(p)), "mm", alpha=clamp(lt * 20), scale=lerp(1.16, 0.96, eo3(clamp(lt / 0.24))), angle=-3.5 + 1.2 * p)
        word, fg, size, accent, icn = "GROWTH", GREEN_DK, fit_size("GROWTH", "anton", 960, 232, 2), GREEN, "leaf"
        hl_bar = True
    else:
        im = radial_bg((W, H), (250, 246, 232), (222, 204, 164), 0.5, 0.4, 1.1).convert("RGBA")
        add_glow(im, 540, 760, 620, (255, 255, 255), 0.35, 2.2)
        chips = [("mesh", "STRAIN"), ("drop", "RINSE"), ("sun", "DRY")]
        for j, (ic, tx) in enumerate(chips):
            e = eo5(prog(lt, 0.04 + j * 0.09, 0.30 + j * 0.09))
            sp = bubble_sprite(tx, "bar_b", 46, INK, (255, 255, 255), max_w=420, pad_x=28, pad_y=16, radius=48, shadow=True, icon_name=ic, icon_color=GREEN)
            put(im, sp, 300 + j * 240 + (1 - e) * 40 * (j - 1), 1010 + [60, 0, 60][j] + 6 * math.sin(t * 2 + j), "mm", alpha=clamp(prog(lt, 0.03 + j * 0.09, 0.12 + j * 0.09)), scale=lerp(0.72, 0.88, e), angle=[-7, 0, 7][j] * 0.6 + 2 * math.sin(t + j))
        word, fg, size, accent, icn = "HARVEST", INK, fit_size("HARVEST", "anton", 960, 232, 2), GOLD, "mesh"
        hl_bar = True
        wipe_white = True

    s = size
    tw = text_w(word, "anton", s, 2)
    y_w = 306
    if kind == "light":
        overlay(im, (255, 255, 255), 0.55 * (1 - eo3(clamp(lt / 0.07))))
    if kind == "harvest":
        overlay(im, (250, 250, 244), 0.65 * (1 - eo3(clamp(lt / 0.07))))
    if hl_bar:
        hl = LIME if kind == "light" else (GOLD if kind == "harvest" else GREEN_BR)
        hc = INK if hl == GOLD else fg
        highlight_bar(im, 540 - tw / 2 - 8, y_w, int(tw) + 18, int(s * 0.96), hl, prog(lt, 0.02, 0.22), radius=int(s * 0.13))
        slam(im, word, "anton", s, hc if hl == GOLD else fg, 540, y_w, t, m["a"], tracking=2, rot=1.5 if kind == "light" else -1.5, from_scale=1.5,
             shadow=dict(blur=14, off=(0, 8), opacity=0.18) if kind != "light" else dict(blur=22, off=(0, 12), opacity=0.24, color=(16, 66, 42)))
    else:
        slam(im, word, "anton", s, fg, 540, y_w, t, m["a"], tracking=2, rot=[-1.8, 1.5, -1.2, 1.8, -1.5, 1.4][idx], from_scale=1.55,
             shadow=dict(blur=24, off=(0, 12), opacity=0.85, color=(0, 0, 0)) if fg != INK else dict(blur=12, off=(0, 6), opacity=0.12))
        highlight_bar(im, 540 - tw / 2 - 4, y_w + int(s * 0.50), int(tw) + 12, 14, accent, prog(lt, 0.04, 0.26), alpha=0.95)
    # index dots
    for i in range(6):
        cx_d = 540 + (i - 2.5) * 46
        light_bg = kind in ("light", "growth", "harvest")
        if i == idx:
            col = GREEN_DK if kind in ("light", "growth") else (INK if kind == "harvest" else accent)
            wd = int(24 + 24 * eo3(prog(lt, 0.0, 0.14)))
            put_pill(im, cx_d, 1836, wd, 12, col, alpha=0.96)
        else:
            put_pill(im, cx_d, 1836, 24, 12, (24, 40, 28) if light_bg else (248, 250, 246), alpha=0.24 if light_bg else 0.34)
    if t > 45.30:
        overlay(im, (0, 0, 0), eio(prog(t, 45.30, 45.40)))
    return im, 4.4, 0.6


def scene_drop(t, f):
    if t < 41.60:
        return drop_plate_part(t, f)
    return drop_montage(t, f)


# =========================================================================== H. ASK (45.40-56.00)
def scene_ask(t, f):
    # ------------------------------------------------------------------ 45.40-47.62 SO WHAT DOES IT BECOME?
    if t < 47.62:
        im = radial_bg((W, H), (12, 34, 24), (3, 7, 6), 0.5, 0.42, 1.15).convert("RGBA")
        add_glow(im, 540, 760 + 30 * math.sin(t * 1.4), 760, GREEN, 0.30, 2.4)
        brand_bug(im, t, "dark", since=45.5)
        p_in = prog(t, 45.40, 45.70)
        # huge translucent question mark drifting behind
        qa = prog(t, 45.55, 46.1)
        if qa > 0:
            text_with_shadow(im, "?", "anton", 940, LIME, 640 + 16 * math.sin(t * 1.1), 1040 + 20 * math.cos(t * 0.9), "mm",
                             alpha=0.085 * qa, angle=12 + 6 * math.sin(t * 0.8), tracking=0, blur=30, off=(0, 0), opacity=0.0)
        put_ring(im, 540, 860, 860, 3, GREEN_BR, alpha=0.28 * qa)
        put_ring(im, 540, 860, 640, 2, GREEN_BR, alpha=0.16 * qa)
        ang = t * 0.6
        add_flare(im, 540 + 430 * math.cos(ang), 860 + 430 * math.sin(ang), 40, GOLD, 0.8 * qa, ang * 30)

        t_so = word_time("ask", "So"); t_wh = word_time("ask", "what")
        t_do = word_time("ask", "does"); t_it = word_time("ask", "it"); t_be = word_time("ask", "become")
        if t >= 45.68:
            pill_tag(im, "THE QUESTION", "bar_b", 36, (7, 14, 11), LIME, 64, 174, t, 45.70, tracking=5, pad_x=26, pad_y=11, shadow_opacity=0.0)
        s1 = fit_size("So what", "arch", 946, 196, tracking=-5)
        pop_line(im, ["So", "what"], [t_so - 0.04, t_wh], "arch", s1, (246, 249, 242), 540, 470, tracking=-5, align="center", t=t,
                 from_scale=1.35, popdur=0.22, shadow=dict(blur=20, off=(0, 10), opacity=0.75))
        s2 = fit_size("does it become?", "arch", 952, 140, tracking=-4)
        pop_line(im, ["does", "it", "become?"], [t_do, t_it, t_be], "arch", s2, (246, 249, 242), 540, 648, tracking=-4, align="center", t=t,
                 from_scale=1.32, popdur=0.22, shadow=dict(blur=20, off=(0, 10), opacity=0.75),
                 fill_overrides=[(246, 249, 242), (246, 249, 242), LIME])
        if t >= t_be:
            wp = prog(t, t_be + 0.03, t_be + 0.34)
            xw = 540 - text_w("does it become?", "arch", s2, -4) / 2
            xb = xw + text_w("does it ", "arch", s2, -4)
            highlight_bar(im, xb - 4, 648 + int(s2 * 0.52), int(text_w("become?", "arch", s2, -4)) + 12, 14, LIME, wp, alpha=0.95)
            sparkles(im, t, t_be + 0.04, 560, 648, n=14, color=GOLD, radius=520, seed=41, dur=0.85, size=28)

        # two fact chips drift in, foreshadowing the powder
        for j, (tt, tx, sb, ic, bgc, fgc, cx, cy, rt) in enumerate([
            (46.74, "Protein-rich", "60\u201370% by dry weight", "leaf", (248, 251, 245), INK, 352, 964, -4.5),
            (47.02, "Deep green", "Phycocyanin 10\u201320% dry weight", "drop", (16, 66, 42), (246, 249, 242), 716, 1158, 3.6),
        ]):
            if t < tt - 0.04:
                continue
            pp = clamp(pop(t, tt - 0.04, 0.42, 2.0))
            spc = feature_card(ic, tx, sb, 640, bg=bgc, fg=fgc, sub_fg=(78, 104, 86) if bgc != (16, 66, 42) else (186, 232, 200),
                               icon_bg=GREEN if j == 0 else LIME, icon_fg=(255, 255, 255) if j == 0 else INK,
                               title_fg_override=fgc if bgc == (16, 66, 42) else None, border=bgc != (16, 66, 42))
            put(im, spc, cx + (1 - clamp(pp)) * (80 if j else -80), cy + (1 - clamp(pp)) * 40 + 5 * math.sin(t * 1.7 + j * 2), "mm",
                alpha=clamp(pp * 2.6), scale=lerp(0.62, 1.0, clamp(pp)) * 0.92, angle=rt + 1.2 * math.sin(t * 1.0 + j))
        # exit zoom + cream flash
        xq = eio(prog(t, 47.38, 47.62))
        if xq > 0:
            overlay(im, (255, 252, 244), 0.94 * xq ** 1.3)
            add_flare(im, 540, 820, int(300 + 760 * xq), (255, 246, 222), 0.9 * xq)
        return im, 4.2, 0.6

    # ------------------------------------------------------------------ 47.62-50.70 POWDER (3D plate)
    if t < 50.70:
        lt = t - 47.62
        z = 1.035 + 0.055 * prog(t, 47.62, 50.70)
        cyz = lerp(0.515, 0.475, eio(prog(t, 47.62, 50.70)))
        im = plate("powder", t, zoom=z, cy=cyz)
        overlay(im, (255, 252, 244), 1 - eo3(prog(t, 47.62, 47.92)))
        veil(im, (3, 10, 6, 208), (3, 10, 6, 0), 0, 740, 1.25)
        veil(im, (3, 10, 6, 0), (3, 10, 6, 135), 1400, H, 1.05)
        ppb = clamp(pop(t, 47.86, 0.36, 1.8))
        if ppb > 0.01:
            put_logo(im, "cream", 200, 62, 148, "lt", alpha=clamp(ppb * 1.6), scale=lerp(0.7, 1.0, ppb))
        shd = dict(blur=20, off=(0, 11), opacity=0.82, color=(2, 8, 4))

        t_a = word_time("use", "A"); t_pr = word_time("use", "protein-rich"); t_foo = word_time("use", "food")
        t_dr = word_time("use", "dried"); t_to = word_time("use", "to"); t_aa = word_time("use", "a", 1); t_po = word_time("use", "powder")
        s1 = fit_size("A PROTEIN-RICH FOOD.", "arch", 936, 108, tracking=-3)
        pop_line(im, ["A", "protein-rich", "food."], [t_a - 0.10, t_pr, t_foo], "arch", s1, (246, 249, 242), 540, 262, tracking=-3, align="center", t=t,
                 from_scale=1.28, popdur=0.22, shadow=shd, fill_overrides=[(246, 249, 242), LIME, (246, 249, 242)])
        # small connector line: DRIED TO A
        s2 = fit_size("DRIED TO A", "bar_b", 600, 62, tracking=7)
        pop_line(im, ["DRIED", "TO", "A"], [t_dr, t_to, t_aa], "bar_b", s2, (176, 232, 190), 62, 392, tracking=7, align="left", t=t,
                 from_scale=1.2, popdur=0.18, shadow=shd)
        if t >= t_dr:
            wp = prog(t, t_dr + 0.03, t_dr + 0.3)
            highlight_bar(im, 58, 424, int(text_w("DRIED TO A", "bar_b", s2, 7)) + 12, 6, GOLD, wp, alpha=0.9, radius=3)
        s3 = fit_size("POWDER.", "anton", 958, 300, tracking=2)
        tw3 = text_w("POWDER.", "anton", s3, tracking=2)
        y3 = 576
        if t >= t_po - 0.02:
            ring_burst(im, 540, y3, t, t_po, color=LIME, d0=180, d1=1300, life=0.62, width=16, alpha=0.75)
            ring_burst(im, 540, y3, t, t_po + 0.07, color=GOLD, d0=130, d1=1020, life=0.72, width=8, alpha=0.55)
            sparkles(im, t, t_po + 0.03, 540, y3, n=22, color=GOLD, radius=620, seed=51, dur=0.9, size=34)
            highlight_bar(im, 540 - tw3 / 2 - 8, y3 + int(s3 * 0.50), int(tw3) + 18, 22, LIME, prog(t, t_po + 0.04, t_po + 0.34), alpha=0.96)
            slam(im, "POWDER.", "anton", s3, LIME, 540, y3, t, t_po, tracking=2, rot=-1.4, shadow=dict(blur=26, off=(0, 14), opacity=0.88, color=(2, 10, 4)), from_scale=1.68)

        # figure note + illustrative-render tag
        if t >= 48.70:
            pa = clamp(prog(t, 48.70, 48.95))
            put_pill_text(im, "60\u201370% PROTEIN BY DRY WEIGHT", "bar_b", 36, (246, 249, 242), (14, 54, 36), 540, 1578 + 5 * math.sin(t * 1.8),
                          alpha=pa * 0.94, tracking=4, pad_x=26, pad_y=11, scale=lerp(0.7, 1.0, clamp(pop(t, 48.70, 0.32, 2.0))), shadow_opacity=0.32,
                          outline=2, outline_color=(120, 200, 140))
        if t >= 48.0:
            text_with_shadow(im, "ILLUSTRATIVE 3D RENDER", "mono", 22, (206, 230, 214), 1010, 1672, "rm", alpha=0.72 * clamp(prog(t, 48.0, 48.3)), blur=4, off=(0, 2), opacity=0.5, tracking=2)
        xq = eo3(prog(t, 50.50, 50.70))
        if xq > 0:
            overlay(im, (250, 252, 244), 0.95 * xq)
        return im, 3.8, 0.58

    # ------------------------------------------------------------------ 50.70-54.10 HARVEST: STRAIN. RINSE. DRY.
    if t < 54.10:
        im = radial_bg((W, H), (250, 252, 246), (232, 240, 226), 0.5, 0.35, 1.05).convert("RGBA")
        # subtle rings + glow
        add_glow(im, 230, 300, 540, LIME, 0.20, 2.4)
        add_glow(im, 900, 1480, 560, GOLD, 0.16, 2.4)
        put_ring(im, 540, 1000, 900, 2, GREEN, alpha=0.10)
        put_ring(im, 540, 1000, 690, 2, GREEN, alpha=0.08)
        overlay(im, (250, 252, 244), 1 - eo3(prog(t, 50.70, 50.98)))
        brand_bug(im, t, "light", since=50.82)
        exitq = eio(prog(t, 53.84, 54.08))

        pill_tag(im, "HARVEST", "bar_b", 36, (246, 249, 242), GREEN_DK, 64, 126, t, 50.82, tracking=5, pad_x=26, pad_y=11)
        t_ha = word_time("harvest", "Harvest"); t_si = word_time("harvest", "simple")
        s_h = fit_size("Harvest is simple.", "arch", 946, 112, tracking=-3)
        pop_line(im, ["Harvest", "is", "simple."], [t_ha - 0.04, word_time("harvest", "is"), t_si], "arch", s_h, INK, 62, 242, tracking=-3, t=t,
                 from_scale=1.24, popdur=0.22, shadow=dict(blur=10, off=(0, 5), opacity=0.10))
        if t >= t_si:
            wp = prog(t, t_si + 0.03, t_si + 0.34)
            xs = 62 + text_w("Harvest is ", "arch", s_h, -3)
            highlight_bar(im, xs - 2, 292, int(text_w("simple.", "arch", s_h, -3)) + 8, 10, GOLD, wp, alpha=0.95, radius=5)

        # three tall step tiles
        tiles = [
            (51.79, 194, 1010, -3.2, "mesh", "01", "Strain", "through a fine mesh", (255, 255, 255), INK, (62, 96, 68), GREEN, (255, 255, 255)),
            (52.51, 540, 950, 1.2, "drop", "02", "Rinse", "with fresh water", (16, 66, 42), (246, 249, 242), (176, 226, 190), LIME, INK),
            (52.97, 886, 1010, 3.2, "sun", "03", "Dry", "warm air, low light", (240, 190, 110), INK, (84, 60, 24), INK, GOLD),
        ]
        if t >= 51.06:
            ga = clamp(prog(t, 51.06, 51.36)) * (1 - exitq)
            for j, (tin, cx, cy, rot, ic, step, title, sub, bgc, fgc, subc, icbg, icfg) in enumerate(tiles):
                if t >= tin - 0.02:
                    continue
                gp = clamp(pop(t, 51.06 + j * 0.08, 0.4, 2.0))
                put(im, pill_sprite(292, 392, (236, 243, 232), 255, radius=42, outline=3, outline_color=(178, 206, 180)), cx, cy + 6 * math.sin(t * 1.4 + j), "mm",
                    alpha=0.78 * ga * clamp(gp * 2), scale=lerp(0.9, 1.0, clamp(gp)), angle=rot * 0.6)
                text_with_shadow(im, step, "bar_b", 40, (146, 182, 152), cx - 112, cy - 150, "lm", alpha=0.8 * ga * clamp(gp * 2), blur=2, off=(0, 1), opacity=0.0)
        for j, (tin, cx, cy, rot, ic, step, title, sub, bgc, fgc, subc, icbg, icfg) in enumerate(tiles):
            if t < tin - 0.02:
                continue
            p = clamp(pop(t, tin, 0.42, 2.1))
            sp = _step_tile(ic, step, title, sub, bgc, fgc, subc, icbg, icfg)
            dirx = -1 if cx < 540 else 1
            x = cx + (1 - clamp(p)) * 140 * dirx
            y = cy + (1 - clamp(p)) * 80 + (1 if j == 1 else -1) + 7 * math.sin(t * 1.6 + j * 1.5)
            sc = lerp(0.6, 1.0, clamp(p)) * (1 + 0.015 * math.sin(t * 2.0 + j))
            ring_burst(im, cx, cy - 60, t, tin + 0.04, color=GOLD if j == 2 else GREEN_BR, d0=60, d1=330, life=0.5, width=7, alpha=0.5)
            put(im, sp, x, y, "mm", alpha=clamp(p * 3) * (1 - exitq), scale=sc, angle=rot + (1 - clamp(p)) * 8 * dirx + 0.8 * math.sin(t * 1.1 + j))

        # fact pills / footer line
        if t >= 51.98:
            pp = clamp(pop(t, 51.98, 0.34, 2.0))
            put_pill_text(im, "MESH OPENINGS: 20\u201350 \u00b5m", "bar_b", 38, (246, 249, 242), (20, 60, 42), 540, 1322 + 6 * (1 - clamp(pp)), alpha=clamp(pp * 2.4) * (1 - exitq),
                          tracking=4, pad_x=28, pad_y=12, scale=lerp(0.68, 1.0, clamp(pp)), shadow_opacity=0.26, outline=2, outline_color=(140, 210, 158))
        if t >= 53.12:
            pa = clamp(prog(t, 53.12, 53.40)) * (1 - exitq)
            text_with_shadow(im, "Strain. Rinse. Dry.", "arch", 86, (20, 92, 58), 540, 1456, "mm", alpha=pa, tracking=-2,
                             blur=10, off=(0, 5), opacity=0.10)
            pb = clamp(prog(t, 53.34, 53.62)) * (1 - exitq)
            text_with_shadow(im, "Fresh spirulina is perishable. Drying helps it keep.", "bar_m", 40, (56, 84, 64), 540, 1540, "mm", alpha=0.92 * pb,
                             tracking=0, blur=8, off=(0, 4), opacity=0.06)
        overlay(im, INK, exitq ** 1.3)
        return im, 2.4, 0.24

    # ------------------------------------------------------------------ 54.10-56.00 PRE-LOGO BUILD
    im = bg_dark(t, 0.36 + 0.10 * prog(t, 55.0, 56.0), 0.16)
    overlay(im, INK, 1 - eo3(prog(t, 54.10, 54.36)))
    brand_bug(im, t, "dark", since=54.3)
    rng = np.random.default_rng(77)
    rise = prog(t, 54.10, 56.0)
    for i in range(46):
        x0 = rng.uniform(40, 1040); sp = rng.uniform(0.35, 1.0); ph = rng.uniform(0, 1); sz = rng.uniform(5, 20)
        y = H + 40 - ((ph + rise * sp * 1.6) % 1.2) * (H + 120)
        a = (0.25 + 0.65 * sp) * (0.6 + 0.4 * math.sin(t * 6 + i)) * (1 - 0.4 * prog(t, 55.7, 56.0))
        add_glow(im, x0 + 30 * math.sin(t * 2 + i), y, sz * 2.2, LIME if i % 3 else GOLD, a, 2.0)
    sl = prog(t, 55.0, 56.0)
    if sl > 0:
        speed_lines(im, 540, 800, t, (200, 255, 180), 54, 0.34 * sl, 480 - 140 * sl, seed=61, width=6)
    es = eo5(prog(t, 54.12, 54.66))
    gs = 1.0 + 0.14 * ei3(prog(t, 55.0, 56.0))
    add_glow(im, 540, 790, 560 + 160 * sl, GREEN, 0.34 + 0.12 * sl, 2.3)
    lw = int(740 * lerp(0.88, 1.0, es) * gs)
    put_logo(im, "cream", lw, 540, 790, "mm", alpha=clamp(es * 1.8), scale=1.0)
    sw = prog(t, 54.55, 55.35)
    if 0 < sw < 1:
        add_flare(im, lerp(180, 900, sw), 790, 240, (255, 255, 255), 0.55 * math.sin(sw * math.pi), 25)
    if t >= 54.50:
        p = clamp(pop(t, 54.50, 0.36, 2.0))
        put_pill_text(im, "A MICROALGAE FARM", "bar_b", 46, (248, 250, 246), (22, 60, 34), 540, 962 + 12 * (1 - clamp(p)), alpha=clamp(p * 2.5),
                      tracking=4, pad_x=34, pad_y=14, scale=lerp(0.7, 1.0, clamp(p)), shadow_opacity=0.3, outline=2, outline_color=(120, 200, 100))
    ring_burst(im, 540, 790, t, 55.10, color=LIME, d0=200, d1=1500, life=0.8, width=14, alpha=0.6)
    bq = eio(prog(t, 55.70, 56.0))
    if bq > 0:
        add_glow(im, 540, 800, 220 + 1500 * bq, (240, 255, 228), 0.95 * bq, 1.7)
        overlay(im, (255, 255, 255), 0.96 * bq ** 1.6)
    shk = (2 + 12 * sl)
    return roll(im, shk * math.sin(t * 88), shk * math.cos(t * 71)), 4.4, 0.62


@functools.lru_cache(maxsize=8)
def _step_tile(ic, step, title, sub, bgc, fgc, subc, icbg, icfg):
    w_, h_ = 292, 392
    pad = 58
    out = Image.new("RGBA", (w_ + pad * 2, h_ + pad * 2 + 16), (0, 0, 0, 0))
    ox, oy = pad, pad
    sh = Image.new("L", out.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((ox + 6, oy + 18, ox + w_ - 6, oy + h_ + 18), radius=42, fill=112)
    sh = sh.filter(ImageFilter.GaussianBlur(26))
    sh_rgba = Image.new("RGBA", out.size, (0, 0, 0, 0)); sh_rgba.putalpha(sh)
    out.alpha_composite(sh_rgba)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((ox, oy, ox + w_, oy + h_), radius=42, fill=rgba(bgc, 252))
    # step number
    d.text((ox + 34, oy + 46), step, font=font("bar_b", 40), fill=rgba(subc, 235), anchor="lm")
    # icon disc
    icx, icy, icd = ox + w_ // 2 - 60, oy + 128, 120
    d.ellipse((icx, icy, icx + icd, icy + icd), fill=rgba(icbg, 255))
    out.alpha_composite(icon_sprite(ic, int(icd * 0.56), tuple(icfg)), (int(icx + icd * 0.22), int(icy + icd * 0.22)))
    # title + sub
    f_t = font("arch", 64)
    d.text((ox + w_ // 2, oy + 266), title, font=f_t, fill=rgba(fgc), anchor="mm")
    ssz = 32
    f_s = font("bar_m", ssz)
    while f_s.getlength(sub) > w_ - 44 and ssz > 20:
        ssz -= 1; f_s = font("bar_m", ssz)
    d.text((ox + w_ // 2, oy + 330), sub, font=f_s, fill=rgba(subc), anchor="mm")
    return out


# =========================================================================== I. LOGO (56.00-63.40)
def scene_logo(t, f):
    t_spi = word_time("logo", "Spirulina")
    t_gr = word_time("logo", "Grown"); t_by1 = word_time("logo", "by", 0); t_li = word_time("logo", "light")
    t_te = word_time("logo", "tended"); t_by2 = word_time("logo", "by", 1); t_ha = word_time("logo", "hand")

    # ---------- 56.00-56.60: white/lime burst resolving into the 2D wordmark
    if t < 56.60:
        p = clamp((t - 56.0) / 0.6)
        im = radial_bg((W, H), (244, 255, 236), (124, 214, 85), 0.5, 0.45, 1.0).convert("RGBA")
        add_glow(im, 540, 860, 700, (255, 255, 255), 0.85 * (1 - p), 2.0)
        speed_lines(im, 540, 860, t, (255, 255, 255), 50, 0.35 * (1 - p), 520, seed=71, width=6)
        put_logo(im, "deep", int(760 * lerp(1.04, 1.16, eo5(p))), 540, 860, "mm", alpha=1.0)
        overlay(im, (255, 255, 255), 0.8 * (1 - eo3(clamp(p / 0.25))) + 0.25 * eo3(clamp((p - 0.75) / 0.25)))
        return im, 2.2, 0.2

    # ---------- 56.60-63.40: 3D logo plate
    hold = prog(t, 60.20, 63.40)
    z = 1.02 + 0.02 * prog(t, 56.6, 60.2) + 0.045 * eio(hold)
    im = plate("logo", min(t, 60.19), zoom=z, cy=lerp(0.50, 0.515, hold))
    overlay(im, (255, 255, 255), 0.75 * math.exp(-(t - 56.60) * 11) if t < 57.0 else 0)
    if t > 60.2:
        ph = ((t - 60.2) / 2.8) % 1.0
        add_flare(im, lerp(80, 1020, ph), 1140, 360, (255, 255, 255), 0.20 * math.sin(ph * math.pi), 24)

    veil(im, (3, 10, 7, 168), (3, 10, 7, 0), 0, 760, 1.25)
    veil(im, (3, 10, 7, 0), (3, 10, 7, 172), 1220, H, 1.12)

    shd = dict(blur=18, off=(0, 9), opacity=0.78, color=(0, 4, 2))
    # eyebrow wordmark
    if t >= t_spi - 0.02:
        pp = clamp(pop(t, t_spi - 0.02, 0.36, 2.0))
        put_logo(im, "cream", int(250 * lerp(0.7, 1.0, pp)), 540, 252, "mm", alpha=clamp(pp * 2.2), scale=1.0)
        add_glow(im, 540, 252, 260, LIME, 0.28 * (1 - prog(t, t_spi, t_spi + 0.7)), 2.2)
        highlight_bar(im, 540 - 130, 306, 260, 8, LIME, prog(t, t_spi + 0.06, t_spi + 0.4), alpha=0.95, radius=4)

    # top line: GROWN BY LIGHT.
    s_t = fit_size("GROWN BY LIGHT.", "gsf", 930, 122, tracking=-2)
    pop_line(im, ["Grown", "by", "light."], [t_gr, t_by1, t_li], "gsf", s_t, (248, 250, 246), 540, 432, tracking=-2, align="center", t=t,
             from_scale=1.28, popdur=0.22, shadow=shd, fill_overrides=[(248, 250, 246), (248, 250, 246), LIME])
    if t >= t_li:
        wp = prog(t, t_li + 0.03, t_li + 0.32)
        xw = 540 - text_w("GROWN BY LIGHT.", "gsf", s_t, -2) / 2
        xl = xw + text_w("GROWN BY ", "gsf", s_t, -2)
        highlight_bar(im, xl - 2, 432 + int(s_t * 0.52), int(text_w("LIGHT.", "gsf", s_t, -2)) + 8, 10, LIME, wp, alpha=0.95)

    # bottom line: TENDED BY HAND.
    s_b = fit_size("TENDED BY HAND.", "anton", 960, 176, tracking=2)
    bw = text_w("TENDED BY HAND.", "anton", s_b, tracking=2)
    y_b = 1368
    if t >= t_te - 0.02:
        wp = prog(t, t_ha + 0.02, t_ha + 0.34)
        if wp > 0:
            x_ha = 540 - bw / 2 + text_w("TENDED BY ", "anton", s_b, tracking=2)
            highlight_bar(im, x_ha - 4, y_b + int(s_b * 0.50), int(text_w("HAND.", "anton", s_b, tracking=2)) + 16, 16, LIME, wp, alpha=0.95)
        pop_line(im, ["tended", "by", "hand."], [t_te, t_by2, t_ha], "anton", s_b, (246, 249, 242), 540, y_b, tracking=2, align="center", t=t,
                 from_scale=1.45, popdur=0.22, shadow=shd, fill_overrides=[(246, 249, 242), (246, 249, 242), LIME])
        if t >= t_ha:
            sparkles(im, t, t_ha + 0.04, 540, y_b, n=14, color=LIME, radius=600, seed=81, dur=0.85, size=28)

    # CTA
    if t >= 60.26:
        pa = clamp(pop(t, 60.26, 0.42, 1.9))
        pulse_s = 1 + 0.018 * math.sin((t - 60.26) * 2 * math.pi * 0.7) if t > 60.7 else 1.0
        sc = lerp(0.55, 1.0, clamp(pa)) * pulse_s
        cw, chh = 868, 106
        cyc = 1596
        add_glow(im, 540, cyc, 380, LIME, 0.32 * clamp(pa), 2.3)
        put(im, pill_sprite(cw, chh, LIME, 255, radius=53), 540, cyc, "mm", alpha=clamp(pa * 2.5), scale=sc)
        put(im, pill_sprite(cw - 8, chh - 8, (0, 0, 0), 0, outline=3, outline_color=(244, 255, 220), radius=49), 540, cyc, "mm", alpha=0.60 * clamp(pa * 2.5), scale=sc)
        text_with_shadow(im, "Explore the farm at orrbiologicals.com", "gsf", 44, INK, 508, cyc - 1, "mm", alpha=clamp(pa * 2.5), scale=sc, tracking=-1, blur=6, off=(0, 3), opacity=0.22)
        icon(im, "arrow", 926, cyc, 44, INK, alpha=clamp(pa * 2.5), scale=sc)
    if t >= 60.78:
        a = clamp(prog(t, 60.78, 61.1))
        text_with_shadow(im, "Real facts. Illustrative 3D. Synthetic voice.", "bar_m", 40, (248, 250, 246), 540, 1708, "mm", alpha=0.86 * a, tracking=1, blur=8, off=(0, 4), opacity=0.6)
    if t >= 61.35:
        a = clamp(prog(t, 61.35, 61.65))
        text_with_shadow(im, "Photos: Peter Potrowl, AlgaEnergy, IGV Biotech (CC BY-SA) \u00b7 3D: Blender Cycles", "mono", 19, (206, 228, 210), 540, 1838, "mm", alpha=0.62 * a, blur=4, off=(0, 2), opacity=0.5)
    return im, 3.4, 0.62
