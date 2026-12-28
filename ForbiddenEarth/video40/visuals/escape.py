"""video40 main device "ESCAPE ROUTE" (imported by render.py).

route: in the right third a simple top-down scheme of the place drawn with white lines (no real plans, no icons):
  kind "island": a blob of land with wavy water lines around it; "neck": a peninsula joined to the top edge by a narrow
  strip; "walls": concentric walls around the cell. A small square is the cell. A white dashed "escape" line leaves the cell
  (tgo) and runs to the main obstacle (tstop), stops, greys out, and an amber cross lights where it stopped. Under the
  scheme an amber BLOCKED: ... plate slides out; a thin counter sits at the bottom of the scheme.
Optional per place:
  water   text written in the water (e.g. "< 100 FT NECK")
  dogs    [n0, n1, t, dur]   a line of dots across the neck, growing from n0 to n1
  walls   n walls (kind walls); towers [n, t] dots on the outer wall; doors [n, t] steel doors across the route
  blind   t: the route turns invisible ("never learn the layout")
  grid    [n, t, dur, label]: a grid of small doors filling up
  slit    t: the cell grows a 4-inch slit window
  all4    [t, dur]: the line tries all four sides and dies on each, then end
  end     [text, t]   big line under the scheme (0 ESCAPES)
  facts   [[text, t], ...] small plates under the BLOCKED plate
o: {"type": "route", "t0", "t1", "kind", "seed", "dir" (deg, 0 = right, 90 = up), "tgo", "tstop", "blocked": [text, t], ...}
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
PX, PY = 1585, 345          # centre of the scheme
X0, Y0, X1, Y1 = 1330, 120, 1850, 590


def _tw(d, s, f, tr): return sum(d.textlength(c, font=f) for c in s) + tr * len(s)


def blob(seed, r, cx=PX, cy=PY, n=72, amp=0.22):
    rng = np.random.RandomState(seed); ph = rng.uniform(0, 6.3, 4); am = rng.uniform(0.3, 1.0, 4) * amp
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        k = 1 + sum(am[j] * math.sin((j + 2) * a + ph[j]) / (j + 1) for j in range(4))
        pts.append((cx + r * k * math.cos(a) * 1.25, cy - r * k * math.sin(a)))
    return pts


def dashed(d, p0, p1, k, col, w=4, on=14, off=10):
    L = math.dist(p0, p1) * k
    if L <= 0: return
    ux, uy = (p1[0] - p0[0]) / max(1e-6, math.dist(p0, p1)), (p1[1] - p0[1]) / max(1e-6, math.dist(p0, p1))
    s = 0.0
    while s < L:
        e = min(L, s + on)
        d.line([(p0[0] + ux * s, p0[1] + uy * s), (p0[0] + ux * e, p0[1] + uy * e)], fill=col, width=w)
        s += on + off


def cross(d, x, y, r, col, w=7):
    d.line([(x - r, y - r), (x + r, y + r)], fill=col, width=w)
    d.line([(x - r, y + r), (x + r, y - r)], fill=col, width=w)


def waves(d, pts, al, t):
    """thin wavy water lines around a coast"""
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    for j, (g, a2) in enumerate(((26, 0.55), (52, 0.35), (80, 0.2))):
        out = []
        for i, (x, y) in enumerate(pts):
            dx, dy = x - cx, y - cy; L = math.hypot(dx, dy) or 1
            off = g + 4 * math.sin(i * 0.9 + t * 1.6 + j)
            out.append((x + dx / L * off, y + dy / L * off))
        for i in range(0, len(out) - 1, 2):
            d.line([out[i], out[i + 1]], fill=WH + (int(al * a2),), width=2)


def route_frame(out, o, t):
    t0, t1 = o["t0"], o["t1"]
    a = sm((t - t0) / 0.5) * (1 - sm((t - (t1 - 0.5)) / 0.5))
    if o.get("blink"): a *= 0.55 + 0.45 * math.cos((t - t0) * 6.0)
    if a <= 0: return out
    band = np.clip((np.arange(W) - (X0 - 330)) / 280.0, 0, 1).astype(np.float32)
    out = out * (1 - 0.55 * a * band[None, :, None])
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    k = sm((t - t0) / 1.0); al = int(255 * a)
    kind = o.get("kind", "island")
    cell = (PX - 60, PY + 20)
    if kind in ("island", "neck"):
        r = o.get("r", 135)
        pts = blob(o.get("seed", 1), r)
        if kind == "neck":                                    # cut the blob open at the top and run a thin strip to the edge
            nw = 16
            top = min(pts, key=lambda p: p[1]); i0 = pts.index(top)
            pts = pts[:i0] + [(top[0] - nw, top[1]), (top[0] - nw, Y0 - 10), (top[0] + nw, Y0 - 10), (top[0] + nw, top[1])] + pts[i0 + 1:]
            o.setdefault("_neck", (top[0], top[1]))
        n = max(2, int(len(pts) * k))
        d.polygon(pts, fill=(40, 44, 50, int(150 * a * k)))
        d.line(pts[:n], fill=WH + (al,), width=3, joint="curve")
        if k > 0.9: waves(d, pts, al, t)
        if o.get("water") and k > 0.9:
            ws = o["water"]; fw = F("Inter-Bold.ttf", 22)
            d.text((PX, Y1 - 20), ws, font=fw, fill=(200, 208, 214, al), anchor="ms")
    else:                                                     # walls: concentric rectangles around the cell
        nwl = o.get("walls", 2); cell = (PX, PY)
        for i in range(nwl):
            g = 60 + i * 48
            kk = sm((t - t0 - 0.2 * i) / 0.8)
            if kk <= 0: continue
            rect = [PX - g * 1.45, PY - g, PX + g * 1.45, PY + g]
            d.rectangle(rect, outline=WH + (int(al * kk),), width=3 if i == nwl - 1 else 2)
        tw = o.get("towers")
        if tw and t >= tw[1]:
            g = 60 + (nwl - 1) * 48; n = tw[0]
            per = [(PX - g * 1.45, PY - g), (PX + g * 1.45, PY - g), (PX + g * 1.45, PY + g), (PX - g * 1.45, PY + g), (PX - g * 1.45, PY - g)]
            L = sum(math.dist(per[i], per[i + 1]) for i in range(4))
            shown = int(n * sm((t - tw[1]) / 2.0))
            for j in range(shown):
                s = L * j / n
                for i in range(4):
                    l = math.dist(per[i], per[i + 1])
                    if s <= l:
                        x = per[i][0] + (per[i + 1][0] - per[i][0]) * s / l; y = per[i][1] + (per[i + 1][1] - per[i][1]) * s / l
                        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=A + (al,)); break
                    s -= l
    # the cell
    cs = 22 if not o.get("slit") else 22 + 26 * sm((t - o["slit"]) / 0.8)
    d.rectangle([cell[0] - cs, cell[1] - cs * 0.75, cell[0] + cs, cell[1] + cs * 0.75], outline=WH + (al,), width=3,
                fill=(60, 64, 70, int(200 * a)))
    if o.get("slit") and t >= o["slit"]:
        ks = sm((t - o["slit"] - 0.6) / 0.6)
        d.rectangle([cell[0] - 3, cell[1] - cs * 0.75 + 4, cell[0] + 3, cell[1] + cs * 0.75 - 4], fill=(150, 190, 230, int(al * ks)))
        if ks > 0.5: d.text((cell[0] + cs + 12, cell[1]), "4 IN", font=F("Inter-Bold.ttf", 20), fill=A + (int(al * ks),), anchor="lm")
    # escape routes
    dirs = [o.get("dir", 0)]
    if o.get("all4"): dirs = [0, 90, 180, 270]
    for di, ang in enumerate(dirs):
        if o.get("all4"):
            ta, dur = o["all4"]; seg = dur / 4; tgo = ta + di * seg; tstop = tgo + seg * 0.65
        else:
            tgo, tstop = o["tgo"], o["tstop"]
        if t < tgo: continue
        rad = math.radians(ang); ux, uy = math.cos(rad), -math.sin(rad)
        reach = o.get("reach", 190) if not o.get("all4") else (60 + (o.get("walls", 2) - 1) * 48) * (1.45 if ang in (0, 180) else 1.0)
        if kind == "neck" and "_neck" in o:
            nx, ny = o["_neck"]; p1 = (nx, ny - 40); ux, uy = (p1[0] - cell[0]), (p1[1] - cell[1]); L = math.hypot(ux, uy); ux, uy = ux / L, uy / L; reach = L
        p0 = (cell[0] + ux * 26, cell[1] + uy * 20); p1 = (cell[0] + ux * reach, cell[1] + uy * reach)
        kr = sm((t - tgo) / max(0.3, tstop - tgo))
        dead = sm((t - tstop) / 0.8) if t > tstop else 0.0
        vis = 1.0
        if o.get("blind") and t >= o["blind"]: vis = 1 - sm((t - o["blind"]) / 1.2)
        col = tuple(int(WH[c] + (GR[c] - WH[c]) * dead) for c in range(3)) + (int(al * vis * (1 - 0.45 * dead)),)
        dashed(d, p0, p1, kr, col, 4)
        if o.get("blind") and t >= o["blind"] + 1.0:
            d.text(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - 18), "?", font=F("Oswald-Bold.ttf", 40), fill=WH + (int(al * 0.8),), anchor="mm")
        if t > tstop:
            kc = sm((t - tstop) / 0.4); cross(d, p1[0], p1[1], 14 * kc + 2, A + (int(al * kc),))
    # dogs across the neck
    dg = o.get("dogs")
    if dg and "_neck" in o and t >= dg[2]:
        nx, ny = o["_neck"]; n = int(round(dg[0] + (dg[1] - dg[0]) * sm((t - dg[2] - 0.8) / dg[3])))
        y = ny - 40; sp = 13
        for j in range(n):
            x = nx + (j - (n - 1) / 2) * sp
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=A + (al,))
        d.text((nx + n * sp / 2 + 14, y), f"{n} DOGS", font=F("Inter-Bold.ttf", 20), fill=A + (al,), anchor="lm")
    # steel doors across the route
    dr = o.get("doors")
    if dr and t >= dr[1]:
        for j in range(dr[0]):
            kj = sm((t - dr[1] - 0.35 * j) / 0.3)
            x = cell[0] + 50 + j * 26
            d.rectangle([x - 5, cell[1] - 22, x + 5, cell[1] + 22], fill=WH + (int(al * kj),))
    # a grid of doors filling up
    gr = o.get("grid")
    if gr and t >= gr[1]:
        cols, rows = 20, 7; n = int(cols * rows * sm((t - gr[1]) / gr[2]))
        gx0, gy0 = PX - cols * 10, Y1 - 76
        for j in range(n):
            x = gx0 + (j % cols) * 20; y = gy0 + (j // cols) * 10
            d.rectangle([x, y, x + 13, y + 6], fill=(190, 196, 202, int(al * 0.9)))
    # counter at the bottom of the scheme
    c = o.get("counter")
    if c and t >= c[3]:
        v = c[0] + (c[1] - c[0]) * sm((t - c[3]) / c[4])
        d.text((X0, Y0 + 20), c[2].format(v), font=F("Oswald-Bold.ttf", 52), fill=A + (al,), anchor="ls")
        if o.get("sub"): d.text((X0, Y0 + 48), o["sub"], font=F("Inter-Bold.ttf", 22), fill=(200, 206, 210, al), anchor="ls")
    # BLOCKED plate, facts, end line
    y = Y1 + 24
    b = o.get("blocked")
    if b and t >= b[1]:
        kf = sm((t - b[1]) / 0.5); fc = F("Oswald-Bold.ttf", 34)
        w2 = _tw(d, b[0], fc, 3); x = X1 - w2 - 28 + (1 - kf) * min(180, w2 * 0.6)
        d.rectangle([x - 18, y, X1, y + 60], fill=A + (int(al * kf),))
        R.draw_tracked(d, (x, y + 8), b[0], fc, DK + (int(al * kf),), 3)
        y += 76
    for txt, tf in o.get("facts", []):
        if t < tf: continue
        kf = sm((t - tf) / 0.5); fc = F("Oswald-Bold.ttf", 30)
        w2 = _tw(d, txt, fc, 3); x = X1 - w2 - 24 + (1 - kf) * min(160, w2 * 0.6)
        d.rounded_rectangle([x - 16, y, X1, y + 52], 10, fill=DK + (int(225 * a * kf),), outline=A + (int(al * kf),), width=3)
        R.draw_tracked(d, (x, y + 7), txt, fc, A + (int(al * kf),), 3)
        y += 64
    e = o.get("end")
    if e and t >= e[1]:
        ke = sm((t - e[1]) / 0.6)
        d.text((PX, Y1 + 150), e[0], font=F("Oswald-Bold.ttf", 80), fill=WH + (int(al * ke),), anchor="mm", stroke_width=6,
               stroke_fill=DK + (int(al * ke * 0.8),))
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)
