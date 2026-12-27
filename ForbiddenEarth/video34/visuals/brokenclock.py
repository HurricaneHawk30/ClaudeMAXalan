"""video34 main device "BROKEN CLOCKS" (imported by render.py).

clocks: a thin strip in the upper third with two flat white dials: the reference on the left, the clock of the place
on the right. Each dial follows keyframes [(t, hours)] (clock time in hours, eased over 0.6 s between keys), so a dial
can jump, slip by 15 or 45 minutes or move only half a step. Extras for the right side:
  kind "split"    - at `tsplit` the right dial splits in two (labels split_labels, times split_hours), then "??" over 9:00
  kind "spin"     - from `tspin` the right hand runs through 24 hours in 3 s, then settles (label after: spin_label)
  kind "calendar" - tear-off calendar sheets `pages`; at each time in `flips` the next sheet shows; the sheet at
                    `tear` is ripped off and flies away
  kind "bar"      - a month strip `months` with a dark band (band = [i0, i1] as fractional month indices, from `tband`)
                    and optional amber band `band2` and a dot label `dot` = [pos, text] from `tdot`
chips: [(t, text)] - a small chip under the right dial (a calendar year flip, a "400 VISITORS MAX" note)
At `tamber` the strip collapses into one amber line `amber` that holds until t1.
dials3: the hook - three dials appear one by one; one bends, one splits, one cracks.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import render as R

W, H = R.W, R.H
A = (242, 169, 59)
WH = (246, 246, 242)
GR = (150, 156, 160)
DK = (10, 12, 16)
sm = R.smooth
F = lambda n, s: R.font(n, s)

def _tw(d, txt, fnt, tr): return sum(d.textlength(c, font=fnt) for c in txt) + tr * len(txt)

def _ctext(d, cx, y, txt, fnt, col, tr=3):
    R.draw_tracked(d, (cx - _tw(d, txt, fnt, tr) / 2, y), txt, fnt, col, tr)

def _key(keys, t):
    """eased value of keyframes [(t, v)] at time t"""
    v = keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t >= tb: v = vb; continue
        if t > tb - 0.6: v = va + (vb - va) * sm((t - (tb - 0.6)) / 0.6)
        break
    return v

def _hm(h):
    h = h % 24; m = int(round(h * 60)) % 1440
    return f"{m // 60:02d}:{m % 60:02d}"

def dial(d, cx, cy, r, hours, a, col=WH, ring=None, crack=0.0, squash=1.0, bend=0.0):
    al = int(255 * a)
    if al <= 2: return
    rc = (ring or col) + (al,)
    d.ellipse([cx - r, cy - r * squash, cx + r, cy + r * squash], outline=rc, width=4)
    for k in range(12):
        ang = k * math.pi / 6; r0 = r * (0.80 if k % 3 else 0.70)
        d.line([cx + r0 * math.sin(ang), cy - r0 * math.cos(ang) * squash,
                cx + r * 0.92 * math.sin(ang), cy - r * 0.92 * math.cos(ang) * squash], fill=col + (al,), width=3 if k % 3 else 5)
    hh = (hours % 12) / 12 * 2 * math.pi; mm = (hours % 1) * 2 * math.pi
    for ang, ln, wd in ((hh, 0.50, 7), (mm, 0.78, 4)):
        if bend:                                         # a bent hand: drawn as a curve
            pts = []
            for j in range(9):
                f = j / 8; a2 = ang + bend * f * f
                pts.append((cx + r * ln * f * math.sin(a2), cy - r * ln * f * math.cos(a2) * squash))
            d.line(pts, fill=col + (al,), width=wd, joint="curve")
        else:
            d.line([cx, cy, cx + r * ln * math.sin(ang), cy - r * ln * math.cos(ang) * squash], fill=col + (al,), width=wd)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=A + (al,))
    if crack > 0:                                        # a zigzag crack across the face
        pts = [(cx - r * 0.95, cy - r * 0.25)]
        for j in range(1, 7): pts.append((cx - r * 0.95 + r * 1.9 * j / 6, cy - r * 0.25 + (r * 0.22 if j % 2 else -r * 0.05) + r * 0.08 * j))
        n = max(2, int(len(pts) * min(1, crack)))
        d.line(pts[:n], fill=A + (al,), width=4)


def _strip(d, a):
    x0, x1, y0, y1 = W / 2 - 470, W / 2 + 470, 46, 316
    d.rounded_rectangle([x0, y0, x1, y1], 18, fill=DK + (int(196 * a),))
    return y0, y1


def clocks_frame(out, o, t):
    t0, t1, tam = o["t0"], o["t1"], o["tamber"]
    a = sm((t - t0) / 0.5) * (1 - sm((t - (t1 - 0.4)) / 0.4))
    if a <= 0: return out
    ks = sm((t - tam) / 0.5)                              # strip -> amber line
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fl = F("Inter-Bold.ttf", 20); ft = F("Oswald-Bold.ttf", 40)
    sa = a * (1 - ks)
    if sa > 0.01:
        sq = 1 - 0.85 * ks
        y0, y1 = _strip(d, sa)
        cy, r = 150, 76; lx, rx = W / 2 - 250, W / 2 + 250
        # left dial
        lh = _key(o["left_keys"], t)
        dial(d, lx, cy, r, lh, sa, squash=sq)
        _ctext(d, lx, cy + r + 10, o["left"], fl, GR + (int(255 * sa),), 4)
        _ctext(d, lx, cy + r + 34, _hm(lh), F("Oswald-Bold.ttf", 30), WH + (int(255 * sa),), 2)
        kind = o.get("kind", "clock")
        rlabel = o["right"]
        if kind in ("clock", "split", "spin"):
            rh = _key(o["right_keys"], t)
            if kind == "spin" and t >= o["tspin"]:
                k = min(1.0, (t - o["tspin"]) / 3.0); rh += 24 * sm(k)
                if k >= 1: rlabel = o.get("spin_label", rlabel)
            if kind == "split" and t >= o["tsplit"]:
                k = sm((t - o["tsplit"]) / 0.8)
                for sgn, lab, hrs in zip((-1, 1), o["split_labels"], o["split_hours"]):
                    x = rx + sgn * 120 * k
                    dial(d, x, cy, r * (1 - 0.25 * k), hrs, sa, squash=sq)
                    _ctext(d, x, cy + r + 10, lab, fl, (A if sgn < 0 else GR) + (int(255 * sa * k),), 3)
                    _ctext(d, x, cy + r + 34, _hm(hrs), F("Oswald-Bold.ttf", 30), WH + (int(255 * sa * k),), 2)
                if o.get("tq") and t >= o["tq"]:
                    kq = sm((t - o["tq"]) / 0.4); fq = F("Oswald-Bold.ttf", 60)
                    for sgn in (-1, 1): _ctext(d, rx + sgn * 120, cy - r - 4, "?", fq, A + (int(255 * sa * kq),), 0)
            else:
                dial(d, rx, cy, r, rh, sa, ring=A, squash=sq)
                _ctext(d, rx, cy + r + 10, rlabel, fl, A + (int(255 * sa),), 4)
                _ctext(d, rx, cy + r + 34, _hm(rh), F("Oswald-Bold.ttf", 30), WH + (int(255 * sa),), 2)
        elif kind == "calendar":
            pages, flips = o["pages"], o["flips"]
            i = sum(1 for f in flips if t >= f)
            def sheet(x, y, txt, al, rot=0.0):
                im = Image.new("RGBA", (190, 190), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
                g.rounded_rectangle([5, 5, 185, 185], 10, fill=(240, 236, 226, int(255 * al)))
                g.rectangle([5, 5, 185, 50], fill=A + (int(255 * al),))
                parts = txt.split(" ", 1)
                fs = F("Oswald-Bold.ttf", 30); fb = F("Oswald-Bold.ttf", 84 if len(parts[-1]) <= 3 else 52)
                g.text((95, 28), parts[0], font=fs, fill=DK + (int(255 * al),), anchor="mm")
                g.text((95, 118), parts[-1], font=fb, fill=DK + (int(255 * al),), anchor="mm")
                if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
                lay.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
            cur = pages[min(i, len(pages) - 1)]
            tear = o.get("tear")
            if i + 1 < len(pages) and i < len(flips):            # next sheet waits underneath
                pass
            sheet(rx, cy + 20, cur, sa)
            if tear is not None and i > tear and t < flips[tear] + 2.2:   # the torn sheet flies off
                k = (t - flips[tear]) / 2.2
                sheet(rx + 520 * k * k, cy + 20 - 160 * k + 420 * k * k, pages[tear], sa * (1 - k), rot=-200 * k)
        elif kind == "bar":
            months = o["months"]; bx0, bx1, by = W / 2 - 40, W / 2 + 420, cy + 10
            n = len(months); px = lambda i: bx0 + (bx1 - bx0) * i / (n - 1)
            fm = F("Inter-Bold.ttf", 18)
            d.line([bx0, by, bx1, by], fill=GR + (int(160 * sa),), width=3)
            for i, m in enumerate(months):
                d.line([px(i), by - 8, px(i), by + 8], fill=GR + (int(220 * sa),), width=2)
                _ctext(d, px(i), by + 18, m, fm, GR + (int(255 * sa),), 1)
            if o.get("band") and t >= o["tband"]:
                k = sm((t - o["tband"]) / 1.2); i0, i1 = o["band"]
                d.rectangle([px(i0), by - 26, px(i0) + (px(i1) - px(i0)) * k, by - 4], fill=(40, 46, 60, int(255 * sa)), outline=WH + (int(200 * sa),), width=2)
                if o.get("band_label"): _ctext(d, (px(i0) + px(i1)) / 2, by - 62, o["band_label"], fm, WH + (int(255 * sa * k),), 2)
            if o.get("band2") and t >= o["tband2"]:
                k = sm((t - o["tband2"]) / 1.2); i0, i1 = o["band2"]
                d.rectangle([px(i0), by - 26, px(i0) + (px(i1) - px(i0)) * k, by - 4], fill=A + (int(220 * sa),))
                if o.get("band2_label"): _ctext(d, (px(i0) + px(i1)) / 2, by - 62, o["band2_label"], fm, A + (int(255 * sa * k),), 2)
            if o.get("dot") and t >= o["tdot"]:
                k = sm((t - o["tdot"]) / 0.4); p, lab = o["dot"]; x = px(p)
                rr = 10 + 6 * math.sin(t * 5) * k
                d.ellipse([x - rr, by - rr, x + rr, by + rr], fill=A + (int(255 * sa * k),))
                _ctext(d, x, by - 66, lab, F("Oswald-Bold.ttf", 30), A + (int(255 * sa * k),), 2)
            _ctext(d, (bx0 + bx1) / 2, y1 - 40, rlabel, fl, A + (int(255 * sa),), 4)
        # chips under the strip
        for i, (tc, txt) in enumerate(o.get("chips", [])):
            nxt = o["chips"][i + 1][0] if i + 1 < len(o["chips"]) else 1e9
            if tc <= t < nxt:
                k = sm((t - tc) / 0.35); fc = F("Oswald-Bold.ttf", 30); tw = _tw(d, txt, fc, 3)
                x = W / 2 - tw / 2; y = y1 + 14
                d.rounded_rectangle([x - 18, y - 4, x + tw + 18, y + 46], 10, fill=DK + (int(215 * sa * k),), outline=A + (int(255 * sa * k),), width=2)
                R.draw_tracked(d, (x, y), txt, fc, A + (int(255 * sa * k),), 3)
    if ks > 0:
        ka = a * ks; fs = F("Oswald-Bold.ttf", 58); txt = o["amber"]
        tw = _tw(d, txt, fs, 4); x = (W - tw) / 2; y = 120
        d.rounded_rectangle([x - 30, y - 8, x + tw + 30, y + 80], 14, fill=DK + (int(215 * ka),), outline=A + (int(255 * ka),), width=3)
        R.draw_tracked(d, (x, y), txt, fs, A + (int(255 * ka),), 4)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)


def dials3_frame(out, o, t):
    """hook: three dials; at tb one bends, at ts one splits, at tc one cracks"""
    t0, t1 = o["t0"], o["t1"]
    a = sm((t - t0) / 0.5) * (1 - sm((t - (t1 - 0.4)) / 0.4))
    if a <= 0: return out
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    _strip(d, a)
    cy, r = 170, 82; xs = [W / 2 - 300, W / 2, W / 2 + 300]; fl = F("Inter-Bold.ttf", 22)
    for i, (x, key, lab) in enumerate(zip(xs, ("tb", "ts", "tc"), ("BENT", "SPLIT", "BROKEN"))):
        ai = a * sm((t - t0 - 0.2 * i) / 0.4); te = o[key]; k = sm((t - te) / 0.8) if t >= te else 0.0
        h = 10.2
        if i == 0: dial(d, x, cy, r, h, ai, bend=1.6 * k, squash=1 - 0.25 * k)
        elif i == 1:
            if k > 0:
                for sgn in (-1, 1):
                    im = Image.new("RGBA", (2 * r + 20, 2 * r + 20), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
                    dial(g, r + 10, r + 10, r, h + (0.75 if sgn > 0 else 0), ai)
                    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rectangle([0, 0, r + 10, 2 * r + 20] if sgn < 0 else [r + 10, 0, 2 * r + 20, 2 * r + 20], fill=255)
                    im.putalpha(Image.fromarray(np.minimum(np.asarray(im)[..., 3], np.asarray(m))))
                    lay.alpha_composite(im, (int(x - r - 10 + sgn * 26 * k), int(cy - r - 10 + sgn * 8 * k)))
            else: dial(d, x, cy, r, h, ai)
        else: dial(d, x, cy, r, h, ai, crack=k * 1.2)
        if k > 0: _ctext(d, x, cy + r + 18, lab, fl, A + (int(255 * ai * k),), 4)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)
