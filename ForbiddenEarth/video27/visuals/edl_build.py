"""Edit decision list for video27 "10 Places Where the Ground Swallowed Everything".
Data-driven like video26: each place uses the stills in src/<place>/ (minus rejects.txt), spread over the free parts of
its section; fixed windows carry the main device ("scale of the hole": white silhouettes + depth bar over a still),
the salt-dome / mine schematics and the Peigneur lake -> funnel animation. Times follow work/sentences.txt.
python edl_build.py > edl.json      (fails if a still repeats within MIN_GAP seconds or a file is missing)
"""
import json, os, sys, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
MIN_GAP = 120.0
DURATION = 654.15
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

def shot(key, t0, t1, move=None, x=0.6, **kw):
    if portrait(key) and "inset" not in kw: kw["inset"] = True
    return {"src": FILES[key], "t0": t0, "t1": t1, "move": move or IN(), "xin": x, "xout": x, **kw}

def keys_of(folder):
    return [k for k, p in FILES.items() if p.split(os.sep)[1] == folder]

def mapshot(frames, a, b):      # long map holds replay the globe -> place zoom, short ones hold the close-up
    return {"frames": f"maps/{frames}", "t0": a, "t1": b, "f0": 0 if b - a > 8 else 104, "xin": 0.6, "xout": 0.6}

shots, overlays = [], []

def seq(keys, t0, t1, frames, with_map):
    keys = list(keys)
    if with_map: keys.insert(min(len(keys), max(1, len(keys) * 2 // 3)), "MAP")
    if not keys:
        return [mapshot(frames, t0, t1)] if t1 - t0 > 0.05 else []
    n = len(keys); step = (t1 - t0) / n; out = []
    for i, k in enumerate(keys):
        a, b = t0 + i * step, (t1 if i == n - 1 else t0 + (i + 1) * step)
        if k == "MAP":
            out.append(mapshot(frames, a, b)); continue
        m = max(1, round((b - a) / 7.5))                 # long holds: cut to detail crops (and the map) every ~7.5 s
        for j in range(m):
            pa, pb = a + (b - a) * j / m, a + (b - a) * (j + 1) / m
            if m >= 3 and j == m // 2:
                out.append(mapshot(frames, pa, pb)); continue
            mv = DETAIL[(i + j) % len(DETAIL)] if j else (OUT(1.12, 1.0) if i == n - 1 and m == 1 else MOVES[i % len(MOVES)])
            out.append(shot(k, pa, pb, mv))
    return out

def place(num, name, sub, folder, card, nxt, badge, fixed=(), exclude=(), skey=None, wkey=None):
    """fixed = [(t0, t1, what, overlay)]: what = "STILL" (the establishing still, no inset), "diag:<name>", "anim:<frames dir>";
    overlay = an overlay dict without t0/t1 (scale / tag) or None. Stills fill the rest of the section."""
    frames = "frames_" + folder
    t_map, t_lower, t_end = card + 3.125, card + 6.625, nxt - 0.8
    overlays.append({"type": "badge", "text": badge, "t0": card + 0.4, "t1": t_lower - 0.1, "fin": 0.5, "fout": 0.5})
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
        elif what.startswith("anim:"):
            shots.append({"frames": f"maps/{what[5:]}", "t0": f0, "t1": f1, "f0": 0, "xin": 0.5, "xout": 0.5})
        if ov: overlays.append({**ov, "t0": f0 + 0.2, "t1": f1})

def scale(sils=(), depth=None, stagger=0.6):
    return {"type": "scale", "sils": list(sils), "depth": depth, "stagger": stagger}

# section cards at "Number N ..." (work/sentences.txt)
S = {"xiaozhai": 28.45, "sima_humboldt": 84.55, "winter_park": 143.85, "guatemala": 201.6, "zacatepec": 259.7,
     "bayou_corne": 322.45, "berezniki": 380.9, "batagaika": 441.1, "darvaza": 500.0, "peigneur": 564.25, "outro": 642.2}

# ---------------- 00_hook: Batagaika -> Darvaza -> Berezniki -> Peigneur ----------------
def last(folder):
    ks = keys_of(folder)
    return ks[-1] if len(ks) > 1 else None
hook_keys = [k for k in (last("batagaika"), last("darvaza"), last("berezniki"), last("peigneur")) if k]
cuts = [0.0, 4.9, 10.68, 15.06, S["xiaozhai"]]
if len(hook_keys) < 4:
    cuts = [S["xiaozhai"] * i / len(hook_keys) for i in range(len(hook_keys))] + [S["xiaozhai"]]
for i, k in enumerate(hook_keys):
    shots.append(shot(k, cuts[i], cuts[i + 1], IN(1.0, 1.10), 0.3, **({"xin": 0} if i == 0 else {})))
overlays.append({"type": "brand", "t0": 22.5, "t1": 27.0, "fin": 0.9, "fout": 0.5})
hx = lambda f: [k for k in hook_keys if k in keys_of(f)]

place("#10", "XIAOZHAI TIANKENG", "CHINA", "xiaozhai", S["xiaozhai"], S["sima_humboldt"], "DEEPEST ON EARTH",
      fixed=[(35.5, 52.3, "STILL", scale([{"kind": "eiffel", "x": 0.42, "y": 0.78, "h": 350, "w": 330, "stack": 2,
                                           "label": "2 × EIFFEL TOWER"}], {"x": 0.72, "y0": 0.12, "y1": 0.78, "text": "662 M"}))])
place("#9", "SIMA HUMBOLDT", "VENEZUELA", "sima_humboldt", S["sima_humboldt"], S["winter_park"], "A FOREST INSIDE A HOLE",
      fixed=[(112.2, 122.4, "STILL", scale([{"kind": "eiffel", "x": 0.42, "y": 0.78, "h": 700, "w": 420, "label": "EIFFEL TOWER"}],
                                           {"x": 0.72, "y0": 0.12, "y1": 0.78, "text": "314 M"}))])
place("#8", "WINTER PARK", "USA", "winter_park", S["winter_park"], S["guatemala"], "IT ATE A HOUSE",
      fixed=[(166.5, 178.2, "STILL", scale([{"kind": "house", "x": 0.5, "y": 0.72, "h": 170, "w": 220, "label": "3-BEDROOM HOUSE"}]))])
place("#7", "GUATEMALA CITY", "GUATEMALA", "guatemala", S["guatemala"], S["zacatepec"], "30 STORIES DEEP",
      fixed=[(221.4, 234.5, "STILL", scale([{"kind": "tower", "x": 0.5, "y": 0.78, "h": 560, "w": 150, "label": "30 STORIES"}]))])
place("#6", "SANTA MARÍA ZACATEPEC", "MEXICO", "zacatepec", S["zacatepec"], S["bayou_corne"], "BIGGER THAN A FOOTBALL FIELD",
      fixed=[(282.6, 293.2, "STILL", scale([{"kind": "field", "x": 0.5, "y": 0.66, "h": 230, "w": 560, "label": "FOOTBALL FIELD"}]))])
place("#5", "BAYOU CORNE", "USA", "bayou_corne", S["bayou_corne"], S["berezniki"], "THE SWAMP OPENED",
      fixed=[(340.0, 348.6, "diag:salt_dome", None), (348.6, 357.0, "diag:salt_dome_collapse", None)])
place("#4", "BEREZNIKI", "RUSSIA", "berezniki", S["berezniki"], S["batagaika"], "A CITY OVER EMPTY MINES",
      fixed=[(390.4, 401.1, "diag:berezniki_mines", None)], exclude=hx("berezniki"))
place("#3", "BATAGAIKA", "RUSSIA", "batagaika", S["batagaika"], S["darvaza"], "GATEWAY TO THE UNDERWORLD",
      fixed=[(448.0, 457.0, "STILL", scale([], {"x": 0.72, "y0": 0.2, "y1": 0.8, "text": "~100 M"}))])
place("#2", "DARVAZA", "TURKMENISTAN", "darvaza", S["darvaza"], S["peigneur"], "BURNING SINCE 1971?",
      wkey=None)
place("#1", "LAKE PEIGNEUR", "USA", "peigneur", S["peigneur"], S["outro"], "GONE IN 3 HOURS",
      fixed=[(574.2, 589.6, "diag:peigneur_mine", None),
             (610.9, 620.6, "anim:frames_peigneur_drain", {"type": "tag", "text": "3 HOURS"})], exclude=hx("peigneur"))

# ---------------- 11_outro ----------------
outro = next((k for f in ("xiaozhai", "winter_park", "sima_humboldt") for k in reversed(keys_of(f)) if k not in hook_keys),
             hook_keys[-1] if hook_keys else None)
if outro:
    shots.append(shot(outro, S["outro"], DURATION, IN(1.0, 1.06), xout=0, inset=False))
else:
    shots.append(mapshot("frames_xiaozhai", S["outro"], DURATION))
overlays.append({"type": "endcard", "t0": S["outro"] + 0.5, "t1": DURATION, "fin": 1.2, "fout": 0.6})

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
