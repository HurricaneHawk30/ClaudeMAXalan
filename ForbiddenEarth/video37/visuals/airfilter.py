"""video37 main device "FILTER + WHO LIMIT" (imported by render.py).

filt: on the right a round white "air filter" with a thin grid inside. From `tdirty` grey particles fill it (density by
place); above it a white tag naming the kind of dirt (AIR, SOOT, RIVER, E-WASTE, TANNERY WASTE, LANDFILL; `labels` can
switch it over time). Below it either a WHO scale (a white tick = WHO SAFE LIMIT, an amber bar growing to xN) or amber
fact plates. Optional:
  style   "dots" (default) | "soot" (black flakes fall in from above) | "dye" (coloured stripes that turn grey)
  who     {"t", "mult", "label"}            the amber bar grows to mult x the limit, tag e.g. x16
  stack   [[label, mult], ...]              earlier bars kept above it in grey (Delhi / Byrnihat / Loni)
  facts   [[text, t], ...]                  amber plates under the filter (100+ TAMPERING CASES ...)
  clean   t                                 the particles fade away (the end of the video)
o: {"type": "filt", "t0", "t1", "label", "tdirty", "density", ...}
blink: the hook - the filter flashes dark and clean again.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import render as R

W, H = R.W, R.H
A = (242, 169, 59)
WH = (246, 246, 242)
GR = (150, 156, 162)
DK = (10, 12, 16)
sm = R.smooth
F = lambda n, s: R.font(n, s)
CX, CY, RAD = 1575, 360, 165          # the filter
BX0, BX1 = 1300, 1850                 # the WHO scale
UNIT = (BX1 - BX0 - 40) / 26.0        # px per 1x the WHO limit (room for x25)
DYES = [(176, 52, 60), (60, 92, 170), (70, 140, 80), (200, 160, 40)]


def _tw(d, s, f, tr): return sum(d.textlength(c, font=f) for c in s) + tr * len(s)


def _particles(seed, n):
    rnd = np.random.RandomState(seed)
    r = RAD * 0.92 * np.sqrt(rnd.rand(n)); th = rnd.rand(n) * 2 * math.pi
    return CX + r * np.cos(th), CY + r * np.sin(th), 2 + rnd.rand(n) * 3.5, rnd.rand(n)


def _ring(d, a, dirt=0.0):
    d.ellipse([CX - RAD, CY - RAD, CX + RAD, CY + RAD], fill=(28, 30, 34, int(150 * a)))
    for k in range(-RAD + 22, RAD, 22):          # the mesh
        h = math.sqrt(max(RAD * RAD - k * k, 0)) - 4
        c = (200, 204, 208, int(70 * a))
        d.line([CX + k, CY - h, CX + k, CY + h], fill=c, width=1)
        d.line([CX - h, CY + k, CX + h, CY + k], fill=c, width=1)
    d.ellipse([CX - RAD, CY - RAD, CX + RAD, CY + RAD], outline=WH + (int(255 * a),), width=5)
    d.ellipse([CX - RAD - 14, CY - RAD - 14, CX + RAD + 14, CY + RAD + 14], outline=GR + (int(120 * a),), width=2)


def _dirt(lay, o, t, a):
    d = ImageDraw.Draw(lay)
    g = sm((t - o["tdirty"]) / 5.0) if t >= o["tdirty"] else 0.0
    if o.get("clean") and t >= o["clean"]: g *= 1 - sm((t - o["clean"]) / 3.0)
    if g <= 0: return
    n = int(o.get("density", 500))
    xs, ys, rs, ph = _particles(sum(map(ord, o["label"])) + n, n)
    style = o.get("style", "dots")
    if style == "dye":
        u = sm((t - o["tdirty"]) / 3.0); gr = sm((t - o["tdirty"] - 4.0) / 3.0)
        for i, col in enumerate(DYES):
            y0 = CY - RAD + i * (2 * RAD / 4)
            c = tuple(int(col[j] * (1 - gr) + 90 * gr) for j in range(3))
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([CX - RAD + 4, CY - RAD + 4, CX + RAD - 4, CY + RAD - 4], fill=255)
            st = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(st).rectangle([CX - RAD, y0, CX + RAD, y0 + 2 * RAD / 4 * u], fill=c + (int(150 * a),))
            lay.paste(st, (0, 0), Image.fromarray(np.minimum(np.asarray(m), np.asarray(st.getchannel("A")))))
    k = int(n * g)
    for i in range(k):
        x, y, r = xs[i], ys[i], rs[i]
        col = (70, 72, 76) if style != "soot" else (14, 14, 16)
        if style == "soot":                       # flakes fall in from above, then settle
            fall = sm(min(1.0, (t - o["tdirty"] - ph[i] * 4.0) / 1.2)) if t > o["tdirty"] + ph[i] * 4.0 else 0
            if fall <= 0: continue
            y = (CY - RAD - 220) + (y - (CY - RAD - 220)) * fall
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(235 * a),))
    # a grey wash grows with the dirt
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([CX - RAD + 4, CY - RAD + 4, CX + RAD - 4, CY + RAD - 4], fill=int(110 * g * a))
    wash = Image.new("RGBA", (W, H), (40, 40, 38, 255)); wash.putalpha(m)
    lay.alpha_composite(wash)


def _bar(d, y, mult, a, k, amber, label, tag):
    d.line([BX0, y + 14, BX1, y + 14], fill=GR + (int(120 * a),), width=2)
    w = UNIT * mult * k
    col = A if amber else (120, 126, 132)
    d.rounded_rectangle([BX0, y + 4, BX0 + max(w, 6), y + 24], 6, fill=col + (int(255 * a),))
    d.line([BX0 + UNIT, y - 6, BX0 + UNIT, y + 34], fill=WH + (int(255 * a),), width=3)
    if label:
        d.text((BX0, y - 10), label, font=F("Inter-Bold.ttf", 22), fill=(WH if amber else GR) + (int(255 * a),), anchor="ls")
    if tag and k > 0.05:
        ft = F("Oswald-Bold.ttf", 36 if amber else 28)
        d.text((min(BX0 + w + 12, BX1 - 10), y + 14), tag, font=ft, fill=col + (int(255 * a),), anchor="lm")


def filt_frame(out, o, t):
    t0, t1 = o["t0"], o["t1"]
    a = sm((t - t0) / 0.5) * (1 - sm((t - (t1 - 0.5)) / 0.5))
    if a <= 0: return out
    band = np.clip((np.arange(W) - (BX0 - 300)) / 260.0, 0, 1).astype(np.float32)
    out = out * (1 - 0.6 * a * band[None, :, None])
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    _ring(d, a)
    _dirt(lay, o, t, a)
    d = ImageDraw.Draw(lay)
    d.ellipse([CX - RAD, CY - RAD, CX + RAD, CY + RAD], outline=WH + (int(255 * a),), width=5)
    lab = o["label"]
    for tl, lb in o.get("labels", []):
        if t >= tl: lab = lb
    fl = F("Oswald-Bold.ttf", 44)
    w_ = _tw(d, lab, fl, 6)
    d.rounded_rectangle([CX - w_ / 2 - 22, CY - RAD - 92, CX + w_ / 2 + 22, CY - RAD - 30], 10, fill=DK + (int(210 * a),))
    R.draw_tracked(d, (CX - w_ / 2, CY - RAD - 86), lab, fl, WH + (int(255 * a),), 6)
    y = CY + RAD + 70
    stack = o.get("stack", [])
    for lb, mult in stack:
        _bar(d, y, mult, a, 1.0, False, lb, f"×{mult:g}")
        y += 70
    wh = o.get("who")
    if wh and t >= wh["t"]:
        k = sm((t - wh["t"]) / 2.0)
        if not stack:
            d.text((BX0 + UNIT + 8, y + 52), "WHO SAFE LIMIT", font=F("Inter-Bold.ttf", 21), fill=WH + (int(220 * a),), anchor="lm")
        _bar(d, y, wh["mult"], a, k, True, wh.get("label", ""), f"×{wh['mult']:g}")
        y += 100 if not stack else 70
    for txt, tf in o.get("facts", []):
        if t < tf: continue
        k = sm((t - tf) / 0.5); fc = F("Oswald-Bold.ttf", 34)
        w2 = _tw(d, txt, fc, 3)
        x = BX1 - w2 - 30 + (1 - k) * 160
        d.rounded_rectangle([x - 18, y, BX1 + 6, y + 58], 10, fill=DK + (int(225 * a * k),), outline=A + (int(255 * a * k),), width=3)
        R.draw_tracked(d, (x, y + 7), txt, fc, A + (int(255 * a * k),), 3)
        y += 72
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)


def blink_frame(out, o, t):
    """hook: the filter darkens and clears in a pulse"""
    a = sm((t - o["t0"]) / 0.3) * (1 - sm((t - (o["t1"] - 0.3)) / 0.3))
    if a <= 0: return out
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    _ring(d, a)
    u = (t - o["t0"]) % 2.0 / 2.0
    g = sm(u / 0.6) * (1 - sm((u - 0.75) / 0.25))
    xs, ys, rs, _ = _particles(7, 700)
    for i in range(int(700 * g)):
        d.ellipse([xs[i] - rs[i], ys[i] - rs[i], xs[i] + rs[i], ys[i] + rs[i]], fill=(60, 62, 66, int(235 * a)))
    d.ellipse([CX - RAD, CY - RAD, CX + RAD, CY + RAD], outline=WH + (int(255 * a),), width=5)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)
