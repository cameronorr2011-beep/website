#!/usr/bin/env python3
"""Scenes part 1: hook, meet, tasks, suite, dawn."""
from __future__ import annotations

from film_common import *


# =========================================================================== A. HOOK (0.00-4.30)
def scene_hook(t, f):
    ex = eio(prog(t, 4.00, 4.30))
    z = (1.085 - 0.085 * eo3(prog(t, 0.0, 0.5))) * (1 + 0.05 * prog(t, 0.3, 3.98)) * (1 + 0.22 * ex * ex)
    sh = 16 * math.exp(-t * 8.5) if t < 0.6 else 0.0
    dx = sh * math.sin(t * 92)
    dy = sh * math.cos(t * 77)
    shot_t = min(t, 4.19)
    im = plate("night", shot_t, zoom=z, cy=0.46, dx=dx, dy=dy)
    nxf = plate_xf("night", shot_t, zoom=z, cy=0.46, dx=dx, dy=dy)   # same crop/zoom as the plate, so quads stay locked

    tr = track("night", nxf[4])
    if tr:
        # laptop screen: real product UI (mock) glowing, then dies at ~1.13 s
        if t < 1.46:
            dim = 1.0 - eio(prog(t, 1.04, 1.30))
            gl = prog(t, 0.98, 1.10) * (1 - prog(t, 1.10, 1.2))
            src = screen_mock("night_code", bright=clamp(dim * (1 + 0.6 * gl), 0.0, 1.25))
            lq = xf_quad(tr["laptop"], nxf)
            paste_quad(im, src, lq, opacity=clamp((1.44 - t) / 0.10))
            cxl, cyl, wl, hl = quad_center(lq)
            add_glow(im, cxl, cyl, 210, (150, 205, 255), 0.30 * dim * (1 + 1.4 * gl), 2.4)
            if gl > 0.01:
                add_flare(im, cxl, cyl, int(wl * 1.3), (220, 240, 255), 0.5 * gl)
        # phone wakes at ~2.05 s
        wake = prog(t, 2.04, 2.24)
        if wake > 0:
            b = eo3(wake)
            src = screen_mock("buffy_phone", state=0, bright=clamp(0.6 + 0.4 * b + 0.3 * (1 - b)))
            pq = xf_quad(tr["phone"], nxf)
            paste_quad(im, src, pq, opacity=clamp(wake * 2.2))
            cxp, cyp, wp, hp = quad_center(pq)
            add_glow(im, cxp, cyp, 175, (175, 235, 255), 0.62 * b * (0.86 + 0.14 * math.sin(t * 9)), 2.6)
            add_glow(im, cxp, cyp, 76, (255, 255, 255), 0.4 * b, 1.6)
            ring_burst(im, cxp, cyp, t, 2.06, color=(190, 240, 255), d0=70, d1=460, life=0.55, width=6, alpha=0.6)

    # veils for type legibility
    veil(im, (2, 6, 12, 205), (2, 6, 12, 0), 0, 980, 1.25)
    veil(im, (2, 6, 12, 0), (2, 6, 12, 80), 1250, H, 1.0)

    shd = dict(blur=18, off=(0, 10), opacity=0.85, color=(0, 3, 8))

    # ---------------- title 1: YOUR COMPUTER SLEEPS.
    if t < 1.75:
        die = eo3(prog(t, 1.12, 1.30))
        outq = eio(prog(t, 1.50, 1.72))
        a = (1 - outq) * (1 - 0.30 * die)   # never dims below ~70 %: "sleeps." is still being spoken
        s1 = fit_size("YOUR COMPUTER", "anton", 940, 174, tracking=2)
        y1 = 300 - 26 * outq + 12 * die
        y2 = y1 + int(s1 * 1.05)
        tw = word_time("hook1", "Your"); tc = word_time("hook1", "computer"); ts = word_time("hook1", "sleeps")
        pop_line(im, ["YOUR", "COMPUTER"], [tw, tc], "anton", s1, (248, 250, 246), 82, y1, tracking=2, t=t, shadow=shd,
                 alpha=a, from_scale=1.42, rot=-1.2)
        pop_line(im, ["SLEEPS."], [ts], "anton", s1, (255, 222, 176), 82, y2, tracking=2, t=t, shadow=shd,
                 alpha=a, from_scale=1.42, rot=-1.2)
        # CRT power-off line at the death moment
        pcol = prog(t, 1.10, 1.28)
        if 0 < pcol < 1:
            wline = int(lerp(900, 0, eo3(pcol)))
            if wline > 6:
                add_flare(im, 540, y1 + int(s1 * 0.05), int(wline * 0.62), (210, 235, 255), 0.55 * (1 - pcol) ** 0.6)
                add_flare(im, 540, y1 + int(s1 * 0.05), int(wline * 0.34), (255, 255, 255), 0.95 * (1 - pcol) ** 0.5)
        # death flash
        fl = prog(t, 1.04, 1.12) * (1 - prog(t, 1.12, 1.24))
        overlay(im, (190, 225, 255), 0.22 * fl)

    # ---------------- title 2: BUFFY DOESN'T.
    if t >= 2.06:
        tb = word_time("hook2", "Buffy"); td = word_time("hook2", "doesn")
        outq = eio(prog(t, 3.94, 4.16))
        a = 1 - outq
        s2 = fit_size("DOESN'T.", "anton", 930, 218, tracking=2)
        y1 = 306 - 34 * outq
        y2 = y1 + int(s2 * 1.02)
        # green glow burst behind text at arrival
        add_glow(im, 300, y1 + 40, 520, LIME, 0.20 * (1 - prog(t, tb, tb + 0.7)), 2.2)
        # underline swipe under BUFFY
        wp = prog(t, tb + 0.04, tb + 0.34)
        if wp > 0:
            highlight_bar(im, 78, y1 + int(s2 * 0.50), int(text_w("BUFFY", "anton", s2, 2)) + 26, 20, LIME, wp, alpha=0.95 * a)
        pop_line(im, ["BUFFY"], [tb], "anton", s2, (238, 255, 222), 82, y1, tracking=2, t=t, shadow=dict(blur=22, off=(0, 12), opacity=0.85), alpha=a, from_scale=1.5, rot=-1.2)
        pop_line(im, ["DOESN'T."], [td - 0.03], "anton", s2, (176, 255, 104), 82, y2, tracking=2, t=t, shadow=dict(blur=22, off=(0, 12), opacity=0.85, color=(10, 30, 0)), alpha=a, from_scale=1.55, rot=-1.2)
        # notification pill flying off the phone
        pop = eo5(prog(t, 2.32, 2.74))
        if pop > 0:
            sp = bubble_sprite("Done.\nWhile you slept.", "gsf_sb", 39, (12, 18, 14), (255, 255, 255), max_w=380, pad_x=30, pad_y=22,
                               radius=40, shadow=True, icon_name="check", icon_color=GREEN)
            cx = lerp(800, 676, pop) + 6 * math.sin(t * 1.9)
            cy = lerp(1180, 1010, pop) + 7 * math.cos(t * 1.6)
            put(im, sp, cx, cy, "mm", alpha=clamp(pop * 2.5) * a, scale=lerp(0.55, 1.0, clamp(pop)) * (1 + 0.025 * math.sin(t * 5)), angle=-4 + 1.2 * math.sin(t * 1.3))
            # connecting sparkle trail from phone
            if pop < 0.85:
                for k in range(4):
                    u = k / 3.0
                    add_flare(im, lerp(800, cx, u), lerp(1180, cy, u), int(26 + 22 * math.sin(t * 20 + k)), LIME, 0.7 * (1 - pop), 10)

    if ex > 0:
        overlay(im, (250, 251, 249), ex ** 1.1)
    return im, 4.2, 0.72


# =========================================================================== B. MEET BUFFY (4.30-11.75)
def scene_meet(t, f):
    im = bg_light(t, 0)
    if t < 4.60:
        overlay(im, (250, 251, 249), 1 - eo3(prog(t, 4.30, 4.58)))
    brand_bug(im, t, "light", since=4.38)

    t_free = word_time("free", "free")
    t_unlim = word_time("free", "unlimited")

    # ------------------------------------------------------------ B1: meet Buffy
    if t < 8.55:
        exitq = eio(prog(t, 8.05, 8.45))
        ent = eo5(prog(t, 4.30, 4.95))
        push = 1 + 0.035 * prog(t, 4.3, 8.3)

        # eyebrow pill
        pill_tag(im, "INSIDE FREEBUFF", "bar_b", 36, (255, 255, 255), GREEN, 64, 164, t, 4.36, tracking=5, pad_x=26, pad_y=11)

        # headline
        s_h = fit_size("Meet Buffy.", "gsf", 946, 132, tracking=-2)
        tm = word_time("meet", "Meet"); tbu = word_time("meet", "Buffy")
        pop_line(im, ["Meet", "Buffy."], [tm, tbu], "gsf", s_h, INK, 62, 296, tracking=-2, t=t, alpha=1 - exitq,
                 from_scale=1.28, popdur=0.22, shadow=dict(blur=10, off=(0, 5), opacity=0.10))
        # sub 1
        ws = line_words("meet")
        t_your = word_time("meet", "the"); t_pers = word_time("meet", "personal"); t_ass = word_time("meet", "assistant")
        pop_line(im, ["The", "personal", "assistant."], [t_your, t_pers, t_ass], "gsf_sb", 58, (36, 60, 42), 66, 420,
                 tracking=0, t=t, alpha=1 - exitq, from_scale=1.12, popdur=0.16, shadow=dict(blur=8, off=(0, 4), opacity=0.06))
        # sub 2: inside Freebuff
        t_in = word_time("meet", "inside"); t_fb = word_time("meet", "Freebuff")
        s_a, pos_a = pop_line(im, ["Inside"], [t_in], "gsf", 60, (30, 52, 36), 66, 500, t=t, alpha=1 - exitq, from_scale=1.1, popdur=0.16,
                              shadow=dict(blur=8, off=(0, 4), opacity=0.06))
        pos_fb, tot_fb = word_positions(["Freebuff."], "gsf", 60, 0, 66 + text_w("Inside ", "gsf", 60, 0))
        pop_line(im, ["Freebuff."], [t_fb], "gsf", 60, (32, 110, 56), 66 + text_w("Inside ", "gsf", 60, 0), 500, t=t, alpha=1 - exitq,
                 from_scale=1.16, popdur=0.18)
        x_fb = 66 + text_w("Inside ", "gsf", 60, 0)
        wp = prog(t, t_fb + 0.02, t_fb + 0.34)
        highlight_bar(im, x_fb, 500 + 42, int(tot_fb), 10, GREEN, wp, alpha=(1 - exitq) * 0.95, radius=5)

        # decorative ring + orbiting dot
        put_ring(im, 560, 1000, 840, 3, GREEN, alpha=0.20 * (1 - exitq) * ent)
        ang = t * 0.65
        add_flare(im, 560 + 420 * math.cos(ang), 1000 + 420 * math.sin(ang), 46, LIME, 0.85 * (1 - exitq) * ent, ang * 30)
        add_glow(im, 260, 1230, 300, GOLD, 0.22 * (1 - exitq), 2.3)

        # app window card
        app = ui_card("buffy_app.png", 880, 44, 108, 48, 28)
        ax = 540 - 820 * exitq
        ay = lerp(1270, 1000, ent) + 6 * math.sin(t * 1.5) - 40 * exitq
        ar = lerp(-9.0, -2.6, eback(prog(t, 4.30, 5.02), 1.1)) + 0.45 * math.sin(t * 0.85) - 12 * exitq
        asc = lerp(1.16, 1.0, ent) * push * (1 + 0.022 * math.exp(-max(0.0, t - (t_fb + 0.02)) * 5) if t > t_fb else 1.0)
        put(im, app, ax, ay, "mm", alpha=clamp(prog(t, 4.30, 4.52)) * (1 - exitq), scale=asc, angle=ar)

        # phone card
        if t >= 4.50:
            p2 = prog(t, 4.52, 5.10)
            e2 = eback(p2, 1.5)
            ph = ui_card("buffy_phone.png", 322, 46, 100, 46, 26)
            px_ = lerp(840, 754, eo5(p2)) + 600 * exitq
            py_ = lerp(1340, 1084, eo5(p2)) + 7 * math.sin(t * 1.7 + 1.0) - 30 * exitq
            pr = lerp(15.0, 4.8, e2) + 0.5 * math.sin(t * 1.1 + 0.5) + 14 * exitq
            psc = lerp(0.78, 1.0, e2) * push * (1 + 0.03 * math.exp(-max(0.0, t - (t_fb + 0.02)) * 5) if t > t_fb else 1.0)
            put(im, ph, px_, py_, "mm", alpha=clamp(prog(t, 4.52, 4.68)) * (1 - exitq), scale=psc, angle=pr)

    # ------------------------------------------------------------ B2: Free & unlimited
    if t >= 8.22:
        ent2 = prog(t, 8.22, 8.55)
        # top pill
        pill_tag(im, "CHATTING WITH BUFFY IS", "bar_b", 38, (248, 250, 246), INK, 64, 164, t, 8.26, tracking=4, pad_x=26, pad_y=11)

        # phone glides to lower right and stays
        q = eio(prog(t, 8.15, 8.62))
        ph = ui_card("buffy_phone.png", 316, 46, 100, 46, 26)
        px_ = lerp(754, 850, q) + 5 * math.sin(t * 1.4)
        py_ = lerp(1084, 1352, q) + 6 * math.sin(t * 1.6 + 1)
        pr = lerp(4.8, 7.5, q) + 0.5 * math.sin(t * 1.0)
        psc = lerp(1.0, 0.88, q) * (1 + 0.035 * math.exp(-max(0.0, t - t_unlim) * 4) if t > t_unlim else 1.0)
        # decorative ring in the empty left space
        put_ring(im, 330, 1120, 720, 3, GREEN, alpha=0.18 * clamp(prog(t, 8.3, 8.8)))
        put_ring(im, 330, 1120, 520, 1, GREEN, alpha=0.12 * clamp(prog(t, 8.3, 8.8)))
        # lime aura at the "unlimited" hit
        if t > t_unlim - 0.1:
            add_glow(im, 850, 1352, 360, LIME, 0.28 * (1 - prog(t, t_unlim, t_unlim + 0.7)) + 0.10, 2.3)
        put(im, ph, px_, py_, "mm", alpha=clamp(prog(t, 8.22, 8.4)), scale=psc, angle=pr)
        # soft fact chips in the lower-left
        if t >= 9.0:
            pc = clamp(pop(t, 9.0, 0.34, 2.0))
            spc = bubble_sprite("Unlimited chats", "gsf_sb", 38, INK, (255, 255, 255), max_w=420, pad_x=28, pad_y=20, radius=38, shadow=True, icon_name="chat", icon_color=GREEN)
            put(im, spc, 292 + (1 - clamp(pc)) * -80, 1218 + 5 * math.sin(t * 1.7), "mm", alpha=clamp(pc * 2.5), scale=lerp(0.6, 1.0, clamp(pc)), angle=-4.0)
        if t >= 9.32:
            pc = clamp(pop(t, 9.32, 0.34, 2.0))
            spc = bubble_sprite("Free, always", "gsf_sb", 38, INK, (255, 255, 255), max_w=420, pad_x=28, pad_y=20, radius=38, shadow=True, icon_name="sparkle", icon_color=GREEN_DK)
            put(im, spc, 246 + (1 - clamp(pc)) * -80, 1352 + 5 * math.sin(t * 1.5 + 1), "mm", alpha=clamp(pc * 2.5), scale=lerp(0.6, 1.0, clamp(pc)), angle=3.0)

        # chat exchange (8.45-9.45)
        if 8.40 <= t < 9.75:
            outb = eio(prog(t, 9.40, 9.62))
            # user bubble
            ub = bubble_sprite("Book a table for Friday.", "gsf_sb", 39, (255, 255, 255), GREEN, max_w=450, pad_x=30, pad_y=22, radius=36)
            put(im, ub, 742 + 120 * outb, 600 + 6 * math.sin(t * 1.8), "mm", alpha=clamp(prog(t, 8.56, 8.70)) * (1 - outb),
                scale=lerp(0.6, 1.0, clamp(pop(t, 8.56, 0.32, 2.0))), angle=1.5)
            # typing dots
            if 8.82 <= t < 9.04:
                tb = bubble_sprite(" ", "gsf_sb", 30, INK, (255, 255, 255), max_w=180, pad_x=34, pad_y=22, radius=36)
                tyx, tyy = 596, 706 + 5 * math.sin(t * 1.8)
                put(im, tb, tyx, tyy, "mm", alpha=clamp(prog(t, 8.82, 8.90)) * (1 - prog(t, 8.98, 9.04)))
                for d in range(3):
                    ph2 = (t * 4.2 - d * 0.28) % 1.0
                    add_glow(im, tyx - 44 + d * 34, tyy - 6 - 8 * math.sin(ph2 * math.pi), 22, (70, 86, 74), 0.9 * (0.5 + 0.5 * math.sin(ph2 * math.pi)), 1.8)
            # buffy reply
            rb = bubble_sprite("Done \u2014 7:30 pm,\nwindow table.", "gsf_sb", 37, (12, 18, 14), (255, 255, 255), max_w=430, pad_x=28, pad_y=20,
                               radius=36, icon_name="buffy", icon_color=GREEN)
            put(im, rb, 668 + 150 * outb, 742 + 6 * math.sin(t * 1.8 + 0.6), "mm", alpha=clamp(prog(t, 9.02, 9.16)) * (1 - outb),
                scale=lerp(0.6, 1.0, clamp(pop(t, 9.02, 0.32, 2.0))), angle=-1.2)

        # giant FREE.
        s_free = 326
        yf = 520
        fcx = 58 + text_w("FREE.", "anton", s_free, 1) / 2
        if t >= t_free - 0.02:
            # burst behind
            ring_burst(im, fcx, yf, t, t_free, color=LIME, d0=140, d1=1150, life=0.6, width=14, alpha=0.8)
            ring_burst(im, fcx, yf, t, t_free + 0.06, color=GREEN, d0=100, d1=900, life=0.7, width=8, alpha=0.6)
            sparkles(im, t, t_free, fcx, yf, n=16, color=LIME, radius=560, seed=11, dur=0.85, size=34)
            slam(im, "FREE.", "anton", s_free, GREEN, fcx, yf, t, t_free, tracking=1, rot=-1.5,
                 shadow=dict(blur=24, off=(0, 14), opacity=0.26, color=(32, 79, 0)), from_scale=1.85)

        # UNLIMITED. with lime highlight
        s_un = fit_size("UNLIMITED.", "anton", 950, 200, tracking=1)
        uw = text_w("UNLIMITED.", "anton", s_un, 1)
        ucx = 54 + uw / 2
        if t >= t_unlim - 0.06:
            hp = prog(t, t_unlim - 0.06, t_unlim + 0.24)
            highlight_bar(im, 50, 868, int(uw) + 14, int(s_un * 1.03), LIME, hp, alpha=0.98, radius=int(s_un * 0.16))
            if hp > 0.5:
                sparkles(im, t, t_unlim + 0.05, ucx, 868, n=12, color=GREEN, radius=520, seed=23, dur=0.7, size=22)
            slam(im, "UNLIMITED.", "anton", s_un, INK, ucx, 868, t, t_unlim, tracking=1, rot=-0.8, from_scale=1.65)

        # floating micro caption under the wordmark
        if t >= t_unlim + 0.25:
            a = clamp(prog(t, t_unlim + 0.25, t_unlim + 0.5))
            text_with_shadow(im, "No limits. No upgrade.", "gsf_sb", 46, (40, 70, 46), 64, 1022, "lm", alpha=a * 0.9, blur=8, off=(0, 4), opacity=0.08)

        # exit green wipe to next section
        overlay(im, GREEN, eio(prog(t, 11.55, 11.75)))
    return im, 2.4, 0.24


# =========================================================================== C. TASKS (11.75-18.60)
def scene_tasks(t, f):
    im = bg_light(t, 1)
    # green wipe recedes
    g = 1 - eo3(prog(t, 11.75, 12.04))
    overlay(im, GREEN, g)
    brand_bug(im, t, "light", since=11.95)
    exitq = eio(prog(t, 18.36, 18.60))

    # eyebrow + heading
    pill_tag(im, "WHAT BUFFY DOES", "bar_b", 36, (255, 255, 255), GREEN_DK, 64, 126, t, 11.86, tracking=5, pad_x=26, pad_y=11)
    s_h = fit_size("Buffy gets it done.", "gsf", 952, 110, tracking=-2)
    pop_line(im, ["Buffy", "gets", "it", "done."], [11.82, 11.96, 12.06, 12.16], "gsf", s_h, INK, 62, 228, tracking=-2, t=t,
             from_scale=1.25, popdur=0.2, shadow=dict(blur=10, off=(0, 5), opacity=0.10))

    # tag chips: Reminders / Alerts / Shopping / Bookings
    tags = ["Reminders", "Alerts", "Shopping", "Bookings"]
    t_act = [word_time("tasks", "reminders"), word_time("tasks", "alerts"), word_time("tasks", "shop"), word_time("tasks", "book")]
    x = 64.0
    for i, tg in enumerate(tags):
        tw = text_w(tg, "bar_b", 44, 1)
        w_ = int(tw + 44)
        h_ = 56
        on = t >= t_act[i] - 0.03
        cx = x + w_ / 2
        if on:
            pp = clamp(pop(t, t_act[i] - 0.03, 0.28, 2.2))
            put(im, pill_sprite(w_, h_, GREEN, 255), cx, 318, "mm", alpha=clamp(pp * 2), scale=lerp(0.72, 1.0, pp))
            text_with_shadow(im, tg, "bar_b", 44, (255, 255, 255), cx, 317, "mm", alpha=clamp(pp * 2), scale=lerp(0.8, 1.0, pp), tracking=1, blur=6, off=(0, 3), opacity=0.3)
        else:
            put(im, pill_sprite(w_, h_, (231, 240, 227), 255), cx, 318, "mm")
            text_with_shadow(im, tg, "bar_b", 44, (60, 92, 66), cx, 317, "mm", tracking=1, blur=6, off=(0, 3), opacity=0.05)
        x += w_ + 12

    # phone
    arrivals = [(12.66, -1), (14.18, 1), (16.52, -1), (17.16, 1)]
    react = sum(d * 9 * math.exp(-max(0, t - a) * 3.0) * math.sin(max(0, t - a) * 13) for a, d in arrivals if t >= a)
    ph = ui_card("buffy_phone.png", 482, 54, 110, 50, 30)
    pe = eo5(prog(t, 11.78, 12.40))
    px_ = 540 + 0.5 * react
    py_ = lerp(1360, 1008, pe) + 6 * math.sin(t * 1.4) - 10 * react
    pr = lerp(-8.0, -1.8, pe) + 0.7 * math.sin(t * 0.8) + react * 0.55
    psc = lerp(0.9, 1.0, pe) * (1 + 0.012 * math.sin(t * 1.2)) * (1 + 0.16 * exitq)
    add_glow(im, 540, 1050, 520, GREEN, 0.16, 2.3)
    put(im, ph, px_, py_, "mm", alpha=clamp(prog(t, 11.78, 11.95)) * (1 - exitq ** 2), scale=psc, angle=pr)

    # feature cards
    cards = [
        (12.66, 300, 472, -2.4, "clock", "Reminder set", "Call the plumber \u00b7 6:00 pm", 590),
        (14.18, 782, 588, 2.2, "bell", "Alert flagged", "Client email \u00b7 Urgent", 590),
        (16.52, 298, 1288, -2.0, "bag", "Order placed", "Arrives tomorrow", 570),
        (17.16, 782, 1408, 2.2, "calendar", "Booking confirmed", "Table for 2 \u00b7 Fri 7:30 pm", 590),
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
        # arrival ring around icon
        icx = x - (w_ / 2) + 72
        ring_burst(im, icx, y, t, tin + 0.04, color=GREEN_BR, d0=40, d1=230, life=0.45, width=5, alpha=0.55)
        put(im, sp, x, y, "mm", alpha=a, scale=sc, angle=r)

    draw_captions(im, t, "light", y=1590, size=62)
    overlay(im, INK, exitq ** 1.4)
    return im, 2.4, 0.24


# =========================================================================== D. SUITE (18.60-24.00)
def scene_suite(t, f):
    im = bg_dark(t, 0.36, 0.18)
    k = 1 - eo3(prog(t, 18.60, 18.90))
    overlay(im, INK, k)
    brand_bug(im, t, "dark", since=18.85)
    exitf = prog(t, 23.70, 24.0)

    # watermark wordmark + ring + orbit
    wm = clamp(pop(t, 18.78, 0.5, 1.4))
    add_glow(im, 540, 900, 560, GREEN, 0.16 * wm, 2.2)
    put_logo(im, "cream", int(640 * lerp(0.86, 1.0, wm)), 540, 900, "mm", alpha=0.085 * wm, angle=-2.0)
    put_ring(im, 540, 900, 920, 2, GREEN, alpha=0.26)
    put_ring(im, 540, 900, 700, 1, GREEN, alpha=0.14)
    ang = t * 0.8
    add_flare(im, 540 + 460 * math.cos(ang), 900 + 460 * math.sin(ang), 46, LIME, 0.85, ang * 40)
    add_flare(im, 540 + 350 * math.cos(-ang * 1.3 + 1), 900 + 350 * math.sin(-ang * 1.3 + 1), 34, GOLD, 0.7, 0)

    t_fb = word_time("suite", "Freebuff")
    t_c = word_time("suite", "Code"); t_ch = word_time("suite", "Chat"); t_b = word_time("suite", "Buffy")

    # eyebrow pill (not the VO words: those are in the bottom caption, so the two lines never repeat)
    if t >= t_fb - 0.06:
        eyebrow = "WHAT YOU GET"
        pw_eb = pill_width(eyebrow, "bar_b", 40, 5, 30)
        pill_tag(im, eyebrow, "bar_b", 40, INK, LIME, 540 - pw_eb / 2, 152, t, t_fb - 0.06, tracking=5, pad_x=30, pad_y=12, shadow_opacity=0.0)

    push = 1 + 0.04 * prog(t, 21.3, 24.0)
    up = -18 * prog(t, 21.3, 24.0)

    # --- CODE card
    if t >= 19.26:
        p = eo5(prog(t, 19.26, 19.84))
        app = ui_card("code_app.png", 770, 40, 115, 50, 28)
        cy = lerp(760, 612, p) + up + 6 * math.sin(t * 1.0)
        rr = lerp(-11.0, -3.4, p) + 0.45 * math.sin(t * 0.9)
        sc = lerp(1.30, 1.0, p) * push
        put(im, app, 540, cy, "mm", alpha=clamp(p * 2.2), scale=sc, angle=rr)
        add_flare(im, 300, 392, 260, (190, 255, 170), 0.45 * (1 - prog(t, t_c + 0.1, t_c + 0.7)))
        pill_tag(im, "CODE", "bar_k", 56, INK, GREEN_BR, 98, 392, t, t_c + 0.12, tracking=4, pad_x=30, pad_y=10, shadow_opacity=0.35, rot=-3.4)

    # --- CHAT card
    if t >= t_ch - 0.02:
        p = eo5(prog(t, t_ch - 0.02, t_ch + 0.42))
        ch = ui_card("chat_window.png", 770, 40, 115, 50, 28)
        cy = lerp(930, 884, p) + up + 6 * math.sin(t * 1.1 + 1.0)
        rr = lerp(9.0, 2.6, p) + 0.45 * math.sin(t * 1.05 + 1.0)
        sc = lerp(1.3, 1.0, p) * push
        put(im, ch, 528, cy, "mm", alpha=clamp(p * 2.6), scale=sc, angle=rr)
        add_flare(im, 800, 700, 240, (255, 225, 170), 0.4 * (1 - prog(t, t_ch + 0.1, t_ch + 0.7)))
        pill_tag(im, "CHAT", "bar_k", 56, INK, GOLD, 756, 668, t, t_ch + 0.12, tracking=4, pad_x=30, pad_y=10, shadow_opacity=0.35, rot=2.6)

    # --- BUFFY phone
    if t >= t_b - 0.02:
        p = clamp(pop(t, t_b - 0.02, 0.45, 1.7))
        phc = ui_card("buffy_phone.png", 302, 48, 110, 48, 28)
        cx = 826
        cy = lerp(1180, 1086, eo5(clamp(p))) + up + 6 * math.sin(t * 1.3 + 2.0)
        rr = 5.0 + 0.6 * math.sin(t * 1.0 + 0.3) + (1 - clamp(p)) * 10
        sc = lerp(0.72, 1.0, clamp(p)) * push
        add_glow(im, 826, 1120, 300, LIME, 0.20, 2.4)
        put(im, phc, cx, cy, "mm", alpha=clamp(p * 3), scale=sc, angle=rr)
        add_flare(im, 950, 800, 240, (215, 255, 190), 0.45 * (1 - prog(t, t_b + 0.1, t_b + 0.7)))
        pill_tag(im, "BUFFY", "bar_k", 54, INK, LIME, 704, 770, t, t_b + 0.12, tracking=4, pad_x=28, pad_y=10, shadow_opacity=0.35, rot=4.5)

    # bottom lockup pill
    if t >= 21.60:
        pw = put_pill_text(im, "ALL IN FREEBUFF", "bar_b", 40, (248, 250, 246), (30, 78, 22), 540, 1472, alpha=clamp(pop(t, 21.60, 0.35, 1.7)),
                           tracking=5, pad_x=34, pad_y=14, shadow_opacity=0.3, outline=2, outline_color=(120, 200, 100))

    draw_captions(im, t, "dark", y=1560, size=64)

    # exit: warm flare sweep + overlay
    if exitf > 0:
        fx = lerp(-200, 1300, eio(exitf))
        add_flare(im, fx, 820, 620, (255, 226, 180), 0.95 * math.sin(exitf * math.pi) ** 0.5)
        light_streak(im, fx, 900, 520, 1500, (255, 236, 205), 0.75, 18)
        overlay(im, (255, 236, 210), eo3(exitf) ** 1.2)
    return im, 4.0, 0.62


# =========================================================================== E. DAWN (24.00-32.00)
def scene_dawn(t, f):
    z = 1.03 + 0.06 * prog(t, 24.0, 32.0)
    cyz = lerp(0.52, 0.47, eio(prog(t, 24.0, 32.0)))
    im = plate("dawn", t, zoom=z, cy=cyz)
    dxf = plate_xf("dawn", t, zoom=z, cy=cyz)   # same crop/zoom as the plate, so the phone quad stays locked
    w_ = 1 - eo3(prog(t, 24.0, 24.32))
    overlay(im, (255, 236, 210), w_)

    tr = track("dawn", dxf[4])
    cxp, cyp = 790.0, 1137.0
    if tr:
        src = screen_mock("buffy_phone", state=1)
        pq = xf_quad(tr["phone"], dxf)
        paste_quad(im, src, pq, opacity=0.97)
        cxp, cyp, wp, hp = quad_center(pq)
        add_glow(im, cxp, cyp, 130, (255, 228, 170), 0.42, 2.4)

    veil(im, (6, 8, 14, 195), (6, 8, 14, 0), 0, 1020, 1.2)
    veil(im, (6, 8, 14, 0), (6, 8, 14, 155), 1250, H, 1.15)

    shd = dict(blur=20, off=(0, 11), opacity=0.8, color=(8, 6, 4))

    # ---------- block 1: RUNS IN THE CLOUD.
    if t < 26.95:
        a = 1 - eio(prog(t, 26.55, 26.85))
        dy = -110 * eio(prog(t, 26.55, 26.85))
        pp = clamp(pop(t, word_time("cloud", "Freebuff") - 0.04, 0.35, 1.7))
        put_logo(im, "cream", 208, 62, 148, "lt", alpha=clamp(pp * 1.5) * a, scale=lerp(0.7, 1.0, pp))
        s = fit_size("THE CLOUD.", "anton", 950, 182, tracking=2)
        y1 = 332 + dy
        y2 = y1 + int(s * 1.04)
        tw, ti, tt, tc = word_time("cloud", "runs"), word_time("cloud", "in"), word_time("cloud", "the"), word_time("cloud", "cloud")
        pop_line(im, ["RUNS", "IN"], [tw, ti], "anton", s, (248, 250, 246), 80, y1, tracking=2, t=t, shadow=shd, alpha=a, rot=-1.2, from_scale=1.4)
        pop_line(im, ["THE", "CLOUD."], [tt, tc], "anton", s, (248, 250, 246), 80, y2, tracking=2, t=t, shadow=shd, alpha=a, rot=-1.2, from_scale=1.4,
                 fill_overrides=[(248, 250, 246), (176, 255, 104)])
        wp = prog(t, tc + 0.03, tc + 0.36)
        highlight_bar(im, 78, y2 + int(s * 0.50), int(text_w("CLOUD.", "anton", s, 2)) + 24, 18, LIME, wp, alpha=0.95 * a)
        # rising sync arcs from the phone
        for k in range(3):
            ph = (t * 1.1 - k * 0.33) % 1.0
            rr = 60 + 150 * ph
            put_ring(im, cxp, cyp, int(rr), 3, LIME, alpha=0.5 * (1 - ph) * prog(t, 24.5, 24.9) * (1 - prog(t, 26.2, 26.6)), progress=0.7)

    # ---------- block 2a: CLOSE YOUR LAPTOP.
    if 26.86 <= t < 28.75:
        a = clamp(prog(t, 26.86, 27.0)) * (1 - eio(prog(t, 28.42, 28.62)))
        dy = -120 * eio(prog(t, 28.42, 28.62))
        s = fit_size("CLOSE YOUR", "anton", 945, 170, tracking=2)
        y1 = 326 + dy
        y2 = y1 + int(s * 1.04)
        tcl, tyo, tla = word_time("life", "close"), word_time("life", "your"), word_time("life", "laptop")
        pop_line(im, ["CLOSE", "YOUR"], [tcl, tyo], "anton", s, (248, 250, 246), 80, y1, tracking=2, t=t, shadow=shd, alpha=a, rot=-1.2, from_scale=1.4)
        pop_line(im, ["LAPTOP."], [tla], "anton", s, (255, 214, 150), 80, y2, tracking=2, t=t, shadow=shd, alpha=a, rot=-1.2, from_scale=1.45)
        wp = prog(t, tla + 0.04, tla + 0.36)
        highlight_bar(im, 78, y2 + int(s * 0.50), int(text_w("LAPTOP.", "anton", s, 2)) + 24, 18, GOLD, wp, alpha=0.95 * a)

    # ---------- block 2b: GO LIVE YOUR LIFE.
    if 28.55 <= t < 30.25:
        a = clamp(prog(t, 28.55, 28.68)) * (1 - eio(prog(t, 29.92, 30.18)))
        dy = -120 * eio(prog(t, 29.92, 30.18))
        s = fit_size("YOUR LIFE.", "anton", 945, 180, tracking=2)
        y1 = 326 + dy
        y2 = y1 + int(s * 1.04)
        tg, tl, tyo, tli = word_time("life", "go"), word_time("life", "live"), word_time("life", "your", 1), word_time("life", "life")
        pop_line(im, ["GO", "LIVE"], [tg - 0.03, tl], "anton", s, (248, 250, 246), 80, y1, tracking=2, t=t, shadow=shd, alpha=a, rot=-1.2, from_scale=1.4)
        pop_line(im, ["YOUR", "LIFE."], [tyo, tli], "anton", s, (248, 250, 246), 80, y2, tracking=2, t=t, shadow=shd, alpha=a, rot=-1.2, from_scale=1.45,
                 fill_overrides=[(248, 250, 246), (255, 205, 120)])
        wp = prog(t, tli + 0.03, tli + 0.36)
        highlight_bar(im, 78, y2 + int(s * 0.50), int(text_w("YOUR LIFE.", "anton", s, 2)) + 24, 18, LIME, wp, alpha=0.95 * a)
        sparkles(im, t, tli + 0.05, 640, y2, n=12, color=(255, 224, 160), radius=560, seed=5, dur=0.8, size=26)

    # ---------- block 3: THE WORK KEEPS GOING.
    if t >= 30.32:
        a = 1.0
        s = fit_size("KEEPS GOING.", "anton", 952, 176, tracking=2)
        y1 = 322
        y2 = y1 + int(s * 1.04)
        tt1, tw1, tk, tg = word_time("work", "The"), word_time("work", "work"), word_time("work", "keeps"), word_time("work", "going")
        pop_line(im, ["THE", "WORK"], [tt1, tw1], "anton", s, (248, 250, 246), 80, y1, tracking=2, t=t, shadow=shd, rot=-1.2, from_scale=1.4)
        pop_line(im, ["KEEPS", "GOING."], [tk, tg], "anton", s, (248, 250, 246), 80, y2, tracking=2, t=t, shadow=shd, rot=-1.2, from_scale=1.45,
                 fill_overrides=[(248, 250, 246), (176, 255, 104)])
        wp = prog(t, tg + 0.02, tg + 0.34)
        highlight_bar(im, 78, y2 + int(s * 0.50), int(text_w("KEEPS GOING.", "anton", s, 2)) + 24, 18, LIME, wp, alpha=0.95)
        # notification card near phone
        if t >= 30.78:
            p = clamp(pop(t, 30.78, 0.42, 2.0))
            spc = feature_card("check", "Task done", "While you were away", 448, title_fg_override=INK)
            put(im, spc, 792 + (1 - clamp(p)) * 90, 690 + (1 - clamp(p)) * 30 + 5 * math.sin(t * 1.8), "mm", alpha=clamp(p * 2.6), scale=lerp(0.6, 1.0, clamp(p)), angle=4.0)

    # (no burnt-in caption here: the Anton blocks above already show every spoken word)

    # exit flash into build
    fq = eo3(prog(t, 31.84, 32.0))
    if fq > 0:
        overlay(im, (255, 252, 244), 0.92 * fq)
        add_flare(im, 540, 520, int(300 + 700 * fq), (255, 245, 220), 0.9 * fq)
    return im, 4.4, 0.66
