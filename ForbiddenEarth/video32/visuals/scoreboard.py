"""video32 main device "ANIMALS vs PEOPLE" scoreboard (imported by render.py).

A two-part board slides up at the bottom centre: left a white person icon and the number of residents, right the
section's animal silhouette and its number. On the number words both counters run up from zero (people fast and
small, animals slow and big) and the animal half grows and pushes the people half aside. At the end the board
collapses into one amber ratio line, e.g. 1 PERSON : 20 CATS, which holds for a few seconds.
o: {"type": "board", "animal": "cat", "people": 4, "animals": 80, "pfmt": "{:,.0f}", "afmt": "{:,.0f}",
    "ptext": None, "atext": None (fixed text instead of a counter, e.g. "HUNDREDS"), "ratio": "1 PERSON : 20 CATS",
    "count": s after t0 when counting starts, "collapse": s after t0 when it turns into the ratio line}
"""
import math, functools
import numpy as np
from PIL import Image, ImageDraw
import render as R

W, H = R.W, R.H
A = (242, 169, 59)
WH = (246, 246, 242)
GR = (150, 156, 160)
INK = (14, 17, 22)
sm = R.smooth
F = lambda n, s: R.font(n, s)


def _poly(d, pts, s, ox, oy, col):
    d.polygon([(ox + x * s, oy + y * s) for x, y in pts], fill=col)


def _ell(d, x0, y0, x1, y1, s, ox, oy, col):
    d.ellipse([ox + x0 * s, oy + y0 * s, ox + x1 * s, oy + y1 * s], fill=col)


def icon(d, kind, ox, oy, s, col):
    """flat silhouettes in a 100x100 box (top-left ox, oy; scale s = px per unit)"""
    E = lambda *a: _ell(d, *a, s, ox, oy, col)
    P = lambda pts: _poly(d, pts, s, ox, oy, col)
    if kind == "person":
        E(38, 4, 62, 28); P([(30, 32), (70, 32), (74, 66), (64, 66), (62, 96), (38, 96), (36, 66), (26, 66)])
    elif kind == "pig":
        E(14, 30, 80, 78); E(68, 40, 96, 66); P([(26, 72), (36, 72), (36, 92), (26, 92)]); P([(58, 72), (68, 72), (68, 92), (58, 92)])
        P([(70, 34), (80, 22), (82, 40)])
    elif kind == "cat":
        E(20, 44, 76, 92); E(52, 16, 88, 50); P([(54, 24), (58, 4), (66, 20)]); P([(74, 20), (84, 4), (86, 26)])
        P([(20, 80), (6, 60), (10, 56), (26, 74)])
    elif kind == "rabbit":
        E(16, 50, 74, 94); E(52, 34, 86, 66); E(56, 2, 68, 42); E(70, 4, 82, 42); E(8, 62, 24, 78)
    elif kind in ("horse", "horses"):
        P([(16, 40), (70, 40), (78, 14), (96, 22), (92, 30), (84, 28), (80, 56), (76, 96), (68, 96), (66, 62), (30, 62), (28, 96), (20, 96), (18, 62), (6, 66), (10, 44)])
    elif kind == "seal":
        P([(4, 86), (30, 60), (54, 40), (66, 20), (80, 14), (92, 22), (86, 32), (74, 34), (70, 60), (86, 86), (70, 90), (60, 74), (30, 90)])
    elif kind == "penguin":
        E(30, 20, 70, 96); E(36, 2, 64, 30); P([(58, 12), (78, 16), (60, 20)]); P([(30, 40), (18, 70), (30, 66)]); P([(70, 40), (82, 70), (70, 66)])
    elif kind == "albatross":
        P([(2, 46), (40, 36), (50, 30), (60, 36), (98, 46), (60, 46), (52, 54), (40, 46)]); E(44, 26, 58, 38); P([(56, 30), (70, 32), (56, 35)])
    elif kind == "bat":
        P([(50, 30), (56, 22), (60, 34), (98, 26), (86, 50), (76, 46), (66, 62), (50, 52), (34, 62), (24, 46), (14, 50), (2, 26), (40, 34), (44, 22)])
    elif kind == "crab":
        E(22, 40, 78, 80); P([(22, 52), (4, 36), (8, 20), (16, 34), (28, 44)]); P([(78, 52), (96, 36), (92, 20), (84, 34), (72, 44)])
        for i in range(3):
            P([(26, 64 + i * 6), (6, 78 + i * 8), (8, 82 + i * 8), (28, 70 + i * 6)]); P([(74, 64 + i * 6), (94, 78 + i * 8), (92, 82 + i * 8), (72, 70 + i * 6)])
    elif kind == "bird":
        P([(10, 50), (50, 40), (90, 50), (50, 56)])
    else:
        E(20, 20, 80, 80)


def _num(fmt, v): return fmt.format(v)


def board_frame(out, o, t):
    t0, t1 = o["t0"], o["t1"]
    slide = sm((t - t0) / 0.45)
    fade = 1 - sm((t - (t1 - 0.45)) / 0.45)
    tc = t0 + o.get("count", 0.6); tcol = t0 + o.get("collapse", 4.5)
    kp = sm((t - tc) / 0.9); ka = sm((t - tc - 0.2) / 2.6)
    col = sm((t - tcol) / 0.5)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bw, bh = 1160, 150
    x0 = (W - bw) / 2; y0 = H - 300 + (1 - slide) * 260
    if col < 1:
        a = 1 - col
        fn = F("Oswald-Bold.ttf", 76)
        pt = o.get("ptext") or _num(o.get("pfmt", "{:,.0f}"), o.get("people", 0) * kp)
        pw = sum(d.textlength(c, font=fn) for c in pt) + 3 * len(pt)
        split = max(bw * (0.5 - 0.22 * ka), 128 + pw + 40)   # the animal half pushes the people half aside
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 18, fill=(12, 14, 18, int(225 * a)))
        d.rounded_rectangle([x0 + split, y0, x0 + bw, y0 + bh], 18, fill=(52, 38, 14, int(235 * a)))
        d.rectangle([x0 + split, y0, x0 + split + 4, y0 + bh], fill=A + (int(255 * a),))
        fl = F("Inter-Bold.ttf", 22); fn = F("Oswald-Bold.ttf", 76)
        icon(d, "person", x0 + 26, y0 + 30, 0.9, WH + (int(255 * a),))
        R.draw_tracked(d, (x0 + 130, y0 + 14), "PEOPLE", fl, GR + (int(255 * a),), 5)
        R.draw_tracked(d, (x0 + 128, y0 + 40), pt, fn, WH + (int(255 * a),), 3)
        icon(d, o.get("animal", "x"), x0 + split + 26, y0 + 30, 0.9, A + (int(255 * a),))
        R.draw_tracked(d, (x0 + split + 130, y0 + 14), o.get("alabel", "ANIMALS"), fl, (230, 190, 120, int(255 * a)), 5)
        at = o["atext"] if o.get("atext") else _num(o.get("afmt", "{:,.0f}"), o.get("animals", 0) * ka)
        R.draw_tracked(d, (x0 + split + 128, y0 + 40), at, fn, A + (int(255 * a),), 3)
    if col > 0 and o.get("ratio"):
        fr = F("Oswald-Bold.ttf", 70); txt = o["ratio"]
        tw = sum(d.textlength(c, font=fr) for c in txt) + 4 * len(txt)
        sc = 1.0 + 0.08 * (1 - col)
        rx = (W - tw) / 2
        d.rounded_rectangle([rx - 34, y0 + 18, rx + tw + 34, y0 + 18 + 112], 16, fill=(12, 14, 18, int(220 * col)), outline=A + (int(255 * col),), width=4)
        R.draw_tracked(d, (rx, y0 + 30), txt, fr, A + (int(255 * col),), 4)
    a = fade
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, a)
