"""Forbidden Earth compositor: stills with slow zoom/pan, unified grade, vignette, crossfades,
title cards, brand card, lower third, map frame sequences. Pipes frames to ffmpeg.

python render.py edl.json out.mp4 [--from 0 --to 92.5] [--stills t1,t2,...]
"""
import json, os, subprocess, sys, math, functools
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
