"""video31 main device "ALTIMETER + CUTAWAY" (imported by render.py).

alti    - a thin vertical ruler at the left edge; an amber marker climbs from zero while its number counts up to the
          value (40 M, 180 M, 900 M ...). The zero is labelled small (VALLEY / RIVER / SEA / PLAIN). Variants:
          "steps" (a counter 777 STEPS), "asl" (grey 3,800 M ASL), "water" (Bell Rock: water first rises over the reef
          to 3.7 M, then the tower grows to 35 M). The ruler slides out at the end of its window.
cutaway - a flat 2D drawing "how it stays up": rock grey, building white, the key detail amber; one short label.
          One function per place, progress p = 0..1 over the window, drawn over a darkened frame.
o (alti):    {"type": "alti", "value": 180, "max": 220, "zero": "PLAIN", "fmt": "{:,.0f} M", "mode": "height|steps|asl|water",
              "water": 3.7}
o (cutaway): {"type": "cutaway", "name": "meteora"}
"""
import math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R

W, H = R.W, R.H
A = (242, 169, 59)            # amber
WH = (246, 246, 242)          # white
GR = (128, 134, 138)          # rock grey
GRL = (170, 176, 180)         # light grey lines
BL = (96, 170, 204)           # water
INK = (14, 17, 22)
sm = R.smooth
F = lambda n, s: R.font(n, s)
GY = int(H * 0.80)            # ground line of the cutaways


def seg(p, a, b): return sm((p - a) / max(b - a, 1e-6))
def al(col, a): return col + (int(255 * max(0.0, min(1.0, a))),)


# ---------------------------------------------------------------- altimeter
X0, YT, YB = 92, 150, H - 210          # ruler x, top, zero


def alti_frame(out, o, t):
    t0, t1 = o["t0"], o["t1"]
    slide = sm((t - t0) / 0.45) * (1 - sm((t - (t1 - 0.5)) / 0.5))
    dx = int(-200 * (1 - slide))
    mode = o.get("mode", "height")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([X0 - 46 + dx, YT - 40, X0 + 30 + dx, YB + 70], 14, fill=(10, 12, 16, 150))
    d.line([X0 + dx, YT, X0 + dx, YB], fill=al(WH, 0.9), width=4)
    for i in range(21):
        y = YB - (YB - YT) * i / 20; ln = 26 if i % 5 == 0 else 14
        d.line([X0 - ln + dx, y, X0 + dx, y], fill=al(WH, 0.8), width=3 if i % 5 == 0 else 2)
    fz = F("Inter-Bold.ttf", 22)
    R.draw_tracked(d, (X0 - 8 + dx, YB + 18), o.get("zero", ""), fz, al(GRL, 1), 3, True)
    vmax = o.get("max", o["value"] * 1.15)
    k = sm((t - t0 - 0.5) / 1.8)
    fn = F("Oswald-Bold.ttf", 64)
    col = GRL if mode == "asl" else A
    if mode == "water":                     # water first, then the tower
        kw = sm((t - t0 - 0.4) / 1.4); kt = sm((t - t0 - 2.2) / 1.8)
        yw = YB - (YB - YT) * (o["water"] / vmax) * kw
        d.rectangle([X0 - 40 + dx, yw, X0 + 24 + dx, YB], fill=al(BL, 0.55))
        if kt <= 0:
            val, y = o["water"] * kw, yw; txt = "{:.1f} M".format(val); col = BL
        else:
            val = o["water"] + (o["value"] - o["water"]) * kt; y = YB - (YB - YT) * (val / vmax); txt = "{:.0f} M".format(val)
    else:
        val = o["value"] * k; y = YB - (YB - YT) * min(1.0, val / vmax)
        txt = o.get("fmt", "{:,.0f} M").format(val)
    d.polygon([(X0 + 8 + dx, y), (X0 + 30 + dx, y - 14), (X0 + 30 + dx, y + 14)], fill=al(col, 1))
    d.line([X0 - 40 + dx, y, X0 + dx, y], fill=al(col, 1), width=6)
    tw = sum(d.textlength(c, font=fn) for c in txt) + 3 * len(txt)
    d.rounded_rectangle([X0 + 42 + dx, y - 44, X0 + 70 + tw + dx, y + 46], 10, fill=(10, 12, 16, 200))
    R.draw_tracked(d, (X0 + 56 + dx, y - 42), txt, fn, al(col, 1), 3)
    a = slide
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, a)


# ---------------------------------------------------------------- helpers
def label(d, x, y, text, col=WH, size=40, center=True):
    f = F("Oswald-Bold.ttf", size)
    tw = sum(d.textlength(c, font=f) for c in text) + 3 * (len(text) - 1)
    x0 = x - tw / 2 if center else x
    d.rounded_rectangle([x0 - 16, y - 8, x0 + tw + 16, y + size * 1.32], 8, fill=(14, 17, 22, 215), outline=col + (255,), width=3)
    R.draw_tracked(d, (x0, y - 2), text, f, col + (255,), 3)


def rock(d, pts, a=1.0):
    d.polygon(pts, fill=al(GR, a), outline=al(GRL, a)); d.line(pts + [pts[0]], fill=al(GRL, a), width=3)


def house(d, x, y, w, h, roof=True, a=1.0, col=WH):
    """a small white building standing on y (bottom)"""
    d.rectangle([x, y - h, x + w, y], fill=al(col, a))
    if roof: d.polygon([(x - 6, y - h), (x + w / 2, y - h - h * 0.45), (x + w + 6, y - h)], fill=al(col, a))
    for i in range(max(1, int(w // 26))):
        wx = x + 8 + i * 26
        if wx + 10 < x + w: d.rectangle([wx, y - h * 0.62, wx + 9, y - h * 0.38], fill=al(INK, a))


def pagoda(d, x, y, s, a=1.0, col=A):
    d.polygon([(x - s, y), (x + s, y), (x + s * 0.55, y - s * 0.6), (x + s * 0.2, y - s * 1.6), (x, y - s * 2.6),
               (x - s * 0.2, y - s * 1.6), (x - s * 0.55, y - s * 0.6)], fill=al(col, a))


def sea(d, level, a=1.0):
    d.rectangle([0, level, W, H], fill=al(BL, 0.55 * a))
    d.line([(x, level + 6 * math.sin(x / 40)) for x in range(0, W + 1, 20)], fill=al(WH, 0.7 * a), width=3)


def ground(d): d.line([(160, GY), (W - 160, GY)], fill=al(GRL, 1), width=4)


# ---------------------------------------------------------------- the ten cutaways
def c_taung_kalat(d, p, t):
    """volcanic plug, gold pagodas on top, a staircase winding round it"""
    ground(d); cx = W / 2; top = GY - 520
    rock(d, [(cx - 230, GY), (cx - 190, top + 60), (cx - 120, top), (cx + 130, top + 10), (cx + 200, top + 70), (cx + 240, GY)])
    for i, dx in enumerate((-90, -30, 40, 100)): pagoda(d, cx + dx, top + 8, 26 + 6 * (i % 2), seg(p, 0.05 + i * 0.05, 0.2 + i * 0.05))
    q = seg(p, 0.25, 0.9); n = 260; pts = []
    for i in range(int(n * q) + 1):
        u = i / n; y = GY - 10 - (GY - top - 30) * u; ang = u * 2 * math.pi * 3.2
        hw = 215 - 70 * u + 25 * math.sin(u * 9)
        pts.append((cx + hw * math.sin(ang), y + 22 * math.cos(ang)))
    for i in range(1, len(pts)):
        front = math.cos(i / n * 2 * math.pi * 3.2) > 0
        d.line([pts[i - 1], pts[i]], fill=al(A if front else (150, 104, 40), 1), width=7 if front else 4)
    if p > 0.55: label(d, cx + 420, top + 140, "777 STEPS", A)


def c_phuktal(d, p, t):
    """a cave mouth in the cliff, rooms spreading out of it like honeycomb; a spring inside; the frozen river path"""
    cx = W / 2 + 60
    rock(d, [(260, GY + 80), (260, 160), (W - 260, 160), (W - 260, GY + 80)])
    d.ellipse([cx - 170, 250, cx + 170, 470], fill=al(INK, 1), outline=al(GRL, 1), width=4)
    cells = [(-240, 520), (-130, 540), (-20, 540), (90, 540), (200, 520), (-300, 610), (-190, 630), (-80, 640), (30, 640), (140, 630),
             (250, 610), (-240, 720), (-130, 730), (-20, 735), (90, 730), (200, 720), (-360, 520), (310, 520), (-350, 710), (310, 710)]
    k = seg(p, 0.08, 0.6)
    for i, (dx, y) in enumerate(cells):
        if i < len(cells) * k: house(d, cx + dx, y + 70, 92, 62, roof=False)
    if p > 0.35:
        dy = ((t * 1.3) % 1.0) * 90
        d.ellipse([cx - 10, 330 + dy, cx + 10, 352 + dy], fill=al(BL, 1 - dy / 90))
        label(d, cx, 200, "SPRING INSIDE THE CAVE", BL, 32)
    q = seg(p, 0.65, 1.0)
    if q > 0:
        sea(d, GY + 110)
        R._dash(d, R._partial([(180, GY + 150), (cx - 300, GY + 140), (cx - 200, GY + 100)], q), al(WH, 1), 5, 18, 12)
        if q > 0.6: label(d, 420, GY + 175, "WINTER: OVER THE ICE", WH, 30)


def c_mont_saint_michel(d, p, t):
    """the tide comes in round the rock; crypts as steps under the church on top; the Merveille on the north side"""
    cx = W / 2; top = 400
    lvl = GY + 40 - 260 * seg(p, 0.02, 0.32)
    rock(d, [(cx - 420, GY + 60), (cx - 300, GY - 120), (cx - 140, top + 120), (cx - 30, top), (cx + 60, top), (cx + 180, top + 120),
             (cx + 330, GY - 120), (cx + 440, GY + 60)])
    sea(d, lvl)
    if p < 0.4: label(d, cx + 560, lvl - 90, "TIDE UP TO 14 M", BL, 32)
    k = seg(p, 0.35, 0.65)
    crypts = [(cx - 170, top + 170, 120, 70), (cx + 60, top + 170, 120, 70), (cx - 60, top + 100, 130, 70)]
    for i, (x, y, w, h) in enumerate(crypts):
        a = seg(k, i * 0.25, i * 0.25 + 0.4)
        if a > 0: d.rectangle([x, y, x + w, y + h], fill=al(A, a)); d.arc([x + 10, y + 10, x + w - 10, y + h * 1.6], 180, 360, fill=al(INK, a), width=6)
    a = seg(p, 0.5, 0.65)
    if a > 0:
        d.rectangle([cx - 90, top - 90, cx + 110, top + 100], fill=al(WH, a))
        d.polygon([(cx - 100, top - 90), (cx + 10, top - 150), (cx + 120, top - 90)], fill=al(WH, a))
        d.rectangle([cx - 8, top - 250, cx + 28, top - 150], fill=al(WH, a)); d.polygon([(cx - 8, top - 250), (cx + 10, top - 330), (cx + 28, top - 250)], fill=al(WH, a))
        if p > 0.6: label(d, cx - 470, top + 120, "CRYPTS HOLD UP THE CHURCH", A, 30)
    a = seg(p, 0.75, 0.9)
    if a > 0:
        house(d, cx + 170, top + 300, 200, 200, roof=False, a=a)
        label(d, cx + 520, top + 180, "MERVEILLE", WH, 32)


def c_sigiriya(d, p, t):
    """the rock, a path cut into its wall, brick terraces and cisterns on the summit; the lion's paws half way up"""
    ground(d); cx = W / 2; top = 250
    rock(d, [(cx - 330, GY), (cx - 300, top + 120), (cx - 230, top), (cx + 240, top), (cx + 300, top + 110), (cx + 340, GY)])
    k = seg(p, 0.03, 0.25)
    R._dash(d, R._partial([(cx - 420, GY - 10), (cx - 340, GY - 120), (cx - 320, GY - 260), (cx - 300, top + 180), (cx - 240, top + 10)], k), al(WH, 1), 6, 16, 10)
    a = seg(p, 0.2, 0.38)
    if a > 0:
        for i in range(4): d.rectangle([cx - 200 + i * 100, top - 40 + (i % 2) * 14, cx - 120 + i * 100, top], fill=al(WH, a))
        for i in range(2): d.rectangle([cx - 140 + i * 220, top + 6, cx - 60 + i * 220, top + 46], fill=al(BL, a))
        if p > 0.32: label(d, cx + 430, top - 20, "CISTERNS ON THE SUMMIT", BL, 30)
    a = seg(p, 0.45, 0.6)
    if a > 0:
        px, py = cx - 360, GY - 250
        for dx in (0, 70):
            d.rounded_rectangle([px + dx - 30, py - 20, px + dx + 30, py + 40], 10, fill=al(A, a))
            for c in range(3): d.ellipse([px + dx - 28 + c * 20, py + 30, px + dx - 12 + c * 20, py + 50], fill=al(A, a))
        if p > 0.62: label(d, cx - 690, GY - 340, "ONLY THE PAWS REMAIN", A, 30)


def c_sumela(d, p, t):
    """the cliff is the back wall; church in a cave, buildings on a ledge, an aqueduct on arches; then nets on the rock"""
    cliff = [(980, 120), (W - 200, 120), (W - 200, GY + 80), (1040, GY + 80), (1060, 640), (1000, 600), (1020, 360)]
    rock(d, cliff)
    d.polygon([(420, GY + 80), (1040, GY + 80), (1060, 640), (420, 640)], fill=al(GR, 0.6))
    d.ellipse([1010, 400, 1180, 560], fill=al(INK, 1))
    k = seg(p, 0.1, 0.45)
    for i in range(5):
        if i < 5 * k: house(d, 560 + i * 92, 640, 84, 120 + (i % 2) * 40, roof=True)
    if k > 0.3: house(d, 1040, 560, 110, 90, roof=False, col=A)
    a = seg(p, 0.45, 0.65)
    if a > 0:
        y = 420; d.line([(180, y), (560, y)], fill=al(WH, a), width=14)
        for i in range(5): d.arc([190 + i * 74, y + 4, 260 + i * 74, y + 130], 180, 360, fill=al(WH, a), width=8); d.line([(190 + i * 74, y + 64), (190 + i * 74, GY + 80)], fill=al(WH, a), width=8)
        label(d, 370, y - 80, "AQUEDUCT", WH, 30)
    q = seg(p, 0.7, 0.95)
    if q > 0:
        for i in range(12):
            x = 1080 + i * 52
            d.line([(x, 140), (x, 140 + 230 * q)], fill=al(A, 0.9), width=3)
        for j in range(int(5 * q) + 1): d.line([(1080, 150 + j * 46), (1650, 150 + j * 46)], fill=al(A, 0.9), width=3)
        if q > 0.6: label(d, 1360, 400, "NETS AND ANCHORS", A, 30)


def c_katskhi(d, p, t):
    """a thin pillar, church and cells on top, an iron ladder up the wall and a winch with a basket"""
    ground(d); cx = W / 2; top = 330
    rock(d, [(cx - 150, GY), (cx - 110, top + 60), (cx - 130, top), (cx + 120, top), (cx + 100, top + 80), (cx + 140, GY)])
    a = seg(p, 0.05, 0.25)
    house(d, cx - 100, top, 110, 90, a=a); house(d, cx + 20, top, 80, 60, roof=False, a=a)
    for i in range(8):
        if a > 0: d.ellipse([cx - 110 + i * 26, top + 12, cx - 92 + i * 26, top + 34], fill=al(A, a))
    k = seg(p, 0.3, 0.7)
    lx = cx + 160
    d.line([(lx, GY), (lx, GY - (GY - top) * k)], fill=al(A, 1), width=6); d.line([(lx + 40, GY), (lx + 40, GY - (GY - top) * k)], fill=al(A, 1), width=6)
    for i in range(int(26 * k)): y = GY - 18 - i * (GY - top) / 26; d.line([(lx, y), (lx + 40, y)], fill=al(A, 1), width=4)
    if k > 0.5: label(d, lx + 260, GY - 300, "IRON LADDER", A, 32)
    q = seg(p, 0.7, 1.0)
    if q > 0:
        wx = cx - 160; d.line([(wx, top - 10), (wx, GY - 20)], fill=al(WH, 0.8), width=2)
        by = GY - 40 - (GY - top - 60) * q
        d.rectangle([wx - 24, by - 30, wx + 24, by + 10], fill=al(WH, 1)); d.ellipse([wx - 26, top - 40, wx + 26, top + 10], outline=al(WH, 1), width=5)
        label(d, wx - 260, top + 120, "FOOD BY WINCH", WH, 30)


def c_meteora(d, p, t):
    """a net on a rope is hauled up the rock face to a tower with a windlass; a ladder that could be pulled up"""
    ground(d); cx = W / 2 - 40; top = 250
    rock(d, [(cx - 360, GY), (cx - 340, top + 100), (cx - 280, top), (cx + 180, top - 10), (cx + 240, top + 80), (cx + 260, GY)])
    house(d, cx - 260, top, 190, 120); house(d, cx - 60, top, 140, 90)
    tx = cx + 120; d.rectangle([tx, top - 140, tx + 150, top], fill=al(WH, 1))
    d.rectangle([tx + 150, top - 110, tx + 210, top - 80], fill=al(WH, 1))
    ang = t * 3.0; d.ellipse([tx + 30, top - 120, tx + 110, top - 40], outline=al(A, 1), width=6)
    for k in range(4): a = ang + k * math.pi / 2; d.line([(tx + 70, top - 80), (tx + 70 + 40 * math.cos(a), top - 80 + 40 * math.sin(a))], fill=al(A, 1), width=4)
    rx = tx + 205; q = seg(p, 0.1, 0.7); ny = GY - 60 - (GY - 60 - (top - 40)) * q
    d.line([(rx, top - 80), (rx, ny - 40)], fill=al(A, 1), width=4)
    for i in range(5): d.line([(rx - 40 + i * 20, ny - 40), (rx - 40 + i * 20, ny + 40)], fill=al(A, 1), width=3); d.line([(rx - 40, ny - 40 + i * 20), (rx + 40, ny - 40 + i * 20)], fill=al(A, 1), width=3)
    d.ellipse([rx - 46, ny - 46, rx + 46, ny + 46], outline=al(A, 1), width=4)
    if p > 0.25: label(d, rx + 270, ny - 30, "HAULED UP IN A NET", A, 32)
    a = seg(p, 0.72, 0.85); b = seg(p, 0.85, 1.0)
    if a > 0:
        lx = cx - 420; ytop = top + 40; ybot = ytop + (GY - ytop) * (1 - b)
        d.line([(lx, ytop), (lx, ybot)], fill=al(WH, a), width=5); d.line([(lx + 34, ytop), (lx + 34, ybot)], fill=al(WH, a), width=5)
        for i in range(int((ybot - ytop) / 34)): y = ytop + 17 + i * 34; d.line([(lx, y), (lx + 34, y)], fill=al(WH, a), width=4)
        if b > 0.3: label(d, lx - 40, top - 120, "LADDER PULLED UP", WH, 30)


def c_bell_rock(d, p, t):
    """dovetailed stones lock like a jigsaw (amber joints); the hut on legs and the work ship; 2 HOURS each low tide"""
    cx = W / 2; base = GY + 20
    lvl = base - 20 - 120 * (0.5 + 0.5 * math.sin(t * 1.3))
    d.rectangle([cx - 520, base, cx + 520, base + 40], fill=al(GR, 1))
    k = seg(p, 0.05, 0.6); rows = 8
    for r in range(int(rows * k) + 1):
        if r >= rows: break
        y = base - (r + 1) * 64; w = 300 - r * 14
        for j in range(4):
            x0 = cx - w / 2 + j * w / 4; x1 = x0 + w / 4
            d.rectangle([x0 + 3, y + 3, x1 - 3, y + 61], fill=al(WH, 1))
            if j: d.polygon([(x0 - 14, y + 20), (x0 + 14, y + 12), (x0 + 14, y + 52), (x0 - 14, y + 44)], fill=al(A, 1))
    if k > 0.5: label(d, cx + 470, base - 540, "STONES LOCK LIKE A JIGSAW", A, 30)
    a = seg(p, 0.55, 0.75)
    if a > 0:
        hx = cx - 560; d.rectangle([hx - 60, base - 330, hx + 60, base - 250], fill=al(WH, a))
        for dx in (-50, 0, 50): d.line([(hx + dx, base - 250), (hx + dx * 1.4, base)], fill=al(WH, a), width=6)
        label(d, hx, base - 420, "BARRACK ON LEGS", WH, 28)
    sea(d, lvl)
    if p > 0.7: label(d, cx + 520, base - 200, "2 HOURS EACH LOW TIDE", BL, 30)


def c_tigers_nest(d, p, t):
    """a sheer wall, white temples on a narrow ledge with a cave inside; a zigzag path from below, no road"""
    wall = [(1000, 100), (W - 160, 100), (W - 160, GY + 80), (980, GY + 80), (960, 560), (1020, 520), (990, 300)]
    rock(d, wall); d.polygon([(160, GY + 80), (980, GY + 80), (960, GY - 40), (160, GY + 20)], fill=al(GR, 0.5))
    ledge = 470; d.polygon([(860, ledge), (1040, ledge), (1040, ledge + 30), (900, ledge + 30)], fill=al(GR, 1))
    a = seg(p, 0.05, 0.35)
    house(d, 870, ledge, 90, 100, a=a); house(d, 965, ledge, 80, 130, a=a); house(d, 920, ledge - 120, 70, 70, a=a)
    if a > 0: d.ellipse([1050, ledge - 90, 1140, ledge - 10], fill=al(INK, a), outline=al(A, a), width=4)
    if p > 0.3: label(d, 1330, ledge - 200, "CAVE INSIDE", A, 30)
    q = seg(p, 0.4, 0.95)
    pts = [(220, GY + 40), (520, GY - 10), (300, GY - 80), (640, GY - 140), (420, GY - 210), (760, GY - 260), (620, GY - 320), (870, ledge + 30)]
    R._dash(d, R._partial(pts, q), al(WH, 1), 5, 16, 10)
    if q > 0.7: label(d, 360, 380, "ON FOOT, NO ROAD", WH, 32)


def c_hanging_temple(d, p, t):
    """the main cutaway: thin posts below are decorative; holes in the rock, beams driven two thirds in, wedges"""
    cliff_x = 1240
    rock(d, [(cliff_x, 100), (W - 120, 100), (W - 120, GY + 100), (cliff_x, GY + 100)])
    d.polygon([(cliff_x - 260, 100), (cliff_x, 100), (cliff_x, 220)], fill=al(GR, 1))          # overhang
    beams = (430, 540, 650)
    k = seg(p, 0.38, 0.68)
    for i, y in enumerate(beams):
        hk = seg(k, i * 0.2, i * 0.2 + 0.3)
        if hk > 0: d.rectangle([cliff_x, y - 10, cliff_x + 420 * hk, y + 34], fill=al(INK, 1))   # the hole
        q = seg(k, i * 0.2 + 0.2, i * 0.2 + 0.5)
        if q > 0:
            x1 = cliff_x + 400 * q
            d.rectangle([cliff_x - 300, y - 4, x1, y + 28], fill=al(A, 1))
            if q > 0.9: d.polygon([(x1 - 30, y - 6), (x1, y - 6), (x1 - 30, y + 12)], fill=al(WH, 1))
    for y in (430, 540): house(d, cliff_x - 300, y - 2, 280, 96, roof=True)
    house(d, cliff_x - 300, 648, 280, 96, roof=False)
    b = seg(p, 0.04, 0.18)
    for x in (cliff_x - 290, cliff_x - 200, cliff_x - 110):
        d.line([(x, 684), (x, 684 + (GY + 100 - 684) * b)], fill=al(GRL, 1), width=6)
    if 0.18 < p: label(d, cliff_x - 200, GY + 120, "DECORATIVE", GRL, 32)
    if p > 0.72: label(d, cliff_x - 660, 330, "REAL SUPPORT", A, 34)
    if p > 0.78: label(d, cliff_x + 210, 720, "2/3 IN THE ROCK", A, 30)
    if p > 0.9:
        g = 0.5 + 0.5 * math.sin(t * 6)
        for y in beams: d.line([(cliff_x - 290, y + 12), (cliff_x + 390, y + 12)], fill=al((140, 230, 255), 0.4 + 0.5 * g), width=3)


CUTS = {"taung_kalat": c_taung_kalat, "phuktal": c_phuktal, "mont_saint_michel": c_mont_saint_michel, "sigiriya": c_sigiriya,
        "sumela": c_sumela, "katskhi": c_katskhi, "meteora": c_meteora, "bell_rock": c_bell_rock, "tigers_nest": c_tigers_nest,
        "hanging_temple": c_hanging_temple}


def cutaway_frame(out, o, t):
    a = sm((t - o["t0"]) / 0.5) * (1 - sm((t - (o["t1"] - 0.5)) / 0.5))
    p0, p1 = o.get("pmin", 0.0), o.get("pmax", 1.0)
    p = p0 + (p1 - p0) * min(max((t - o["t0"] - 0.3) / max(o["t1"] - o["t0"] - 1.1, 1.0), 0.0), 1.0)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    CUTS[o["name"]](ImageDraw.Draw(lay), p, t)
    out = out * (1 - 0.93 * a)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, a)
