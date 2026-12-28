"""video39 main device "TOXIN TAG" (imported by render.py).

ttag: in the right third a white museum label with cut corners draws itself in: the animal's name on top, two switches
drawn with lines - a hand = POISONOUS (harms you if touched or eaten), a fang = VENOMOUS (injects it with a bite or a
sting) - the right one lights amber, the other stays grey; under them the way it gets you (TOUCH / EAT / BITE / STING).
On the section's key fact one amber line slides out under the card. On the left a thin 10 -> 1 scale lights the current
number and keeps grey dots for the places already shown. Optional:
  facts  [[text, t], ...]   small amber plates under the card
  ref    [text, t]          a small grey blinking reference (e.g. SAME TOXIN AS #10)
o: {"type": "ttag", "t0", "t1", "name", "kind": "poison"|"venom", "how", "num", "fact": [text, t], ...}
hand: the hook - a big hand on "poisonous", a big fang on "venomous", then both shrink into the corner.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import render as R

W, H = R.W, R.H
A = (242, 169, 59)
WH = (246, 246, 242)
GR = (120, 126, 132)
DK = (10, 12, 16)
sm = R.smooth
F = lambda n, s: R.font(n, s)
CX0, CY0, CX1, CY1 = 1420, 150, 1850, 520      # the card
CUT = 26


def _tw(d, s, f, tr): return sum(d.textlength(c, font=f) for c in s) + tr * len(s)


def hand(d, cx, cy, s, col, w=4):
    """a raised open hand from lines: palm, four fingers, thumb"""
    pw, ph = 0.62 * s, 0.5 * s
    x0, y0 = cx - pw / 2, cy - ph * 0.1
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=0.18 * s, outline=col, width=w)
    for i, fl in enumerate((0.42, 0.5, 0.47, 0.38)):
        fx = x0 + pw * (0.14 + 0.24 * i)
        d.rounded_rectangle([fx - 0.065 * s, y0 - fl * s, fx + 0.065 * s, y0 + 0.08 * s], radius=0.065 * s, outline=col, width=w)
    d.line([(x0 + 0.02 * s, y0 + ph * 0.55), (x0 - 0.2 * s, y0 + ph * 0.05), (x0 - 0.26 * s, y0 - 0.05 * s)], fill=col, width=w, joint="curve")


def fang(d, cx, cy, s, col, w=4):
    """a curved, tapering fang under a gum line, with a drop at the tip"""
    def q(p0, p1, p2, n=14):
        return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
                 (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]) for u in (k / n for k in range(n + 1))]
    top_l, top_r, tip = (cx - 0.24 * s, cy - 0.42 * s), (cx + 0.2 * s, cy - 0.42 * s), (cx + 0.1 * s, cy + 0.36 * s)
    left = q(top_l, (cx - 0.22 * s, cy + 0.12 * s), tip)
    right = q(tip, (cx + 0.18 * s, cy + 0.02 * s), top_r)
    d.line(left + right + [top_l], fill=col, width=w, joint="curve")
    d.line([(cx - 0.4 * s, cy - 0.42 * s), (cx + 0.36 * s, cy - 0.42 * s)], fill=col, width=w)
    dx, dy, r = tip[0] + 0.02 * s, tip[1] + 0.17 * s, 0.055 * s
    d.ellipse([dx - r, dy - r, dx + r, dy + r], outline=col, width=w)
    d.line([(dx - r * 0.75, dy - r * 0.6), (dx, dy - r * 2.3), (dx + r * 0.75, dy - r * 0.6)], fill=col, width=w)


def _card_path(x0, y0, x1, y1, c):
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c), (x0 + c, y0)]


def _partial(path, k):
    seg = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    L = sum(seg) * k; out = [path[0]]
    for i, l in enumerate(seg):
        if L >= l: out.append(path[i + 1]); L -= l; continue
        out.append((path[i][0] + (path[i + 1][0] - path[i][0]) * L / l, path[i][1] + (path[i + 1][1] - path[i][1]) * L / l)); break
    return out


def scale(d, a, num):
    """left: thin 10 -> 1 scale; current number amber, earlier ones grey dots"""
    x, y0, y1 = 70, 230, 760
    d.line([x, y0, x, y1], fill=GR + (int(160 * a),), width=2)
    for n in range(10, 0, -1):
        y = y0 + (10 - n) * (y1 - y0) / 9
        if n == num:
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=A + (int(255 * a),))
            d.text((x + 20, y), str(n), font=F("Oswald-Bold.ttf", 30), fill=A + (int(255 * a),), anchor="lm")
        elif n > num:
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(150, 156, 162, int(230 * a)))
        else:
            d.ellipse([x - 5, y - 5, x + 5, y + 5], outline=GR + (int(180 * a),), width=2)


def ttag_frame(out, o, t):
    t0, t1 = o["t0"], o["t1"]
    a = sm((t - t0) / 0.5) * (1 - sm((t - (t1 - 0.5)) / 0.5))
    if a <= 0: return out
    band = np.clip((np.arange(W) - (CX0 - 300)) / 260.0, 0, 1).astype(np.float32)
    out = out * (1 - 0.5 * a * band[None, :, None])
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    k = sm((t - t0) / 1.0)
    path = _card_path(CX0, CY0, CX1, CY1, CUT)
    d.rounded_rectangle([CX0 + 2, CY0 + 2, CX1 - 2, CY1 - 2], 20, fill=DK + (int(150 * a * k),))
    d.line(_partial(path, k), fill=WH + (int(255 * a),), width=3, joint="curve")
    d.line([CX0 + 30, CY0 + 96, CX1 - 30, CY0 + 96], fill=WH + (int(110 * a * k),), width=1)
    kt = sm((t - t0 - 0.6) / 0.5)
    if kt > 0:
        al = int(255 * a * kt)
        n = len(o["name"]); ft = F("Oswald-Bold.ttf", 44 if n <= 14 else (36 if n <= 18 else 31))
        R.draw_tracked(d, (CX0 + 34, CY0 + 30), o["name"], ft, WH + (al,), 2)
        ks = sm((t - t0 - 1.1) / 0.5)
        poison = o["kind"] == "poison"
        for i, (lab, on) in enumerate((("POISONOUS", poison), ("VENOMOUS", not poison))):
            cx = CX0 + 110 + i * 210; cy = CY0 + 200
            col = (A if on and ks > 0.5 else (110, 116, 122)) + (al,)
            d.rounded_rectangle([cx - 70, cy - 74, cx + 70, cy + 66], 18, outline=col, width=3 if on else 2,
                                fill=(A + (int(40 * a * ks),)) if on else None)
            (hand if i == 0 else fang)(d, cx, cy - 6, 92, col, 4)
            d.text((cx, cy + 92), lab, font=F("Inter-Bold.ttf", 22), fill=col, anchor="mm")
        if ks > 0:
            d.text(((CX0 + CX1) / 2, CY1 - 34), "· " + o["how"] + " ·", font=F("Oswald-Bold.ttf", 34),
                   fill=WH + (int(al * ks),), anchor="mm")
    if o.get("ref") and t >= o["ref"][1]:
        bl = 0.55 + 0.45 * math.cos((t - o["ref"][1]) * 4.0)
        d.text((CX1, CY0 - 18), o["ref"][0], font=F("Inter-Bold.ttf", 22), fill=(170, 176, 182, int(255 * a * bl)), anchor="rs")
    y = CY1 + 24
    fact = o.get("fact")
    if fact and t >= fact[1]:
        kf = sm((t - fact[1]) / 0.5); fc = F("Oswald-Bold.ttf", 33)
        w2 = _tw(d, fact[0], fc, 3)
        x = CX1 - w2 - 28 + (1 - kf) * min(180, w2 * 0.6)
        d.rectangle([x - 18, y, CX1, y + 60], fill=A + (int(255 * a * kf),))
        R.draw_tracked(d, (x, y + 8), fact[0], fc, DK + (int(255 * a * kf),), 3)
        y += 76
    for txt, tf in o.get("facts", []):
        if t < tf: continue
        kf = sm((t - tf) / 0.5); fc = F("Oswald-Bold.ttf", 30)
        w2 = _tw(d, txt, fc, 3)
        x = CX1 - w2 - 24 + (1 - kf) * min(160, w2 * 0.6)
        d.rounded_rectangle([x - 16, y, CX1, y + 52], 10, fill=DK + (int(225 * a * kf),), outline=A + (int(255 * a * kf),), width=3)
        R.draw_tracked(d, (x, y + 7), txt, fc, A + (int(255 * a * kf),), 3)
        y += 64
    if o.get("num"): scale(d, a, o["num"])
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)


def hand_frame(out, o, t):
    """hook: a big hand on "poisonous", a big fang on "venomous", then both shrink into the top-right corner"""
    a = sm((t - o["t0"]) / 0.3) * (1 - sm((t - (o["t1"] - 0.4)) / 0.4))
    if a <= 0: return out
    out = out * (1 - 0.45 * a)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    k = sm((t - o["tshrink"]) / 0.9) if t >= o["tshrink"] else 0.0
    for i, (ts, lab) in enumerate(((o["t0"], "POISONOUS"), (o["tv"], "VENOMOUS"))):
        if t < ts: continue
        ki = sm((t - ts) / 0.4)
        big = (W / 2 + (i - 0.5) * 560 * sm((t - o["tv"]) / 0.5), H / 2 - 40, 330)
        small = (CX0 + 110 + i * 210, CY0 + 194, 92)
        cx = big[0] + (small[0] - big[0]) * k; cy = big[1] + (small[1] - big[1]) * k; s = big[2] + (small[2] - big[2]) * k
        col = (A if (i == 0 and t < o["tv"]) or (i == 1 and k == 0) else WH) + (int(255 * a * ki),)
        (hand if i == 0 else fang)(d, cx, cy, s * (0.85 + 0.15 * ki), col, int(9 - 5 * k))
        d.text((cx, cy + s * 0.75 + 10), lab, font=F("Oswald-Bold.ttf", int(60 - 36 * k)), fill=col, anchor="mm")
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)
