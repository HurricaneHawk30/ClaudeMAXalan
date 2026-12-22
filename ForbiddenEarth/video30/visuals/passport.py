"""video30 main device "passport stamp" (imported by render.py).

A blank passport page (cream paper, fine grid, no emblems) slides up from the bottom; on the founding words an amber
stamp drops onto it with a small bounce (rotated 2-4 deg, worn edges) - name, year, size lines; under it a small grey
line NOT RECOGNISED AS A COUNTRY. Then the page shrinks into the top-right corner and stays there for the section.
o: {"type": "passport", "lines": [...], "grey": "...", "stamp": s after t0, "hold": s after t0, "rot": deg,
    "cross": "2020" (optional: a date struck across the stamp at o["cross_at"]), "corner": bool}
"""
import math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R

W, H = R.W, R.H
sm = R.smooth
AMB = (214, 128, 30)
PW, PH = 900, 600


@functools.lru_cache(maxsize=2)
def page():
    L = Image.new("RGBA", (PW + 60, PH + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([36, 44, PW + 36, PH + 44], 18, fill=(0, 0, 0, 190))
    L = Image.alpha_composite(L, sh.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(L)
    d.rounded_rectangle([30, 30, PW + 30, PH + 30], 18, fill=(238, 230, 210, 255))
    for x in range(30 + 30, PW + 30, 30): d.line([x, 34, x, PH + 26], fill=(214, 204, 182, 255), width=1)
    for y in range(30 + 30, PH + 30, 30): d.line([34, y, PW + 26, y], fill=(214, 204, 182, 255), width=1)
    rng = np.random.default_rng(4)
    for _ in range(14):                                   # faint guilloche-like waves
        y0 = 30 + rng.random() * PH; a = 6 + rng.random() * 10; k = 0.01 + rng.random() * 0.02
        pts = [(x, y0 + a * math.sin(k * x + rng.random())) for x in range(36, PW + 26, 8)]
        d.line(pts, fill=(222, 208, 180, 255), width=1)
    d.rectangle([30, 30, PW + 30, 92], fill=(226, 216, 192, 255))
    R.draw_tracked(d, (60, 44), "VISAS", R.font("Oswald-Bold.ttf", 34), (150, 136, 110, 255), 10)
    R.draw_tracked(d, (PW - 140, 50), "No. 30", R.font("Inter-Bold.ttf", 24), (150, 136, 110, 255), 3)
    return L


@functools.lru_cache(maxsize=24)
def stamp(lines, grey, rot):
    f1, f2 = R.font("Oswald-Bold.ttf", 64), R.font("Oswald-Bold.ttf", 44)
    tmp = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    widths = [sum(tmp.textlength(c, font=f1 if i == 0 else f2) for c in t) + 4 * len(t) for i, t in enumerate(lines)]
    sw = int(max(widths) + 90); shh = int(64 * 1.3 + 44 * 1.35 * (len(lines) - 1) + 70)
    S = Image.new("RGBA", (sw + 40, shh + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    col = AMB + (255,)
    d.rounded_rectangle([20, 20, sw + 20, shh + 20], 16, outline=col, width=9)
    d.rounded_rectangle([34, 34, sw + 6, shh + 6], 10, outline=col, width=3)
    y = 40
    for i, t in enumerate(lines):
        f = f1 if i == 0 else f2
        R.draw_tracked(d, ((sw + 40) / 2, y), t, f, col, 4, True)
        y += 64 * 1.3 if i == 0 else 44 * 1.35
        if i == 0: d.line([60, y - 6, sw - 20, y - 6], fill=col, width=3)
    # worn ink: random holes in the alpha
    a = np.asarray(S).copy(); rng = np.random.default_rng(len("".join(lines)))
    noise = rng.random(a.shape[:2])
    blot = np.asarray(Image.fromarray((rng.random((a.shape[0] // 12 + 1, a.shape[1] // 12 + 1)) * 255).astype(np.uint8))
                      .resize((a.shape[1], a.shape[0]), Image.BILINEAR)).astype(np.float32) / 255
    keep = (noise > 0.18) & (blot > 0.22)
    a[..., 3] = (a[..., 3] * keep * (0.78 + 0.22 * blot)).astype(np.uint8)
    S = Image.fromarray(a).rotate(rot, resample=Image.BICUBIC, expand=True)
    return S


def passport_frame(out, o, t):
    t0, t1 = o["t0"], o["t1"]
    slide = sm((t - t0) / 0.6)
    st_t = t0 + o.get("stamp", 1.3)
    hold = o.get("hold", 4.2); corner = o.get("corner", True)
    u = sm((t - t0 - hold) / 0.8) if corner else 0.0
    a = sm((t - t0) / 0.25) * (1 - sm((t - (t1 - 0.45)) / 0.45))
    P = page().copy()
    if t >= st_t:
        k = sm((t - st_t) / 0.22)
        sc = 1.45 - 0.45 * k + 0.04 * math.sin(min(1.0, (t - st_t) / 0.4) * math.pi) * (k >= 1)
        S = stamp(tuple(o["lines"]), o.get("grey", ""), o.get("rot", -3.0))
        S = S.resize((max(2, int(S.width * sc)), max(2, int(S.height * sc))), Image.LANCZOS)
        if S.width > PW - 40:
            r = (PW - 40) / S.width; S = S.resize((int(S.width * r), int(S.height * r)), Image.LANCZOS)
        sa = S.getchannel("A").point(lambda v: int(v * min(1.0, k * 1.4)))
        S.putalpha(sa)
        P.alpha_composite(S, (int(30 + PW / 2 - S.width / 2), int(30 + 92 + (PH - 92 - 80) / 2 - S.height / 2)))
        ga = sm((t - st_t - 0.5) / 0.4)
        if o.get("grey") and ga > 0:
            g = Image.new("RGBA", P.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            R.draw_tracked(gd, (30 + PW / 2, PH - 32), o["grey"], R.font("Inter-Bold.ttf", 28), (112, 112, 112, int(255 * ga)), 5, True)
            P.alpha_composite(g)
        if o.get("cross") and t >= t0 + o.get("cross_at", 99):
            c = sm((t - t0 - o["cross_at"]) / 0.4)
            dd = ImageDraw.Draw(P); y = 30 + 92 + (PH - 92 - 80) / 2
            dd.line([120, y + 70, 120 + (PW - 180) * c, y - 70 * c + 70 * (1 - c) - 0], fill=(150, 40, 30, 255), width=12)
            if c > 0.6:
                R.draw_tracked(dd, (30 + PW - 150, 110), o["cross"], R.font("Oswald-Bold.ttf", 60), (150, 40, 30, 255), 4, True)
    s0 = min(1.0, W * 0.6 / P.width); s1 = 0.36
    sc = s0 + (s1 - s0) * u
    w, h = int(P.width * sc), int(P.height * sc)
    x0, y0 = (W - w) / 2, (H - h) / 2 + (1 - slide) * (H * 0.75)
    x1, y1 = W - w - 60, 50
    x, y = int(x0 + (x1 - x0) * u), int(y0 + (y1 - y0) * u)
    img = P.resize((w, h), Image.LANCZOS)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(img, (x, y), img)
    out = out * (1 - 0.35 * a * (1 - u))
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, a)
