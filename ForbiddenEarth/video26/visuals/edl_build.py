"""Edit decision list for video26 "10 Lost Cities Found Underwater".
Data-driven: each place uses the stills that exist in src/<place>/ (minus rejects.txt), spread evenly over its
section; the main device ("water level") is a fixed still with the water overlay on the flooding sentence.
Times follow voice/timings.txt and work/sentences.txt.
python edl_build.py > edl.json      (fails if a still repeats within MIN_GAP seconds or a file is missing)
"""
import json, os, sys, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
MIN_GAP = 120.0
DURATION = 646.275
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
STILL = IN(1.0, 1.0)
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

shots, overlays = [], []

def seq(keys, t0, t1, frames, with_map):
    keys = list(keys)
    if with_map: keys.insert(min(len(keys), max(1, len(keys) * 2 // 3)), "MAP")
    if not keys: return []
    n = len(keys); step = (t1 - t0) / n; out = []
    for i, k in enumerate(keys):
        a, b = t0 + i * step, (t1 if i == n - 1 else t0 + (i + 1) * step)
        if k == "MAP":
            out.append({"frames": f"maps/{frames}", "t0": a, "t1": b, "f0": 104, "xin": 0.6, "xout": 0.6})
        else:
            m = max(1, round((b - a) / 7.5))             # long holds: cut to detail crops (and the map) every ~7.5 s
            for j in range(m):
                pa, pb = a + (b - a) * j / m, a + (b - a) * (j + 1) / m
                if m >= 3 and j == m // 2 and with_map is not None:
                    out.append({"frames": f"maps/{frames}", "t0": pa, "t1": pb, "f0": 104, "xin": 0.6, "xout": 0.6}); continue
                mv = DETAIL[(i + j) % len(DETAIL)] if j else (OUT(1.12, 1.0) if i == n - 1 and m == 1 else MOVES[i % len(MOVES)])
                out.append(shot(k, pa, pb, mv))
    return out

def place(num, name, sub, folder, card, nxt, water, badge, exclude=(), before=None, wkey=None):
    """water = (t0, t1, depth label, level); before = (t_split) for a before/after pair at the start of `water`."""
    frames = "frames_" + folder
    t_map, t_lower, t_end = card + 3.125, card + 6.625, nxt - 0.8
    overlays.append({"type": "badge", "text": badge, "t0": card + 0.4, "t1": t_lower - 0.1, "fin": 0.5, "fout": 0.5})
    shots.append({"card": True, "bg_map": f"maps/{frames}", "num": num, "name": name, "sub": sub,
                  "t0": card, "t1": t_map, "xin": 0.5, "xout": 0.5})
    shots.append({"frames": f"maps/{frames}", "t0": t_map, "t1": t_lower, "xin": 0.5, "xout": 0.6})
    overlays.append({"type": "lower", "num": num, "text": f"{name}, {sub}", "t0": t_lower + 0.1, "t1": t_end})
    ks = [k for k in keys_of(folder) if k not in exclude]
    if wkey in ks: ks.remove(wkey); ks.insert(0, wkey)
    w0, w1, depth, level = water
    if ks:
        wkey = ks[0]                                 # the establishing still carries the water
        rest = ks[1:]
    else:                                            # no free photo: the water rises over the map's close-up
        last_frame = sorted(os.listdir(os.path.join(HERE, "maps", frames)))[-1]
        wkey = "map_" + folder; FILES[wkey] = os.path.join("maps", frames, last_frame); rest = []
    # stills before the water / after it, proportionally to the time available
    n_before = round(len(rest) * (w0 - t_lower) / max(1e-3, (w0 - t_lower) + (nxt - w1)))
    shots.extend(seq(rest[:n_before], t_lower, w0, frames, False))
    if n_before == 0 and w0 - t_lower > 0.05:            # nothing before the water: hold the map close-up
        shots.append({"frames": f"maps/{frames}", "t0": t_lower, "t1": w0, "f0": 104, "xin": 0.6, "xout": 0.6})
    shots.append(shot(wkey, w0, w1, STILL, inset=False))
    overlays.append({"type": "water", "t0": w0, "t1": w1, "level": level, "rise": min(3.5, (w1 - w0) * 0.55), "depth": depth})
    shots.extend(seq(rest[n_before:], w1, nxt, frames, True))
    if not rest[n_before:] and not shots[-1].get("frames"):
        shots.append({"frames": f"maps/{frames}", "t0": w1, "t1": nxt, "f0": 104, "xin": 0.6, "xout": 0.6})
    return wkey

# section starts from voice/timings.txt
S = {"dunwich": 27.925, "rungholt": 91.55, "samabaj": 154.0, "port_royal": 211.425, "baiae": 268.3, "atlit_yam": 327.9,
     "pavlopetri": 386.775, "alexandria": 442.9, "heracleion": 505.15, "shicheng": 566.2, "outro": 634.4}

# ---------------- 00_hook: Dunwich -> Baiae -> Alexandria -> Qiandao lake ----------------
def last(folder):
    ks = keys_of(folder)
    return ks[-1] if len(ks) > 1 else None
hook_keys = [k for k in (last("dunwich"), last("baiae"), last("alexandria"), last("shicheng")) if k]
cuts = [0.0, 9.62, 14.96, 20.40, S["dunwich"]]
if len(hook_keys) < 4:                           # fewer distinct places with photos: spread what there is
    cuts = [S["dunwich"] * i / len(hook_keys) for i in range(len(hook_keys))] + [S["dunwich"]]
for i, k in enumerate(hook_keys):
    shots.append(shot(k, cuts[i], cuts[i + 1], IN(1.0, 1.10), 0.3, **({"xin": 0} if i == 0 else {})))
overlays.append({"type": "brand", "t0": 22.5, "t1": 26.9, "fin": 0.9, "fout": 0.5})

place("#10", "DUNWICH", "ENGLAND", "dunwich", S["dunwich"], S["rungholt"], (46.34, 53.12, "UNDER THE SEA", 0.42),
      "ENGLAND'S ATLANTIS", wkey="dun_03", exclude=[k for k in hook_keys if k.startswith("dun")])
place("#9", "RUNGHOLT", "GERMANY", "rungholt", S["rungholt"], S["samabaj"], (133.8, 146.4, "UNDER THE MUD", 0.40),
      "FOUND AFTER 660 YEARS")
place("#8", "SAMABAJ", "GUATEMALA", "samabaj", S["samabaj"], S["port_royal"], (192.48, 200.74, "-15 M", 0.40),
      "THE MAYA ISLAND")
place("#7", "PORT ROYAL", "JAMAICA", "port_royal", S["port_royal"], S["baiae"], (242.92, 253.64, "INTO THE SEA", 0.38),
      "11:43 AM", wkey="por_02")
place("#6", "BAIAE", "ITALY", "baiae", S["baiae"], S["atlit_yam"], (303.68, 316.78, "-6 M", 0.42),
      "THE PARTY TOWN THAT SANK", exclude=[])
place("#5", "ATLIT YAM", "ISRAEL", "atlit_yam", S["atlit_yam"], S["pavlopetri"], (367.54, 380.68, "-10 M", 0.40),
      "9,000 YEARS UNDER")
place("#4", "PAVLOPETRI", "GREECE", "pavlopetri", S["pavlopetri"], S["alexandria"], (433.16, 441.42, "-4 M", 0.45),
      "THE OLDEST SUNKEN TOWN")
place("#3", "ALEXANDRIA", "EGYPT", "alexandria", S["alexandria"], S["heracleion"], (478.62, 485.36, "-6 M", 0.42),
      "CLEOPATRA'S PALACE")
place("#2", "THONIS-HERACLEION", "EGYPT", "heracleion", S["heracleion"], S["shicheng"], (552.86, 559.26, "-10 M", 0.40),
      "LESS THAN 5% EXPLORED")
place("#1", "SHICHENG", "CHINA", "shicheng", S["shicheng"], S["outro"], (605.28, 612.40, "-30 M", 0.32),
      "FLOODED ON PURPOSE", exclude=[k for k in hook_keys if k.startswith("shi")])

# ---------------- 11_outro ----------------
outro = next((k for f in ("baiae", "shicheng", "alexandria") for k in reversed(keys_of(f)) if k not in hook_keys), hook_keys[-1])
shots.append(shot(outro, S["outro"], DURATION, IN(1.0, 1.06), xout=0, inset=False))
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
