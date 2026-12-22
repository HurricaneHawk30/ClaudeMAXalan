"""Edit decision list for video30 "10 Countries That Shouldn't Exist".
Built like video29: stills from src/<place>/ (minus rejects.txt) fill each section. Main device "passport stamp"
(passport.py): a blank passport page slides up, the amber stamp lands on the founding words, a grey line says
NOT RECOGNISED AS A COUNTRY, then the page waits in the top-right corner. Times come from work/words_full.json and
voice/timings.txt, so the EDL follows the voice after any rebuild.
python edl_build.py > edl.json      (fails if a still repeats within MIN_GAP seconds or a file is missing)
"""
import json, os, sys, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
MIN_GAP = 120.0
TIM = [l.split() for l in open(os.path.join(HERE, "..", "voice", "timings.txt")) if l[:2].isdigit()]
SEC = {l[0][3:]: (lambda m: int(m[0]) * 60 + float(m[1]))(l[1].split(":")) for l in TIM}
DURATION = float(open(os.path.join(HERE, "..", "voice", "timings.txt")).read().split("(")[-1].split("s)")[0])
WORDS = json.load(open(os.path.join(HERE, "work", "words_full.json")))
def wt(phrase, after=0.0):
    """start time of the first occurrence of phrase (lower case, no punctuation) after a time"""
    ws = phrase.lower().split(); norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    for i in range(len(WORDS) - len(ws) + 1):
        if WORDS[i][0] >= after and all(norm(WORDS[i + j][2]) == norm(w) for j, w in enumerate(ws)): return WORDS[i][0]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")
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

CROPS = {"con_01": [0.0, 0.0, 0.93, 1.0], "con_04": [0.05, 0.0, 0.95, 1.0], "con_05": [0.03, 0.0, 0.97, 1.0],
         "con_06": [0.04, 0.02, 0.96, 0.98], "con_07": [0.04, 0.0, 0.97, 1.0], "mal_06": [0.03, 0.0, 1.0, 0.96],
         "mal_07": [0.12, 0.1, 0.93, 0.92], "mol_01": [0.03, 0.02, 0.97, 0.98],
         **{f"uzu_0{i}": [0.03, 0.03, 0.97, 0.97] for i in range(1, 6)}}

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
        idx = [88, 96, 72, 100, 80, 92, 64, 84, 102, 76, 58, 90, 68, 98, 78, 94, 62, 86, 74, 82][(i - 1) % 20]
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




S = {k: SEC[k] for k in ("molossia", "seborga", "uzupis", "liberland", "conch_republic", "hutt_river", "minerva",
                         "rose_island", "sealand", "order_of_malta", "outro")}

def stamp(lines, t_stamp, t_end, grey="NOT RECOGNISED AS A COUNTRY", rot=-3.0, **kw):
    t0 = t_stamp - 1.3
    overlays.append({"type": "passport", "lines": list(lines), "grey": grey, "t0": t0, "t1": t_end, "stamp": 1.3,
                     "hold": 4.6, "rot": rot, **kw})

# ---------------- 00_hook: blank page -> roadblock bridge -> reef -> sea fort -> Malta -> LAND: 0 KM² ----------------
HOOK = [("conch_republic", "con_01", 0.0), ("conch_republic", "con_05", 6.6), ("MAP", "frames_minerva", wt("one was built")),
        ("MAP", "frames_sealand", wt("one is a wartime")), ("order_of_malta", "mal_02", wt("and at number one")),
        ("order_of_malta", "mal_06", wt("but no land"))]
cuts = [c for _, _, c in HOOK] + [S["molossia"]]
hook_keys = []
for i, (f, k, c) in enumerate(HOOK):
    if f == "MAP": shots.append({"frames": f"maps/{k}", "t0": cuts[i], "t1": cuts[i + 1], "f0": 70, "xin": 0.3, "xout": 0.3})
    else:
        hook_keys.append(k); shots.append(shot(k, cuts[i], cuts[i + 1], IN(1.0, 1.10), 0.3, **({"xin": 0} if i == 0 else {})))
overlays.append({"type": "passport", "lines": ["NOT A COUNTRY"], "grey": "", "t0": 1.0, "t1": 6.4, "stamp": 1.6,
                 "corner": False, "rot": -3.5})
overlays.append({"type": "passport", "lines": ["LAND: 0 KM²"], "grey": "SOVEREIGN ENTITY · NO TERRITORY",
                 "t0": wt("and at number one") + 0.4, "t1": wt("but no land") + 1.6, "stamp": 2.2, "corner": False, "rot": 2.5})
overlays.append({"type": "brand", "t0": wt("but no land") + 1.7, "t1": S["molossia"] - 0.3, "fin": 0.6, "fout": 0.4})
hx = lambda f: [k for k in hook_keys if k in keys_of(f)]

def P(num, name, sub, folder, badge, lines, t_stamp, nxt, **kw):
    stamp(lines, t_stamp, S[nxt] - 0.8, **kw)
    place(num, name, sub, folder, S[folder], S[nxt], badge, exclude=())

P("#10", "MOLOSSIA", "USA", "molossia", "AT WAR WITH EAST GERMANY", ["MOLOSSIA", "SINCE 1977 · POP. ~30", "A FEW ACRES"],
  wt("began in", S["molossia"]), "seborga")
P("#9", "SEBORGA", "ITALY", "seborga", "A VILLAGE WITH A PRINCESS", ["SEBORGA", "CLAIM 1963 · POP. ~300", "14 KM²"],
  wt("announced", S["seborga"]), "uzupis", rot=2.5)
P("#8", "UŽUPIS", "LITHUANIA", "uzupis", "A DOG IS A DOG", ["UŽUPIS", "1 APRIL 1997 · POP. ~7,000", "0.6 KM²"],
  wt("declared itself", S["uzupis"]), "liberland", rot=-2.0)
P("#7", "LIBERLAND", "ON THE DANUBE", "liberland", "CLAIMED BY NO ONE", ["LIBERLAND", "CLAIMED 2015 · POP. 0", "~7 KM²"],
  wt("and declared", S["liberland"]), "conch_republic", rot=3.0)
P("#6", "CONCH REPUBLIC", "USA", "conch_republic", "A ONE-MINUTE WAR", ["CONCH REPUBLIC", "23 APRIL 1982", "WAR: ~1 MIN"],
  wt("announced that", S["conch_republic"]), "hutt_river", rot=-3.0)
t_hutt = wt("he declared his farm", S["hutt_river"])
P("#5", "HUTT RIVER", "AUSTRALIA", "hutt_river", "SECEDED OVER WHEAT", ["HUTT RIVER", "1970–2020", "~75 KM²"],
  t_hutt, "minerva", rot=2.5, cross="2020", cross_at=wt("was dissolved", S["hutt_river"]) - (t_hutt - 1.3))
P("#4", "MINERVA", "PACIFIC OCEAN", "minerva", "A COUNTRY MADE OF SAND", ["MINERVA", "1972 · POP. 0", "REEF UNDER WATER"],
  wt("declared its independence", S["minerva"]), "rose_island", rot=-2.5)
P("#3", "ROSE ISLAND", "ITALY", "rose_island", "SUNK BY A STORM", ["ROSE ISLAND", "1968–1969", "~400 M²"],
  wt("rosa declared", S["rose_island"]), "sealand", rot=3.0)
P("#2", "SEALAND", "ENGLAND", "sealand", "A FORT WITH A PRINCE", ["SEALAND", "1967 · POP. 1", "0.0004 KM²"],
  wt("he declared it", S["sealand"]), "order_of_malta", rot=-3.0)
P("#1", "ORDER OF MALTA", "ROME", "order_of_malta", "NO LAND AT ALL", ["ORDER OF MALTA", "SINCE ~1099", "LAND: 0 KM²"],
  wt("sovereign entity", S["order_of_malta"] + 20), "outro", rot=2.0, grey="SOVEREIGN ENTITY · NO TERRITORY")

# ---------------- 11_outro: the Western Australian coast and the open sea ----------------
outro = "hut_02" if "hut_02" in FILES else (hook_keys[-1] if hook_keys else None)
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
