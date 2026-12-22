"""video29 main device "RULE / REALITY" (imported by render.py).

strike  - the rule as a sign in the centre; an amber line crosses it out left to right, then the sign shrinks to the
          lower-left corner (above the lower third) and stays there while the "miracle" is told.
reality - white REALITY plate at the top centre on the answer words.
scheme  - a short animated diagram of the real cause, drawn in amber + white over a darkened frame
          (one function per place, progress p = 0..1 over the window).
"""
import math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import render as R

W, H = R.W, R.H
A = (242, 169, 59)            # amber
WH = (246, 246, 242)          # white
GR = (150, 160, 164)          # grey lines
BL = (110, 190, 214)          # water / ice blue
RD = (214, 82, 58)            # heat / red
INK = (14, 17, 22)
sm = R.smooth
F = lambda n, s: R.font(n, s)


def seg(p, a, b):
    """progress of p inside [a, b], smoothed."""
    return sm((p - a) / max(b - a, 1e-6))


# ---------------------------------------------------------------- strike
def strike_frame(out, o, t):
    sign = R.rule_sign(o["text"])
    t0 = o["t0"]; hold = o.get("hold", 2.6); strike_at = o.get("strike", 1.1); mv = 0.7
    corner = o.get("corner", True)
    u = sm((t - t0 - hold) / mv) if corner else 0.0
    sp = sm((t - t0 - strike_at) / 0.45)
    sg = sign.copy()
    if sp > 0:
        d = ImageDraw.Draw(sg); y = sg.height / 2 + 6
        x0, x1 = 40, sg.width - 40; xe = x0 + (x1 - x0) * sp
        d.line([x0, y + 6, xe, y - 6], fill=(0, 0, 0, 160), width=26)
        d.line([x0, y, xe, y - 12], fill=A + (255,), width=18)
    s0 = min(1.0, (W * 0.74) / sg.width); s1 = 0.30
    sc = s0 + (s1 - s0) * u
    w, h = max(2, int(sg.width * sc)), max(2, int(sg.height * sc))
    x0, y0 = (W - w) / 2, (H - h) / 2 - 20
    x1, y1 = 78, H - 168 - h
    x, y = int(x0 + (x1 - x0) * u), int(y0 + (y1 - y0) * u)
    a = sm((t - t0) / 0.3) * (1 - sm((t - (o["t1"] - 0.4)) / 0.4))
    pop = 1.0 + 0.06 * (1 - sm((t - t0) / 0.3))
    if u <= 0 and pop != 1.0:
        w, h = int(w * pop), int(h * pop); x, y = int((W - w) / 2), int((H - h) / 2 - 20)
    img = sg.resize((w, h), Image.LANCZOS)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(img, (x, y), img)
    out = out * (1 - 0.38 * a * (1 - u))
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, a)


# ---------------------------------------------------------------- reality plate
@functools.lru_cache(maxsize=16)
def reality_plate(text):
    f1, f2 = F("Inter-Bold.ttf", 30), F("Oswald-Bold.ttf", 78)
    tmp = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    tw = sum(tmp.textlength(c, font=f2) for c in text) + 5 * (len(text) - 1)
    pw, ph = int(tw + 110), 168
    L = Image.new("RGBA", (pw + 40, ph + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([24, 30, pw + 24, ph + 30], 16, fill=(0, 0, 0, 170))
    L = Image.alpha_composite(L, sh.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(L)
    d.rounded_rectangle([20, 20, pw + 20, ph + 20], 16, fill=(246, 246, 242, 248))
    d.rectangle([20, 20, 32, ph + 20], fill=A + (255,))
    R.draw_tracked(d, (20 + 55, 34), "REALITY", f1, (150, 104, 30, 255), 8)
    R.draw_tracked(d, (20 + 55, 66), text, f2, INK + (255,), 5)
    return L


def reality_frame(out, o, t):
    pl = reality_plate(o["text"])
    a = sm((t - o["t0"]) / 0.35) * (1 - sm((t - (o["t1"] - 0.4)) / 0.4))
    sc = min(1.0, W * 0.8 / pl.width) * (1.0 + 0.05 * (1 - sm((t - o["t0"]) / 0.35)))
    w, h = int(pl.width * sc), int(pl.height * sc)
    img = pl.resize((w, h), Image.LANCZOS)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(img, (int((W - w) / 2), 48), img)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, a)


# ---------------------------------------------------------------- drawing helpers
def label(d, x, y, text, col=WH, size=34,  center=True, box=True):
    size = int(size * 1.25); f = F("Oswald-Bold.ttf", size)
    tw = sum(d.textlength(c, font=f) for c in text) + 3 * (len(text) - 1)
    x0 = x - tw / 2 if center else x
    if box:
        d.rounded_rectangle([x0 - 16, y - 8, x0 + tw + 16, y + size * 1.32], 8, fill=(14, 17, 22, 215), outline=col + (255,), width=3)
    R.draw_tracked(d, (x0, y - 2), text, f, col + (255,), 3)


def arrow(d, pts, col=A, width=8, head=26, frac=1.0):
    pts = R._partial(pts, frac) if frac < 1 else pts
    if len(pts) < 2: return
    d.line(pts, fill=(0, 0, 0, 150), width=width + 8, joint="curve")
    d.line(pts, fill=col + (255,), width=width, joint="curve")
    (px, py), (hx, hy) = pts[-2], pts[-1]
    ang = math.atan2(hy - py, hx - px)
    d.polygon([(hx + head * 0.5 * math.cos(ang), hy + head * 0.5 * math.sin(ang)),
               (hx - head * math.cos(ang - 0.5), hy - head * math.sin(ang - 0.5)),
               (hx - head * math.cos(ang + 0.5), hy - head * math.sin(ang + 0.5))], fill=col + (255,))


def dashed(d, pts, col=WH, width=4):
    R._dash(d, pts, col + (255,), width, 22, 14)


def alpha(col, a): return col + (int(255 * max(0, min(1, a))),)


# ---------------------------------------------------------------- the ten schemes
def s_magnetic_hill(d, p, t):
    """Tilted view: the road seems to climb. Then the true horizon is drawn and the slope shows downhill."""
    rot = math.radians(-7.0 * (1 - seg(p, 0.45, 0.7)))      # the landscape tilt that fools the eye
    cx, cy = W / 2, H * 0.60
    def T(x, y):
        x, y = x - cx, y - cy
        return (cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot))
    hills = [T(x, cy - 120 - 130 * math.sin((x - 200) / 520) - 0.12 * (x - cx)) for x in range(160, 1761, 40)]
    d.line(hills, fill=GR + (255,), width=5, joint="curve")
    road = [T(x, cy + 0.06 * (x - cx)) for x in (260, 1660)]          # really goes DOWN to the right
    d.line(road, fill=WH + (255,), width=12)
    k = seg(p, 0.05, 0.42) * 0.55 + seg(p, 0.72, 1.0) * 0.3
    x = 520 + 760 * k; car = [T(x - 60, cy + 0.06 * (x - 60 - cx) - 46), T(x + 60, cy + 0.06 * (x + 60 - cx) - 46)]
    (ax, ay), (bx, by) = car
    d.polygon([(ax, ay), (bx, by), (bx, by + 34), (ax, ay + 34)], fill=A + (255,))
    for wx, wy in ((ax + 22, ay + 40), (bx - 22, by + 40)): d.ellipse([wx - 14, wy - 14, wx + 14, wy + 14], fill=INK + (255,), outline=WH + (255,), width=3)
    if p < 0.45:
        label(d, W / 2, 300, "LOOKS UPHILL", WH, 40)
    q = seg(p, 0.62, 0.82)
    if q > 0:
        y = H * 0.42
        dashed(d, [(140, y), (140 + (W - 280) * q, y)], WH, 4)
        label(d, 330, y - 64, "TRUE HORIZON", WH, 32)
    r = seg(p, 0.78, 0.95)
    if r > 0:
        arrow(d, [(1180, cy - 60), (1180 + 360 * r, cy - 60 + 0.06 * 360 * r + 20 * r)], A, 8, 28)
        label(d, 1370, cy - 150, "REAL SLOPE: DOWN", A, 34)


def s_kelso(d, p, t):
    pts = [(x, H * 0.82 - 380 * math.exp(-((x - 860) / 330) ** 2)) for x in range(100, 1821, 20)]
    crest = (860, H * 0.82 - 380)
    d.polygon(pts + [(1820, H * 0.86), (100, H * 0.86)], fill=(120, 96, 66, 255))
    d.line(pts, fill=A + (255,), width=5, joint="curve")
    q = seg(p, 0.05, 0.6)
    rng = np.random.default_rng(3)
    for i in range(90):                                   # grains sliding down the lee slope together
        u = (rng.random() * 0.5 + q * 0.9 + 0.12 * math.sin(i)) % 1.0 if q > 0 else rng.random() * 0.1
        x = crest[0] + 40 + u * 380 + rng.normal(0, 8)
        y = crest[1] + 40 + u * 330 + rng.normal(0, 10) - 18
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=WH + (int(255 * min(1, q * 3)),))
    w = seg(p, 0.35, 0.75)
    if w > 0:                                             # the boom: sound waves going out
        for k in range(5):
            r = 120 + 110 * k + 60 * ((t * 1.3) % 1.0)
            al = w * (1 - k / 5)
            bb = [crest[0] + 260 - r, crest[1] + 200 - r, crest[0] + 260 + r, crest[1] + 200 + r]
            d.arc(bb, -70, 20, fill=alpha(A, al), width=5)
        label(d, 1480, 300, "70 - 105 HZ", A, 46)
    if p > 0.62: label(d, 520, 330, "MILLIONS OF GRAINS IN SYNC", WH, 32)


def s_brocken(d, p, t):
    gy = H * 0.78
    d.polygon([(120, gy), (420, gy - 150), (620, gy - 170), (760, gy), ], fill=(60, 66, 70, 255))
    sx, sy = 230, 300                                      # sun low, behind the walker
    d.ellipse([sx - 44, sy - 44, sx + 44, sy + 44], fill=(255, 214, 130, 255))
    label(d, sx, sy + 70, "SUN", A, 30)
    px, py = 610, gy - 250                                 # walker on the summit
    d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=WH + (255,))
    d.line([px, py + 16, px, py + 80], fill=WH + (255,), width=10)
    d.line([px, py + 80, px - 18, py + 120], fill=WH + (255,), width=8); d.line([px, py + 80, px + 18, py + 120], fill=WH + (255,), width=8)
    fog = seg(p, 0.0, 0.25)
    d.rounded_rectangle([960, 200, 1820, 880], 40, fill=(180, 190, 196, int(110 * fog)))
    label(d, 1390, 900, "FOG BANK", WH, 30)
    r = seg(p, 0.15, 0.45)
    if r > 0:
        for dy in (-30, 0, 30):
            arrow(d, [(sx + 60, sy + dy * 0.3), (sx + 60 + (1250 - sx) * r, sy + (py + 10 - sy) * r * 1.2 + dy)], (255, 214, 130), 3, 16)
    s = seg(p, 0.4, 0.62)
    if s > 0:                                              # the shadow, huge on the fog
        hx, hy = 1380, 470
        d.ellipse([hx - 40, hy - 40, hx + 40, hy + 40], fill=(20, 22, 26, int(230 * s)))
        d.polygon([(hx - 40, hy + 40), (hx + 40, hy + 40), (hx + 120, hy + 400), (hx - 120, hy + 400)], fill=(20, 22, 26, int(200 * s)))
        label(d, hx, hy + 420, "YOUR SHADOW", WH, 30)
    g = seg(p, 0.6, 0.85)
    if g > 0:                                              # glory rings around the head
        hx, hy = 1380, 470
        for k, col in enumerate([(120, 140, 230), (120, 210, 160), (240, 220, 110), (230, 110, 90)]):
            rr = 70 + 18 * k
            d.ellipse([hx - rr, hy - rr, hx + rr, hy + rr], outline=col + (int(230 * g),), width=9)
        label(d, hx + 220, hy - 150, "GLORY", A, 40)
    if p > 0.86: label(d, W / 2, 960 - 0, "EACH PERSON SEES ONLY THEIR OWN", A, 30)


def s_kinder(d, p, t):
    edge = (1220, 420)
    d.polygon([(edge[0], edge[1]), (1840, edge[1] - 40), (1840, 980), (edge[0] + 40, 980)], fill=(70, 66, 60, 255))
    d.polygon([(80, 900), (700, 840), (edge[0] + 40, 980), (80, 980)], fill=(60, 64, 58, 255))
    d.line([(edge[0], edge[1]), (1840, edge[1] - 40)], fill=GR + (255,), width=4)
    label(d, 1530, edge[1] - 120, "PLATEAU", WH, 30)
    wind = seg(p, 0.1, 0.5); up = seg(p, 0.45, 0.85)
    rng = np.random.default_rng(5)
    for i in range(70):                                   # the stream: falls at first, then is thrown back up
        u = ((t * 0.9 + i / 70) % 1.0)
        fx = edge[0] - 10 - u * 40 * (1 - up)
        fy = edge[1] + u * 520 * (1 - up) - u * 320 * up
        fx -= up * u * 80 * (1 + 0.4 * math.sin(i))
        d.ellipse([fx - 5 + rng.normal(0, 4), fy - 5, fx + 5, fy + 5], fill=BL + (230,))
    if wind > 0:
        for k, y in enumerate((760, 660, 560)):
            arrow(d, [(140, y + 60), (600, y), (edge[0] - 90, y - 140), (edge[0] - 60, y - 140 - 360 * up)][:3 + (up > 0.05)], A, 9, 30, wind)
        label(d, 360, 480, "WEST WIND", A, 36)
    if up > 0.4:
        label(d, edge[0] - 200, 180, "SPRAY BLOWN BACK UP", WH, 32)


def s_cenote(d, p, t):
    x0, x1, top, bot = 620, 1300, 150, 990
    d.rectangle([x0 - 120, top, x0, bot], fill=(66, 62, 56, 255)); d.rectangle([x1, top, x1 + 120, bot], fill=(66, 62, 56, 255))
    mid = top + (bot - top) * 0.5
    d.rectangle([x0, top, x1, mid - 30], fill=(60, 140, 170, 140))
    d.rectangle([x0, mid + 30, x1, bot], fill=(18, 60, 80, 210))
    c = seg(p, 0.1, 0.35)
    rng = np.random.default_rng(9)
    for i in range(260):                                  # the milky hydrogen-sulfide cloud
        x = x0 + rng.random() * (x1 - x0); y = mid + rng.normal(0, 16)
        r = 8 + rng.random() * 16
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(220, 224, 220, int(70 * c)))
    for bx, ang in ((760, -0.9), (980, -1.4), (1180, -2.1)):
        L = 150 * c; d.line([bx, mid + 60, bx + L * math.cos(ang), mid + 60 + L * math.sin(ang)], fill=(40, 34, 28, 255), width=7)
    for k, (yy, lab) in enumerate(((top, "0 M"), (mid, "30 M"), (bot - 10, "60 M"))):
        d.line([x1 + 150, yy, x1 + 180, yy], fill=WH + (255,), width=3)
        R.draw_tracked(d, (x1 + 195, yy - 22), lab, F("Oswald-Bold.ttf", 38), WH + (255,), 2)
    d.line([x1 + 165, top, x1 + 165, bot - 10], fill=WH + (255,), width=3)
    if p > 0.2:
        label(d, x0 - 300, top + 110, "FRESH WATER", BL, 32)
        label(d, x0 - 300, mid - 20, "SULFIDE CLOUD", WH, 32)
        label(d, x0 - 300, bot - 140, "SALT WATER", BL, 32)
    dv = seg(p, 0.35, 0.95)                               # a diver silhouette passing down through the layer
    if dv > 0:
        x, y = 960 + 40 * math.sin(t * 2), top + 120 + (bot - top - 260) * dv
        d.ellipse([x - 22, y - 50, x + 22, y + 50], fill=(8, 10, 12, 255))
        d.polygon([(x - 10, y + 46), (x - 34, y + 100), (x - 4, y + 90)], fill=(8, 10, 12, 255))
        d.polygon([(x + 10, y + 46), (x + 34, y + 100), (x + 4, y + 90)], fill=(8, 10, 12, 255))
        for k in range(4):
            by = y - 70 - k * 50 - (t * 80) % 50
            d.ellipse([x - 6 + 8 * math.sin(k + t), by - 6, x + 6 + 8 * math.sin(k + t), by + 6], outline=WH + (200,), width=2)


def s_morning_glory(d, p, t):
    a = 1 - seg(p, 0.48, 0.56); b = seg(p, 0.52, 0.6)
    if a > 0.01:                                          # top view: two sea breezes meet over Cape York
        pen = [(1180, 120), (1300, 150), (1340, 420), (1320, 700), (1260, 960), (1120, 960), (1080, 700), (1100, 400)]
        d.polygon(pen, fill=(86, 100, 90, int(255 * a)))
        label(d, 1210, 975, "CAPE YORK", alpha(WH, a)[:3], 30) if a > 0.5 else None
        label(d, 560, 820, "GULF OF CARPENTARIA", BL, 30) if a > 0.5 else None
        q = seg(p, 0.05, 0.3)
        arrow(d, [(780, 520), (780 + 360 * q, 520)], A, 10, 32, 1.0 if q > 0.02 else 0.01)
        arrow(d, [(1660, 520), (1660 - 360 * q, 520)], A, 10, 32, 1.0 if q > 0.02 else 0.01)
        if q > 0.6 and a > 0.5:
            label(d, 760, 430, "SEA BREEZE", A, 30); label(d, 1640, 430, "SEA BREEZE", A, 30)
        w = seg(p, 0.3, 0.48)
        if w > 0:
            x = 1180 - 520 * w
            d.rounded_rectangle([x - 26, 220, x + 26, 860], 26, fill=(240, 240, 236, int(230 * a)))
    if b > 0.01:                                          # side view: air lifted in front, sinking behind
        gy = 880
        d.rectangle([0, gy, W, gy + 200], fill=(26, 70, 90, int(200 * b)))
        x = 1500 - 700 * seg(p, 0.56, 1.0)
        for k in range(9):
            r = 120 - abs(k - 4) * 12
            d.ellipse([x - 300 + k * 70 - r, 470 - r * 0.8, x - 300 + k * 70 + r, 470 + r * 0.8], fill=(236, 236, 232, int(235 * b)))
        arrow(d, [(x - 520, gy - 40), (x - 470, 600), (x - 390, 420)], A, 9, 30, b)
        arrow(d, [(x + 360, 360), (x + 430, 560), (x + 470, gy - 40)], BL, 9, 30, b)
        label(d, x - 500, 300, "AIR RISES: CLOUD GROWS", A, 30)
        label(d, x + 470, 260, "AIR SINKS: CLOUD FADES", BL, 30)
        arrow(d, [(x - 80, 680), (x - 330, 680)], WH, 6, 22, b)
        label(d, x - 200, 720, "UP TO 1,000 KM LONG", WH, 30)


def s_eternal_flame(d, p, t):
    bands = [(260, (92, 84, 70)), (420, (78, 74, 66)), (580, (70, 66, 60)), (760, (56, 52, 48)), (1000, (44, 38, 34))]
    y = 180
    for y1, col in bands:
        d.rectangle([140, y, 1780, y1], fill=col + (255,)); y = y1
    d.rectangle([140, 760, 1780, 1000], fill=(60, 42, 30, 255))
    label(d, 470, 850, "RHINESTREET SHALE  ~400 M DOWN", A, 32)
    for fx0, fx1 in ((900, 1040), (1400, 1180)):
        d.line([fx0, 1000, fx1, 180], fill=(30, 26, 22, 255), width=6)
    g = seg(p, 0.15, 0.75)
    for i in range(40):                                   # gas bubbles rising along the faults
        u = ((t * 0.45 + i / 40) % 1.0) * g
        if u <= 0: continue
        fx0, fx1 = ((900, 1040), (1400, 1180))[i % 2]
        x = fx0 + (fx1 - fx0) * u; yy = 1000 - 820 * u
        d.ellipse([x - 7, yy - 7, x + 7, yy + 7], fill=(255, 214, 130, 220))
    d.rectangle([1040, 60, 1110, 180], fill=BL + (200,))   # the little waterfall at the top
    d.rectangle([1050, 180, 1100, 260], fill=BL + (150,))
    f = seg(p, 0.6, 0.8)
    if f > 0:
        fl = 1 + 0.12 * math.sin(t * 13)
        cx, cy = 1140, 230
        d.ellipse([cx - 20, cy - 10, cx + 20, cy + 30], fill=(255, 150, 40, int(255 * f)))
        d.polygon([(cx - 20, cy + 10), (cx, cy - 60 * fl), (cx + 20, cy + 10)], fill=(255, 196, 80, int(255 * f)))
        label(d, 1430, 100, "35% ETHANE + PROPANE", A, 32)
    if p > 0.3: label(d, 560, 240, "GAS SEEPS UP THROUGH CRACKS", WH, 30)


def s_blood_falls(d, p, t):
    d.polygon([(100, 260), (1300, 300), (1500, 640), (100, 640)], fill=(214, 226, 232, 255))
    d.polygon([(100, 640), (1500, 640), (1820, 760), (1820, 980), (100, 980)], fill=(84, 76, 70, 255))
    label(d, 330, 190, "TAYLOR GLACIER", WH, 32)
    b = seg(p, 0.05, 0.3)
    d.ellipse([360, 560, 1140, 760], fill=(150, 70, 50, int(230 * b)))
    if b > 0.5:
        label(d, 750, 790, "ANCIENT SALT BRINE", A, 32)
        label(d, 750, 870, "-7 °C AND STILL LIQUID", WH, 30)
    q = seg(p, 0.35, 0.7)
    if q > 0:                                             # brine runs out at the glacier tongue
        d.line([(1140, 660), (1300, 640), (1440, 660)][:2 + (q > 0.5)], fill=(210, 220, 230, 255), width=18)
        x, y = 1450 + 140 * q, 640 + 200 * q
        r = sm((q - 0.35) / 0.5)
        col = tuple(int(c0 + (c1 - c0) * r) for c0, c1 in zip((210, 226, 236), (196, 56, 36)))
        d.ellipse([x - 30, y - 36, x + 30, y + 30], fill=col + (255,))
        if r > 0.5:
            label(d, 1560, 420, "IRON + AIR = RED", A, 34)


def s_racetrack(d, p, t):
    d.rectangle([140, 160, 1780, 960], fill=(196, 182, 160, 255))
    rng = np.random.default_rng(11)
    for i in range(40):
        x, y = rng.random() * 1640 + 140, rng.random() * 800 + 160
        d.line([x, y, x + rng.normal(0, 60), y + rng.normal(0, 60)], fill=(160, 146, 126, 255), width=2)
    ice = seg(p, 0.05, 0.25); brk = seg(p, 0.3, 0.45); mv = seg(p, 0.45, 0.95)
    if ice > 0:
        d.rectangle([140, 160, 1780, 960], fill=(180, 220, 236, int(120 * ice * (1 - 0.4 * brk))))
        if brk == 0: label(d, 960, 860, "NIGHT: ICE UNDER 5 MM", BL, 34)
    if brk > 0:
        for i in range(26):
            x, y = 200 + (i % 7) * 240 + (i // 7) * 40, 260 + (i // 7) * 190
            d.polygon([(x, y), (x + 200, y + 20), (x + 190, y + 170), (x - 10, y + 160)], outline=(230, 246, 250, int(255 * brk)), width=3)
        if mv < 0.3: label(d, 960, 860, "MORNING: ICE BREAKS INTO PANELS", BL, 34)
    rx, ry = 560 + 760 * mv, 620 - 60 * mv
    if mv > 0:
        d.line([(560, 620), (rx, ry)], fill=(120, 106, 88, 255), width=26)
    d.ellipse([rx - 60, ry - 46, rx + 60, ry + 46], fill=(70, 70, 72, 255), outline=(40, 40, 42, 255), width=4)
    if mv > 0:
        for k, y in enumerate((420, 820)):
            arrow(d, [(260, y), (260 + 420 * mv + 120, y - 20)], A, 8, 28)
        label(d, 420, 330, "WIND 3 - 5 M/S", A, 34)
        label(d, rx, ry + 80, "2 - 6 M PER MINUTE", WH, 30)
    if p > 0.9: label(d, 1500, 880, "15 GPS ROCKS  DEC 2013", A, 30)


def s_boiling_river(d, p, t):
    d.rectangle([100, 280, 1820, 1040], fill=(64, 54, 46, 255))
    d.rectangle([100, 1000, 1820, 1040], fill=(170, 60, 40, 255))
    label(d, 960, 940, "HEAT OF THE EARTH", RD, 32)
    d.polygon([(1180, 260), (1420, 260), (1390, 300), (1210, 300)], fill=BL + (255,))      # the river channel
    rain = seg(p, 0.0, 0.3)
    for i in range(30):
        x = 220 + (i * 97) % 700; y = 80 + ((t * 300 + i * 53) % 180)
        d.line([x, y, x - 8, y + 26], fill=BL + (int(220 * rain),), width=3)
    if rain > 0.5: label(d, 260, 150, "RAIN", BL, 30)
    dn = seg(p, 0.15, 0.5); up = seg(p, 0.45, 0.85)
    arrow(d, [(520, 300), (560, 620), (720, 900), (980, 960)], BL, 10, 32, max(dn, 0.01))
    d.line([(1000, 1000), (1300, 300)], fill=(30, 26, 22, 255), width=6)
    if up > 0:
        arrow(d, [(1000, 960), (1150, 640), (1290, 330)], RD, 10, 32, up)
        label(d, 1520, 620, "HOT WATER RISES ON FAULTS", RD, 30)
    s = seg(p, 0.8, 1.0)
    if s > 0:
        d.polygon([(1180, 260), (1420, 260), (1390, 300), (1210, 300)], fill=(230, 120, 70, int(255 * s)))
        for k in range(6):
            x = 1210 + k * 34; yy = 240 - ((t * 60 + k * 23) % 90)
            d.ellipse([x - 16, yy - 16, x + 16, yy + 16], fill=(236, 236, 232, int(120 * s)))
        label(d, 1300, 140, "UP TO ~95 °C", A, 34)
    if p > 0.5: label(d, 540, 560, "NO VOLCANO FOR 700 KM", A, 30)


SCHEMES = {"magnetic_hill": s_magnetic_hill, "kelso": s_kelso, "brocken": s_brocken, "kinder": s_kinder,
           "cenote": s_cenote, "morning_glory": s_morning_glory, "eternal_flame": s_eternal_flame,
           "blood_falls": s_blood_falls, "racetrack": s_racetrack, "boiling_river": s_boiling_river}


def scheme_frame(out, o, t):
    a = sm((t - o["t0"]) / 0.5) * (1 - sm((t - (o["t1"] - 0.5)) / 0.5))
    p = min(max((t - o["t0"] - 0.3) / max(o["t1"] - o["t0"] - 1.1, 1.0), 0.0), 1.0) * o.get("pmax", 1.0)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    SCHEMES[o["name"]](ImageDraw.Draw(lay), p, t)
    out = out * (1 - 0.82 * a)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, a)
