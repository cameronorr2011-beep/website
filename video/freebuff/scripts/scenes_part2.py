#!/usr/bin/env python3
"""Scenes part 2: build, drop, ask, logo."""
from __future__ import annotations

from film_common import *
from PIL import ImageChops


def roll(im: Image.Image, dx: float, dy: float) -> Image.Image:
    return ImageChops.offset(im, int(round(dx)), int(round(dy)))


def circle_wipe(im: Image.Image, cx: float, cy: float, r: float, color: tuple, alpha: float = 1.0):
    if r <= 1 or alpha <= 0.004:
        return
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgba(color, int(clamp(alpha) * 255)))
    im.alpha_composite(ov)


# =========================================================================== F. BUILD (32.00-36.60)
def scene_build(t, f):
    lt = t - 32.00
    shake = (0.4 + 1.0 * prog(t, 32.0, 36.4)) * (0.35 + 0.65 * prog(t, 34.7, 36.3))

    if t < 32.85:
        # ---- c1: ALWAYS ON.
        im = radial_bg((W, H), (20, 60, 34), (5, 12, 9), 0.5, 0.4, 1.15).convert("RGBA")
        add_glow(im, 540, 700, 780, GREEN, 0.42, 2.2)
        add_glow(im, 880, 1500, 560, LIME, 0.20, 2.4)
        speed_lines(im, 540, 760, t, (190, 255, 170), 40, 0.22, 420, seed=5)
        p = prog(t, 32.0, 32.85)
        card = ui_card("code_app.png", 840, 42, 115, 50, 28)
        put(im, card, 540, lerp(1160, 1080, eo5(clamp(p * 2.2))) , "mm", alpha=clamp(p * 6), scale=lerp(1.34, 1.02, eo5(clamp(p * 1.8))), angle=-3.2 + 0.9 * p)
        slam(im, "ALWAYS ON.", "anton", fit_size("ALWAYS ON.", "anton", 966, 212, 2), (248, 250, 246), 540, 356, t, 32.03, tracking=2, rot=-1.5,
             shadow=dict(blur=22, off=(0, 12), opacity=0.8), from_scale=1.6)
        highlight_bar(im, 540 - text_w("ALWAYS ON.", "anton", fit_size("ALWAYS ON.", "anton", 966, 212, 2), 2) / 2, 498, int(text_w("ALWAYS ON.", "anton", fit_size("ALWAYS ON.", "anton", 966, 212, 2), 2)) + 10, 16, LIME, prog(t, 32.08, 32.36))
        overlay(im, (255, 255, 255), 0.85 * (1 - eo3(prog(t, 32.0, 32.16))))
        return roll(im, shake * 5 * math.sin(t * 90), shake * 5 * math.cos(t * 77)), 4.6, 0.6

    if t < 33.475:
        # ---- c2: FREE.
        tt = t - 32.85
        im = bg_light(t, 0)
        p = clamp(tt / 0.625)
        put_ring(im, 540, 800, int(lerp(300, 1000, eo3(p))), 16, LIME, alpha=0.7 * (1 - p))
        ph = ui_card("buffy_phone.png", 320, 46, 100, 46, 26)
        put(im, ph, lerp(820, 780, eo3(p)), 1290 + 30 * (1 - eo3(clamp(p * 1.6))), "mm", alpha=clamp(tt * 14), scale=lerp(0.8, 1.0, eo3(clamp(p * 2))), angle=8 - 5 * p)
        slam(im, "FREE.", "anton", 360, GREEN, 540, 740, t, 32.875, tracking=1, rot=-2.0,
             shadow=dict(blur=24, off=(0, 14), opacity=0.28, color=(32, 79, 0)), from_scale=1.7)
        if tt >= 0.1:
            put_pill_text(im, "TO CHAT WITH BUFFY", "bar_b", 42, (248, 250, 246), INK, 540, 950, alpha=clamp(prog(tt, 0.1, 0.22)), tracking=4, pad_x=28, pad_y=12, scale=lerp(0.7, 1.0, clamp(pop(tt, 0.1, 0.25, 2.0))))
        overlay(im, (255, 255, 255), 0.8 * (1 - eo3(clamp(tt / 0.1))))
        return im, 2.6, 0.26

    if t < 34.10:
        # ---- c3: UNLIMITED.
        tt = t - 33.475
        p = clamp(tt / 0.625)
        im = bg_dark(t, 0.36, 0.16)
        overlay(im, INK, 0.7 * (1 - eo3(clamp(tt / 0.1))))
        speed_lines(im, 540, 1000, t, LIME, 36, 0.2, 360, seed=8)
        card = ui_card("free_phone.png", 400, 50, 110, 48, 28)
        put(im, card, 540, lerp(1010, 1040, eo3(p)), "mm", alpha=clamp(tt * 12), scale=lerp(1.22, 1.0, eo3(clamp(tt / 0.24))), angle=-5 + 4 * p)
        s = fit_size("UNLIMITED.", "anton", 966, 196, 1)
        ww = text_w("UNLIMITED.", "anton", s, 1)
        highlight_bar(im, 540 - ww / 2 - 6, 300, int(ww) + 16, int(s * 0.96), LIME, prog(tt, 0.03, 0.24), radius=int(s * 0.14))
        slam(im, "UNLIMITED.", "anton", s, INK if tt > 0.215 else (248, 250, 246), 540, 300, t, 33.49, tracking=1, rot=0, from_scale=1.5,
             shadow=dict(blur=16, off=(0, 8), opacity=0.28 if tt > 0.215 else 0.8, color=(0, 0, 0)))
        return im, 4.4, 0.6

    if t < 34.725:
        # ---- c4: CODE. CHAT. BUFFY.
        tt = t - 34.10
        p = clamp(tt / 0.625)
        im = radial_bg((W, H), (18, 44, 26), (5, 10, 8), 0.5, 0.45, 1.1).convert("RGBA")
        add_glow(im, 540, 900, 720, GREEN, 0.35, 2.2)
        overlay(im, INK, 0.7 * (1 - eo3(clamp(tt / 0.08))))
        speed_lines(im, 540, 960, t, (210, 255, 190), 42, 0.24, 400, seed=12)
        # three mini cards fanning in
        c1 = ui_card("code_app.png", 560, 34, 100, 44, 24)
        c2 = ui_card("chat_window.png", 560, 34, 100, 44, 24)
        c3 = ui_card("buffy_phone.png", 268, 42, 100, 44, 24)
        e1 = eo5(prog(tt, 0.0, 0.26)); e2 = eo5(prog(tt, 0.07, 0.33)); e3 = eo5(prog(tt, 0.14, 0.42))
        put(im, c1, lerp(300, 372, e1), lerp(1420, 720, e1), "mm", alpha=clamp(prog(tt, 0.0, 0.06)), scale=lerp(1.15, 1.0, e1), angle=-11 + 3 * p)
        put(im, c2, lerp(800, 706, e2), lerp(1480, 930, e2), "mm", alpha=clamp(prog(tt, 0.07, 0.13)), scale=lerp(1.15, 1.0, e2), angle=10 - 4 * p)
        put(im, c3, 620, lerp(1560, 1250, e3), "mm", alpha=clamp(prog(tt, 0.14, 0.2)), scale=lerp(0.75, 1.0, e3), angle=4)
        s = 120   # one line that fits 966 px: CODE. CHAT. BUFFY.
        pop_line(im, ["CODE.", "CHAT.", "BUFFY."], [34.115, 34.24, 34.40], "anton", s, (248, 250, 246), 540, 300, tracking=2, align="center", t=t,
                 shadow=dict(blur=20, off=(0, 10), opacity=0.75), from_scale=1.5, fill_overrides=[GOLD, LIME, (248, 250, 246)])
        return im, 4.4, 0.6

    if t < 35.35:
        # ---- c5: YOUR COMPUTER SLEEPS. (callback)
        tt = t - 34.725
        p = clamp(tt / 0.625)
        im = radial_bg((W, H), (14, 26, 40), (4, 7, 12), 0.5, 0.35, 1.15).convert("RGBA")
        add_glow(im, 300, 520, 520, SKY, 0.22, 2.4)
        add_glow(im, 840, 1400, 520, GOLD, 0.16, 2.4)
        overlay(im, INK, 0.7 * (1 - eo3(clamp(tt / 0.08))))
        card = ui_card("buffy_app.png", 860, 42, 112, 48, 28)
        put(im, card, 540, lerp(1150, 1070, eo3(clamp(p * 1.9))), "mm", alpha=clamp(tt * 12), scale=lerp(1.26, 1.0, eo3(clamp(tt / 0.26))), angle=-2.6 + 0.8 * p)
        # dim the card as "the computer sleeps"
        dim = 0.42 * eo3(prog(tt, 0.24, 0.46))
        if dim > 0:
            overlay(im, (6, 10, 18), dim * 0.6)
        s = 128
        pop_line(im, ["YOUR", "COMPUTER"], [34.74, 34.80], "anton", s, (248, 250, 246), 540, 236, tracking=2, align="center", t=t,
                 shadow=dict(blur=18, off=(0, 9), opacity=0.8), from_scale=1.4)
        pop_line(im, ["SLEEPS."], [34.90], "anton", s, (255, 214, 150), 540, 372, tracking=2, align="center", t=t,
                 shadow=dict(blur=18, off=(0, 9), opacity=0.8), from_scale=1.45)
        return im, 4.6, 0.62

    if t < BURST_START:
        # ---- c6: BUFFY DOESN'T. (callback)
        tt = t - 35.35
        p = clamp(tt / 0.625)
        im = bg_dark(t, 0.4, 0.18)
        overlay(im, INK, 0.65 * (1 - eo3(clamp(tt / 0.08))))
        speed_lines(im, 420, 760, t, LIME, 44, 0.3, 380, seed=17)
        ring_burst(im, 380, 760, t, 35.36, color=LIME, d0=160, d1=1300, life=0.55, width=16, alpha=0.8)
        ph = ui_card("buffy_phone.png", 300, 46, 100, 46, 26)
        put(im, ph, 840, 1320, "mm", alpha=clamp(tt * 12), scale=lerp(0.8, 1.0, clamp(pop(tt, 0.0, 0.35, 2.0))), angle=7 - 2 * p)
        s = fit_size("DOESN'T.", "anton", 930, 230, 2)
        slam(im, "BUFFY", "anton", 150, (238, 255, 222), 540 - 150, 356, t, 35.36, tracking=2, rot=-1.5, shadow=dict(blur=20, off=(0, 10), opacity=0.8), from_scale=1.5)
        slam(im, "DOESN'T.", "anton", s, (176, 255, 104), 540, 590, t, 35.40, tracking=2, rot=-1.5,
             shadow=dict(blur=24, off=(0, 12), opacity=0.85, color=(10, 30, 0)), from_scale=1.62)
        highlight_bar(im, 540 - text_w("DOESN'T.", "anton", s, 2) / 2, 590 + int(s * 0.5), int(text_w("DOESN'T.", "anton", s, 2)) + 20, 18, LIME, prog(tt, 0.06, 0.3))
        return im, 4.6, 0.64

    # ---- c7: six rapid words, then blackout before the drop
    words = [("PROJECTS", (248, 250, 246), (10, 16, 12)), ("CHATS", GREEN, (248, 250, 246)), ("REMINDERS", (248, 250, 246), (64, 140, 70)),
             ("ALERTS", LIME, (7, 12, 9)), ("SHOPPING", INK, GOLD), ("BOOKINGS", (248, 250, 246), (28, 72, 34))]
    k = int(clamp((t - BURST_START) / BURST_SLICE, 0, 5.999))   # slices from timeline.py
    tt = (t - BURST_START) - k * BURST_SLICE
    word, fg, bg = words[k]
    if isinstance(bg, tuple) and bg in (GREEN,):
        im = radial_bg((W, H), (104, 172, 92), (54, 116, 58), 0.5, 0.5, 1.2).convert("RGBA")
    elif bg == GOLD:
        im = radial_bg((W, H), (246, 190, 108), (176, 112, 44), 0.5, 0.5, 1.2).convert("RGBA")
    elif bg == (64, 140, 70):
        im = radial_bg((W, H), (70, 150, 78), (30, 84, 42), 0.5, 0.5, 1.2).convert("RGBA")
    elif bg == (28, 72, 34):
        im = radial_bg((W, H), (34, 86, 42), (7, 20, 12), 0.5, 0.5, 1.2).convert("RGBA")
    else:
        im = radial_bg((W, H), (18, 30, 26), (5, 8, 8), 0.5, 0.5, 1.15).convert("RGBA")
        add_glow(im, 540, 900, 720, GREEN, 0.3, 2.3)
    speed_lines(im, 540, 920, t, fg if bg == INK else (255, 255, 255), 52, 0.34, 340, seed=20 + k)
    # fast flash words (about 3 frames each): no clipping, readable from the first frame
    s = fit_size(word, "anton", 850, 250, 2)
    ang = [-2.0, 1.6, -1.2, 2.0, -1.6, 1.4][k]
    shd = dict(blur=20, off=(0, 12), opacity=0.45 if bg != INK else 0.85, color=(0, 0, 0))
    slam(im, word, "anton", s, fg, 540, 905 + [0, -30, 20, -10, 30, 0][k], t, BURST_START + k * BURST_SLICE, tracking=2, rot=ang,
         shadow=shd, from_scale=1.26, in_dur=0.12, fade=16.0)
    overlay(im, (255, 255, 255), 0.32 * (1 - eo3(clamp(tt / 0.035))))
    # count ticks (dots) bottom
    light_tick = fg in (GREEN, LIME)
    for i in range(6):
        on = i <= k
        put_pill(im, 540 + (i - 2.5) * 44, 1740, 28 if on else 24, 12,
                 INK if light_tick else fg, alpha=(1.0 if on else 0.32) if light_tick else (0.95 if on else 0.42))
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
    ("PROJECTS", (248, 250, 246), 232, 372, -2.0, LIME),
    ("CHATS", GOLD, 292, 360, 1.6, LIME),
    ("REMINDERS", (248, 250, 246), 212, 372, -1.0, GREEN_BR),
    ("ALERTS", LIME, 310, 360, 2.0, LIME),
    ("SHOPPING", (248, 250, 246), 250, 372, -1.6, GOLD),
    ("BOOKINGS", GOLD, 250, 366, 1.6, LIME),
    ("HANDLED.", LIME, 300, 356, 0.0, LIME),
]


def drop_plate_part(t, f):
    lt = t - 36.60
    hit = math.exp(-lt * 6.5) if lt < 0.9 else 0.0
    z = (1.10 - 0.10 * eo5(prog(t, 36.60, 37.02))) * (1 + 0.055 * prog(t, 37.0, 41.6))
    dx = 20 * hit * math.sin(lt * 70)
    dy = 20 * hit * math.cos(lt * 61)
    shot_t = min(t, 41.80)
    cyb = lerp(0.50, 0.465, eio(prog(t, 36.6, 41.6)))
    im = plate("buffy", shot_t, zoom=z, cy=cyb, dx=dx, dy=dy)
    bxf = plate_xf("buffy", shot_t, zoom=z, cy=cyb, dx=dx, dy=dy)   # same crop/zoom as the plate, so the phone quad stays locked

    tr = track("buffy", bxf[4])
    if tr:
        src = screen_mock("buffy_phone", state=1)
        pq = xf_quad(tr["phone"], bxf)
        paste_quad(im, src, pq, opacity=0.97)
        cxp, cyp, wp, hp = quad_center(pq)
        add_glow(im, cxp, cyp, 160, (205, 255, 175), 0.34 + 0.35 * hit, 2.4)

    sparkles(im, t, 36.62, 420, 880, n=24, color=LIME, radius=660, seed=9, dur=0.95, size=38)
    ring_burst(im, 540, 880, t, 36.62, color=LIME, d0=200, d1=1350, life=0.65, width=16, alpha=0.75)
    ring_burst(im, 540, 880, t, 36.72, color=GOLD, d0=150, d1=1050, life=0.75, width=8, alpha=0.55)
    overlay(im, (255, 255, 255), 0.8 * math.exp(-lt * 16) if lt < 0.35 else 0)

    veil(im, (4, 8, 10, 200), (4, 8, 10, 0), 0, 780, 1.2)
    veil(im, (4, 8, 10, 0), (4, 8, 10, 100), 1350, H, 1.0)

    starts = [word_time("list", w[0].rstrip(".")) for w in _DROP_WORDS]
    shd = dict(blur=24, off=(0, 14), opacity=0.85, color=(0, 4, 2))
    for i, (text, fill, size, cy, rot, accent) in enumerate(_DROP_WORDS):
        tin = starts[i]
        tout = starts[i + 1] if i + 1 < len(starts) else None
        if t < tin - 0.01:
            continue
        if tout is not None and t > tout + 0.2:
            continue
        s = fit_size(text, "anton", 984, size, tracking=2)
        tw = text_w(text, "anton", s, tracking=2)
        a_out = 1 - prog(t, tout, tout + 0.16) if tout else 1.0
        # underline glow bar
        ww = prog(t, tin + 0.03, tin + 0.26) * a_out
        highlight_bar(im, 540 - tw / 2 - 4, cy + int(s * 0.50), int(tw) + 12, 16, accent, ww, alpha=0.95)
        slam(im, text, "anton", s, fill, 540, cy, t, tin, t_out=tout, tracking=2, rot=rot, shadow=shd, from_scale=1.62)
        # chapter counter
        cnt = f"{i + 1:02d}"
        put_pill(im, 176, 232, 236, 62, (8, 14, 11), alpha=0.55 * a_out, outline=0, radius=31)
        text_with_shadow(im, cnt, "bar_b", 46, accent, 176 - 8, 231, "rm", alpha=a_out, tracking=2, blur=6, off=(0, 3), opacity=0.4)
        text_with_shadow(im, "/ 07", "bar_b", 40, (248, 250, 246), 176 + 8, 232, "lm", alpha=0.75 * a_out, tracking=2, blur=6, off=(0, 3), opacity=0.4)
        # small icon badge next to the word
        icn = ["doc", "chat", "clock", "bell", "bag", "calendar", "check"][i]
        p_ic = clamp(pop(t, tin + 0.10, 0.28, 2.4))
        if p_ic > 0.01 and a_out > 0.02:
            bx = 540 + tw / 2 + 4
            by = cy - int(s * 0.40)
            put(im, pill_sprite(84, 84, accent, 255, radius=42), bx, by, "mm", alpha=clamp(p_ic * 2) * a_out, scale=p_ic)
            icon(im, icn, bx, by, 48, INK, alpha=a_out, scale=p_ic)
        if i == 6:
            # hold: pulsing badge ring + sub pill
            ring_burst(im, 540, cy + int(s * 0.5), t, tin + 0.12, color=LIME, d0=120, d1=1100, life=0.6, width=12, alpha=0.6)
            ring_burst(im, 540, cy + int(s * 0.5), t, tin + 0.72, color=LIME, d0=120, d1=900, life=0.6, width=8, alpha=0.45)
            pa = prog(t, tin + 0.18, tin + 0.40)
            if pa > 0:
                put_pill_text(im, "BY BUFFY", "bar_b", 46, INK, LIME, 540, cy + int(s * 0.50) + 78, alpha=pa, tracking=5, pad_x=34, pad_y=12,
                              scale=lerp(0.6, 1.0, clamp(pop(t, tin + 0.18, 0.32, 2.0))), shadow_opacity=0.3)

    # exit: push toward the phone + flash
    xq = eio(prog(t, 41.42, 41.60))
    if xq > 0:
        overlay(im, (255, 255, 255), 0.85 * xq ** 1.4)
    return im, 4.4, 0.62


_MONTAGE = [
    dict(kind="projects", a=41.60),
    dict(kind="chats", a=42.225),
    dict(kind="reminders", a=42.85),
    dict(kind="alerts", a=43.475),
    dict(kind="shopping", a=44.10),
    dict(kind="bookings", a=44.725),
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

    if kind == "projects":
        im = bg_dark(t, 0.36, 0.16)
        speed_lines(im, 540, 1020, t, (200, 255, 180), 36, 0.2, 400, seed=31)
        card = ui_card("code_app.png", 850, 42, 115, 50, 28)
        put(im, card, 540, lerp(1070, 1010, eo5(p)), "mm", alpha=clamp(lt * 20), scale=lerp(1.28, 1.02, eo3(clamp(lt / 0.24))), angle=-4.5 + 1.2 * p)
        word, fg, size = "PROJECTS", (248, 250, 246), fit_size("PROJECTS", "anton", 960, 214, 2)
        accent = LIME
    elif kind == "chats":
        im = bg_light(t, 0)
        # real Chat output: the "Docs" card answers "Plan a long weekend in Lisbon for two" (full-contrast screen on cream)
        card = ui_card("chat_doc0.png", 610, 44, 110, 50, 28)
        put(im, card, 540, lerp(1170, 1098, eo5(p)), "mm", alpha=clamp(lt * 20), scale=lerp(1.2, 1.0, eo3(clamp(lt / 0.24))) * (1 + 0.02 * p), angle=3.5 - 1.2 * p)
        word, fg, size, accent = "CHATS", INK, fit_size("CHATS", "anton", 960, 236, 2), GOLD
        add_flare(im, 820, 620, 300, (255, 214, 150), 0.35 * (1 - p))
    elif kind == "reminders":
        im = radial_bg((W, H), (106, 174, 94), (46, 110, 54), 0.5, 0.42, 1.15).convert("RGBA")
        add_glow(im, 540, 1080, 620, (190, 255, 170), 0.22, 2.3)
        card = ui_card("free_phone.png", 420, 52, 115, 48, 30, border=6, border_color=(248, 250, 246))
        put(im, card, 540, lerp(1130, 1066, eo5(p)), "mm", alpha=clamp(lt * 20), scale=lerp(1.2, 1.0, eo3(clamp(lt / 0.24))) * (1 + 0.02 * p), angle=-4 + 1.5 * p)
        word, fg, size, accent = "REMINDERS", (248, 250, 246), fit_size("REMINDERS", "anton", 964, 188, 2), (248, 250, 246)
        overlay(im, (255, 255, 255), 0.7 * (1 - eo3(clamp(lt / 0.08))))
    elif kind == "alerts":
        im = bg_dark(t, 0.22, 0.30)
        speed_lines(im, 540, 1020, t, GOLD, 34, 0.2, 420, seed=37)
        card = ui_card("free_ad.png", 770, 44, 115, 50, 28)
        put(im, card, 540, lerp(1090, 1030, eo5(p)), "mm", alpha=clamp(lt * 20), scale=lerp(1.24, 1.0, eo3(clamp(lt / 0.24))) * (1 + 0.02 * p), angle=3.5 - 1.2 * p)
        word, fg, size, accent = "ALERTS", GOLD, 258, GOLD
    elif kind == "shopping":
        im = bg_light(t, 1)
        card = ui_card("buffy_phone.png", 430, 54, 110, 48, 28)
        put(im, card, 540, lerp(1130, 1064, eo5(p)), "mm", alpha=clamp(lt * 20), scale=lerp(1.2, 1.0, eo3(clamp(lt / 0.24))) * (1 + 0.02 * p), angle=-4 + 1.5 * p)
        word, fg, size = "SHOPPING", INK, fit_size("SHOPPING", "anton", 960, 212, 2)
        accent = LIME
    else:
        im = radial_bg((W, H), (40, 34, 16), (8, 7, 6), 0.5, 0.4, 1.15).convert("RGBA")
        add_glow(im, 540, 800, 700, GOLD, 0.30, 2.3)
        add_glow(im, 540, 1300, 560, GREEN, 0.25, 2.4)
        card = ui_card("buffy_app.png", 860, 44, 115, 50, 30, border=5, border_color=(242, 180, 92))
        put(im, card, 540, lerp(1100, 1030, eo5(p)), "mm", alpha=clamp(lt * 20), scale=lerp(1.22, 1.0, eo3(clamp(lt / 0.24))) * (1 + 0.02 * p), angle=-3.5 + 1.2 * p)
        word, fg, size, accent = "BOOKINGS", (248, 250, 246), fit_size("BOOKINGS", "anton", 960, 212, 2), GOLD
        overlay(im, (255, 255, 255), 0.45 * (1 - eo3(clamp(lt / 0.08))))

    s = size
    tw = text_w(word, "anton", s, 2)
    y_w = 322
    if kind in ("shopping", "chats"):
        hl = LIME if kind == "shopping" else GOLD
        highlight_bar(im, 540 - tw / 2 - 8, y_w, int(tw) + 18, int(s * 0.96), hl, prog(lt, 0.02, 0.22), radius=int(s * 0.13))
        slam(im, word, "anton", s, INK, 540, y_w, t, m["a"], tracking=2, rot=-1.5 if kind == "shopping" else 1.5, from_scale=1.5,
             shadow=dict(blur=14, off=(0, 8), opacity=0.18))
    else:
        slam(im, word, "anton", s, fg, 540, y_w, t, m["a"], tracking=2, rot=[-1.8, 1.5, -1.2, 1.8, -1.5, 1.4][idx], from_scale=1.55,
             shadow=dict(blur=22, off=(0, 12), opacity=0.8, color=(0, 0, 0)) if fg != INK else dict(blur=12, off=(0, 6), opacity=0.12))
        highlight_bar(im, 540 - tw / 2 - 4, y_w + int(s * 0.50), int(tw) + 12, 14, accent, prog(lt, 0.04, 0.26), alpha=0.95)
    # index dots: light backgrounds use ink, green uses white, dark uses the accent colour
    light_bg = kind in ("chats", "shopping")
    for i in range(6):
        cx_d = 540 + (i - 2.5) * 46
        if i == idx:
            col = (248, 250, 246) if kind == "reminders" else (INK if light_bg else accent)
            wd = int(24 + 24 * eo3(prog(lt, 0.0, 0.14)))
            put_pill(im, cx_d, 1836, wd, 12, col, alpha=0.96)
        else:
            put_pill(im, cx_d, 1836, 24, 12, (20, 26, 22) if light_bg else (248, 250, 246), alpha=0.30 if light_bg else 0.34)
    if kind != "reminders" and kind != "chats":
        overlay(im, (255, 255, 255), 0.5 * (1 - eo3(clamp(lt / 0.07))))
    if t > 45.30:
        overlay(im, (0, 0, 0), eio(prog(t, 45.30, 45.40)))
    return im, 4.4, 0.6


def scene_drop(t, f):
    if t < 41.60:
        return drop_plate_part(t, f)
    return drop_montage(t, f)


# =========================================================================== H. ASK (45.40-56.00)
def scene_ask(t, f):
    # ------------------------------------------------------------------ 45.40-47.62 HOW IS IT FREE?
    if t < 47.62:
        im = radial_bg((W, H), (12, 30, 22), (3, 7, 6), 0.5, 0.42, 1.15).convert("RGBA")
        add_glow(im, 540, 760 + 30 * math.sin(t * 1.4), 760, GREEN, 0.30, 2.4)
        add_glow(im, 540, 1040, 420, LIME, 0.14 + 0.06 * math.sin(t * 2.2), 2.2)
        overlay(im, (0, 0, 0), 1 - eo3(prog(t, 45.40, 45.60)))
        brand_bug(im, t, "dark", since=45.5)
        # pulsing dot before the question
        if t < 45.95:
            pa = 1 - prog(t, 45.86, 45.95)
            for k in range(2):
                ph = ((t - 45.40) * 1.6 - k * 0.5) % 1.0
                put_ring(im, 540, 900, int(60 + 260 * ph), 4, LIME, alpha=0.5 * (1 - ph) * pa)
            add_glow(im, 540, 900, 80, LIME, 0.85 * pa * (0.65 + 0.35 * math.sin(t * 16)), 2.0)
            add_glow(im, 540, 900, 30, (255, 255, 255), 0.9 * pa, 1.6)
        shd = dict(blur=24, off=(0, 14), opacity=0.85, color=(0, 3, 2))
        th = word_time("howfree", "how"); ti = word_time("howfree", "is"); tit = word_time("howfree", "it"); tf = word_time("howfree", "free")
        s1 = fit_size("HOW IS", "anton", 950, 252, 2)
        pop_line(im, ["HOW", "IS"], [th, ti], "anton", s1, (248, 250, 246), 80, 430, tracking=2, t=t, shadow=shd, rot=-1.4, from_scale=1.45)
        pop_line(im, ["IT"], [tit], "anton", s1, (248, 250, 246), 80, 430 + int(s1 * 1.03), tracking=2, t=t, shadow=shd, rot=-1.4, from_scale=1.45)
        s3 = 336
        y3 = 1000
        if t >= tf - 0.02:
            ring_burst(im, 440, y3, t, tf, color=LIME, d0=180, d1=1400, life=0.7, width=18, alpha=0.75)
            ring_burst(im, 440, y3, t, tf + 0.08, color=GREEN_BR, d0=140, d1=1100, life=0.8, width=10, alpha=0.6)
            sparkles(im, t, tf, 440, y3, n=18, color=LIME, radius=620, seed=41, dur=0.9, size=34)
            slam(im, "FREE?", "anton", s3, LIME, 80 + text_w("FREE?", "anton", s3, 2) / 2, y3, t, tf, tracking=2, rot=-1.4,
                 shadow=dict(blur=28, off=(0, 16), opacity=0.8, color=(4, 18, 2)), from_scale=1.75)
        # slow breathing while held
        if t > tf + 0.5:
            add_glow(im, 440, y3, 480, LIME, 0.10 + 0.05 * math.sin((t - tf) * 5.0), 2.2)
        # (no burnt-in caption: HOW IS IT FREE? is on screen word for word)
        # green ring swept by a cream circle wipe (fast, no flat frames)
        r1 = 2300 * eio(prog(t, 47.22, 47.44))
        if r1 > 1:
            circle_wipe(im, 540, 860, r1, (108, 176, 96))
        r2 = 2500 * eio(prog(t, 47.38, 47.60))
        if r2 > 1:
            circle_wipe(im, 540, 860, r2, (250, 251, 249))
        return im, 4.4, 0.64

    # ------------------------------------------------------------------ 47.62-50.50 NON-INTRUSIVE ADS
    if t < 50.50:
        im = bg_light(t, 1)
        overlay(im, (250, 251, 249), 1 - eo3(prog(t, 47.62, 47.82)))
        brand_bug(im, t, "light", since=47.7)
        exitq = eio(prog(t, 50.20, 50.50))
        offx = -420 * exitq
        pill_tag(im, "THE ANSWER", "bar_b", 36, (255, 255, 255), GREEN_DK, 64 + offx, 126, t, 47.64, tracking=5, pad_x=26, pad_y=11)
        shd = dict(blur=10, off=(0, 5), opacity=0.10)
        t1, t2, t3, t4, t5 = word_time("ads", "Non-intrusive"), word_time("ads", "ads"), word_time("ads", "pay"), word_time("ads", "for"), word_time("ads", "it")
        s_h = fit_size("Non-intrusive ads", "gsf", 920, 116, tracking=-2)
        pop_line(im, ["Non-intrusive", "ads"], [t1 - 0.08, t2], "gsf", s_h, INK, 62 + offx, 222, tracking=-2, t=t, from_scale=1.22, popdur=0.22, shadow=shd, alpha=1 - exitq)
        s_h2 = fit_size("pay for it.", "gsf", 920, 116, tracking=-2)
        pop_line(im, ["pay", "for", "it."], [t3, t4, t5], "gsf", s_h2, (38, 120, 62), 62 + offx, 338, tracking=-2, t=t, from_scale=1.22, popdur=0.2, alpha=1 - exitq)
        x_pay = 64 + offx
        wp = prog(t, t5 + 0.02, t5 + 0.34)
        highlight_bar(im, x_pay, 338 + 54, int(text_w("pay for it.", "gsf", s_h2, -2)), 10, GREEN, wp, alpha=(1 - exitq) * 0.95, radius=5)

        ent = eo5(prog(t, 47.62, 48.14))
        card = ui_card("free_ad.png", 760, 46, 118, 52, 30)
        ccx, ccy, ccr = 506 + offx, lerp(1310, 1002, ent) + 5 * math.sin(t * 1.5), lerp(-7.5, -2.2, eback(prog(t, 47.62, 48.24), 1.2)) + 0.35 * math.sin(t * 0.9)
        put(im, card, ccx, ccy, "mm", alpha=clamp(prog(t, 47.62, 47.84)) * (1 - exitq), scale=lerp(1.14, 1.0, ent) * (1 + 0.03 * exitq), angle=ccr)
        # callout ring around the real ad banner inside the card
        if t > 48.42:
            bq = clamp(pop(t, 48.42, 0.35, 2.2))
            a_call = clamp(prog(t, 48.42, 48.55)) * (1 - exitq)
            bw, bh = 706, 156
            glow = pill_sprite(bw + 30, bh + 30, GOLD, 70, radius=(bh + 30) // 2)
            put(im, glow, ccx, ccy - 2, "mm", alpha=0.55 * a_call * (0.75 + 0.25 * math.sin(t * 7)), scale=lerp(0.88, 1.0, bq) * (1 + 0.03 * math.sin(t * 5)), angle=ccr)
            ring = pill_sprite(bw, bh, (0, 0, 0), 0, outline=7, outline_color=GOLD, radius=bh // 2)
            put(im, ring, ccx, ccy - 2, "mm", alpha=a_call, scale=lerp(0.82, 1.0, bq), angle=ccr)
            # badge
            put_pill_text(im, "ONE QUIET AD", "bar_k", 42, INK, GOLD, ccx - 200, ccy - 108, alpha=a_call, tracking=4, pad_x=24, pad_y=9,
                          scale=lerp(0.6, 1.0, bq), rot=-4, shadow_opacity=0.35)
        # phone with the mobile view
        if t > 48.90:
            pp = clamp(pop(t, 48.90, 0.4, 2.0))
            ph = ui_card("free_phone.png", 232, 42, 95, 42, 24)
            put(im, ph, 892 + offx, 1240 + 5 * math.sin(t * 1.7 + 1) + (1 - clamp(pp)) * 50, "mm", alpha=clamp(pp * 2.5) * (1 - exitq), scale=lerp(0.7, 1.0, clamp(pp)) * (1 + 0.03 * exitq), angle=7.0 + 0.5 * math.sin(t * 1.1))
        # stamp "FREE FOR YOU"
        if t > 49.50:
            sp_ = clamp(pop(t, 49.50, 0.34, 2.4))
            put_pill_text(im, "FREE FOR YOU", "bar_k", 50, INK, GREEN_BR, 792 + offx, 712, alpha=clamp(sp_ * 2) * (1 - exitq), tracking=4, pad_x=30, pad_y=11,
                          scale=lerp(1.7, 1.0, sp_), rot=7, shadow_opacity=0.35)
            ring_burst(im, 792 + offx, 712, t, 49.52, color=GREEN_BR, d0=80, d1=420, life=0.45, width=8, alpha=0.6)
        # (no burnt-in caption: the headline above is the same sentence)
        return im, 2.4, 0.24

    # ------------------------------------------------------------------ 50.50-54.10 WHY IT IS FREE
    if t < 54.10:
        im = bg_light(t, 0)
        add_glow(im, 880, 420 + 30 * math.sin(t * 0.9), 620, GREEN, 0.22, 2.3)
        brand_bug(im, t, "light", since=50.5)
        off = (1 - eo5(prog(t, 50.28, 50.66))) * 420
        exitq = ei3(prog(t, 54.02, 54.10))
        # heading line
        tcw = word_time("whyfree", "chatting"); twi = word_time("whyfree", "with"); tbu = word_time("whyfree", "Buffy"); tis = word_time("whyfree", "is", 1)
        pill_tag(im, "THAT IS WHY", "bar_b", 36, (248, 250, 246), INK, 64 + off, 160, t, 50.52, tracking=5, pad_x=26, pad_y=11)
        s_h = fit_size("Chatting with Buffy is", "gsf", 946, 86, tracking=-2)
        pop_line(im, ["Chatting", "with", "Buffy", "is"], [tcw, twi, tbu, tis], "gsf", s_h, INK, 64 + off, 224, tracking=-2, t=t, from_scale=1.2, popdur=0.2,
                 shadow=dict(blur=10, off=(0, 5), opacity=0.10))
        tf = word_time("whyfree", "free"); tu = word_time("whyfree", "unlimited"); tand = word_time("whyfree", "and")
        s_f = 336
        fwid = text_w("FREE,", "anton", s_f, 1)
        fcx = 58 + off + fwid / 2
        if t >= tf - 0.02:
            ring_burst(im, fcx, 492, t, tf, color=GREEN_BR, d0=160, d1=1200, life=0.65, width=14, alpha=0.7)
            sparkles(im, t, tf, fcx, 492, n=16, color=GREEN, radius=560, seed=51, dur=0.85, size=30)
            slam(im, "FREE,", "anton", s_f, GREEN, fcx, 492, t, tf, tracking=1, rot=-1.5,
                 shadow=dict(blur=24, off=(0, 14), opacity=0.30, color=(32, 79, 0)), from_scale=1.8)
        if t >= tand - 0.02:
            p = eo5(prog(t, tand - 0.02, tand + 0.2))
            text_with_shadow(im, "AND", "gsf", 74, (30, 52, 36), 66 + off, 760 + 24 * (1 - p), "lm", alpha=clamp(p * 2.5), blur=8, off=(0, 4), opacity=0.1, tracking=1)
        s_u = fit_size("UNLIMITED.", "anton", 946, 204, 1)
        uw = text_w("UNLIMITED.", "anton", s_u, 1)
        ucx = 54 + off + uw / 2
        if t >= tu - 0.06:
            highlight_bar(im, 48 + off, 966, int(uw) + 26, int(s_u * 1.03), LIME, prog(t, tu - 0.06, tu + 0.24), alpha=0.98, radius=int(s_u * 0.16))
            slam(im, "UNLIMITED.", "anton", s_u, INK, ucx, 966, t, tu, tracking=1, rot=-0.8, from_scale=1.7)
            sparkles(im, t, tu + 0.06, ucx, 966, n=12, color=GREEN, radius=560, seed=57, dur=0.7, size=22)
        # real UI lockup below
        if t > 51.95:
            pe = eo5(prog(t, 51.95, 52.45))
            app = ui_card("buffy_app.png", 590, 38, 105, 46, 26)
            put(im, app, lerp(400, 468, pe) + off, lerp(1640, 1408, pe) + 5 * math.sin(t * 1.4), "mm", alpha=clamp(prog(t, 51.95, 52.15)), scale=lerp(1.12, 1.0, pe), angle=lerp(-8, -2.6, pe) + 0.4 * math.sin(t * 0.9))
        if t > 52.95:
            pp = clamp(pop(t, 52.95, 0.4, 2.0))
            ph = ui_card("buffy_phone.png", 224, 42, 95, 42, 24)
            put(im, ph, 898 + off, lerp(1500, 1388, eo5(clamp(pp))) + 5 * math.sin(t * 1.6 + 1), "mm", alpha=clamp(pp * 2.5), scale=lerp(0.72, 1.0, clamp(pp)), angle=7.0 + 0.5 * math.sin(t * 1.1))
        if exitq > 0:
            overlay(im, (8, 18, 13), exitq)
        return im, 2.4, 0.24

    # ------------------------------------------------------------------ 54.10-56.00 PRE-LOGO BUILD
    im = bg_dark(t, 0.36 + 0.10 * prog(t, 55.0, 56.0), 0.16)
    brand_bug(im, t, "dark", since=54.3)
    # rising particles
    rng = np.random.default_rng(77)
    rise = prog(t, 54.10, 56.0)
    for i in range(46):
        x0 = rng.uniform(40, 1040); sp = rng.uniform(0.35, 1.0); ph = rng.uniform(0, 1); sz = rng.uniform(5, 20)
        y = H + 40 - ((ph + rise * sp * 1.6) % 1.2) * (H + 120)
        a = (0.25 + 0.65 * sp) * (0.6 + 0.4 * math.sin(t * 6 + i)) * (1 - 0.4 * prog(t, 55.7, 56.0))
        add_glow(im, x0 + 30 * math.sin(t * 2 + i), y, sz * 2.2, LIME if i % 3 else GOLD, a, 2.0)
    # speed lines + shake grow
    sl = prog(t, 55.0, 56.0)
    if sl > 0:
        speed_lines(im, 540, 800, t, (200, 255, 180), 54, 0.34 * sl, 480 - 140 * sl, seed=61, width=6)
    es = eo5(prog(t, 54.12, 54.66))
    gs = 1.0 + 0.14 * ei3(prog(t, 55.0, 56.0))
    add_glow(im, 540, 790, 560 + 160 * sl, GREEN, 0.34 + 0.12 * sl, 2.3)
    lw = int(740 * lerp(0.88, 1.0, es) * gs)
    put_logo(im, "cream", lw, 540, 790, "mm", alpha=clamp(es * 1.8), scale=1.0)
    # light sweep across the wordmark
    sw = prog(t, 54.55, 55.35)
    if 0 < sw < 1:
        add_flare(im, lerp(180, 900, sw), 790, 240, (255, 255, 255), 0.55 * math.sin(sw * math.pi), 25)
    if t >= 54.50:
        p = clamp(pop(t, 54.50, 0.36, 2.0))
        put_pill_text(im, "ONE FREE AI, FOR EVERYTHING.", "bar_b", 46, (248, 250, 246), (22, 60, 34), 540, 962 + 12 * (1 - clamp(p)), alpha=clamp(p * 2.5),
                      tracking=4, pad_x=34, pad_y=14, scale=lerp(0.7, 1.0, clamp(p)), shadow_opacity=0.3, outline=2, outline_color=(120, 200, 100))
    ring_burst(im, 540, 790, t, 55.10, color=LIME, d0=200, d1=1500, life=0.8, width=14, alpha=0.6)
    # burst into white
    bq = eio(prog(t, 55.70, 56.0))
    if bq > 0:
        add_glow(im, 540, 800, 220 + 1500 * bq, (240, 255, 228), 0.95 * bq, 1.7)
        overlay(im, (255, 255, 255), 0.96 * bq ** 1.6)
    shk = (2 + 12 * sl)
    return roll(im, shk * math.sin(t * 88), shk * math.cos(t * 71)), 4.4, 0.62


# =========================================================================== I. LOGO (56.00-63.40)
def scene_logo(t, f):
    t_fb = word_time("logo", "Freebuff")
    t_one = word_time("logo", "One"); t_free = word_time("logo", "free"); t_ai = word_time("logo", "AI")
    t_for = word_time("logo", "for"); t_every = word_time("logo", "everything")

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
    # sweeping reflection light across the floor logo while holding
    if t > 60.2:
        ph = ((t - 60.2) / 2.8) % 1.0
        add_flare(im, lerp(80, 1020, ph), 1140, 360, (255, 255, 255), 0.20 * math.sin(ph * math.pi), 24)

    veil(im, (3, 6, 8, 165), (3, 6, 8, 0), 0, 760, 1.25)
    veil(im, (3, 6, 8, 0), (3, 6, 8, 165), 1250, H, 1.15)

    shd = dict(blur=18, off=(0, 9), opacity=0.75, color=(0, 0, 0))
    # eyebrow wordmark
    if t >= t_fb - 0.02:
        pp = clamp(pop(t, t_fb - 0.02, 0.36, 2.0))
        put_logo(im, "cream", int(250 * lerp(0.7, 1.0, pp)), 540, 252, "mm", alpha=clamp(pp * 2.2), scale=1.0)
        add_glow(im, 540, 252, 260, LIME, 0.28 * (1 - prog(t, t_fb, t_fb + 0.7)), 2.2)
        highlight_bar(im, 540 - 130, 306, 260, 8, LIME, prog(t, t_fb + 0.06, t_fb + 0.4), alpha=0.95, radius=4)

    # top line: ONE FREE AI.
    s_t = fit_size("ONE FREE AI.", "gsf", 930, 132, tracking=-2)
    pop_line(im, ["One", "free", "AI."], [t_one, t_free, t_ai], "gsf", s_t, (248, 250, 246), 540, 430, tracking=-2, align="center", t=t,
             from_scale=1.3, popdur=0.22, shadow=shd, fill_overrides=[(248, 250, 246), LIME, (248, 250, 246)])

    # bottom line: FOR EVERYTHING.
    s_b = fit_size("FOR EVERYTHING.", "anton", 964, 198, tracking=2)
    bw = text_w("FOR EVERYTHING.", "anton", s_b, tracking=2)
    y_b = 1372
    if t >= t_for - 0.02:
        wp = prog(t, t_every + 0.02, t_every + 0.34)
        if wp > 0:
            x_ev = 540 - bw / 2 + text_w("FOR ", "anton", s_b, tracking=2)
            highlight_bar(im, x_ev - 4, y_b + int(s_b * 0.50), int(text_w("EVERYTHING.", "anton", s_b, tracking=2)) + 16, 16, LIME, wp, alpha=0.95)
        pop_line(im, ["FOR", "EVERYTHING."], [t_for, t_every], "anton", s_b, (248, 250, 246), 540, y_b, tracking=2, align="center", t=t,
                 from_scale=1.5, popdur=0.22, shadow=shd, fill_overrides=[(248, 250, 246), LIME])
        if t >= t_every:
            sparkles(im, t, t_every + 0.04, 540, y_b, n=14, color=LIME, radius=600, seed=81, dur=0.85, size=28)

    # CTA
    if t >= 60.26:
        pa = clamp(pop(t, 60.26, 0.42, 1.9))
        pulse_s = 1 + 0.018 * math.sin((t - 60.26) * 2 * math.pi * 0.7) if t > 60.7 else 1.0
        sc = lerp(0.55, 1.0, clamp(pa)) * pulse_s
        cw, chh = 664, 108
        cyc = 1600
        add_glow(im, 540, cyc, 320, GREEN_BR, 0.35 * clamp(pa), 2.3)
        put(im, pill_sprite(cw, chh, (95, 160, 82), 255, radius=54), 540, cyc, "mm", alpha=clamp(pa * 2.5), scale=sc)
        put(im, pill_sprite(cw - 8, chh - 8, (0, 0, 0), 0, outline=3, outline_color=(190, 240, 170), radius=50), 540, cyc, "mm", alpha=0.55 * clamp(pa * 2.5), scale=sc)
        text_with_shadow(im, "Start free at freebuff.com", "gsf", 49, (255, 255, 255), 540 - 26, cyc - 1, "mm", alpha=clamp(pa * 2.5), scale=sc, blur=6, off=(0, 3), opacity=0.3)
        icon(im, "arrow", 540 + 258, cyc, 46, (255, 255, 255), alpha=clamp(pa * 2.5), scale=sc)
    if t >= 60.78:
        a = clamp(prog(t, 60.78, 61.1))
        text_with_shadow(im, "Chatting with Buffy is free and unlimited.", "bar_m", 40, (248, 250, 246), 540, 1712, "mm", alpha=0.82 * a, tracking=1, blur=8, off=(0, 4), opacity=0.6)

    return im, 3.4, 0.62
