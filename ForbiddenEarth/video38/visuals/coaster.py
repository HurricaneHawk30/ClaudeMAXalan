"""video38 main device "COASTER PROFILE + RECORD TICKET" (imported by render.py).

prof: on the right a simplified ride profile drawn as one white line grows in; a small dot (the car) runs along it under a
counter (0 -> 74 MPH, or years 1583 -> 2026). Left of it a thin height ruler shared by the whole video (0-700 ft) with grey
ticks of every ride already shown and an amber tick for this one. On "the killer fact" an amber ticket with a torn edge
slides in from below and gets punched. Optional:
  counter  [a, b, fmt, t, dur]      e.g. [0, 74, "{:,.0f} MPH", t, 3.0]
  ticket   [text, t]
  facts    [[text, t], ...]         small amber plates above the ticket
  steps    [[ft, label, t], ...]    extra amber ticks appearing on the ruler (Cedar Point records)
  scale    [t_up, t_down, 1200]     the ruler stretches to 0-1,200 ft and back (The Strat)
  collapse t                        the profile folds down and its tick turns grey (Kingda Ka)
  stop     [u, t0, t1]              the car waits at fraction u of the path (Falcons Flight on the cliff edge)
o: {"type": "prof", "t0", "t1", "shape", "feet", "tgrow", "trun", "dur", "marks": [[name, ft], ...], ...}
blink: the hook - a line climbs a cliff and drops off it, again and again.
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
SX = 1290                                   # ruler x
BY0, BY1 = 150, 640                         # ruler top / ground
PX0, PX1 = 1350, 1850                       # profile box


def _tw(d, s, f, tr): return sum(d.textlength(c, font=f) for c in s) + tr * len(s)


def shape_pts(shape):
    """(u, h): u along the box 0..1, h as a fraction of the ride's height (may dip below 0)"""
    if shape == "wood":          # classic out-and-back hills
        return [(0, 0), (0.12, 0), (0.28, 1.0), (0.40, 0.05), (0.50, 0.62), (0.60, 0.1), (0.70, 0.45), (0.80, 0.12),
                (0.90, 0.25), (1.0, 0)]
    if shape == "hyper":         # big lift, a drop below the start, airtime hills
        return [(0, 0), (0.08, 0), (0.25, 1.0), (0.34, -0.08), (0.46, 0.66), (0.56, 0.05), (0.66, 0.5), (0.76, 0.1),
                (0.88, 0.3), (1.0, 0)]
    if shape == "long":          # long, low, many hills
        pts = [(0, 0), (0.06, 0), (0.18, 1.0), (0.25, 0.05)]
        for k in range(6):
            u = 0.3 + k * 0.11
            pts += [(u, 0.55 - k * 0.07), (u + 0.055, 0.08)]
        return pts + [(1.0, 0)]
    if shape == "tower":         # launch, vertical up and down
        return [(0, 0), (0.30, 0), (0.42, 0.05), (0.46, 0.6), (0.5, 1.0), (0.54, 0.6), (0.58, 0.05), (0.70, 0), (1.0, 0)]
    if shape == "steep":         # wooden coaster with a 76 deg drop
        return [(0, 0), (0.10, 0), (0.30, 0.82), (0.35, 0.0), (0.48, 0.55), (0.58, 0.08), (0.70, 0.4), (0.82, 0.1),
                (1.0, 0)]
    if shape == "loop":          # a looping slide (Cannonball Loop)
        pts = [(0, 1.0), (0.12, 0.85), (0.3, 0.25)]
        for k in range(1, 24):
            a = -math.pi / 2 + k * 2 * math.pi / 24
            pts.append((0.42 + 0.1 * math.cos(a), 0.32 + 0.28 * math.sin(a) + 0.0))
        return pts + [(0.55, 0.05), (0.75, 0.0), (1.0, 0.0)]
    if shape == "needle":        # the Strat: a tower; the ride sits on top
        return [(0.46, 0), (0.48, 0.85), (0.44, 0.9), (0.56, 0.9), (0.52, 0.85), (0.54, 0)]
    if shape == "carousel":      # the Flying Machine: a mast with arms
        return [(0.5, 0), (0.5, 1.0), (0.2, 0.75), (0.5, 1.0), (0.8, 0.75)]
    if shape == "launch":        # a flat launch then a top hat
        return [(0, 0), (0.35, 0), (0.45, 0.35), (0.50, 1.0), (0.55, 0.35), (0.62, 0.0), (0.75, 0.3), (0.85, 0.0),
                (1.0, 0)]
    if shape == "cliff":         # Falcons Flight: up the cliff, stop at the edge, vertical drop, launch to the desert
        return [(0, 0.30), (0.18, 0.30), (0.30, 1.0), (0.42, 1.0), (0.43, 0.2), (0.48, 0.0), (0.70, 0.05), (0.82, 0.18),
                (1.0, 0.05)]
    return [(0, 0), (0.3, 1.0), (0.6, 0), (1.0, 0)]


def frame_scale(o, t):
    sc = o.get("scale")
    if not sc: return 700.0
    k = sm((t - sc[0]) / 1.2) * (1 - sm((t - sc[1]) / 1.2))
    return 700.0 + (sc[2] - 700.0) * k


def fy(ft, mx): return BY1 - (BY1 - BY0) * ft / mx


def _path(o, mx):
    pts = shape_pts(o["shape"])
    if o["shape"] in ("needle",):     # tower body to 1,149 ft, the shot ring separately
        pass
    return [(PX0 + (PX1 - PX0) * u, fy(o["feet"] * h, mx)) for u, h in pts]


def _along(path, s):
    seg = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    L = sum(seg) * s
    for i, l in enumerate(seg):
        if L <= l or i == len(seg) - 1:
            k = 0 if l == 0 else min(1.0, L / l)
            return (path[i][0] + (path[i + 1][0] - path[i][0]) * k, path[i][1] + (path[i + 1][1] - path[i][1]) * k)
        L -= l


def _ruler(d, a, mx, marks, cur=None, grey_cur=False, steps=(), t=0.0):
    d.line([SX, fy(0, mx), SX, BY0], fill=GR + (int(200 * a),), width=2)
    fs = F("Inter-Bold.ttf", 18)
    step = 100 if mx <= 800 else 200
    for ft in range(0, int(mx) + 1, step):
        y = fy(ft, mx)
        if y < BY0 - 1: break
        d.line([SX - 10, y, SX, y], fill=GR + (int(200 * a),), width=2)
        if ft % (200 if mx <= 800 else 400) == 0:
            d.text((SX - 16, y), f"{ft:,}", font=fs, fill=GR + (int(200 * a),), anchor="rm")
    for nm, ft in marks:
        y = fy(ft, mx)
        if y < BY0: continue
        d.line([SX - 6, y, SX + 16, y], fill=(120, 126, 132, int(230 * a)), width=3)
    for ft, lb, ts in steps:
        if t < ts: continue
        k = sm((t - ts) / 0.4); y = fy(ft, mx)
        d.line([SX - 8, y, SX + 22, y], fill=A + (int(255 * a * k),), width=4)
        d.text((SX + 30, y), lb, font=F("Oswald-Bold.ttf", 24), fill=A + (int(255 * a * k),), anchor="lm")
    if cur is not None:
        y = fy(cur, mx)
        d.line([SX - 8, y, SX + 22, y], fill=((120, 126, 132) if grey_cur else A) + (int(255 * a),), width=4)


def _ticket(lay, text, t, ts, a):
    k = sm((t - ts) / 0.5)
    if k <= 0: return
    d = ImageDraw.Draw(lay)
    ft = F("Oswald-Bold.ttf", 40)
    w = _tw(d, text, ft, 3) + 150
    x1 = PX1 + 10; x0 = x1 - w; y0 = H - 300 + (1 - k) * 220; y1 = y0 + 96
    al = int(255 * a * min(1, k * 1.5))
    teeth = []
    n = int((y1 - y0) / 12)
    for i in range(n + 1):                       # zig-zag left edge
        teeth.append((x0 + (8 if i % 2 else 0), y0 + i * (y1 - y0) / n))
    poly = [(x1, y0)] + teeth + [(x1, y1)]
    d.polygon(poly, fill=A + (al,))
    d.line([x0 + 92, y0 + 8, x0 + 92, y1 - 8], fill=DK + (int(al * 0.6),), width=2)      # tear-off line
    for yy in range(int(y0) + 10, int(y1) - 8, 12):
        d.line([x0 + 92, yy, x0 + 92, yy + 5], fill=A + (al,), width=3)
    R.draw_tracked(d, (x0 + 116, y0 + 20), text, ft, DK + (al,), 3)
    if t >= ts + 0.8:                            # punched
        kp = sm((t - ts - 0.8) / 0.2); r = 15 * kp
        cx, cy = x0 + 46, (y0 + y1) / 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 20, 22, al))


def prof_frame(out, o, t):
    t0, t1 = o["t0"], o["t1"]
    a = sm((t - t0) / 0.5) * (1 - sm((t - (t1 - 0.5)) / 0.5))
    if a <= 0: return out
    band = np.clip((np.arange(W) - (SX - 280)) / 240.0, 0, 1).astype(np.float32)
    out = out * (1 - 0.58 * a * band[None, :, None])
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    mx = frame_scale(o, t)
    path = _path(o, mx)
    if o["shape"] == "needle":                      # the tower body to 1,149 ft with the Big Shot ring
        path = [(PX0 + 230, fy(0, mx)), (PX0 + 245, fy(1149, mx)), (PX0 + 255, fy(1149, mx)), (PX0 + 270, fy(0, mx))]
    g = sm((t - o["tgrow"]) / 2.4) if t >= o["tgrow"] else 0.0
    col = o.get("collapse")
    fold = sm((t - col) / 1.6) if col and t >= col else 0.0
    grey = fold > 0.5
    if g > 0:
        if fold > 0:
            gy = fy(0, mx)
            path = [(x, gy - (gy - y) * (1 - fold)) for x, y in path]
        n = max(2, int(len(path) * g + 0.999))
        pts = path[:n]
        if g < 1:
            pts = pts[:-1] + [tuple(np.array(pts[-2]) + (np.array(pts[-1]) - np.array(pts[-2])) * min(1.0, max(0.0, len(path) * g - (n - 1))))] if n >= 2 else pts
        d.line(pts, fill=(WH if not grey else (130, 134, 138)) + (int(255 * a),), width=5, joint="curve")
        d.line([PX0 - 20, fy(0, mx), PX1 + 10, fy(0, mx)], fill=GR + (int(200 * a),), width=2)
    # the car
    if o.get("trun") is not None and t >= o["trun"] and fold == 0:
        s = min(1.0, (t - o["trun"]) / o.get("dur", 3.0))
        st = o.get("stop")
        if st:                                       # wait on the edge
            if t < st[2]: s = min(s, st[0])          # st = [u, t_arrive (unused), t_release]
            else: s = st[0] + min(1 - st[0], (t - st[2]) / max(0.1, o.get("dur2", 2.0)))
        if o["shape"] == "needle":                   # the ring shoots up from 921 to 1,081 ft and back
            u = (t - o["trun"]) % 3.0 / 3.0
            hh = 921 + 160 * (sm(u / 0.25) * (1 - sm((u - 0.5) / 0.4)))
            cx, cy = PX0 + 250, fy(hh, mx)
            d.ellipse([cx - 24, cy - 9, cx + 24, cy + 9], outline=A + (int(255 * a),), width=4)
        else:
            cx, cy = _along(path, s)
            d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=A + (int(255 * a),))
    _ruler(d, a, mx, o.get("marks", []), o["feet"] if g > 0 and not o.get("notick") else None, grey, o.get("steps", []), t)
    if g > 0:                                        # ride name above the profile; the height sits on the ruler tick
        d.text((PX0, BY0 - 26), o.get("ftlabel", ""), font=F("Oswald-Bold.ttf", 26),
               fill=((130, 134, 138) if grey else A) + (int(255 * a),), anchor="ls")
        if not o.get("notick"):
            yt = max(BY0 + 10, fy(o["feet"], mx))
            d.text((SX + 26, yt), o.get("fttick", f"{o['feet']:,} FT"), font=F("Oswald-Bold.ttf", 24),
                   fill=((130, 134, 138) if grey else A) + (int(255 * a),), anchor="lm")
    c = o.get("counter")
    if c and t >= c[3]:
        k = min(1.0, (t - c[3]) / c[4]); v = c[0] + (c[1] - c[0]) * sm(k)
        d.text((PX1 + 10, BY0 - 70), c[2].format(v), font=F("Oswald-Bold.ttf", 64), fill=WH + (int(255 * a),), anchor="rs")
    if o.get("sub"):
        d.text((PX1 + 10, BY0 - 26), o["sub"], font=F("Inter-Bold.ttf", 22), fill=GR + (int(255 * a),), anchor="rs")
    y = H - 300 - 76 * len([f for f in o.get("facts", []) if t >= f[1]])
    for txt, tf in o.get("facts", []):
        if t < tf: continue
        k = sm((t - tf) / 0.5); fc = F("Oswald-Bold.ttf", 32)
        w2 = _tw(d, txt, fc, 3)
        x = PX1 + 10 - w2 - 30 + (1 - k) * 160
        d.rounded_rectangle([x - 18, y, PX1 + 10, y + 56], 10, fill=DK + (int(225 * a * k),), outline=A + (int(255 * a * k),), width=3)
        R.draw_tracked(d, (x, y + 7), txt, fc, A + (int(255 * a * k),), 3)
        y += 70
    if o.get("ticket"): _ticket(lay, o["ticket"][0], t, o["ticket"][1], a)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)


def blink_frame(out, o, t):
    """hook: a white line climbs a cliff and drops off it"""
    a = sm((t - o["t0"]) / 0.3) * (1 - sm((t - (o["t1"] - 0.3)) / 0.3))
    if a <= 0: return out
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    path = [(PX0 + (PX1 - PX0) * u, fy(640 * h, 700)) for u, h in shape_pts("cliff")]
    u = (t - o["t0"]) % 2.4 / 2.4
    s = sm(u / 0.8)
    d.line(path, fill=WH + (int(220 * a),), width=5, joint="curve")
    cx, cy = _along(path, s)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=A + (int(255 * a),))
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)
