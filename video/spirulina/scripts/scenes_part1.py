#!/usr/bin/env python3
"""Scenes part 1: hook, meet, care, systems, pond."""
from __future__ import annotations

from film_common import *


# =========================================================================== A. HOOK (0.00-4.30)
def scene_hook(t, f):
    ex = eio(prog(t, 4.02, 4.30))
    z = (1.075 - 0.075 * eo3(prog(t, 0.0, 0.5))) * (1 + 0.05 * prog(t, 0.3, 4.0)) * (1 + 0.20 * ex * ex)
    sh = 14 * math.exp(-t * 8.5) if t < 0.6 else 0.0
    dx = sh * math.sin(t * 92)
    dy = sh * math.cos(t * 77)
    im = plate("micro", min(t, 4.19), zoom=z, cy=0.47, dx=dx, dy=dy)

    # veils for type legibility
    veil(im, (2, 8, 7, 185), (2, 8, 7, 0), 0, 950, 1.25)
    veil(im, (2, 8, 7, 0), (2, 8, 7, 115), 1240, H, 1.0)
    add_glow(im, 980, 1780, 620, GREEN, 0.16, 2.4)

    shd = dict(blur=18, off=(0, 10), opacity=0.85, color=(0, 4, 3))

    # ---------------- title 1: THIS WATER IS NOT FOR DRINKING.
    if t < 2.56:
        outq = eio(prog(t, 2.30, 2.52))
        a = 1 - outq
        s1 = fit_size("THIS WATER", "anton", 946, 196, tracking=2)
        y1 = 252 - 30 * outq
        y2 = y1 + int(s1 * 1.03)
        y3 = y2 + int(s1 * 1.03)
        t1 = word_time("hook1", "This"); t2 = word_time("hook1", "water"); t3 = word_time("hook1", "is")
        t4 = word_time("hook1", "not"); t5 = word_time("hook1", "for"); t6 = word_time("hook1", "drinking")
        pop_line(im, ["THIS", "WATER"], [t1, t2], "anton", s1, (246, 249, 242), 82, y1, tracking=2, t=t, shadow=shd,
                 alpha=a, from_scale=1.42, rot=-1.2)
        s2 = fit_size("IS NOT FOR", "anton", 946, 196, tracking=2)
        pop_line(im, ["IS", "NOT", "FOR"], [t3 - 0.02, t4 - 0.02, t5], "anton", s2, (246, 249, 242), 82, y2, tracking=2, t=t, shadow=shd,
                 alpha=a, from_scale=1.38, rot=-1.2)
        s3 = fit_size("DRINKING.", "anton", 960, 232, tracking=2)
        pop_line(im, ["DRINKING."], [t6], "anton", s3, (240, 190, 110), 82, y3, tracking=2, t=t, shadow=shd,
                 alpha=a, from_scale=1.5, rot=-1.2)
        # gold underline swipe on DRINKING.
        wp = prog(t, t6 + 0.04, t6 + 0.34)
        highlight_bar(im, 78, y3 + int(s3 * 0.50), int(text_w("DRINKING.", "anton", s3, 2)) + 26, 18, GOLD, wp, alpha=0.95 * a)
        # ripple rings around the title when "water" lands
        ring_burst(im, 540, 700, t, t2, color=GREEN_BR, d0=140, d1=1100, life=0.7, width=8, alpha=0.4)
        # small tag at bottom
        if t > t3:
            pp = clamp(pop(t, t3, 0.32, 1.9))
            put_pill_text(im, "ALKALINE WATER", "bar_b", 42, (246, 249, 242), (16, 66, 42), 540, 1488 + 8 * math.sin(t * 2.2),
                          alpha=clamp(pp * 2) * a, tracking=5, pad_x=32, pad_y=13, scale=lerp(0.7, 1.0, pp), outline=2, outline_color=(120, 200, 140), shadow_opacity=0.3)

    # ---------------- title 2: IT'S A FARM.
    if t >= 2.62:
        ti = word_time("hook2", "It's"); ta = word_time("hook2", "a"); tfm = word_time("hook2", "farm")
        outq = eio(prog(t, 3.98, 4.20))
        a = 1 - outq
        s_a = fit_size("IT'S A", "anton", 900, 214, tracking=2)
        y1 = 304 - 34 * outq
        y2 = y1 + int(s_a * 1.02)
        add_glow(im, 440, y2 + 20, 620, LIME, 0.26 * (1 - prog(t, tfm, tfm + 0.8)), 2.2)
        pop_line(im, ["IT'S", "A"], [ti, ta], "anton", s_a, (246, 249, 242), 82, y1, tracking=2, t=t,
                 shadow=dict(blur=22, off=(0, 12), opacity=0.85, color=(0, 4, 3)), alpha=a, from_scale=1.45, rot=-1.2)
        s_f = fit_size("FARM.", "anton", 952, 344, tracking=2)
        pop_line(im, ["FARM."], [tfm - 0.02], "anton", s_f, (154, 255, 96), 78, y2, tracking=2, t=t,
                 shadow=dict(blur=26, off=(0, 14), opacity=0.85, color=(4, 24, 4)), alpha=a, from_scale=1.62, rot=-1.2)
        wp = prog(t, tfm + 0.05, tfm + 0.38)
        highlight_bar(im, 76, y2 + int(s_f * 0.50), int(text_w("FARM.", "anton", s_f, 2)) + 28, 22, LIME, wp, alpha=0.95 * a)
        ring_burst(im, 520, y2, t, tfm + 0.04, color=LIME, d0=160, d1=1350, life=0.65, width=14, alpha=0.7)
        sparkles(im, t, tfm + 0.04, 520, y2, n=16, color=GOLD, radius=600, seed=4, dur=0.85, size=30)
        if t >= tfm + 0.05:
            pp = clamp(pop(t, tfm + 0.05, 0.36, 2.0))
            put_pill_text(im, "A SPIRULINA FARM", "bar_b", 44, (246, 249, 242), (16, 66, 42), 62 + pill_width("A SPIRULINA FARM", "bar_b", 44, 5, 30) / 2, 136,
                          alpha=clamp(pp * 2.2) * a, tracking=5, pad_x=30, pad_y=13, scale=lerp(0.7, 1.0, pp), outline=2, outline_color=(140, 220, 150), shadow_opacity=0.3)
            # floating chip about the water
            pc = clamp(pop(t, tfm + 0.30, 0.38, 2.0))
            spc = bubble_sprite("Warm. Alkaline. Alive.", "arch_sb", 39, INK, (246, 249, 242), max_w=640, pad_x=30, pad_y=20,
                                radius=40, shadow=True, icon_name="helix", icon_color=GREEN_DK)
            put(im, spc, 540 + 6 * math.sin(t * 1.8), 1310 + 7 * math.cos(t * 1.5), "mm", alpha=clamp(pc * 2.4) * a, scale=lerp(0.55, 1.0, clamp(pc)) * (1 + 0.02 * math.sin(t * 5)), angle=-2.5 + 1.0 * math.sin(t * 1.3))

    if ex > 0:
        overlay(im, (246, 249, 242), ex ** 1.1)
    return im, 4.6, 0.70


# =========================================================================== B. MEET SPIRULINA (4.30-11.75)
def scene_meet(t, f):
    im = bg_light(t, 0)
    if t < 4.60:
        overlay(im, (248, 251, 245), 1 - eo3(prog(t, 4.30, 4.58)))
    brand_bug(im, t, "light", since=4.38)

    t_meet = word_time("meet", "Meet"); t_spi = word_time("meet", "Spirulina")
    t_a = word_time("meet", "a"); t_cya = word_time("meet", "cyanobacterium")
    t_that = word_time("meet", "that"); t_farm = word_time("meet", "farms"); t_light = word_time("meet", "light")

    # ------------------------------------------------------------ B1: meet Spirulina
    if t < 8.62:
        exitq = eio(prog(t, 8.12, 8.52))
        ent = eo5(prog(t, 4.30, 4.98))
        push = 1 + 0.03 * prog(t, 4.3, 8.3)

        pill_tag(im, "THE ORGANISM", "bar_b", 36, (255, 255, 255), GREEN, 64, 172, t, 4.36, tracking=5, pad_x=26, pad_y=11)

        s_h = fit_size("Meet Spirulina.", "arch", 946, 120, tracking=-3)
        pop_line(im, ["Meet", "Spirulina."], [t_meet, t_spi], "arch", s_h, INK, 62, 296, tracking=-3, t=t, alpha=1 - exitq,
                 from_scale=1.26, popdur=0.22, shadow=dict(blur=10, off=(0, 5), opacity=0.10))

        # sub line 1: A cyanobacterium.
        pop_line(im, ["A"], [t_a], "arch_sb", 60, (30, 62, 44), 64, 410, tracking=0, t=t, alpha=1 - exitq, from_scale=1.10, popdur=0.16,
                 shadow=dict(blur=8, off=(0, 4), opacity=0.06))
        s_c = fit_size("cyanobacterium.", "arch", 946, 74, tracking=-1)
        pop_line(im, ["cyanobacterium."], [t_cya], "arch", s_c, (20, 92, 58), 64, 494, tracking=-1, t=t, alpha=1 - exitq,
                 from_scale=1.16, popdur=0.18, shadow=dict(blur=8, off=(0, 4), opacity=0.08))
        if t >= t_cya:
            wp = prog(t, t_cya + 0.02, t_cya + 0.34)
            highlight_bar(im, 62, 546, int(text_w("cyanobacterium.", "arch", s_c, -1)), 10, GREEN, wp, alpha=(1 - exitq) * 0.95, radius=5)

        # sub line 2: that farms light.
        s_2 = 60
        x2 = 64
        w_that = text_w("that ", "arch_sb", s_2, 0)
        w_farm = text_w("farms ", "arch_sb", s_2, 0)
        pop_line(im, ["that", "farms"], [t_that, t_farm], "arch_sb", s_2, (30, 62, 44), x2, 626, tracking=0, t=t, alpha=1 - exitq, from_scale=1.1, popdur=0.16,
                 shadow=dict(blur=8, off=(0, 4), opacity=0.06))
        xl = x2 + w_that + w_farm
        pop_line(im, ["light."], [t_light], "arch", s_2, (20, 110, 62), xl, 626, tracking=0, t=t, alpha=1 - exitq, from_scale=1.18, popdur=0.18)
        if t >= t_light:
            wp = prog(t, t_light + 0.02, t_light + 0.32)
            highlight_bar(im, xl - 4, 662, int(text_w("light.", "arch", s_2, 0)) + 8, 9, LIME, wp, alpha=(1 - exitq) * 0.95, radius=4)

        # decorative rings + drifting motes
        put_ring(im, 560, 1100, 840, 3, GREEN, alpha=0.20 * (1 - exitq) * ent)
        ang = t * 0.65
        add_flare(im, 560 + 420 * math.cos(ang), 1100 + 420 * math.sin(ang), 44, GOLD, 0.85 * (1 - exitq) * ent, ang * 30)
        add_glow(im, 230, 1340, 320, GOLD, 0.20 * (1 - exitq), 2.3)

        # real photo card: spirulina farm (Peter Potrowl, CC BY-SA 4.0)
        ph = photo_card("spirulina-farm.jpg", 870, 42, 112, 48, 28)
        px_ = 540 - 820 * exitq
        py_ = lerp(1390, 1130, ent) + 6 * math.sin(t * 1.5) - 40 * exitq
        pr = lerp(-8.0, -2.4, eback(prog(t, 4.30, 5.04), 1.1)) + 0.42 * math.sin(t * 0.85) - 12 * exitq
        psc = lerp(1.14, 1.0, ent) * push * (1 + 0.02 * math.exp(-max(0.0, t - (t_spi + 0.02)) * 5) if t > t_spi else 1.0)
        put(im, ph, px_, py_, "mm", alpha=clamp(prog(t, 4.30, 4.54)) * (1 - exitq), scale=psc, angle=pr)

        # circular macro inset from the 3D micro plate
        if t >= 4.70:
            p2 = prog(t, 4.70, 5.28)
            e2 = eback(p2, 1.5)
            mc = plate_card("micro", 236, 118, 95, 42, 24, border=6, border_color=(246, 249, 242), crop=(170, 690, 910, 1430))
            mx_ = lerp(950, 846, eo5(p2)) + 620 * exitq
            my_ = lerp(820, 780, eo5(p2)) + 7 * math.sin(t * 1.7 + 1.0) - 30 * exitq
            put(im, mc, mx_, my_, "mm", alpha=clamp(prog(t, 4.70, 4.86)) * (1 - exitq), scale=lerp(0.72, 1.0, e2) * push, angle=lerp(15, 6, e2) + 1.4 * math.sin(t * 1.1 + 0.5))
            add_glow(im, mx_, my_, 210, LIME, 0.22 * (1 - exitq) * ent, 2.4)

        # photo credit (small, required for CC BY-SA)
        if t >= 4.9:
            a_c = clamp(prog(t, 4.9, 5.2)) * (1 - exitq)
            text_with_shadow(im, "Photo: Peter Potrowl · CC BY-SA 4.0", "mono", 22, (70, 92, 76), 66, 1538, "lm", alpha=0.80 * a_c, blur=4, off=(0, 2), opacity=0.05, tracking=0)

    # ------------------------------------------------------------ B2: feed it light and bicarbonate
    if t >= 8.28:
        pill_tag(im, "FEED IT", "bar_b", 38, (246, 249, 242), INK, 64, 172, t, 8.32, tracking=4, pad_x=26, pad_y=11)

        s_l = 322
        yl = 430
        lcx = 60 + text_w("LIGHT.", "anton", s_l, 1) / 2
        if t >= t_light - 0.02:
            ring_burst(im, lcx, yl, t, t_light, color=LIME, d0=140, d1=1050, life=0.6, width=14, alpha=0.75)
            ring_burst(im, lcx, yl, t, t_light + 0.06, color=GREEN, d0=100, d1=850, life=0.7, width=8, alpha=0.55)
            sparkles(im, t, t_light, lcx, yl, n=16, color=LIME, radius=520, seed=11, dur=0.85, size=32)
            slam(im, "LIGHT.", "anton", s_l, GREEN, lcx, yl, t, t_light, tracking=1, rot=-1.5,
                 shadow=dict(blur=22, off=(0, 14), opacity=0.24, color=(16, 66, 42)), from_scale=1.82)

        t_bi = word_time("feed", "bicarbonate")
        t_it = word_time("feed", "it", 1); t_gr = word_time("feed", "grows")
        s_b = fit_size("BICARBONATE.", "anton", 956, 168, 1)
        bw = text_w("BICARBONATE.", "anton", s_b, 1)
        bcx = 54 + bw / 2
        if t >= t_bi - 0.05:
            hp = prog(t, t_bi - 0.05, t_bi + 0.24)
            highlight_bar(im, 50, 706, int(bw) + 16, int(s_b * 1.03), LIME, hp, alpha=0.98, radius=int(s_b * 0.16))
            if hp > 0.5:
                sparkles(im, t, t_bi + 0.05, bcx, 706, n=12, color=GREEN, radius=480, seed=23, dur=0.7, size=22)
            slam(im, "BICARBONATE.", "anton", s_b, INK, bcx, 706, t, t_bi, tracking=1, rot=-0.8, from_scale=1.62)

        # small connector + giant GROWS.
        if t >= t_it - 0.05:
            p = eo5(prog(t, t_it - 0.05, t_it + 0.2))
            put_pill_text(im, "AND IT", "bar_b", 42, (255, 255, 255), INK, 138, 858, alpha=clamp(p * 2.4), tracking=4, pad_x=24, pad_y=10,
                          scale=lerp(0.7, 1.0, clamp(pop(t, t_it - 0.05, 0.24, 2.0))), shadow_opacity=0.25)
        s_g = fit_size("GROWS.", "anton", 956, 310, 1)
        gw = text_w("GROWS.", "anton", s_g, 1)
        gcx = 58 + gw / 2
        yg = 1102
        if t >= t_gr - 0.02:
            ring_burst(im, gcx, yg, t, t_gr, color=GREEN_BR, d0=180, d1=1280, life=0.65, width=14, alpha=0.7)
            sparkles(im, t, t_gr + 0.03, gcx, yg, n=18, color=GOLD, radius=560, seed=31, dur=0.85, size=30)
            slam(im, "GROWS.", "anton", s_g, (20, 92, 58), gcx, yg, t, t_gr, tracking=1, rot=-1.2,
                 shadow=dict(blur=24, off=(0, 14), opacity=0.24, color=(16, 66, 42)), from_scale=1.7)
        if t >= t_gr + 0.22:
            a = clamp(prog(t, t_gr + 0.22, t_gr + 0.48))
            text_with_shadow(im, "Warm water.", "arch_sb", 40, (36, 72, 50), 64, 1362, "lm", alpha=a * 0.92, blur=8, off=(0, 4), opacity=0.08)
            text_with_shadow(im, "Alkaline pH. Soft, steady light.", "arch_sb", 40, (36, 72, 50), 64, 1416, "lm", alpha=a * 0.92, blur=8, off=(0, 4), opacity=0.08)
        # floating 3D farm card lower right
        if t >= 9.35:
            pp = clamp(pop(t, 9.35, 0.44, 2.0))
            pc = plate_card("pond", 300, 38, 96, 42, 24, border=5, border_color=(246, 249, 242))
            put(im, pc, 896 + (1 - clamp(pp)) * 90, 1585 + 6 * math.sin(t * 1.6 + 1), "mm", alpha=clamp(pp * 2.4), scale=lerp(0.68, 1.0, clamp(pp)) * 0.94, angle=5.0 + 0.6 * math.sin(t * 1.1))
            add_glow(im, 896, 1580, 260, LIME, 0.22, 2.4)

        # exit green wipe to next section
        overlay(im, GREEN, eio(prog(t, 11.55, 11.75)))
    return im, 2.4, 0.24


# =========================================================================== C. CARE (11.75-18.60)
def scene_care(t, f):
    im = bg_light(t, 1)
    overlay(im, GREEN, 1 - eo3(prog(t, 11.75, 12.04)))
    brand_bug(im, t, "light", since=11.95)
    exitq = eio(prog(t, 18.36, 18.60))

    pill_tag(im, "WHAT A FARM DOES", "bar_b", 36, (246, 249, 242), GREEN_DK, 64, 150, t, 11.86, tracking=5, pad_x=26, pad_y=11)
    s_h = fit_size("Balance is everything.", "arch", 952, 96, tracking=-3)
    pop_line(im, ["Balance", "is", "everything."], [11.82, 11.96, 12.06], "arch", s_h, INK, 62, 258, tracking=-3, t=t,
             from_scale=1.24, popdur=0.2, shadow=dict(blur=10, off=(0, 5), opacity=0.10))

    # tag chips light up on the spoken word
    tags = ["Warmth", "Mixing", "Oxygen", "Nutrients"]
    t_act = [13.30, 14.04, 15.40, 16.62]
    x = 64.0
    for i, tg in enumerate(tags):
        tw = text_w(tg, "bar_b", 44, 1)
        w_ = int(tw + 44)
        h_ = 56
        on = t >= t_act[i] - 0.03
        cx = x + w_ / 2
        if on:
            pp = clamp(pop(t, t_act[i] - 0.03, 0.28, 2.2))
            put(im, pill_sprite(w_, h_, GREEN, 255), cx, 344, "mm", alpha=clamp(pp * 2), scale=lerp(0.72, 1.0, pp))
            text_with_shadow(im, tg, "bar_b", 44, (255, 255, 255), cx, 343, "mm", alpha=clamp(pp * 2), scale=lerp(0.8, 1.0, pp), tracking=1, blur=6, off=(0, 3), opacity=0.3)
        else:
            put(im, pill_sprite(w_, h_, (226, 238, 222), 255), cx, 344, "mm")
            text_with_shadow(im, tg, "bar_b", 44, (62, 96, 68), cx, 343, "mm", tracking=1, blur=6, off=(0, 3), opacity=0.05)
        x += w_ + 12

    # central macro card reacts to each arrival
    arrivals = [(13.34, -1), (14.08, 1), (15.44, -1), (16.66, 1)]
    react = sum(d * 9 * math.exp(-max(0, t - a) * 3.0) * math.sin(max(0, t - a) * 13) for a, d in arrivals if t >= a)
    hero = plate_card("micro", 372, 46, 108, 48, 28, border=5, border_color=(248, 251, 245), crop=(150, 420, 930, 1520))
    pe = eo5(prog(t, 11.78, 12.40))
    px_ = 540 + 0.5 * react
    py_ = lerp(1390, 1010, pe) + 6 * math.sin(t * 1.4) - 10 * react
    pr = lerp(-8.0, -1.8, pe) + 0.7 * math.sin(t * 0.8) + react * 0.55
    psc = lerp(0.9, 1.0, pe) * (1 + 0.012 * math.sin(t * 1.2)) * (1 + 0.16 * exitq)
    add_glow(im, 540, 1010, 480, GREEN, 0.17, 2.3)
    put(im, hero, px_, py_, "mm", alpha=clamp(prog(t, 11.78, 11.95)) * (1 - exitq ** 2), scale=psc, angle=pr)

    cards = [
        (13.34, 296, 482, -2.4, "sun", "Warmth", "Warm water \u00b7 30\u201337 \u00b0C", 572),
        (14.08, 772, 602, 2.2, "bubbles", "Mixing", "Keeps cells in light \u00b7 gas exchange", 572),
        (15.44, 296, 1272, -2.0, "helix", "Oxygen", "Carbon in \u00b7 oxygen out", 560),
        (16.66, 772, 1392, 2.2, "drop", "Nutrients", "Bicarbonate \u00b7 nitrate \u00b7 trace metals", 572),
    ]
    for i, (tin, cx, cy, rot, ic, title, sub, w_) in enumerate(cards):
        if t < tin - 0.02:
            continue
        p = clamp(pop(t, tin, 0.42, 2.1))
        sp = feature_card(ic, title, sub, w_)
        dirx = -1 if cx < 540 else 1
        x = cx + (1 - clamp(p)) * 120 * dirx
        y = cy + (1 - clamp(p)) * 46 + 5 * math.sin(t * 1.8 + i * 1.3)
        r = rot + (1 - clamp(p)) * 9 * dirx
        sc = lerp(0.62, 1.0, clamp(p)) * (1 + 0.02 * math.sin(t * 2.1 + i))
        a = clamp(p * 3.0) * (1 - exitq)
        icx = x - (w_ / 2) + 72
        ring_burst(im, icx, y, t, tin + 0.04, color=GREEN_BR, d0=40, d1=230, life=0.45, width=5, alpha=0.55)
        put(im, sp, x, y, "mm", alpha=a, scale=sc, angle=r)

    draw_captions(im, t, "light", y=1612, size=58)
    overlay(im, INK, exitq ** 1.4)
    return im, 2.4, 0.24


# =========================================================================== D. SYSTEMS (18.60-24.00)
def scene_systems(t, f):
    im = bg_dark(t, 0.34, 0.16)
    overlay(im, INK, 1 - eo3(prog(t, 18.60, 18.90)))
    brand_bug(im, t, "dark", since=18.85)
    exitf = prog(t, 23.70, 24.0)

    wm = clamp(pop(t, 18.78, 0.5, 1.4))
    add_glow(im, 540, 900, 560, GREEN, 0.16 * wm, 2.2)
    put_logo(im, "cream", int(700 * lerp(0.86, 1.0, wm)), 540, 880, "mm", alpha=0.075 * wm, angle=-2.0)
    put_ring(im, 540, 900, 920, 2, GREEN, alpha=0.24)
    put_ring(im, 540, 900, 700, 1, GREEN, alpha=0.13)
    ang = t * 0.8
    add_flare(im, 540 + 460 * math.cos(ang), 900 + 460 * math.sin(ang), 46, LIME, 0.85, ang * 40)
    add_flare(im, 540 + 350 * math.cos(-ang * 1.3 + 1), 900 + 350 * math.sin(-ang * 1.3 + 1), 34, GOLD, 0.7, 0)

    t_op = word_time("suite", "Open"); t_po = word_time("suite", "ponds")
    t_cl = word_time("suite", "Closed"); t_tu = word_time("suite", "tubes")
    t_ca = word_time("suite", "Careful"); t_co = word_time("suite", "control")
    if t >= t_op - 0.06:
        eyebrow = "WHAT A FARM USES"
        pw_eb = pill_width(eyebrow, "bar_b", 40, 5, 30)
        pill_tag(im, eyebrow, "bar_b", 40, INK, LIME, 540 - pw_eb / 2, 152, t, t_op - 0.06, tracking=5, pad_x=30, pad_y=12, shadow_opacity=0.0)

    push = 1 + 0.04 * prog(t, 21.3, 24.0)
    up = -18 * prog(t, 21.3, 24.0)

    # --- Open ponds (real farm photo)
    if t >= t_op + 0.10:
        p = eo5(prog(t, t_op + 0.10, t_op + 0.66))
        ph = photo_card("spirulina-farm.jpg", 752, 30, 112, 48, 28)
        cy = lerp(820, 610, p) + up + 6 * math.sin(t * 1.0)
        rr = lerp(-11.0, -3.4, p) + 0.45 * math.sin(t * 0.9)
        put(im, ph, 540, cy, "mm", alpha=clamp(p * 2.2), scale=lerp(1.24, 1.0, p) * push, angle=rr)
        add_flare(im, 300, 392, 260, (190, 255, 170), 0.40 * (1 - prog(t, t_po + 0.1, t_po + 0.7)))
        pill_tag(im, "OPEN PONDS", "bar_k", 56, INK, GREEN_BR, 98, 392, t, t_po + 0.12, tracking=4, pad_x=30, pad_y=10, shadow_opacity=0.35, rot=-3.4)

    # --- Closed tubes (real tubular photobioreactor photo)
    if t >= t_cl - 0.02:
        p = eo5(prog(t, t_cl - 0.02, t_cl + 0.42))
        ch = photo_card("tubular-pbr.jpg", 752, 30, 112, 48, 28)
        cy = lerp(940, 880, p) + up + 6 * math.sin(t * 1.1 + 1.0)
        rr = lerp(9.0, 2.6, p) + 0.45 * math.sin(t * 1.05 + 1.0)
        put(im, ch, 528, cy, "mm", alpha=clamp(p * 2.6), scale=lerp(1.24, 1.0, p) * push, angle=rr)
        add_flare(im, 800, 700, 240, (255, 225, 170), 0.38 * (1 - prog(t, t_tu + 0.1, t_tu + 0.7)))
        pill_tag(im, "CLOSED TUBES", "bar_k", 56, INK, GOLD, 706, 668, t, t_tu + 0.12, tracking=4, pad_x=30, pad_y=10, shadow_opacity=0.35, rot=2.6)

    # --- Careful control (3D photobioreactor)
    if t >= t_ca - 0.04:
        p = clamp(pop(t, t_ca - 0.04, 0.45, 1.7))
        rc = plate_card("reactor", 310, 38, 108, 46, 28, border=4, border_color=(248, 251, 245), crop=(0, 120, 1080, 1800))
        cx = 834
        cy = lerp(1250, 1130, eo5(clamp(p))) + up + 6 * math.sin(t * 1.3 + 2.0)
        rr = 5.0 + 0.6 * math.sin(t * 1.0 + 0.3) + (1 - clamp(p)) * 10
        add_glow(im, 834, 1130, 300, LIME, 0.20, 2.4)
        put(im, rc, cx, cy, "mm", alpha=clamp(p * 3), scale=lerp(0.72, 1.0, clamp(p)) * push, angle=rr)
        add_flare(im, 950, 800, 240, (215, 255, 190), 0.42 * (1 - prog(t, t_co + 0.1, t_co + 0.7)))
        pill_tag(im, "CAREFUL CONTROL", "bar_k", 52, INK, LIME, 604, 1034, t, t_co + 0.12, tracking=4, pad_x=28, pad_y=10, shadow_opacity=0.35, rot=4.0)

    # bottom lockup pill
    if t >= 21.85:
        put_pill_text(im, "OUTDOORS OR INDOORS", "bar_b", 40, (246, 249, 242), (12, 42, 30), 540, 1708, alpha=clamp(pop(t, 21.85, 0.35, 1.7)),
                      tracking=5, pad_x=34, pad_y=14, shadow_opacity=0.3, outline=2, outline_color=(120, 200, 140))

    # photo credit
    if t >= 19.6:
        text_with_shadow(im, "Photos: Peter Potrowl, AlgaEnergy (CC BY-SA 4.0) \u00b7 IGV Biotech (CC BY-SA 3.0)", "mono", 19, (196, 214, 202), 540, 1846, "mm", alpha=0.72, blur=4, off=(0, 2), opacity=0.5)

    # exit: warm flare sweep + overlay into the sunrise
    if exitf > 0:
        fx = lerp(-200, 1300, eio(exitf))
        add_flare(im, fx, 820, 620, (255, 226, 180), 0.95 * math.sin(exitf * math.pi) ** 0.5)
        light_streak(im, fx, 900, 520, 1500, (255, 236, 205), 0.75, 18)
        overlay(im, (255, 236, 210), eo3(exitf) ** 1.2)
    return im, 4.0, 0.62


# =========================================================================== E. SUNRISE FARM (24.00-32.00)
def scene_pond(t, f):
    z = 1.03 + 0.06 * prog(t, 24.0, 32.0)
    cyz = lerp(0.52, 0.47, eio(prog(t, 24.0, 32.0)))
    im = plate("pond", t, zoom=z, cy=cyz)
    overlay(im, (255, 236, 210), 1 - eo3(prog(t, 24.0, 24.32)))

    veil(im, (4, 8, 12, 190), (4, 8, 12, 0), 0, 1010, 1.2)
    veil(im, (4, 8, 12, 0), (4, 8, 12, 150), 1230, H, 1.12)
    shd = dict(blur=20, off=(0, 11), opacity=0.82, color=(6, 5, 4))

    # ---------- block 1: AT SUNRISE, LIGHT REACHES EVERY CHANNEL.
    if t < 27.06:
        a = 1 - eio(prog(t, 26.70, 27.00))
        dy = -110 * eio(prog(t, 26.70, 27.00))
        pp = clamp(pop(t, word_time("sun", "At") - 0.04, 0.35, 1.7))
        put_logo(im, "cream", 208, 62, 148, "lt", alpha=clamp(pp * 1.5) * a, scale=lerp(0.7, 1.0, pp))
        s = fit_size("AT SUNRISE,", "anton", 950, 168, tracking=2)
        s2 = fit_size("LIGHT REACHES", "anton", 950, 168, tracking=2)
        s3 = fit_size("EVERY CHANNEL.", "anton", 954, 178, tracking=2)
        y1 = 330 + dy
        y2 = y1 + int(s * 1.03)
        y3 = y2 + int(s2 * 1.03)
        ta, tsr = word_time("sun", "At"), word_time("sun", "sunrise")
        tl, tr = word_time("sun", "light"), word_time("sun", "reaches")
        te, tc = word_time("sun", "every"), word_time("sun", "channel")
        pop_line(im, ["AT", "SUNRISE,"], [ta - 0.04, tsr], "anton", s, (246, 249, 242), 80, y1, tracking=2, t=t, shadow=shd, alpha=a, rot=-1.2, from_scale=1.4)
        pop_line(im, ["LIGHT", "REACHES"], [tl, tr], "anton", s2, (246, 249, 242), 80, y2, tracking=2, t=t, shadow=shd, alpha=a, rot=-1.2, from_scale=1.4)
        pop_line(im, ["EVERY", "CHANNEL."], [te, tc], "anton", s3, (246, 249, 242), 80, y3, tracking=2, t=t, shadow=shd, alpha=a, rot=-1.2, from_scale=1.42,
                 fill_overrides=[(246, 249, 242), (154, 255, 96)])
        wp = prog(t, tc + 0.03, tc + 0.36)
        highlight_bar(im, 78, y3 + int(s3 * 0.50), int(text_w("CHANNEL.", "anton", s3, 2)) + 24, 18, LIME, wp, alpha=0.95 * a)
        # light arcs rippling across the water
        for k in range(3):
            ph = (t * 0.9 - k * 0.33) % 1.0
            put_ring(im, 540, 1180, int(160 + 520 * ph), 3, LIME, alpha=0.35 * (1 - ph) * prog(t, 24.5, 24.9) * (1 - prog(t, 26.4, 26.8)), progress=0.72)

    # ---------- block 2: PADDLE WHEELS KEEP THE CULTURE MOVING.
    if 27.02 <= t < 29.92:
        a = clamp(prog(t, 27.02, 27.16)) * (1 - eio(prog(t, 29.62, 29.88)))
        dy = -120 * eio(prog(t, 29.62, 29.88))
        s = fit_size("PADDLE WHEELS", "anton", 952, 142, tracking=2)
        s2 = fit_size("KEEP THE CULTURE", "anton", 950, 112, tracking=2)
        s3 = fit_size("MOVING.", "anton", 952, 250, tracking=2)
        y1 = 286 + dy
        y2 = y1 + 158
        y3 = y2 + 214
        tp, tw = word_time("mix", "Paddle"), word_time("mix", "wheels")
        tk, tt, tcu = word_time("mix", "keep"), word_time("mix", "the"), word_time("mix", "culture")
        tm = word_time("mix", "moving")
        pop_line(im, ["PADDLE", "WHEELS"], [tp, tw], "anton", s, (246, 249, 242), 80, y1, tracking=2, t=t, shadow=shd, alpha=a, rot=-1.2, from_scale=1.4)
        pop_line(im, ["KEEP", "THE", "CULTURE"], [tk, tt, tcu], "anton", s2, (246, 249, 242), 80, y2, tracking=2, t=t, shadow=shd, alpha=a, rot=-1.2, from_scale=1.35)
        pop_line(im, ["MOVING."], [tm], "anton", s3, (240, 190, 110), 80, y3, tracking=2, t=t, shadow=shd, alpha=a, rot=-1.2, from_scale=1.5)
        wp = prog(t, tm + 0.04, tm + 0.36)
        highlight_bar(im, 78, y3 + int(s3 * 0.50), int(text_w("MOVING.", "anton", s3, 2)) + 24, 18, GOLD, wp, alpha=0.95 * a)
        ring_burst(im, 500, y3, t, tm + 0.04, color=GOLD, d0=140, d1=1100, life=0.65, width=10, alpha=0.55)
        # spinning ripple around the paddle wheel side
        for k in range(2):
            ph = (t * 1.4 - k * 0.5) % 1.0
            put_ring(im, 760, 1130, int(120 + 360 * ph), 4, (246, 249, 242), alpha=0.35 * (1 - ph) * a, progress=0.65)

    # ---------- block 3: THE CULTURE KEEPS GROWING.
    if t >= 29.98:
        s = fit_size("THE CULTURE", "anton", 952, 168, tracking=2)
        s2 = fit_size("KEEPS GROWING.", "anton", 954, 184, tracking=2)
        y1 = 322
        y2 = y1 + int(s * 1.04)
        ta, tb, tc, td = word_time("grow", "The"), word_time("grow", "culture"), word_time("grow", "keeps"), word_time("grow", "growing")
        pop_line(im, ["THE", "CULTURE"], [ta, tb], "anton", s, (246, 249, 242), 80, y1, tracking=2, t=t, shadow=shd, rot=-1.2, from_scale=1.4)
        pop_line(im, ["KEEPS", "GROWING."], [tc, td], "anton", s2, (246, 249, 242), 80, y2, tracking=2, t=t, shadow=shd, rot=-1.2, from_scale=1.45,
                 fill_overrides=[(246, 249, 242), (154, 255, 96)])
        wp = prog(t, td + 0.02, td + 0.34)
        highlight_bar(im, 78, y2 + int(s2 * 0.50), int(text_w("GROWING.", "anton", s2, 2)) + 24, 18, LIME, wp, alpha=0.95)
        sparkles(im, t, td + 0.04, 600, y2, n=12, color=(255, 224, 160), radius=520, seed=5, dur=0.8, size=26)
        if t >= 30.85:
            p = clamp(pop(t, 30.85, 0.42, 2.0))
            spc = feature_card("bubbles", "Oxygen released", "Carbon in \u00b7 oxygen out", 500, title_fg_override=INK, icon_bg=GREEN_DK)
            put(im, spc, 720 + (1 - clamp(p)) * 90, 690 + (1 - clamp(p)) * 30 + 5 * math.sin(t * 1.8), "mm", alpha=clamp(p * 2.6), scale=lerp(0.6, 1.0, clamp(p)), angle=4.0)

    # exit flash into build
    fq = eo3(prog(t, 31.84, 32.0))
    if fq > 0:
        overlay(im, (255, 252, 244), 0.92 * fq)
        add_flare(im, 540, 520, int(300 + 700 * fq), (255, 245, 220), 0.9 * fq)
    return im, 4.4, 0.66

