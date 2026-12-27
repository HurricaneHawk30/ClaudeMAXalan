"""video33 main device "BUILT -> GONE" (imported by render.py).

timeline: a thin time scale on a dark plate at the bottom. The year of building lights up on the left, a year
counter runs to the right while the line grows; a white outline of the wonder stands in the top-right corner.
At `tgone` the counter stops on the year it vanished, the outline breaks into falling dots and is left as a faint
dashed ghost, and an amber line STOOD FOR ... YEARS flashes under the scale. Options:
  extra  - grey continuation line and text after the amber one (Colossus: LAY ON THE GROUND 800+ YEARS)
  glitch - Hanging Gardens: years flicker as ????, the outline trembles and never fully forms; `after` replaces
           the amber line (DID IT EVER EXIST?)
o: {"type": "timeline", "shape": "pagoda", "y0": 1431, "y1": 1856, "built": "1431", "gone": "1856",
    "stood": "STOOD FOR 425 YEARS", "t0", "t1", "tgone", "extra": None, "glitch": False, "after": None}
wonders: a row of seven outlines in the hook; at `toff` six of them dissolve, only the pyramid stays lit.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import render as R

W, H = R.W, R.H
A = (242, 169, 59)
WH = (246, 246, 242)
GR = (150, 156, 160)
sm = R.smooth
F = lambda n, s: R.font(n, s)

# ---------- outlines: polylines in a 100 x 100 box (y down), drawn as white strokes ----------
def _rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]

def _shape(name):
    L = []
    if name == "pagoda":
        for i in range(9):
            w = 30 - i * 2.4; y = 96 - i * 9.6
            L.append(_rect(50 - w / 2, y - 7.5, 50 + w / 2, y))
            L.append([(50 - w / 2 - 6, y - 7.5), (50, y - 10), (50 + w / 2 + 6, y - 7.5)])
        L.append([(50, 9.6), (50, 2)])
    elif name == "pavilion":
        L += [_rect(14, 70, 86, 96), [(8, 70), (50, 46), (92, 70)], _rect(24, 30, 76, 46), [(18, 30), (50, 12), (82, 30)]]
        for x in (24, 38, 50, 62, 76): L.append([(x, 72), (x, 96)])
    elif name == "temple":                                   # Temple of Bel / Artemis style colonnade
        L += [[(6, 40), (50, 18), (94, 40), (6, 40)], _rect(4, 40, 96, 46), _rect(2, 92, 98, 98)]
        for i in range(8): x = 10 + i * 11.4; L.append(_rect(x - 2.5, 46, x + 2.5, 92))
    elif name == "buddha":
        L += [_rect(20, 4, 80, 98)[:-1] + [(20, 4)], [(30, 98), (30, 30), (50, 12), (70, 30), (70, 98)]]
        L += [[(42, 26), (50, 18), (58, 26), (58, 34), (50, 38), (42, 34), (42, 26)],
              [(38, 40), (62, 40), (64, 90), (36, 90), (38, 40)]]
    elif name == "mausoleum":
        L += [_rect(14, 60, 86, 96)]
        for i in range(8): x = 18 + i * 9.1; L.append([(x, 62), (x, 94)])
        for i in range(6):
            w = 70 - i * 9; y = 60 - i * 5
            L.append(_rect(50 - w / 2, y - 5, 50 + w / 2, y))
        L.append(_rect(40, 20, 60, 30))
    elif name == "zeus":
        L += [_rect(18, 92, 82, 98), [(26, 92), (26, 56), (74, 56), (74, 92)], [(30, 30), (70, 30)],
              [(40, 30), (38, 56)], [(60, 30), (62, 56)], [(44, 10), (56, 10), (58, 24), (50, 30), (42, 24), (44, 10)],
              [(70, 32), (80, 10)], [(38, 56), (34, 92)], [(62, 56), (66, 92)]]
    elif name == "colossus":
        L += [[(46, 98), (44, 60), (40, 34), (50, 30), (60, 34), (56, 60), (54, 98)], [(42, 34), (28, 8)],
              [(58, 36), (66, 52)], [(44, 18), (56, 18), (56, 28), (44, 28), (44, 18)],
              [(42, 18), (40, 10)], [(50, 18), (50, 8)], [(58, 18), (60, 10)], _rect(36, 96, 64, 100)]
    elif name == "lighthouse":
        L += [_rect(22, 54, 78, 98), _rect(32, 24, 68, 54), _rect(42, 8, 58, 24), [(46, 8), (50, 0), (54, 8)]]
        for y in (64, 76, 88): L.append([(30, y), (70, y)])
    elif name == "gardens":
        for i in range(4):
            w = 90 - i * 18; y = 98 - i * 20
            L.append(_rect(50 - w / 2, y - 14, 50 + w / 2, y))
            for j in range(int(w / 10)): x = 50 - w / 2 + 6 + j * 10; L.append([(x, y - 14), (x - 3, y - 20), (x + 3, y - 20), (x, y - 14)])
    elif name == "pyramid":
        L += [[(4, 96), (50, 8), (96, 96), (4, 96)], [(50, 8), (58, 96)]]
    else:
        L.append(_rect(10, 10, 90, 90))
    return L

def _pts_along(L, step=2.0):
    out = []
    for pl in L:
        for (x0, y0), (x1, y1) in zip(pl, pl[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
            out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    return out

def draw_shape(d, name, ox, oy, s, alpha, state=0.0, t=0.0, jitter=0.0, seed=1):
    """state 0 = solid outline; 0..1 = dissolving into falling dots; 1 = dashed ghost only"""
    L = _shape(name)
    P = lambda pl: [(ox + x * s + (jitter * math.sin(t * 37 + i * 1.7) if jitter else 0), oy + y * s) for i, (x, y) in enumerate(pl)]
    if state < 1.0:
        a = alpha * (1 - sm(state * 1.6))
        if a > 0.01:
            for pl in L: d.line(P(pl), fill=WH + (int(255 * a),), width=max(2, int(s * 0.9)), joint="curve")
    if state > 0:
        ga = alpha * 0.32 * sm((state - 0.3) / 0.7)
        if ga > 0.01:
            for pl in L: R._dash(d, P(pl), WH + (int(255 * ga),), 2, 8, 9)
        if state < 1.0:
            rnd = random.Random(seed)
            for (x, y) in _pts_along(L, 3.0):
                vx, vy = rnd.uniform(-1, 1), rnd.uniform(0.3, 1.2)
                k = state
                px, py = ox + (x + vx * 18 * k) * s, oy + (y + vy * 60 * k * k) * s
                da = alpha * (1 - k)
                r = max(1.5, s * 0.6)
                d.ellipse([px - r, py - r, px + r, py + r], fill=WH + (int(255 * da),))

def _year(v):
    v = int(round(v))
    if v < 0: return f"{-v} BC"
    if v < 1000: return f"AD {v}"
    return str(v)

def _tw(d, txt, fnt, tr): return sum(d.textlength(c, font=fnt) for c in txt) + tr * len(txt)


def timeline_frame(out, o, t):
    t0, t1, tg = o["t0"], o["t1"], o["tgone"]
    a_in = sm((t - t0) / 0.5) * (1 - sm((t - (t1 - 0.5)) / 0.5))
    if a_in <= 0: return out
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    glitch = o.get("glitch")
    # outline, top right
    s = 3.0; ox, oy = W - 110 - 100 * s, 100
    d.rounded_rectangle([ox - 40, oy - 34, ox + 100 * s + 40, oy + 100 * s + 34], 18, fill=(10, 12, 16, int(150 * a_in)))
    state = 0.0 if t < tg else min(1.0, (t - tg) / 1.4)
    if glitch:
        form = 0.55 + 0.25 * math.sin(t * 9) * math.sin(t * 2.3)
        draw_shape(d, o["shape"], ox, oy, s, a_in * form, state * 0.6, t, jitter=3.0)
    else:
        draw_shape(d, o["shape"], ox, oy, s, a_in, state, t, seed=hash(o["shape"]) % 1000)
    # plate + scale
    px0, px1, py = 300, W - 300, H - 340
    d.rounded_rectangle([px0, py - 70, px1, py + 64], 14, fill=(10, 12, 16, int(200 * a_in)))
    lx0, lx1, ly = px0 + 260, px1 - 230, py + 10
    run = sm((t - t0 - 0.8) / max(tg - t0 - 0.8, 0.6))
    fy = F("Oswald-Bold.ttf", 46); fl = F("Inter-Bold.ttf", 18); fs = F("Oswald-Bold.ttf", 52)
    d.line([lx0, ly, lx1, ly], fill=GR + (int(110 * a_in),), width=2)
    d.line([lx0, ly, lx0 + (lx1 - lx0) * run, ly], fill=WH + (int(255 * a_in),), width=5)
    d.ellipse([lx0 - 8, ly - 8, lx0 + 8, ly + 8], fill=WH + (int(255 * a_in),))
    flick = lambda: "????" if int(t * 12) % 3 else "?? ??"
    bl = flick() if glitch else o["built"]
    R.draw_tracked(d, (px0 + 26, py - 58), "BUILT", fl, GR + (int(255 * a_in),), 4)
    R.draw_tracked(d, (px0 + 24, py - 30), bl, fy, WH + (int(255 * a_in),), 2)
    # running counter rides the head of the line
    hx = lx0 + (lx1 - lx0) * run
    if t < tg:
        cur = flick() if glitch else _year(o["y0"] + (o["y1"] - o["y0"]) * run)
        if run > 0.02:
            tw = _tw(d, cur, F("Oswald-Bold.ttf", 34), 2)
            R.draw_tracked(d, (min(hx - tw / 2, lx1 - tw), ly - 58), cur, F("Oswald-Bold.ttf", 34), A + (int(255 * a_in),), 2)
    else:
        d.ellipse([lx1 - 9, ly - 9, lx1 + 9, ly + 9], fill=A + (int(255 * a_in),))
    gl = flick() if glitch else o["gone"]
    ga = a_in * (sm((t - tg) / 0.3) if t >= tg else 0.35)
    R.draw_tracked(d, (px1 - 180, py - 58), "GONE", fl, GR + (int(255 * a_in),), 4)
    R.draw_tracked(d, (px1 - 182, py - 30), gl if t >= tg or glitch else "", fy, WH + (int(255 * ga),), 2)
    # amber verdict under the scale
    if t >= tg + 0.4 and o.get("stood"):
        k = sm((t - tg - 0.4) / 0.4)
        txt = o["stood"]
        if glitch and o.get("after") and t > tg + 3.2:
            k2 = sm((t - tg - 3.2) / 0.4); txt = o["after"]; k = k2
        tw = _tw(d, txt, fs, 4); x = (W - tw) / 2; y = py + 82
        d.rounded_rectangle([x - 26, y - 6, x + tw + 26, y + 70], 12, fill=(12, 14, 18, int(215 * a_in * k)), outline=A + (int(255 * a_in * k),), width=3)
        R.draw_tracked(d, (x, y), txt, fs, A + (int(255 * a_in * k),), 4)
    if o.get("extra") and t >= tg + 2.4:
        k = sm((t - tg - 2.4) / 0.6)
        R._dash(d, [(lx1, ly + 30), (lx1 + (px1 - 20 - lx1) * k, ly + 30)], GR + (int(230 * a_in),), 4, 12, 8)
        fe = F("Oswald-Bold.ttf", 34); tw = _tw(d, o["extra"], fe, 3)
        R.draw_tracked(d, (px1 - tw - 20, py - 130), o["extra"], fe, GR + (int(255 * a_in * k),), 3)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)


SEVEN = ["pyramid", "gardens", "zeus", "temple", "mausoleum", "colossus", "lighthouse"]

def wonders_frame(out, o, t):
    t0, t1, toff = o["t0"], o["t1"], o["toff"]
    a = sm((t - t0) / 0.6) * (1 - sm((t - (t1 - 0.5)) / 0.5))
    if a <= 0: return out
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    s = 1.7; gap = 60; tot = 7 * 100 * s + 6 * gap; x0 = (W - tot) / 2; y0 = 120
    d.rounded_rectangle([x0 - 40, y0 - 30, x0 + tot + 40, y0 + 100 * s + 70], 16, fill=(10, 12, 16, int(170 * a)))
    for i, nm in enumerate(SEVEN):
        ai = a * sm((t - t0 - 0.15 * i) / 0.4)
        st = 0.0 if (i == 0 or t < toff) else min(1.0, (t - toff - 0.12 * i) / 1.4)
        st = max(0.0, st)
        draw_shape(d, nm, x0 + i * (100 * s + gap), y0, s, ai, st, t, seed=i + 3)
        if i == 0 and t > toff + 1.2:
            g = 0.5 + 0.5 * math.sin(t * 4)
            d.line([x0 + 4 * s, y0 + 100 * s + 14, x0 + 96 * s, y0 + 100 * s + 14], fill=A + (int(255 * a * (0.6 + 0.4 * g)),), width=4)
    if o.get("label") and t > toff + 1.0:
        k = sm((t - toff - 1.0) / 0.5); fl = F("Oswald-Bold.ttf", 44)
        tw = _tw(d, o["label"], fl, 4)
        R.draw_tracked(d, ((W - tw) / 2, y0 + 100 * s + 26), o["label"], fl, A + (int(255 * a * k),), 4)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)
