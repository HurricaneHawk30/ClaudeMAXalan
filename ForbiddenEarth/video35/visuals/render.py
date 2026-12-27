"""Forbidden Earth compositor: stills with slow zoom/pan, unified grade, vignette, crossfades,
title cards, brand card, lower third, map frame sequences. Pipes frames to ffmpeg.

python render.py edl.json out.mp4 [--from 0 --to 92.5] [--stills t1,t2,...]
"""
import math, json, os, subprocess, sys, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n: os.path.join(HERE, "fonts", n)
AMBER = (224, 168, 74)

def smooth(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

# ---------- look ----------
def grade(img):
    x = img.astype(np.float32) / 255.0
    lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    lo, hi = np.percentile(lum, 0.5), np.percentile(lum, 99.5)
    st = np.clip((x - lo) / max(hi - lo, 1e-3), 0, 1)
    x = 0.65 * st + 0.35 * x
    lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    x = lum[..., None] + (x - lum[..., None]) * 0.72          # desaturate
    x = np.clip(x * 0.84, 0, 1) ** 1.12                         # exposure + contrast
    lum = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    x = x + ((1 - lum) ** 2) * np.array([-0.025, 0.012, 0.03], np.float32)   # teal shadows
    x = x + (lum ** 2) * np.array([0.03, 0.012, -0.02], np.float32)          # warm highlights
    return np.clip(0.015 + 0.975 * x, 0, 1)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
VIGNETTE = (1 - 0.5 * np.clip(_r, 0, 1) ** 2.0)[..., None].astype(np.float32)

@functools.lru_cache(maxsize=12)
def load_still(path, smax, crop):
    im = cv2.cvtColor(cv2.imread(os.path.join(HERE, path), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
    if crop:  # crop = (x0,y0,x1,y1) normalized, e.g. to cut a border or caption strip
        h, w = im.shape[:2]; x0, y0, x1, y1 = crop
        im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    h, w = im.shape[:2]
    f = max(W / w, H / h) * smax
    nw, nh = int(math.ceil(w * f)), int(math.ceil(h * f))
    im = cv2.resize(im, (nw, nh), interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_LANCZOS4)
    return grade(im)

def still_frame(s, u):
    m = s.get("move", {})
    s0, s1 = m.get("s0", 1.0), m.get("s1", 1.08)
    c0, c1 = m.get("c0", [0.5, 0.5]), m.get("c1", [0.5, 0.5])
    smax = max(s0, s1)
    img = load_still(s["src"], smax, tuple(s["crop"]) if s.get("crop") else None)
    ih, iw = img.shape[:2]
    p = 0.55 * u + 0.45 * smooth(u)
    k = (s0 + (s1 - s0) * p) / smax
    cx = (c0[0] + (c1[0] - c0[0]) * p) * iw; cy = (c0[1] + (c1[1] - c0[1]) * p) * ih
    hw, hh = W / 2 / k, H / 2 / k
    rotating = bool(m.get("rot0", 0.0) or m.get("rot1", 0.0))
    if not rotating:
        cx = min(max(cx, hw), iw - hw); cy = min(max(cy, hh), ih - hh)
    r0, r1 = m.get("rot0", 0.0), m.get("rot1", 0.0)
    if r0 or r1:   # rotation in degrees around the frame centre (e.g. a map drawn with south at the top)
        th = math.radians(r0 + (r1 - r0) * p); c, sn = math.cos(th), math.sin(th)
        M = np.float32([[k * c, -k * sn, W / 2 - k * (c * cx - sn * cy)],
                        [k * sn, k * c, H / 2 - k * (sn * cx + c * cy)]])
        fg = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        mask = cv2.warpAffine(np.ones(img.shape[:2], np.float32), M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
        bg = cv2.GaussianBlur(cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA), (0, 0), 25) * 0.35
        sh = cv2.GaussianBlur(mask[..., 0], (0, 0), 16)[..., None] * 0.6
        return (bg * (1 - sh)) * (1 - mask) + fg * mask
    M = np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def seq_frame(s, t):
    d = os.path.join(HERE, s["frames"]); files = sorted(os.listdir(d))
    i = min(s.get("f0", 0) + int((t - s["t0"]) * FPS), len(files) - 1); i = max(i, 0)
    return cv2.cvtColor(cv2.imread(os.path.join(d, files[i])), cv2.COLOR_BGR2RGB).astype(np.float32) / 255

# ---------- text layers ----------
def font(n, size): return ImageFont.truetype(F(n), size)

def draw_tracked(d, xy, text, fnt, fill, tracking=0, anchor_center=False):
    widths = [d.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x, y = xy
    if anchor_center: x -= total / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=fnt, fill=fill); x += w + tracking
    return total

@functools.lru_cache(maxsize=8)
def card_layer(num, name, sub):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    big = 300 if len(num) <= 4 else 230
    draw_tracked(d, (W / 2, 250 + (300 - big) // 2), num, font("Oswald-Bold.ttf", big), AMBER + (255,), 6 if big == 300 else 14, True)
    draw_tracked(d, (W / 2, 615), name, font("Oswald-Bold.ttf", 120), (245, 245, 242, 255), 10, True)
    d.rectangle([W / 2 - 70, 842, W / 2 + 70, 846], fill=AMBER + (255,))
    draw_tracked(d, (W / 2, 866), sub, font("Inter-Bold.ttf", 40), (200, 205, 207, 255), 12, True)
    return np.asarray(L).astype(np.float32) / 255

@functools.lru_cache(maxsize=2)
def brand_layer():
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    draw_tracked(d, (W / 2, 430), "FORBIDDEN EARTH", font("Oswald-Bold.ttf", 170), (245, 245, 242, 255), 16, True)
    d.rectangle([W / 2 - 160, 660, W / 2 + 160, 664], fill=AMBER + (255,))
    return np.asarray(L).astype(np.float32) / 255

@functools.lru_cache(maxsize=8)
def lower_layer(num, text):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    x, y = 96, H - 150
    for dd, col in [(ds, (0, 0, 0, 170))]:
        dd.rectangle([x, y, x + 7, y + 58], fill=col)
        w = draw_tracked(dd, (x + 26, y - 4), num, font("Oswald-Bold.ttf", 50), col, 2)
        draw_tracked(dd, (x + 26 + w + 22, y + 10), text, font("Inter-Bold.ttf", 34), col, 3)
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(L)
    d.rectangle([x, y, x + 7, y + 58], fill=AMBER + (255,))
    w = draw_tracked(d, (x + 26, y - 4), num, font("Oswald-Bold.ttf", 50), AMBER + (255,), 2)
    draw_tracked(d, (x + 26 + w + 22, y + 10), text, font("Inter-Bold.ttf", 34), (242, 242, 240, 255), 3)
    L = Image.alpha_composite(sh, L)
    return np.asarray(L).astype(np.float32) / 255

@functools.lru_cache(maxsize=12)
def badge_layer(text):
    """Age badge, bottom-left: Oswald #F2A93B on a #0E1116 plate (video05)."""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = font("Oswald-Bold.ttf", 46)
    tw = sum(d.textlength(c, font=f) for c in text) + 3 * (len(text) - 1)
    x, y, px, ph = 96, H - 124, 26, 78
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([x + 4, y + 8, x + tw + 2 * px + 4, y + ph + 8], fill=(0, 0, 0, 150))
    L = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), L); d = ImageDraw.Draw(L)
    d.rectangle([x, y, x + tw + 2 * px, y + ph], fill=(14, 17, 22, 236))
    d.rectangle([x, y, x + 6, y + ph], fill=(242, 169, 59, 255))
    draw_tracked(d, (x + px + 4, y + 6), text, f, (242, 169, 59, 255), 3)
    return np.asarray(L).astype(np.float32) / 255

@functools.lru_cache(maxsize=24)
def tag_layer(text, now):
    """THEN / NOW tag, top-left (video21 'then and now'): year of an old photo, or TODAY on the present-day frame."""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = font("Oswald-Bold.ttf", 44)
    tw = sum(d.textlength(c, font=f) for c in text) + 4 * (len(text) - 1)
    x, y, px, ph = 96, 84, 24, 72
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([x + 4, y + 8, x + tw + 2 * px + 4, y + ph + 8], fill=(0, 0, 0, 150))
    L = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), L); d = ImageDraw.Draw(L)
    fill = (242, 169, 59, 255) if now else (14, 17, 22, 236)
    d.rectangle([x, y, x + tw + 2 * px, y + ph], fill=fill)
    if not now: d.rectangle([x, y, x + tw + 2 * px, y + ph], outline=(242, 169, 59, 255), width=3)
    draw_tracked(d, (x + px, y + 5), text, f, (14, 17, 22, 255) if now else (242, 169, 59, 255), 4)
    return np.asarray(L).astype(np.float32) / 255

@functools.lru_cache(maxsize=24)
def lastseen_layer(date, x, y, left_side=None):
    """video22 main device: thin amber cross-hair at the last known place + LAST SEEN / date label."""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    X, Y = int(x * W), int(y * H); A = (242, 169, 59, 255)
    r = 46
    d.ellipse([X - r, Y - r, X + r, Y + r], outline=A, width=3)
    for a0, a1 in ((X - r - 34, X - r + 14), (X + r - 14, X + r + 34)): d.line([a0, Y, a1, Y], fill=A, width=3)
    for b0, b1 in ((Y - r - 34, Y - r + 14), (Y + r - 14, Y + r + 34)): d.line([X, b0, X, b1], fill=A, width=3)
    d.ellipse([X - 5, Y - 5, X + 5, Y + 5], fill=A)
    f1, f2 = font("Oswald-Bold.ttf", 46), font("Inter-Bold.ttf", 30)
    left = (X > W * 0.62) if left_side is None else left_side
    tx = X - r - 54 if left else X + r + 54
    w1 = sum(d.textlength(c, font=f1) for c in "LAST SEEN") + 4 * 8
    w2 = sum(d.textlength(c, font=f2) for c in date) + 3 * (len(date) - 1)
    bw = max(w1, w2) + 44
    bx = tx - bw if left else tx
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([bx + 4, Y - 62, bx + bw + 4, Y + 66], fill=(0, 0, 0, 160))
    L = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), L); d = ImageDraw.Draw(L)
    d.rectangle([bx, Y - 70, bx + bw, Y + 58], fill=(14, 17, 22, 228))
    d.rectangle([bx, Y - 70, bx + 6, Y + 58], fill=A)
    draw_tracked(d, (bx + 24, Y - 66), "LAST SEEN", f1, A, 4)
    draw_tracked(d, (bx + 24, Y + 8), date, f2, (242, 242, 240, 255), 3)
    return np.asarray(L).astype(np.float32) / 255

@functools.lru_cache(maxsize=24)
def rule_sign(text):
    """video23 main device: the rule as an official sign - dark plate, white Oswald text, amber frame. Returns RGBA (sign only)."""
    f = font("Oswald-Bold.ttf", 120)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = sum(tmp.textlength(c, font=f) for c in text) + 6 * (len(text) - 1)
    pw, ph = int(tw + 2 * 90), 260
    L = Image.new("RGBA", (pw + 60, ph + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([34, 40, pw + 34, ph + 40], 22, fill=(0, 0, 0, 170))
    L = Image.alpha_composite(L, sh.filter(ImageFilter.GaussianBlur(16))); d = ImageDraw.Draw(L)
    d.rounded_rectangle([30, 30, pw + 30, ph + 30], 22, fill=(14, 17, 22, 240), outline=(242, 169, 59, 255), width=10)
    d.rounded_rectangle([52, 52, pw + 8, ph + 8], 12, outline=(242, 169, 59, 150), width=3)
    draw_tracked(d, (30 + 90, 30 + 52), text, f, (246, 246, 242, 255), 6)
    return L

def rule_frame(out, o, t):
    """Big sign in the centre for `hold` s, then it shrinks into the lower-left corner and stays there until t1."""
    sign = rule_sign(o["text"]); hold = o.get("hold", 3.5); move = 0.7
    u = smooth((t - o["t0"] - hold) / move)
    s0 = min(1.0, (W * 0.78) / sign.width); s1 = 0.34
    sc = s0 + (s1 - s0) * u
    w, h = max(2, int(sign.width * sc)), max(2, int(sign.height * sc))
    x0, y0 = (W - w) / 2, (H - h) / 2 - 20
    x1, y1 = 70, 60
    x, y = int(x0 + (x1 - x0) * u), int(y0 + (y1 - y0) * u)
    a = smooth((t - o["t0"]) / 0.35) * (1 - smooth((t - (o["t1"] - 0.4)) / 0.4))
    pop = 1.0 + 0.06 * (1 - smooth((t - o["t0"]) / 0.35))
    if u <= 0 and pop != 1.0:
        w, h = int(w * pop), int(h * pop); x, y = int((W - w) / 2), int((H - h) / 2 - 20)
    img = sign.resize((w, h), Image.LANCZOS)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(img, (x, y), img)
    dim = 0.35 * a * (1 - u)          # darken the picture while the sign is big
    out = out * (1 - dim)
    return over(out, np.asarray(lay).astype(np.float32) / 255, a)

BORDER_A, BORDER_B = (242, 169, 59), (88, 170, 230)      # two territories: amber / blue

def _dash(d, pts, color, width, dash=26, gap=16):
    """Dashed polyline through pts (pixels)."""
    on, left = True, dash
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg == 0: continue
        pos = 0.0
        while pos < seg:
            step = min(left, seg - pos)
            if on:
                a, b = pos / seg, (pos + step) / seg
                d.line([x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b], fill=color, width=width)
            pos += step; left -= step
            if left <= 0: on = not on; left = dash if on else gap

def _partial(pts, frac):
    """The first `frac` of a polyline, by length."""
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    tot = sum(L) or 1; want = tot * frac; out = [pts[0]]
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if want >= l: out.append(b); want -= l; continue
        if l > 0: out.append((a[0] + (b[0] - a[0]) * want / l, a[1] + (b[1] - a[1]) * want / l))
        break
    return out

def _pill(d, x, y, text, color, f):
    tw = sum(d.textlength(c, font=f) for c in text) + 3 * (len(text) - 1)
    w, h = tw + 44, 62
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 10, fill=(14, 17, 22, 225), outline=color + (255,), width=4)
    d.rectangle([x - w / 2 + 4, y - h / 2 + 4, x - w / 2 + 12, y + h / 2 - 4], fill=color + (255,))
    draw_tracked(d, (x - tw / 2 + 4, y - h / 2 + 7), text, f, (246, 246, 242, 255), 3)

def border_frame(out, o, t):
    """video24 main device: the border is drawn over the picture as an animated dashed line; the two sides are tinted
    (amber / blue) and labelled. pts / polygons / labels are in screen fractions (the shot under it does not move)."""
    p = smooth((t - o["t0"]) / o.get("draw", 1.6))
    a = smooth((t - o["t0"]) / 0.4) * (1 - smooth((t - (o["t1"] - 0.5)) / 0.5))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lab_a = smooth((t - o["t0"] - o.get("draw", 1.6) * 0.6) / 0.5)
    for poly in o.get("tint", []):
        col = BORDER_A if poly["side"] == "A" else BORDER_B
        tl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(tl).polygon([(x * W, y * H) for x, y in poly["pts"]], fill=col + (int(70 * lab_a),))
        lay = Image.alpha_composite(lay, tl)
    for line in o.get("lines", [o.get("pts")] if o.get("pts") else []):
        pts = _partial([(x * W, y * H) for x, y in line], p)
        if len(pts) > 1:
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
            gd.line(pts, fill=(0, 0, 0, 200), width=16, joint="curve")
            gl = gl.filter(ImageFilter.GaussianBlur(5)); lay = Image.alpha_composite(lay, gl)
            d = ImageDraw.Draw(lay)
            _dash(d, pts, (232, 72, 52, 255), 9)
            _dash([d][0], pts, (255, 214, 120, 255), 3)
            x, y = pts[-1]
            if p < 1: d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 230, 170, 255))
    if lab_a > 0.01:
        lb = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lb)
        f = font("Oswald-Bold.ttf", 38)
        for l in o.get("labels", []):
            _pill(d, l["x"] * W, l["y"] * H, l["text"], BORDER_A if l.get("side", "A") == "A" else BORDER_B, f)
        lb.putalpha(lb.getchannel("A").point(lambda v: int(v * lab_a)))
        lay = Image.alpha_composite(lay, lb)
    return over(out, np.asarray(lay).astype(np.float32) / 255, a)

SUN_A = (242, 169, 59)

@functools.lru_cache(maxsize=16)
def datechip_layer(text):
    """video25: calendar chip, top-right - amber header strip + date in Oswald."""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = font("Oswald-Bold.ttf", 54); fs = font("Inter-Bold.ttf", 22)
    tw = sum(d.textlength(c, font=f) for c in text) + 4 * (len(text) - 1)
    bw, bh = max(tw + 64, 230), 128
    x1, y0 = W - 96, 78; x0 = x1 - bw
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([x0 + 5, y0 + 9, x1 + 5, y0 + bh + 9], 12, fill=(0, 0, 0, 160))
    L = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), L); d = ImageDraw.Draw(L)
    d.rounded_rectangle([x0, y0, x1, y0 + bh], 12, fill=(14, 17, 22, 236), outline=SUN_A + (255,), width=3)
    d.rounded_rectangle([x0, y0, x1, y0 + 36], 12, fill=SUN_A + (255,)); d.rectangle([x0, y0 + 20, x1, y0 + 36], fill=SUN_A + (255,))
    for rx in (x0 + 34, x1 - 34): d.rounded_rectangle([rx - 5, y0 - 12, rx + 5, y0 + 14], 4, fill=(246, 246, 242, 255))
    draw_tracked(d, ((x0 + x1) / 2, y0 + 5), "SUNLIGHT DAY", fs, (14, 17, 22, 255), 4, True)
    draw_tracked(d, ((x0 + x1) / 2, y0 + 42), text, f, (246, 246, 242, 255), 4, True)
    return np.asarray(L).astype(np.float32) / 255

def beam_frame(out, o, t):
    """video25 main device ("beam on schedule"): a glowing sun on the horizon, a thin amber ray drawn from it through
    the opening to the target, a pulsing ring on the target, the date chip in the corner. Points in screen fractions,
    the shot under it does not move. o["beams"] = list of polylines (first point = sun)."""
    dr = o.get("draw", 2.0)
    a = smooth((t - o["t0"]) / 0.4) * (1 - smooth((t - (o["t1"] - 0.5)) / 0.5))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dim = o.get("dim", 0.25)
    for k, line in enumerate(o["beams"]):
        p = smooth((t - o["t0"] - 0.5 - k * o.get("stagger", 0.0)) / dr)
        pts = [(x * W, y * H) for x, y in line]
        sx, sy = pts[0]
        # sun: soft glow + disc
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        r = o.get("sun_r", 34)
        if not o.get("no_sun"):
            gd.ellipse([sx - r * 2.6, sy - r * 2.6, sx + r * 2.6, sy + r * 2.6], fill=(255, 190, 90, 120))
            g = g.filter(ImageFilter.GaussianBlur(r * 0.9)); lay = Image.alpha_composite(lay, g)
            d = ImageDraw.Draw(lay); d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 214, 130, 255))
        part = _partial(pts, p)
        if len(part) > 1:
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            gd.line(part, fill=(255, 176, 70, 200), width=26, joint="curve")
            g = g.filter(ImageFilter.GaussianBlur(9)); lay = Image.alpha_composite(lay, g)
            d = ImageDraw.Draw(lay)
            d.line(part, fill=(255, 196, 96, 255), width=7, joint="curve")
            d.line(part, fill=(255, 246, 214, 255), width=2, joint="curve")
            hx, hy = part[-1]
            if p < 1: d.ellipse([hx - 10, hy - 10, hx + 10, hy + 10], fill=(255, 246, 214, 255))
        if p >= 1:   # target reached: pulsing ring
            tx, ty = pts[-1]; q = ((t - o["t0"] - 0.5 - k * o.get("stagger", 0.0) - dr) % 1.6) / 1.6
            d = ImageDraw.Draw(lay)
            for rr, al in ((22 + 46 * q, int(255 * (1 - q))), (16, 255)):
                d.ellipse([tx - rr, ty - rr, tx + rr, ty + rr], outline=(255, 214, 120, al), width=4)
            d.ellipse([tx - 7, ty - 7, tx + 7, ty + 7], fill=(255, 246, 214, 255))
    lab_a = smooth((t - o["t0"] - 0.5 - dr * 0.8) / 0.5)
    if lab_a > 0.01 and o.get("labels"):
        lb = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lb); f = font("Oswald-Bold.ttf", 38)
        for l in o["labels"]: _pill(d, l["x"] * W, l["y"] * H, l["text"], SUN_A, f)
        lb.putalpha(lb.getchannel("A").point(lambda v: int(v * lab_a)))
        lay = Image.alpha_composite(lay, lb)
    out = out * (1 - dim * a)
    out = over(out, np.asarray(lay).astype(np.float32) / 255, a)
    if o.get("date"):
        ca = smooth((t - o["t0"] - 0.2) / 0.5) * (1 - smooth((t - (o["t1"] - 0.5)) / 0.5))
        sh = int(round(14 * (1 - ca))); lay = datechip_layer(o["date"])
        out = over(out, np.roll(lay, -sh, axis=0) if sh else lay, ca)
    return out

OLD_C, NEW_C = (196, 92, 74), (242, 169, 59)

def move_frame(out, o, t):
    """video28 main device ("moving arrow"): OLD point (red) and NEW point (amber), a dashed curved arrow drawn from
    old to new, and a distance pill at its middle. o["old"], o["new"] = (x, y) screen fractions; o["dist"] text;
    optional o["bend"] (fraction of the length, sideways curve), o["old_label"], o["new_label"], o["old_dx"] (px: OLD pill
    beside the dot instead of above it, so it does not cover the map's own place label)."""
    a = smooth((t - o["t0"]) / 0.4) * (1 - smooth((t - (o["t1"] - 0.5)) / 0.5))
    p = smooth((t - o["t0"] - 0.9) / o.get("draw", 1.8))
    (x0, y0), (x1, y1) = [(x * W, y * H) for x, y in (o["old"], o["new"])]
    L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / max(L, 1), (x1 - x0) / max(L, 1); bend = o.get("bend", -0.18) * L
    curve = [(x0 + (x1 - x0) * u + nx * bend * 4 * u * (1 - u), y0 + (y1 - y0) * u + ny * bend * 4 * u * (1 - u))
             for u in np.linspace(0, 1, 60)]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = font("Oswald-Bold.ttf", 38)
    def dot(lay, x, y, col, lab, al, dx=0):
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse([x - 30, y - 30, x + 30, y + 30], fill=col + (int(150 * al),)); lay = Image.alpha_composite(lay, g.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(lay); d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=(250, 250, 246, int(255 * al)), outline=col + (int(255 * al),), width=6)
        lb = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _pill(ImageDraw.Draw(lb), x + dx, y - 62 if not dx else y, lab, col, f)
        lb.putalpha(lb.getchannel("A").point(lambda v: int(v * al))); return Image.alpha_composite(lay, lb)
    lay = dot(lay, x0, y0, OLD_C, o.get("old_label", "OLD"), smooth((t - o["t0"] - 0.2) / 0.5), o.get("old_dx", 0))
    part = _partial(curve, p)
    if len(part) > 1:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.line(part, fill=(0, 0, 0, 200), width=16, joint="curve")
        lay = Image.alpha_composite(lay, g.filter(ImageFilter.GaussianBlur(5))); d = ImageDraw.Draw(lay)
        _dash(d, part, (250, 250, 246, 255), 7)
        hx, hy = part[-1]; px, py = part[-2]; ang = math.atan2(hy - py, hx - px)
        if p > 0.97:
            tip = (x1 - 26 * math.cos(ang), y1 - 26 * math.sin(ang))
            d.polygon([tip, (tip[0] - 34 * math.cos(ang - 0.45), tip[1] - 34 * math.sin(ang - 0.45)),
                       (tip[0] - 34 * math.cos(ang + 0.45), tip[1] - 34 * math.sin(ang + 0.45))], fill=(250, 250, 246, 255))
    if p > 0.97:
        lay = dot(lay, x1, y1, NEW_C, o.get("new_label", "NEW"), smooth((t - o["t0"] - 0.9 - o.get("draw", 1.8)) / 0.5))
        al = smooth((t - o["t0"] - 1.1 - o.get("draw", 1.8)) / 0.5)
        sg = 1 if o.get("bend", -0.18) >= 0 else -1      # distance pill on the outer side of the curve
        mx, my = curve[30]; lb = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _pill(ImageDraw.Draw(lb), mx + sg * nx * 60, my + sg * ny * 60, o["dist"], (250, 250, 246), f)
        lb.putalpha(lb.getchannel("A").point(lambda v: int(v * al))); lay = Image.alpha_composite(lay, lb)
    return over(out * (1 - 0.15 * a), np.asarray(lay).astype(np.float32) / 255, a)

WATER = (26, 112, 128)

def water_frame(out, o, t):
    """video26 main device ("water level"): translucent blue-green water rises from the bottom to o["level"]
    (screen fraction of the surface line, 0 = top) over o["rise"] s, with a thin light surface line and a depth scale
    on the right whose pill shows o["depth"] ("-4 M", "UNDER THE MUD"). The shot under it does not move."""
    a = smooth((t - o["t0"]) / 0.4) * (1 - smooth((t - (o["t1"] - 0.5)) / 0.5))
    p = smooth((t - o["t0"] - 0.3) / o.get("rise", 3.0))
    lvl = 1.0 + (o.get("level", 0.45) - 1.0) * p
    ys = np.arange(H, dtype=np.float32)[:, None] / H
    xs = np.arange(W, dtype=np.float32)[None, :] / W
    surf = lvl + 0.006 * np.sin(xs * 19.0 + t * 2.2) + 0.003 * np.sin(xs * 47.0 - t * 3.1)
    depth = np.clip((ys - surf) / max(1.0 - lvl, 0.05), 0, 1)
    inside = (ys > surf).astype(np.float32)
    al = inside * (0.38 + 0.30 * depth)
    col = np.array(WATER, np.float32) / 255 * (1 - 0.45 * depth[..., None])
    res = out * (1 - (al * a)[..., None]) + col * (al * a)[..., None]
    line = np.exp(-((ys - surf) * H / 2.2) ** 2) * 0.85
    res = res * (1 - (line * a)[..., None]) + np.array([0.86, 0.97, 0.97], np.float32) * (line * a)[..., None]
    if p > 0.02:   # depth scale on the right: bar from the surface down, ticks, pill
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x = W - 150; y0 = lvl * H; y1 = min(H - 150, y0 + o.get("bar", 0.7) * (H - y0))
        if y1 > y0 + 4:
            d.line([x, y0, x, y1], fill=(220, 246, 246, 255), width=4)
            for k in range(0, 6):
                yy = y0 + (y1 - y0) * k / 5; d.line([x - (18 if k in (0, 5) else 10), yy, x, yy], fill=(220, 246, 246, 255), width=3)
            lab_a = smooth((t - o["t0"] - 0.3 - o.get("rise", 3.0) * 0.8) / 0.5)
            if lab_a > 0.01:
                lb = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lb); f = font("Oswald-Bold.ttf", 40)
                txt = o.get("depth", ""); tw = sum(ld.textlength(c, font=f) for c in txt) + 3 * (len(txt) - 1)
                _pill(ld, x - 30 - (tw + 44) / 2, y1, txt, (120, 214, 220), f)
                lb.putalpha(lb.getchannel("A").point(lambda v: int(v * lab_a)))
                lay = Image.alpha_composite(lay, lb)
        res = over(res, np.asarray(lay).astype(np.float32) / 255, a)
    return res

@functools.lru_cache(maxsize=1)
def endcard_layer():
    """Logo + Subscribe in the LEFT half; centre and right stay clear for YouTube end screen elements."""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cx = W * 0.24
    draw_tracked(d, (cx, 370), "FORBIDDEN", font("Oswald-Bold.ttf", 128), (245, 245, 242, 255), 10, True)
    draw_tracked(d, (cx, 520), "EARTH", font("Oswald-Bold.ttf", 128), (245, 245, 242, 255), 10, True)
    d.rectangle([cx - 120, 712, cx + 120, 716], fill=AMBER + (255,))
    fb = font("Inter-Bold.ttf", 38)
    tw = sum(d.textlength(c, font=fb) for c in "SUBSCRIBE") + 8 * 8
    d.rounded_rectangle([cx - tw / 2 - 34, 760, cx + tw / 2 + 34, 836], radius=10, outline=AMBER + (255,), width=3)
    draw_tracked(d, (cx, 776), "SUBSCRIBE", fb, AMBER + (255,), 8, True)
    return np.asarray(L).astype(np.float32) / 255

def over(base, layer, a):
    al = layer[..., 3:4] * a
    return base * (1 - al) + layer[..., :3] * al

# ---------- timeline ----------
def shot_image(s, t):
    u = (t - s["t0"]) / max(s["t1"] - s["t0"], 1e-3)
    u = min(max(u, 0), 1)
    if "frames" in s: return seq_frame(s, t) * VIGNETTE
    if s.get("card"):
        if s.get("bg_map"):
            bg = map_bg(s["bg_map"])
        else:
            bg = still_frame({**s, "move": s.get("move", {"s0": 1.12, "s1": 1.18})}, u)
            bg = cv2.GaussianBlur(bg, (0, 0), 9) * 0.38
        lay = card_layer(s["num"], s["name"], s["sub"])
        a = smooth((t - s["t0"] - 0.15) / 0.5)
        sh = int(round(18 * (1 - a)))
        if sh: lay = np.roll(lay, sh, axis=0)
        return over(bg * VIGNETTE, lay, a)
    if s.get("inset"):
        return inset_frame(s, u) * VIGNETTE
    return still_frame(s, u) * VIGNETTE

@functools.lru_cache(maxsize=12)
def map_bg(d):
    d = os.path.join(HERE, d); f = sorted(os.listdir(d))[0]
    im = cv2.cvtColor(cv2.imread(os.path.join(d, f)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    return cv2.GaussianBlur(im, (0, 0), 14) * 0.55

@functools.lru_cache(maxsize=6)
def load_inset(path, crop):
    im = cv2.cvtColor(cv2.imread(os.path.join(HERE, path), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
    if crop:
        h, w = im.shape[:2]; x0, y0, x1, y1 = crop
        im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    return grade(im)

def inset_frame(s, u):
    """Small source: sharp image at moderate size, centred on a blurred, darkened cover of itself."""
    crop = tuple(s["crop"]) if s.get("crop") else None
    bg = still_frame({**s, "move": {"s0": 1.15, "s1": 1.22}}, u)
    bg = cv2.GaussianBlur(bg, (0, 0), 22) * 0.42
    fg = load_inset(s["src"], crop)
    h, w = fg.shape[:2]
    k = min(W * 0.66 / w, H * 0.74 / h, s.get("max_up", 1.35))
    k *= 1.0 + 0.04 * (0.55 * u + 0.45 * smooth(u))
    nw, nh = int(w * k), int(h * k)
    fgr = cv2.resize(fg, (nw, nh), interpolation=cv2.INTER_LANCZOS4 if k > 1 else cv2.INTER_AREA)
    x0, y0 = (W - nw) // 2, (H - nh) // 2
    sh = np.zeros((H, W), np.float32); sh[y0 + 10:y0 + nh + 10, x0 + 6:x0 + nw + 6] = 1
    sh = cv2.GaussianBlur(sh, (0, 0), 18)[..., None] * 0.65
    out = bg * (1 - sh)
    out[y0:y0 + nh, x0:x0 + nw] = np.clip(fgr, 0, 1)
    return out

def weight(s, t):
    xi, xo = s.get("xin", 0.5), s.get("xout", 0.5)
    a = 1.0 if xi <= 0 else smooth((t - (s["t0"] - xi / 2)) / xi)
    b = 1.0 if xo <= 0 else 1 - smooth((t - (s["t1"] - xo / 2)) / xo)
    return min(a, b)

def frame(edl, t):
    shots = [s for s in edl["shots"] if s["t0"] - s.get("xin", .5) / 2 <= t <= s["t1"] + s.get("xout", .5) / 2]
    out = np.zeros((H, W, 3), np.float32)
    for s in sorted(shots, key=lambda s: s["t0"]):
        w = weight(s, t)
        if w <= 0: continue
        out = out * (1 - w) + shot_image(s, t) * w if w < 1 else shot_image(s, t)
    for o in edl.get("overlays", []):
        if not (o["t0"] <= t <= o["t1"]): continue
        a = smooth((t - o["t0"]) / o.get("fin", 0.6)) * (1 - smooth((t - (o["t1"] - o.get("fout", 0.6))) / o.get("fout", 0.6)))
        if o["type"] == "brand":
            out = out * (1 - 0.45 * a)
            out = over(out, brand_layer(), a)
        elif o["type"] == "endcard":
            out = out * (1 - 0.35 * a)
            out = over(out, endcard_layer(), a)
        elif o["type"] == "badge":
            sh = int(round(14 * (1 - a)))
            lay = badge_layer(o["text"])
            out = over(out, np.roll(lay, sh, axis=0) if sh else lay, a)
        elif o["type"] == "border":
            out = border_frame(out, o, t)
        elif o["type"] == "water":
            out = water_frame(out, o, t)
        elif o["type"] == "move":
            out = move_frame(out, o, t)
        elif o["type"] == "beam":
            out = beam_frame(out, o, t)
        elif o["type"] == "datechip":
            sh = int(round(14 * (1 - a))); lay = datechip_layer(o["text"])
            out = over(out, np.roll(lay, -sh, axis=0) if sh else lay, a)
        elif o["type"] in ("dossier", "stamp", "prop", "years"):
            import dossier
            out = {"dossier": dossier.dossier_frame, "stamp": dossier.stamp_frame, "prop": dossier.prop_frame,
                   "years": dossier.years_frame}[o["type"]](out, o, t)
        elif o["type"] == "rule":
            out = rule_frame(out, o, t)
        elif o["type"] == "lastseen":
            out = over(out, lastseen_layer(o["text"], o.get("x", 0.5), o.get("y", 0.5), o.get("left")), a)
        elif o["type"] == "tag":
            out = over(out, tag_layer(o["text"], o["text"] == "TODAY"), a)
        elif o["type"] == "lower":
            out = over(out, lower_layer(o["num"], o["text"]), a)
    fade_in = smooth(t / 0.4); fade_out = 1 - smooth((t - (edl["duration"] - 0.6)) / 0.6)
    return out * fade_in * fade_out

def main():
    edl = json.load(open(sys.argv[1])); out = sys.argv[2]
    args = sys.argv[3:]
    if "--stills" in args:
        ts = [float(x) for x in args[args.index("--stills") + 1].split(",")]
        for t in ts:
            f = frame(edl, t)
            Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).save(f"{out}_{t:06.2f}.jpg", quality=90)
        return
    t_from = float(args[args.index("--from") + 1]) if "--from" in args else 0.0
    t_to = float(args[args.index("--to") + 1]) if "--to" in args else edl["duration"]
    n = int(round((t_to - t_from) * FPS))
    audio = os.path.join(HERE, edl["audio"])
    if "--noaudio" in args:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "21",
               "-pix_fmt", "yuv420p", "-profile:v", "high", "-an", out]
    else:
      cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-ss", str(t_from), "-t", str(t_to - t_from), "-i", audio,
           "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "21",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-af", f"afade=t=out:st={max(t_to - t_from - 0.4, 0)}:d=0.4", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    rng = np.random.default_rng(7)
    for i in range(n):
        t = t_from + i / FPS
        f = frame(edl, t) * 255 + rng.uniform(-0.6, 0.6, (H, W, 1)).astype(np.float32)  # dither vs banding
        p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        if i % 300 == 0: print(f"{t:6.1f}s", flush=True)
    p.stdin.close(); p.wait()
    print("done", out)

if __name__ == "__main__":
    main()
