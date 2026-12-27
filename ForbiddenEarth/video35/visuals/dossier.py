"""video35 main device "LEGEND / EVIDENCE dossier" (imported by render.py).

dossier: a column on the right side of the frame.
  tleg   - a cracked amber LEGEND stamp drops in with a thud (the frame shakes for a moment, amber light runs along
           the crack), with one line of the legend under it; tleg2 (optional) drops the stamp a second time
  tstill - a small grey plate STILL OBEYED: <what people still do>
  tevi   - the stamp slides aside and a clean white EVIDENCE card with a paper clip slides in with one fact
  tver   - everything collapses into one amber line VERDICT: ... that holds until t1
o: {"type": "dossier", "t0", "t1", "tleg", "tstill", "tevi", "tver", "legend", "still", "evidence", "verdict", "tleg2"?}
stamp: the bare stamp (hook), {"type": "stamp", "t0", "t1", "tleg"}
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import render as R

W, H = R.W, R.H
A = (242, 169, 59)
WH = (246, 246, 242)
GR = (160, 166, 170)
DK = (10, 12, 16)
PAPER = (238, 234, 222)
sm = R.smooth
F = lambda n, s: R.font(n, s)
X0, X1 = W - 760, W - 110                  # the dossier column
_BAND = np.clip((np.arange(W) - (X0 - 160)) / 200.0, 0, 1).astype(np.float32)
CRACK = [(0.08, 0.30), (0.26, 0.46), (0.37, 0.38), (0.52, 0.62), (0.63, 0.50), (0.78, 0.72), (0.93, 0.66)]

def _tw(d, txt, fnt, tr): return sum(d.textlength(c, font=fnt) for c in txt) + tr * len(txt)

def _wrap(d, txt, fnt, tr, maxw):
    lines, cur = [], ""
    for wd in txt.split(" "):
        t = (cur + " " + wd).strip()
        if _tw(d, t, fnt, tr) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = wd
    return lines + [cur]

_STAMP = {}
def stamp_img(glow):
    """the LEGEND stamp: a rotated double frame, cracked; glow 0..1 = how far the amber light ran along the crack"""
    key = round(glow, 2)
    if key in _STAMP: return _STAMP[key]
    w, h = 520, 190
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([6, 6, w - 6, h - 6], outline=A + (255,), width=9)
    d.rectangle([22, 22, w - 22, h - 22], outline=A + (255,), width=3)
    f = F("Oswald-Bold.ttf", 120)
    d.text((w / 2, h / 2 + 4), "LEGEND", font=f, fill=A + (255,), anchor="mm")
    pts = [(x * w, y * h) for x, y in CRACK]
    d.line(pts, fill=(0, 0, 0, 0), width=9)            # the crack cuts through the ink
    # worn ink: knock out a few speckles
    rnd = np.random.RandomState(4); a = np.asarray(im).copy()
    m = rnd.rand(h, w) < 0.035; a[m, 3] = 0
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    if glow > 0:
        n = max(2, int(len(pts) * min(1.0, glow) + 0.999))
        d.line(pts[:n], fill=(255, 214, 140, int(255 * (1 - max(0, glow - 1)))), width=4)
    im = im.rotate(-7, expand=True, resample=Image.BICUBIC)
    if len(_STAMP) > 60: _STAMP.clear()
    _STAMP[key] = im
    return im

def _drop(t, tl):
    """scale and alpha of a stamp that lands at tl+0.22"""
    k = (t - tl) / 0.22
    if k < 0: return None
    return (1.0 + 0.7 * (1 - sm(k)) if k < 1 else 1.0), sm(k * 1.4)

def shake(out, t, times):
    for tl in times:
        u = t - (tl + 0.22)
        if 0 <= u < 0.35:
            amp = 9 * (1 - u / 0.35)
            dx, dy = int(amp * math.sin(u * 90)), int(amp * 0.6 * math.cos(u * 70))
            out = np.roll(np.roll(out, dy, axis=0), dx, axis=1)
    return out

def _put_stamp(lay, t, tl, cx, cy, a, scale_extra=1.0):
    dr = _drop(t, tl)
    if not dr: return
    sc, al = dr; sc *= scale_extra
    glow = min(2.0, max(0.0, (t - tl - 0.22) / 0.5))
    im = stamp_img(glow)
    if abs(sc - 1) > 0.01: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
    al = al * a
    if al < 1:
        arr = np.asarray(im).copy(); arr[..., 3] = (arr[..., 3] * al).astype(np.uint8); im = Image.fromarray(arr)
    lay.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def dossier_frame(out, o, t):
    t0, t1 = o["t0"], o["t1"]
    a = sm((t - t0) / 0.4) * (1 - sm((t - (t1 - 0.4)) / 0.4))
    if a <= 0 or t < o["tleg"]: return out
    out = shake(out, t, [o["tleg"]] + ([o["tleg2"]] if o.get("tleg2") else []))
    # the dossier column sits on a soft dark band, so a map label underneath reads as background
    ka = a * sm((t - o["tleg"]) / 0.4)
    out = out * (1 - 0.6 * ka * _BAND[None, :, None])
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    kv = sm((t - o["tver"]) / 0.5)                        # collapse into the verdict
    ke = sm((t - o["tevi"]) / 0.6) if t >= o["tevi"] else 0.0
    ca = a * (1 - kv)
    cx = (X0 + X1) / 2
    if ca > 0.01:
        # legend stamp + line (slides up-left and dims when the evidence arrives)
        sx, sy = cx - 150 * ke, 190 - 40 * ke
        sa = ca * (1 - 0.6 * ke)
        tl = o["tleg2"] if o.get("tleg2") and t >= o["tleg2"] else o["tleg"]
        _put_stamp(lay, t, tl, sx, sy, sa, 1 - 0.35 * ke)
        fl = F("Oswald-Bold.ttf", 40)
        k = sm((t - o["tleg"] - 0.35) / 0.4)
        lines = _wrap(d, o["legend"], fl, 2, X1 - X0 - 60)
        y = 312 - 40 * ke
        if k > 0 and ke < 1:
            la = ca * k * (1 - ke)
            hgt = 52 * len(lines) + 24
            d.rounded_rectangle([X0, y, X1, y + hgt], 12, fill=DK + (int(205 * la),))
            for i, ln in enumerate(lines):
                R.draw_tracked(d, (X0 + 30, y + 12 + 52 * i), ln, fl, WH + (int(255 * la),), 2)
            y += hgt + 16
        else: y += 52 * len(lines) + 40
        # still obeyed
        if o.get("still") and t >= o["tstill"]:
            k = sm((t - o["tstill"]) / 0.4)
            fs, fb = F("Inter-Bold.ttf", 22), F("Oswald-Bold.ttf", 32)
            ys = y
            lines2 = _wrap(d, o["still"], fb, 2, X1 - X0 - 60)
            hgt = 40 + 42 * len(lines2)
            yy = ys if ke == 0 else ys + (H - 330 - hgt - ys) * ke
            d.rounded_rectangle([X0, yy, X1, yy + hgt], 10, fill=(40, 44, 50, int(220 * ca * k)))
            R.draw_tracked(d, (X0 + 30, yy + 10), "STILL OBEYED:", fs, GR + (int(255 * ca * k),), 4)
            for i, ln in enumerate(lines2):
                R.draw_tracked(d, (X0 + 30, yy + 36 + 42 * i), ln, fb, WH + (int(255 * ca * k),), 2)
        # evidence card
        if ke > 0:
            fe = F("Oswald-Bold.ttf", 48)
            lines3 = _wrap(d, o["evidence"], fe, 2, X1 - X0 - 100)
            ch = 120 + 60 * len(lines3)
            off = (1 - ke) * 820
            x0, y0 = X0 + 40 + off, 300
            card = Image.new("RGBA", (int(X1 - X0 - 40), int(ch)), (0, 0, 0, 0)); g = ImageDraw.Draw(card)
            g.rectangle([0, 0, card.width - 1, card.height - 1], fill=PAPER + (255,), outline=(120, 116, 104, 255), width=2)
            g.line([24, 66, card.width - 24, 66], fill=(160, 150, 130, 255), width=2)
            R.draw_tracked(g, (26, 14), "EVIDENCE", F("Oswald-Bold.ttf", 38), (30, 32, 36, 255), 6)
            for i, ln in enumerate(lines3):
                R.draw_tracked(g, (26, 86 + 60 * i), ln, fe, (18, 20, 24, 255), 2)
            card = card.rotate(1.5, expand=True, resample=Image.BICUBIC)
            arr = np.asarray(card).copy(); arr[..., 3] = (arr[..., 3] * ca * ke).astype(np.uint8)
            sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); sh.putalpha(Image.fromarray((arr[..., 3] * 0.5).astype(np.uint8)))
            lay.alpha_composite(sh, (int(x0 + 12), int(y0 + 16)))
            lay.alpha_composite(Image.fromarray(arr), (int(x0), int(y0)))
            # paper clip, drawn over the top edge
            px, py = int(x0 + card.width - 110), int(y0 - 34); ca_ = int(255 * ca * ke)
            clip = [(px, py + 90), (px, py + 10), (px + 14, py - 4), (px + 28, py + 10), (px + 28, py + 110), (px + 14, py + 124),
                    (px - 8, py + 110), (px - 8, py + 24)]
            d.line(clip, fill=(190, 196, 204, ca_), width=6, joint="curve")
            d.line(clip, fill=(120, 126, 134, ca_), width=2, joint="curve")
    if kv > 0:
        ka = a * kv; fv = F("Oswald-Bold.ttf", 52)
        lines = _wrap(d, o["verdict"], fv, 4, X1 - X0 - 40)
        hgt = 70 * len(lines) + 30; y = 330
        d.rounded_rectangle([X0 - 20, y, X1 + 20, y + hgt], 14, fill=DK + (int(220 * ka),), outline=A + (int(255 * ka),), width=3)
        for i, ln in enumerate(lines):
            R.draw_tracked(d, (X0 + 10, y + 16 + 70 * i), ln, fv, A + (int(255 * ka),), 4)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)


def stamp_frame(out, o, t):
    a = sm((t - o["t0"]) / 0.3) * (1 - sm((t - (o["t1"] - 0.4)) / 0.4))
    if a <= 0 or t < o["tleg"]: return out
    out = shake(out, t, [o["tleg"]])
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _put_stamp(lay, t, o["tleg"], W / 2, H / 2 - 60, a, 1.3)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)


# ---------------------------------------------------------------- props (left part of the frame, all drawn here)
PX0, PY0, PW, PH = 150, 250, 760, 520                 # the prop panel
INK = (30, 32, 36)

def _panel(d, a, fill=DK, alpha=215):
    d.rounded_rectangle([PX0, PY0, PX0 + PW, PY0 + PH], 18, fill=fill + (int(alpha * a),), outline=(90, 94, 100, int(160 * a)), width=2)

def _chair(d, cx, by, s, col):
    """a wooden chair with turned spindles, side-on front view; by = bottom of the legs"""
    L = lambda pts, w=6: d.line([(cx + x * s, by - y * s) for x, y in pts], fill=col, width=max(2, int(w * s / 2)), joint="curve")
    for x in (-60, 60):                                          # back legs/uprights
        L([(x, 0), (x, 300)], 7)
    d.rounded_rectangle([cx - 70 * s, by - 150 * s, cx + 70 * s, by - 136 * s], int(4 * s), fill=col)   # seat
    L([(-60, 300), (60, 300)], 7); L([(-60, 270), (60, 270)], 4)
    for i in range(5):                                           # turned spindles: beads along each one
        x = -40 + 20 * i; L([(x, 150), (x, 270)], 3)
        for yb in (180, 215, 245): d.ellipse([cx + (x - 4) * s, by - (yb + 4) * s, cx + (x + 4) * s, by - (yb - 4) * s], fill=col)
    L([(-60, 40), (60, 40)], 3); L([(-60, 90), (60, 90)], 3)

def prop_frame(out, o, t):
    t0, t1 = o["t0"], o["t1"]
    a = sm((t - t0) / 0.4) * (1 - sm((t - (t1 - 0.4)) / 0.4))
    if a <= 0: return out
    u = t - t0
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    k = o["kind"]
    if k == "chair":                                             # chair rises and hangs on a wall with two hooks
        _panel(d, a, (34, 30, 26))
        d.line([PX0 + 20, PY0 + 140, PX0 + PW - 20, PY0 + 140], fill=(70, 62, 52, int(255 * a)), width=3)  # dado rail
        r = sm((u - 0.6) / 2.2); by = PY0 + PH - 40 - 60 * r
        col = (170, 120, 70, int(255 * a))
        for hx in (-60, 60):
            d.line([PX0 + PW / 2 + hx * 1.3, PY0 + 40, PX0 + PW / 2 + hx * 1.3, by - 300 * 1.3], fill=(150, 150, 150, int(200 * a * r)), width=2)
        _chair(d, PX0 + PW / 2, by, 1.3, col)
        if o.get("text"):
            R.draw_tracked(d, (PX0 + 30, PY0 + PH - 52), o["text"], F("Oswald-Bold.ttf", 30), A + (int(255 * a * r),), 4)
    elif k == "parcel":                                          # brown paper parcel, REGISTERED stamp, values
        _panel(d, a)
        x0, y0, x1, y1 = PX0 + 120, PY0 + 110, PX0 + PW - 120, PY0 + PH - 110
        d.rectangle([x0, y0, x1, y1], fill=(168, 128, 84, int(255 * a)), outline=(110, 80, 50, int(255 * a)), width=3)
        d.line([(x0 + x1) / 2, y0, (x0 + x1) / 2, y1], fill=(225, 210, 180, int(255 * a)), width=8)   # string
        d.line([x0, (y0 + y1) / 2, x1, (y0 + y1) / 2], fill=(225, 210, 180, int(255 * a)), width=8)
        for i, (txt, tt) in enumerate(o.get("lines", [])):
            if t >= tt:
                kk = sm((t - tt) / 0.3)
                R.draw_tracked(d, (PX0 + 40, PY0 + 24 + 0 * i if i == 0 else PY0 + PH - 70), txt, F("Oswald-Bold.ttf", 40), WH + (int(255 * a * kk),), 3) if i < 2 else None
        if t >= o.get("tstamp", 1e9):
            ks = sm((t - o["tstamp"]) / 0.25)
            st = Image.new("RGBA", (360, 90), (0, 0, 0, 0)); g = ImageDraw.Draw(st)
            g.rectangle([3, 3, 356, 86], outline=(200, 40, 34, 255), width=6)
            g.text((180, 46), "REGISTERED", font=F("Oswald-Bold.ttf", 54), fill=(200, 40, 34, 255), anchor="mm")
            st = st.rotate(12, expand=True, resample=Image.BICUBIC)
            arr = np.asarray(st).copy(); arr[..., 3] = (arr[..., 3] * a * ks).astype(np.uint8)
            lay.alpha_composite(Image.fromarray(arr), (int(x0 + 40), int(y0 + 20)))
        for txt, tt, xy in o.get("labels", []):
            if t >= tt:
                kk = sm((t - tt) / 0.3); fx = F("Oswald-Bold.ttf", 46)
                w_ = d.textlength(txt, font=fx)
                d.rounded_rectangle([PX0 + xy[0] - 14, PY0 + xy[1] - 8, PX0 + xy[0] + w_ + 14, PY0 + xy[1] + 60], 8, fill=DK + (int(230 * a * kk),), outline=A + (int(255 * a * kk),), width=2)
                d.text((PX0 + xy[0], PY0 + xy[1]), txt, font=fx, fill=A + (int(255 * a * kk),))
    elif k == "epitaph":                                         # the four lines typed one letter at a time
        _panel(d, a, (52, 48, 42), 225)
        fe = F("Oswald-Bold.ttf", 33); lines = o["lines"]; cps = o.get("cps", 18)
        n = int(max(0, u - 0.4) * cps)
        y = PY0 + 90
        for i, ln in enumerate(lines):
            shown = ln[:max(0, n)]; n -= len(ln)
            col = A if i == len(lines) - 1 else (226, 218, 200)
            R.draw_tracked(d, (PX0 + 50, y), shown, fe, col + (int(255 * a),), 3); y += 84
    elif k == "radar":                                           # floor cross-section, GPR waves, disturbed patch
        _panel(d, a)
        gy = PY0 + 150
        d.rectangle([PX0 + 30, gy, PX0 + PW - 30, PY0 + PH - 40], fill=(70, 58, 44, int(230 * a)))
        d.rectangle([PX0 + 30, gy - 16, PX0 + PW - 30, gy], fill=(150, 146, 136, int(255 * a)))  # floor stone
        R.draw_tracked(d, (PX0 + 40, PY0 + 30), "GROUND-PENETRATING RADAR · 2016", F("Inter-Bold.ttf", 24), GR + (int(255 * a),), 3)
        sx = PX0 + 120 + (PW - 300) * sm(u / 6.0)                 # the scanner slides along the floor
        d.rounded_rectangle([sx - 40, gy - 60, sx + 40, gy - 18], 8, fill=(200, 200, 196, int(255 * a)))
        for j in range(4):
            r_ = ((u * 120 + j * 60) % 240)
            d.arc([sx - r_, gy - r_ * 0.6, sx + r_, gy + r_ * 0.9], 20, 160, fill=(120, 200, 230, int(180 * a * (1 - r_ / 240))), width=3)
        if t >= o["tpatch"]:
            kp = sm((t - o["tpatch"]) / 0.6)
            hx = PX0 + 170
            rnd = np.random.RandomState(7)
            for _ in range(90):
                px, py = hx + rnd.rand() * 150 - 75, gy + 30 + rnd.rand() * 130
                d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=A + (int(200 * a * kp),))
            d.rectangle([hx - 90, gy + 20, hx + 90, gy + 175], outline=A + (int(255 * a * kp),), width=3)
            R.draw_tracked(d, (hx - 90, gy + 190), "DISTURBED · HEAD END", F("Oswald-Bold.ttf", 30), A + (int(255 * a * kp),), 3)
            d.rectangle([hx + 110, gy + 60, PX0 + PW - 80, gy + 120], outline=(150, 140, 120, int(180 * a)), width=2)
            R.draw_tracked(d, (hx + 120, gy + 74), "SHALLOW GRAVE · NO COFFIN", F("Inter-Bold.ttf", 22), GR + (int(255 * a * kp),), 2)
    elif k == "letters":                                         # envelopes fly in and pile up at a target
        _panel(d, a)
        tx, ty = PX0 + PW - 170, PY0 + PH - 120
        d.rounded_rectangle([tx - 110, ty - 30, tx + 110, ty + 70], 12, outline=A + (int(255 * a),), width=3)
        R.draw_tracked(d, (tx - 92, ty + 76), o["target"], F("Oswald-Bold.ttf", 34), A + (int(255 * a),), 3)
        rnd = np.random.RandomState(11); n = o.get("n", 26)
        for i in range(n):
            ti = 0.4 + i * o.get("every", 0.35); kf = sm((u - ti) / 1.1)
            if kf <= 0: continue
            sx0, sy0 = PX0 + 40 + rnd.rand() * 200, PY0 + 60 + rnd.rand() * 260
            ex, ey = tx - 80 + rnd.rand() * 160, ty + 40 - (i // 5) * 9 - rnd.rand() * 10
            x, y = sx0 + (ex - sx0) * kf, sy0 + (ey - sy0) * kf - 80 * math.sin(math.pi * kf)
            env = Image.new("RGBA", (84, 54), (0, 0, 0, 0)); g = ImageDraw.Draw(env)
            g.rectangle([1, 1, 82, 52], fill=PAPER + (255,), outline=(120, 112, 96, 255), width=2)
            g.line([(1, 1), (42, 30), (82, 1)], fill=(150, 140, 120, 255), width=2)
            if o.get("stone"): g.ellipse([54, 30, 70, 44], fill=(170, 80, 50, 255))
            env = env.rotate(rnd.rand() * 50 - 25, expand=True, resample=Image.BICUBIC)
            arr = np.asarray(env).copy(); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8)
            lay.alpha_composite(Image.fromarray(arr), (int(x - 42), int(y - 27)))
        if o.get("caption"):
            R.draw_tracked(d, (PX0 + 30, PY0 + 24), o["caption"], F("Oswald-Bold.ttf", 34), WH + (int(255 * a),), 3)
    elif k == "spores":                                          # spores rise from a dark slit
        _panel(d, a, (12, 14, 12), 225)
        sy = PY0 + PH - 70
        d.rectangle([PX0 + 160, sy, PX0 + PW - 160, sy + 18], fill=(0, 0, 0, int(255 * a)))
        rnd = np.random.RandomState(3)
        for i in range(160):
            ph = rnd.rand(); sp = 0.05 + rnd.rand() * 0.07
            kf = (ph + u * sp) % 1.0
            x = PX0 + 170 + rnd.rand() * (PW - 340) + 30 * math.sin(u * 0.7 + i)
            y = sy - kf * (PH - 120)
            r_ = 2 + rnd.rand() * 4
            d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=(190, 210, 120, int(200 * a * (1 - kf))))
        R.draw_tracked(d, (PX0 + 30, PY0 + 24), o.get("caption", ""), F("Oswald-Bold.ttf", 34), (190, 210, 120, int(255 * a)), 3)
    elif k == "headline":                                        # an invented newspaper front page
        _panel(d, a, (40, 40, 40))
        x0, y0, x1, y1 = PX0 + 90, PY0 + 40, PX0 + PW - 90, PY0 + PH - 40
        d.rectangle([x0, y0, x1, y1], fill=(232, 226, 210, int(255 * a)))
        R.draw_tracked(d, (x0 + 30, y0 + 16), "THE DAILY GAZETTE · APRIL 1923", F("Inter-Bold.ttf", 22), INK + (int(255 * a),), 3)
        d.line([x0 + 20, y0 + 56, x1 - 20, y0 + 56], fill=INK + (int(255 * a),), width=3)
        kz = sm((u - 0.3) / 0.35); s = 1 + 0.4 * (1 - kz)
        fh = F("Oswald-Bold.ttf", int(150 * s))
        d.text(((x0 + x1) / 2, y0 + 170), "CURSE!", font=fh, fill=INK + (int(255 * a * kz),), anchor="mm")
        R.draw_tracked(d, (x0 + 40, y0 + 270), "THE PHARAOH'S REVENGE?", F("Oswald-Bold.ttf", 44), INK + (int(255 * a * kz),), 3)
        for i in range(5):
            d.line([x0 + 40, y0 + 350 + i * 22, x1 - 40 - (i % 2) * 120, y0 + 350 + i * 22], fill=(150, 146, 136, int(255 * a)), width=8)
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)


def years_frame(out, o, t):
    """the zero-year row: 1840 ... 1960 light up red with names, then 1980 2000 2020 green FINISHED TERM"""
    a = sm((t - o["t0"]) / 0.4) * (1 - sm((t - (o["t1"] - 0.4)) / 0.4))
    if a <= 0: return out
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    items = o["items"]                                   # [year, name, t_on, "red"|"green"]
    n = len(items); x0, x1, y = 120, W - 120, H - 290
    d.rounded_rectangle([x0 - 30, y - 30, x1 + 30, y + 120], 16, fill=DK + (int(210 * a),))
    step = (x1 - x0) / (n - 1)
    d.line([x0, y + 20, x1, y + 20], fill=(90, 94, 100, int(255 * a)), width=3)
    fy, fn = F("Oswald-Bold.ttf", 34), F("Inter-Bold.ttf", 20)
    for i, (yr, name, ton, col) in enumerate(items):
        x = x0 + i * step; k = sm((t - ton) / 0.4) if t >= ton else 0.0
        c = (220, 60, 50) if col == "red" else (90, 200, 120)
        base = (150, 154, 160)
        cc = tuple(int(base[j] + (c[j] - base[j]) * k) for j in range(3))
        d.ellipse([x - 11, y + 9, x + 11, y + 31], fill=cc + (int(255 * a),))
        d.text((x, y - 6), str(yr), font=fy, fill=cc + (int(255 * a),), anchor="mb")
        if k > 0:
            d.text((x, y + 48), name, font=fn, fill=cc + (int(255 * a * k),), anchor="mt")
    return R.over(out, np.asarray(lay).astype(np.float32) / 255, 1.0)
