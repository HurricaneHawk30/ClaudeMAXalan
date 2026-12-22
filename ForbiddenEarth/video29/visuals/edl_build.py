"""Edit decision list for video29 "10 Places Where Physics Seems Broken".
Built like video28: stills from src/<place>/ (minus rejects.txt) fill each section. Main device "RULE / REALITY":
the rule sign is crossed out after the lower third and waits in the lower-left corner; on the answer words the REALITY
plate and a short animated scheme of the real cause run over the darkened map close-up. Times follow work/words_full.json.
python edl_build.py > edl.json      (fails if a still repeats within MIN_GAP seconds or a file is missing)
"""
import json, os, sys, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
MIN_GAP = 120.0
DURATION = 682.875
REJ = os.path.join(HERE, "rejects.txt")
SKIP = {l.split()[0] for l in open(REJ) if l.strip()} if os.path.exists(REJ) else set()
FILES = {}
for p in sorted(glob.glob(os.path.join(HERE, "src", "*", "*"))):
    k = os.path.splitext(os.path.basename(p))[0]
    if p.endswith((".jpg", ".png")) and k not in SKIP: FILES[k] = os.path.relpath(p, HERE)
IN = lambda s0=1.0, s1=1.10, c0=(0.5, 0.5), c1=None: {"s0": s0, "s1": s1, "c0": list(c0), "c1": list(c1 or c0)}
OUT = lambda s0=1.12, s1=1.0, c0=(0.5, 0.5), c1=None: {"s0": s0, "s1": s1, "c0": list(c0), "c1": list(c1 or c0)}
PAN = lambda a, b, s=1.15, y=0.5: {"s0": s, "s1": s, "c0": [a, y], "c1": [b, y]}
TILT = lambda a, b, s=1.15, x=0.5: {"s0": s, "s1": s, "c0": [x, a], "c1": [x, b]}
STILL = IN(1.0, 1.03)
DETAIL = [PAN(0.3, 0.55, 1.35, 0.45), PAN(0.7, 0.45, 1.35, 0.55), IN(1.3, 1.45, (0.5, 0.45)), TILT(0.35, 0.6, 1.35)]
MOVES = [IN(1.0, 1.10), IN(1.0, 1.08), PAN(0.35, 0.65, 1.12), IN(1.0, 1.10), TILT(0.35, 0.6, 1.1), IN(1.0, 1.08)]

def portrait(key):
    w, h = Image.open(os.path.join(HERE, FILES[key])).size
    return w / h < 1.25

CROPS = {"cen_01": [0.0, 0.0, 1.0, 0.49]}

def shot(key, t0, t1, move=None, x=0.6, **kw):
    if key in CROPS: kw.setdefault("crop", CROPS[key])
    if portrait(key) and key not in CROPS and "inset" not in kw: kw["inset"] = True
    return {"src": FILES[key], "t0": t0, "t1": t1, "move": move or IN(), "xin": x, "xout": x, **kw}

def keys_of(folder):
    return [k for k, p in FILES.items() if p.split(os.sep)[1] == folder]

def _mapshot(frames, a, b):
    return {"frames": f"maps/{frames}", "t0": a, "t1": b, "f0": 0 if b - a > 8 else 104, "xin": 0.6, "xout": 0.6}

MAPIDX = {}
def mapshot(frames, a, b):
    """Short holds show the map close-up. Long ones (towns with few free photos) are cut every ~6 s: first the
    globe -> place zoom, then slow moves over frames of that zoom at different scales (country, region, close-up)."""
    if b - a <= 8.5: return _mapshot(frames, a, b)
    n = max(2, round((b - a) / 6.0)); out = []
    for j in range(n):
        pa, pb = a + (b - a) * j / n, a + (b - a) * (j + 1) / n
        if j == 0 and frames not in MAPIDX:
            out.append({**_mapshot(frames, pa, pb), "f0": 0}); MAPIDX[frames] = 0; continue
        i = MAPIDX[frames] = MAPIDX.get(frames, 0) + 1
        idx = [88, 96, 72, 100, 80, 92, 64, 84, 102, 76][(i - 1) % 10]
        key = f"map_{frames}_{idx}"; FILES[key] = os.path.join("maps", frames, "%04d.jpg" % idx)
        mv = [IN(1.0, 1.18), PAN(0.42, 0.58, 1.2), OUT(1.2, 1.02), TILT(0.42, 0.58, 1.2)][i % 4]
        out.append({"src": FILES[key], "t0": pa, "t1": pb, "move": mv, "xin": 0.6, "xout": 0.6})
    return out

shots, overlays = [], []

def seq(keys, t0, t1, frames, with_map):
    keys = list(keys)
    if with_map: keys.insert(min(len(keys), max(1, len(keys) * 2 // 3)), "MAP")
    if not keys:
        r = mapshot(frames, t0, t1) if t1 - t0 > 0.05 else []
        return r if isinstance(r, list) else [r]
    n = len(keys); step = (t1 - t0) / n; out = []
    for i, k in enumerate(keys):
        a, b = t0 + i * step, (t1 if i == n - 1 else t0 + (i + 1) * step)
        if k == "MAP":
            r = mapshot(frames, a, b); out.extend(r if isinstance(r, list) else [r]); continue
        m = max(1, round((b - a) / 7.5))                 # long holds: cut to detail crops (and the map) every ~7.5 s
        for j in range(m):
            pa, pb = a + (b - a) * j / m, a + (b - a) * (j + 1) / m
            if m >= 3 and j == m // 2:
                out.append(_mapshot(frames, pa, pb)); continue
            mv = DETAIL[(i + j) % len(DETAIL)] if j else (OUT(1.12, 1.0) if i == n - 1 and m == 1 else MOVES[i % len(MOVES)])
            out.append(shot(k, pa, pb, mv))
    return out

def place(num, name, sub, folder, card, nxt, badge, fixed=(), exclude=(), skey=None, wkey=None):
    """fixed = [(t0, t1, what, overlay)]: what = "STILL" (the establishing still, no inset), "diag:<name>", "anim:<frames dir>";
    overlay = an overlay dict without t0/t1 (scale / tag) or None. Stills fill the rest of the section."""
    frames = "frames_" + folder
    MAPIDX[frames] = 0                                   # the zoom already plays after the card
    t_map, t_lower, t_end = card + 3.125, card + 6.625, nxt - 0.8
    if badge: overlays.append({"type": "badge", "text": badge, "t0": card + 0.4, "t1": t_lower - 0.1, "fin": 0.5, "fout": 0.5})
    shots.append({"card": True, "bg_map": f"maps/{frames}", "num": num, "name": name, "sub": sub,
                  "t0": card, "t1": t_map, "xin": 0.5, "xout": 0.5})
    shots.append({"frames": f"maps/{frames}", "t0": t_map, "t1": t_lower, "xin": 0.5, "xout": 0.6})
    overlays.append({"type": "lower", "num": num, "text": f"{name}, {sub}" if sub else name, "t0": t_lower + 0.1, "t1": t_end})
    ks = [k for k in keys_of(folder) if k not in exclude]
    if skey in ks: ks.remove(skey); ks.insert(0, skey)
    still = None
    if any(f[2] == "STILL" for f in fixed):
        if ks: still = ks.pop(0)
        else:                                            # no photo: the device goes over the map close-up
            last_frame = sorted(os.listdir(os.path.join(HERE, "maps", frames)))[-1]
            still = "map_" + folder; FILES[still] = os.path.join("maps", frames, last_frame)
    # free gaps between the fixed windows
    gaps, t = [], t_lower
    for f0, f1, what, ov in sorted(fixed):
        if f0 - t > 0.05: gaps.append((t, f0))
        t = f1
    if nxt - t > 0.05: gaps.append((t, nxt))
    total = sum(b - a for a, b in gaps); alloc, used = [], 0
    for i, (a, b) in enumerate(gaps):
        n = len(ks) - used if i == len(gaps) - 1 else min(len(ks) - used, round(len(ks) * (b - a) / total))
        alloc.append(ks[used:used + n]); used += n
    longest = max(range(len(gaps)), key=lambda i: gaps[i][1] - gaps[i][0]) if gaps else -1
    for i, (a, b) in enumerate(gaps):
        shots.extend(seq(alloc[i], a, b, frames, i == longest and len(alloc[i]) > 0))
    for f0, f1, what, ov in fixed:
        if what == "STILL": shots.append(shot(still, f0, f1, STILL, inset=False))
        elif what.startswith("diag:"):
            k = what[5:]; shots.append(shot(k, f0, f1, IN(1.0, 1.04), inset=False))
        elif what.startswith("map:"):                     # a closer map made only for the arrow
            k = "mapc_" + folder; FILES[k] = os.path.join("maps", what[4:], "0002.jpg")
            shots.append({"src": FILES[k], "t0": f0, "t1": f1, "move": STILL, "xin": 0.5, "xout": 0.5})
        elif what == "MAP":                               # move arrow over the map close-up (last zoom frame)
            shots.append({"frames": f"maps/{frames}", "t0": f0, "t1": f1, "f0": 104, "xin": 0.5, "xout": 0.5})
        elif what.startswith("anim:"):
            shots.append({"frames": f"maps/{what[5:]}", "t0": f0, "t1": f1, "f0": 0, "xin": 0.5, "xout": 0.5})
        if ov: overlays.append({**ov, "t0": f0 + 0.2, "t1": f1})



def rr(folder, rule, card, reality, r0, dur, scheme):
    """the RULE / REALITY windows of one place: [(t0, t1, what, overlay)] for place(fixed=...)"""
    overlays.append({"type": "strike", "text": rule, "t0": card + 6.75, "t1": r0 - 0.15, "fin": 0.3, "fout": 0.4})
    overlays.append({"type": "reality", "text": reality, "t0": r0, "t1": r0 + 3.4, "fin": 0.35, "fout": 0.4})
    return [(r0 - 0.2, r0 + dur, "MAP", {"type": "scheme", "name": scheme})]

S = {"magnetic_hill": 29.075, "kelso_dunes": 89.225, "brocken": 151.55, "kinder_downfall": 218.5, "cenote_angelita": 277.55,
     "morning_glory": 339.65, "eternal_flame": 403.175, "blood_falls": 465.4, "racetrack_playa": 525.725,
     "boiling_river": 594.5, "outro": 670.575}

# ---------------- 00_hook: rules crossed out -> moving rock -> Dry Valleys -> the Gulf -> playa -> the Amazon river ----------------
HOOK = [("racetrack_playa", "rac_01", 0.0), ("blood_falls", "blo_01", 7.6), ("morning_glory", "mor_02", 11.54),
        ("racetrack_playa", "rac_02", 17.42), ("boiling_river", "boi_01", 22.56)]
hook_keys = [k for f, k, _ in HOOK if k in keys_of(f)]
cuts = [c for f, k, c in HOOK if k in keys_of(f)] + [S["magnetic_hill"]]
for i, k in enumerate(hook_keys):
    shots.append(shot(k, cuts[i], cuts[i + 1], IN(1.0, 1.10), 0.3, **({"xin": 0} if i == 0 else {})))
for t0, t1, txt in ((2.2, 3.75, "WATER FLOWS DOWN"), (3.75, 5.8, "FIRE AND WATER DON'T MIX"), (5.8, 7.7, "ROCKS STAY PUT")):
    overlays.append({"type": "strike", "text": txt, "t0": t0, "t1": t1, "strike": 0.55, "corner": False, "fin": 0.2, "fout": 0.25})
overlays.append({"type": "brand", "t0": 23.4, "t1": 28.0, "fin": 0.9, "fout": 0.5})
hx = lambda f: [k for k in hook_keys if k in keys_of(f)]

def P(num, name, sub, folder, rule, reality, r0, dur, scheme, nxt, extra=(), **kw):
    place(num, name, sub, folder, S[folder], S[nxt], None, fixed=rr(folder, rule, S[folder], reality, r0, dur, scheme) + list(extra),
          exclude=hx(folder), **kw)

P("#10", "MAGNETIC HILL", "CANADA", "magnetic_hill", "GRAVITY PULLS DOWN", "HIDDEN HORIZON", 62.9, 10.5, "magnetic_hill", "kelso_dunes",
  extra=[(40.6, 47.6, "MAP", {"type": "scheme", "name": "magnetic_hill", "pmax": 0.42})])   # "rolls backwards up the hill"
P("#9", "KELSO DUNES", "USA", "kelso_dunes", "SAND IS SILENT", "GRAINS IN SYNC", 127.2, 10.0, "kelso", "brocken")
P("#8", "BROCKEN", "GERMANY", "brocken", "SHADOWS STAY SMALL", "YOUR OWN SHADOW", 190.0, 12.0, "brocken", "kinder_downfall")
P("#7", "KINDER DOWNFALL", "ENGLAND", "kinder_downfall", "WATER FLOWS DOWN", "WIND BEATS GRAVITY", 256.6, 10.0, "kinder", "cenote_angelita")
P("#6", "CENOTE ANGELITA", "MEXICO", "cenote_angelita", "NO RIVERS UNDERWATER", "TWO WATERS MEET", 307.7, 11.0, "cenote", "morning_glory")
P("#5", "MORNING GLORY", "AUSTRALIA", "morning_glory", "CLOUDS DRIFT", "A WAVE IN THE AIR", 378.3, 12.5, "morning_glory", "eternal_flame")
P("#4", "ETERNAL FLAME FALLS", "USA", "eternal_flame", "FIRE AND WATER DON'T MIX", "GAS FROM SHALE", 436.4, 13.0, "eternal_flame", "blood_falls")
P("#3", "BLOOD FALLS", "ANTARCTICA", "blood_falls", "WATER FREEZES AT ZERO", "ANCIENT SALT BRINE", 497.0, 13.0, "blood_falls", "racetrack_playa")
P("#2", "RACETRACK PLAYA", "USA", "racetrack_playa", "ROCKS DON'T WALK", "THIN ICE + WIND", 575.6, 12.0, "racetrack", "boiling_river")
P("#1", "BOILING RIVER", "PERU", "boiling_river", "RIVERS NEED VOLCANOES", "RAIN HEATED BY EARTH", 637.8, 12.0, "boiling_river", "outro")

# ---------------- 11_outro: a rock and its track on the playa ----------------
outro = "rac_01" if "rac_01" in FILES else (hook_keys[-1] if hook_keys else None)
shots.append(shot(outro, S["outro"], DURATION, IN(1.0, 1.06), xout=0, inset=False))
overlays.append({"type": "endcard", "t0": S["outro"] + 0.5, "t1": DURATION, "fin": 1.2, "fout": 0.6})

overlays.sort(key=lambda o: o["type"] != "scheme")   # schemes darken the frame: draw them before the plates

# ---------------- checks ----------------
errors, lastuse = [], {}
for s in sorted(shots, key=lambda s: s["t0"]):
    src = s.get("src") if not s.get("card") else None
    if not src: continue
    if not os.path.exists(os.path.join(HERE, src)): errors.append(f"missing {src}")
    if src in lastuse and 9.0 < s["t0"] - lastuse[src] < MIN_GAP:   # a detail cut around one map insert is intended
        errors.append(f"repeat {src}: {lastuse[src]:.1f}s -> {s['t0']:.1f}s")
    lastuse[src] = s["t1"]
for s in shots:
    if "frames" in s and not os.path.isdir(os.path.join(HERE, s["frames"])): errors.append(f"missing {s['frames']}")
ts = sorted((s["t0"], s["t1"]) for s in shots)
for (a0, a1), (b0, b1) in zip(ts, ts[1:]):
    if b0 - a1 > 0.05: errors.append(f"gap {a1:.2f}-{b0:.2f}")
    if a1 - b0 > 0.05: errors.append(f"overlap {b0:.2f}-{a1:.2f}")
if errors and "--force" not in sys.argv:
    print("\n".join(errors), file=sys.stderr); sys.exit(1)
print(json.dumps({"duration": DURATION, "audio": "../voice/full.mp3", "shots": shots, "overlays": overlays}, indent=1))
