"""Edit decision list for video33 "10 Wonders of the World That Vanished".
Built like video32: stills from src/<place>/ (minus rejects.txt) fill each section. Main device "BUILT -> GONE"
(builtgone.py): a time scale counts from the year of building to the year the wonder vanished, the white outline
of the wonder in the corner breaks into dots, and an amber STOOD FOR ... YEARS line appears. Engravings are
artists' reconstructions and carry an ARTIST'S IMPRESSION tag. Times come from work/words_full.json and voice/timings.txt.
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

ST = [0.03, 0.07, 0.49, 0.86]                          # left half of a stereo card
CROPS = {"hook_01": [0.51, 0.08, 0.97, 0.95], "hook_02": [0.52, 0.05, 0.98, 0.95], "art_01": ST, "art_02": ST,
         "zeu_02": ST, "zeu_03": ST, "zeu_04": ST, "lig_03": ST, "por_03": [0.33, 0.28, 0.62, 1.0], "han_03": [0.30, 0.02, 0.74, 0.98]}
INSET = {"por_03", "han_03"}
IMPRESSION = {"col_01": "ARTIST'S IMPRESSION, 1770", "han_03": "ARTIST'S IMPRESSION"}

def shot(key, t0, t1, move=None, x=0.6, **kw):
    if key in CROPS: kw.setdefault("crop", CROPS[key])
    if key in INSET: kw.setdefault("inset", True)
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




S = {k: SEC[k] for k in ("porcelain_tower", "old_summer_palace", "temple_of_bel", "bamiyan", "halicarnassus",
                         "zeus_olympia", "colossus_rhodes", "lighthouse_alexandria", "temple_of_artemis",
                         "hanging_gardens", "outro")}

def tl(folder, shape, y0, y1, built, gone, stood, tgone, hold=8.5, **kw):
    overlays.append({"type": "timeline", "shape": shape, "y0": y0, "y1": y1, "built": built, "gone": gone,
                     "stood": stood, "t0": S[folder] + 7.2, "tgone": tgone, "t1": tgone + hold, **kw})

# ---------------- 00_hook: Giza -> the Colossus engraving -> Ephesus -> the Hanging Gardens ----------------
t_rest, t_statue, t_temple, t_one = wt("the rest have"), wt("one giant statue"), wt("one temple burned"), wt("and at number one")
hk = [k for k in ("hook_01", "hook_02", "hook_03") if k in FILES]
shots.append(shot(hk[0], 0.0, t_statue, IN(1.0, 1.10), 0.3, xin=0))
shots.append(shot("col_01", t_statue, t_temple, IN(1.0, 1.10), 0.3))
shots.append(shot("art_01", t_temple, t_one, IN(1.0, 1.10), 0.3))
shots.append(shot("han_03", t_one, S["porcelain_tower"], IN(1.0, 1.12), 0.3))
overlays.append({"type": "wonders", "t0": 0.4, "t1": t_statue - 0.1, "toff": t_rest + 0.2, "label": "7 WONDERS · 1 LEFT"})
overlays.append({"type": "brand", "t0": wt("it may never") - 0.2, "t1": S["porcelain_tower"] - 0.3, "fin": 0.6, "fout": 0.4})

def P(num, name, sub, folder, badge, nxt):
    place(num, name, sub, folder, S[folder], S[nxt], badge)

w = lambda ph, f: wt(ph, S[f])
tl("porcelain_tower", "pagoda", 1431, 1856, "1431", "1856", "STOOD FOR 425 YEARS", w("during the", "porcelain_tower") - 1.0)
P("#10", "PORCELAIN TOWER OF NANJING", "CHINA", "porcelain_tower", "THE TOWER OF PORCELAIN", "old_summer_palace")
tl("old_summer_palace", "pavilion", 1707, 1860, "1707", "1860", "STOOD FOR 153 YEARS", w("ordered it burned", "old_summer_palace"))
P("#9", "OLD SUMMER PALACE", "CHINA", "old_summer_palace", "BURNED FOR THREE DAYS", "temple_of_bel")
tl("temple_of_bel", "temple", 32, 2015, "AD 32", "2015", "STOOD FOR NEARLY 2,000 YEARS", w("blew it up", "temple_of_bel"))
P("#8", "TEMPLE OF BEL", "SYRIA", "temple_of_bel", "ONLY THE GATE REMAINS", "bamiyan")
tl("bamiyan", "buddha", 600, 2001, "c. AD 600", "2001", "STOOD FOR ~1,400 YEARS", w("destroyed them with", "bamiyan"))
P("#7", "BUDDHAS OF BAMIYAN", "AFGHANISTAN", "bamiyan", "TWO EMPTY NICHES", "halicarnassus")
tl("halicarnassus", "mausoleum", -350, 1494, "c.350 BC", "1494", "STOOD FOR 1,500+ YEARS", w("then a series of", "halicarnassus"), hold=11)
P("#6", "MAUSOLEUM AT HALICARNASSUS", "TURKEY", "halicarnassus", "RECYCLED INTO A CASTLE", "zeus_olympia")
tl("zeus_olympia", "zeus", -435, 475, "c.435 BC", "AD 475?", "STOOD FOR ~900 YEARS", w("burned there in", "zeus_olympia"))
P("#5", "STATUE OF ZEUS AT OLYMPIA", "GREECE", "zeus_olympia", "IVORY, GOLD AND OLIVE OIL", "colossus_rhodes")
tl("colossus_rhodes", "colossus", -280, -226, "c.280 BC", "226 BC", "STOOD FOR 54 YEARS", w("earthquake snapped it", "colossus_rhodes"),
   hold=w("it lay there", "colossus_rhodes") - w("earthquake snapped it", "colossus_rhodes") + 6.0, extra="LAY ON THE GROUND 800+ YEARS")
P("#4", "COLOSSUS OF RHODES", "GREECE", "colossus_rhodes", "STOOD JUST 54 YEARS", "lighthouse_alexandria")
tl("lighthouse_alexandria", "lighthouse", -280, 1303, "c.280 BC", "1303", "STOOD FOR ~1,600 YEARS", w("a powerful one", "lighthouse_alexandria"))
P("#3", "LIGHTHOUSE OF ALEXANDRIA", "EGYPT", "lighthouse_alexandria", "ITS STONES BUILT A FORTRESS", "temple_of_artemis")
tl("temple_of_artemis", "temple", -550, -356, "c.550 BC", "356 BC", "STOOD FOR ~200 YEARS", w("it burned down", "temple_of_artemis"))
P("#2", "TEMPLE OF ARTEMIS AT EPHESUS", "TURKEY", "temple_of_artemis", "BURNED IN ONE NIGHT", "hanging_gardens")
tl("hanging_gardens", "gardens", 0, 0, "????", "????", "STOOD FOR ??? YEARS", w("found no clear trace", "hanging_gardens"), hold=11,
   glitch=True, after="DID IT EVER EXIST?")
P("#1", "HANGING GARDENS OF BABYLON", "IRAQ", "hanging_gardens", "MAYBE IN THE WRONG CITY", "outro")

# ---------------- 11_outro: the pyramids of Giza ----------------
shots.append(shot(hk[-1], S["outro"], DURATION, IN(1.06, 1.0), xout=0, inset=False))
overlays.append({"type": "endcard", "t0": S["outro"] + 0.5, "t1": DURATION, "fin": 1.2, "fout": 0.6})
# engravings are reconstructions: tag them while they are on screen
for s_ in list(shots):
    k = os.path.splitext(os.path.basename(s_.get("src", "")))[0]
    if k in IMPRESSION: overlays.append({"type": "tag", "text": IMPRESSION[k], "t0": s_["t0"] + 0.3, "t1": s_["t1"] - 0.2, "fin": 0.4, "fout": 0.3})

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
