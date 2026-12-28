"""video36 main device "ALTIMETER + DANGER SCALE" (imported by render.py).

alti: on the right a white mountain outline grows from the bottom while a counter runs 0 -> N FT; to its left a thin
vertical scale 0-30,000 ft shared by the whole video, with grey ticks for the mountains already shown. On "the killer
here is..." an amber KILLER line slides in under the outline. Optional:
  count   [text, t]              a death counter plate (Alps / USA)
  danger  {t, per, label, per2?, t2?, label2?}   a bar of 40 small summit flags, every `per`-th one amber (one death)
  compare {t, per, label, tag}   a second bar (Everest) under the first one and a tag such as 5x EVEREST
o: {"type": "alti", "t0", "t1", "name", "feet", "tgrow", "killer", "tkiller", "marks": [[name, feet], ...], ...}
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
MAXFT = 30000
SX = 1300                       # the vertical scale
BX0, BX1, BY0, BY1 = 1360, 1800, 150, 620     # the outline box (BY1 = sea level)

def fy(feet): return BY1 - (BY1 - BY0) * feet / MAXFT

def outline(name, feet):
    """a simple ridge line: seeded by the name, peak height scaled to the feet"""
    rnd = np.random.RandomState(sum(map(ord, name)))
    n = 9; xs = np.linspace(BX0, BX1, n)
    pk = 3 + rnd.randint(0, 3)
    top = fy(feet)
    ys = []
    for i, x in enumerate(xs):
        k = 1 - abs(i - pk) / max(pk, n - 1 - pk)
        ys.append(BY1 - (BY1 - top) * (0.15 + 0.85 * k ** 1.3) * (0.85 + 0.15 * rnd.rand()) if i != pk else top)
    ys[0] = ys[-1] = BY1
    return list(zip(xs, ys))

def _tw(d, s, f, tr): return sum(d.textlength(c, font=f) for c in s) + tr * len(s)

def _bar(d, x0, y, per, a, label, ndone=40, shift=0.0):
    """40 flags; every per-th one amber. per may be fractional (1 : 10-13 -> 11.5)"""
    step = 26
    for i in range(40):
        if i >= ndone: break
        x = x0 + i * step
        death = per > 0 and (math.floor((i + 1) / per) > math.floor(i / per))
        col = (A if death else (226, 228, 230))
        d.line([x, y + 30, x, y], fill=col + (int(255 * a),), width=3)
        d.polygon([(x + 1, y), (x + 17, y + 7), (x + 1, y + 14)], fill=col + (int(255 * a),))
    if label:
        R.draw_tracked(d, (x0, y + 38), label, F("Oswald-Bold.ttf", 30), WH + (int(255 * a),), 3)

def alti_frame(out, o, t):
    t0, t1 = o["t0"], o["t1"]
    a = sm((t - t0) / 0.5) * (1 - sm((t - (t1 - 0.5)) / 0.5))
    if a <= 0: return out
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # soft dark band behind the right third
    band = np.clip((np.arange(W) - (SX - 260)) / 240.0, 0, 1).astype(np.float32)
    out = out * (1 - 0.55 * a * band[None, :, None])
    # scale
    d.line([SX, fy(0), SX, fy(MAXFT)], fill=GR + (int(200 * a),), width=2)
    fs = F("Inter-Bold.ttf", 18)
    for ft in range(0, MAXFT + 1, 10000):
        d.line([SX - 10, fy(ft), SX, fy(ft)], fill=GR + (int(200 * a),), width=2)
        d.text((SX - 16, fy(ft)), f"{ft:,}", font=fs, fill=GR + (int(200 * a),), anchor="rm")
    for nm, ft in o.get("marks", []):
        y = fy(ft)
        d.line([SX - 6, y, SX + 18, y], fill=(120, 126, 132, int(230 * a)), width=3)
    # outline grows
    g = sm((t - o["tgrow"]) / 2.4) if t >= o["tgrow"] else 0.0
    pts = outline(o["name"], o["feet"])
    cut = BY1 - (BY1 - fy(o["feet"])) * g
    if g > 0:
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([0, cut - 2, W, H], fill=255)
        ol = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ol)
        od.polygon(pts, fill=(255, 255, 255, int(40 * a)))
        od.line(pts, fill=WH + (int(255 * a),), width=4, joint="curve")
        lay.paste(ol, (0, 0), Image.fromarray(np.minimum(np.asarray(m), np.asarray(ol.getchannel("A")))))
        d.line([SX - 6, cut, SX + 18, cut], fill=A + (int(255 * a),), width=4)
        ft = int(round(o["feet"] * g / 1.0))
        d.text((BX1, BY0 - 70), f"{ft:,} FT", font=F("Oswald-Bold.ttf", 64), fill=WH + (int(255 * a),), anchor="rs")
        if o.get("sub"):
            d.text((BX1, BY0 - 20), o["sub"], font=F("Inter-Bold.ttf", 22), fill=GR + (int(255 * a),), anchor="rs")
    d.line([BX0 - 20, BY1, BX1 + 20, BY1], fill=GR + (int(200 * a),), width=2)
    y = BY1 + 30
    if t >= o.get("tkiller", 1e9) and o.get("killer"):
        k = sm((t - o["tkiller"]) / 0.5); fk = F("Oswald-Bold.ttf", 40)
        txt = o["killer"]; w_ = _tw(d, txt, fk, 3)
        x = BX1 + 20 - w_ - 30 + (1 - k) * 200
        d.rounded_rectangle([x - 16, y, BX1 + 30, y + 64], 10, fill=DK + (int(225 * a * k),), outline=A + (int(255 * a * k),), width=3)
        R.draw_tracked(d, (x, y + 8), txt, fk, A + (int(255 * a * k),), 3)
        y += 80
    if o.get("count") and t >= o["count"][1]:
        k = sm((t - o["count"][1]) / 0.4); fc = F("Oswald-Bold.ttf", 34)
        txt = o["count"][0]; w_ = _tw(d, txt, fc, 3)
        d.rounded_rectangle([BX1 + 30 - w_ - 50, y, BX1 + 30, y + 56], 10, fill=(40, 44, 50, int(225 * a * k)))
        R.draw_tracked(d, (BX1 + 30 - w_ - 30, y + 6), txt, fc, WH + (int(255 * a * k),), 3)
    dg = o.get("danger")
    if dg and t >= dg["t"]:
        k = sm((t - dg["t"]) / 0.4)
        nd = int(min(40, (t - dg["t"]) * 30))
        per, lab = dg["per"], dg["label"]
        if dg.get("t2") and t >= dg["t2"]: per, lab = dg["per2"], dg["label2"]
        yb = H - 330 if not o.get("compare") else H - 400
        cmp_ = o.get("compare")
        hgt = 90 if not (cmp_ and t >= cmp_["t"]) else 180
        d.rounded_rectangle([96, yb - 20, 96 + 40 * 26 + 40, yb + hgt], 14, fill=DK + (int(210 * a * k),))
        _bar(d, 120, yb, per, a * k, lab, nd)
        if cmp_ and t >= cmp_["t"]:
            kc = sm((t - cmp_["t"]) / 0.4)
            _bar(d, 120, yb + 90, cmp_["per"], a * kc, cmp_["label"], int(min(40, (t - cmp_["t"]) * 30)))
            if t >= cmp_["t"] + 1.6:
                kt = sm((t - cmp_["t"] - 1.6) / 0.4); ft_ = F("Oswald-Bold.ttf", 64)
                tx, ty = 96, yb - 130                     # above the flag box, clear of the KILLER plate
                d.rounded_rectangle([tx, ty, tx + _tw(d, cmp_["tag"], ft_, 4) + 40, ty + 90], 12,
                                    fill=DK + (int(230 * a * kt),), outline=A + (int(255 * a * kt),), width=3)
                R.draw_tracked(d, (tx + 20, ty + 8), cmp_["tag"], ft_, A + (int(255 * a * kt),), 4)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)


def blink_frame(out, o, t):
    """hook: a bare scale and an outline that flashes up to a height and back"""
    a = sm((t - o["t0"]) / 0.3) * (1 - sm((t - (o["t1"] - 0.3)) / 0.3))
    if a <= 0: return out
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line([SX, fy(0), SX, fy(MAXFT)], fill=GR + (int(200 * a),), width=2)
    u = (t - o["t0"]) % 1.2 / 1.2
    g = sm(u / 0.5) * (1 - sm((u - 0.7) / 0.3))
    pts = outline("hook", 26545)
    cut = BY1 - (BY1 - fy(26545)) * g
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([0, cut, W, H], fill=255)
    ol = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ol).line(pts, fill=WH + (int(255 * a),), width=4, joint="curve")
    lay.paste(ol, (0, 0), Image.fromarray(np.minimum(np.asarray(m), np.asarray(ol.getchannel("A")))))
    d.line([SX - 6, cut, SX + 18, cut], fill=A + (int(255 * a),), width=4)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)
