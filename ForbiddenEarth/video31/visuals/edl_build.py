"""Edit decision list for video31 "10 Buildings in Places Nobody Should Build".
Built like video30: stills from src/<place>/ (minus rejects.txt) fill each section. Main device "altimeter + cutaway"
(altimeter.py): a ruler at the left edge counts up to the height on the height words, then a flat 2D cutaway shows
how the building stays up, drawn over the darkened map close-up. Times come from work/words_full.json and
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

CROPS = {"met_04": [0.08, 0.08, 0.48, 0.80], "met_06": [0.04, 0.06, 0.48, 0.86], "met_11": [0.06, 0.07, 0.48, 0.85],
         "met_13": [0.07, 0.06, 0.48, 0.85], "bel_01": [0.14, 0.08, 0.88, 0.85], "sum_01": [0.0, 0.42, 1.0, 0.95]}
INSET = {"met_04", "met_06", "met_11", "met_13", "sum_01"}      # stereo-card halves and the narrow strip: shown framed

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




S = {k: SEC[k] for k in ("taung_kalat", "phuktal", "mont_saint_michel", "sigiriya", "sumela", "katskhi", "meteora",
                         "bell_rock", "tigers_nest", "hanging_temple", "outro")}

def alti(t0, dur, value, zero, **kw):
    overlays.append({"type": "alti", "value": value, "zero": zero, "t0": t0, "t1": t0 + dur, **kw})

def cut(name, t0, dur, **kw):
    return (t0 - 0.2, t0 + dur, "MAP", {"type": "cutaway", "name": name, **kw})

# ---------------- 00_hook: Meteora -> the pillar on the map -> Bell Rock -> Bhutan -> the hanging temple cutaway ----------------
t_church, t_light, t_mon, t_one = wt("a church on"), wt("a lighthouse on"), wt("a monastery 900"), wt("number one a temple")
shots.append(shot("met_01", 0.0, t_church, IN(1.0, 1.10), 0.3, xin=0))
shots.append({"frames": "maps/frames_katskhi", "t0": t_church, "t1": t_light, "f0": 70, "xin": 0.3, "xout": 0.3})
shots.append(shot("bel_01", t_light, t_mon, IN(1.0, 1.10), 0.3))
shots.append(shot("tig_01", t_mon, t_one, IN(1.0, 1.10), 0.3))
shots.append({"frames": "maps/frames_hanging_temple", "t0": t_one, "t1": S["taung_kalat"], "f0": 104, "xin": 0.3, "xout": 0.6})
overlays.append({"type": "cutaway", "name": "hanging_temple", "t0": t_one + 0.1, "t1": wt("up by beams") + 1.4, "pmin": 0.3, "pmax": 0.8})
alti(t_church + 0.2, 2.9, 40, "VALLEY", max=46)
alti(t_mon + 0.2, 3.4, 900, "VALLEY", max=1000)
overlays.append({"type": "brand", "t0": wt("up by beams") + 1.5, "t1": S["taung_kalat"] - 0.3, "fin": 0.6, "fout": 0.4})
hook_keys = ["met_01", "bel_01", "tig_01"]

def P(num, name, sub, folder, badge, nxt, fixed):
    place(num, name, sub, folder, S[folder], S[nxt], badge, fixed=fixed)

w = lambda ph, f: wt(ph, S[f])
alti(w("it stands around", "taung_kalat"), 5.5, 170, "PLAIN", max=200)
alti(w("theres only one way", "taung_kalat"), 6.0, 777, "BASE", fmt="{:,.0f} STEPS", max=860)
P("#10", "TAUNG KALAT", "MYANMAR", "taung_kalat", "777 STEPS UP", "phuktal", [cut("taung_kalat", w("theres only one way", "taung_kalat") + 0.6, 10.5)])

alti(w("meters above sea", "phuktal") - 1.8, 5.5, 3800, "SEA LEVEL", mode="asl", fmt="{:,.0f} M ASL", max=4400)
P("#9", "PHUKTAL MONASTERY", "INDIA", "phuktal", "BUILT INTO A CAVE", "mont_saint_michel", [cut("phuktal", w("fitting each room", "phuktal"), 26.0)])

alti(w("the difference between", "mont_saint_michel"), 5.5, 14, "LOW TIDE", fmt="{:.0f} M TIDE", max=16)
alti(w("about 80 meters", "mont_saint_michel") - 0.6, 5.0, 80, "SAND", max=92)
P("#8", "MONT-SAINT-MICHEL", "FRANCE", "mont_saint_michel", "ON TOP OF THE TIDE", "sigiriya", [cut("mont_saint_michel", w("but the peak", "mont_saint_michel"), 18.5)])

alti(w("rises about 180", "sigiriya") - 0.4, 5.5, 180, "PLAIN", max=210)
P("#7", "SIGIRIYA", "SRI LANKA", "sigiriya", "A PALACE ON A ROCK", "sumela", [cut("sigiriya", w("how do you build", "sigiriya"), 24.0)])

alti(w("about 300 meters", "sumela") - 1.0, 5.5, 300, "VALLEY", max=350)
P("#6", "SUMELA MONASTERY", "TURKEY", "sumela", "THE CLIFF IS THE WALL", "katskhi",
  [cut("sumela", w("the builders used", "sumela"), 13.5, pmax=0.66), cut("sumela", w("between 2015", "sumela"), 11.0, pmin=0.66)])

alti(w("rises about 40", "katskhi") - 0.4, 5.5, 40, "VALLEY", max=46)
P("#5", "KATSKHI PILLAR", "GEORGIA", "katskhi", "40 METERS OF ROCK", "meteora",
  [cut("katskhi", w("and yet up there", "katskhi"), 11.5, pmax=0.28), cut("katskhi", w("an iron ladder", "katskhi"), 10.5, pmin=0.28)])

alti(w("stands more than", "meteora") - 0.4, 5.0, 400, "VALLEY", max=460)
P("#4", "METEORA", "GREECE", "meteora", "HAULED UP IN NETS", "bell_rock", [cut("meteora", w("for centuries the only", "meteora"), 20.5)])

alti(w("at high tide", "bell_rock"), 6.0, 35, "REEF", mode="water", water=3.7, max=40)
P("#3", "BELL ROCK LIGHTHOUSE", "SCOTLAND", "bell_rock", "BUILT BETWEEN TIDES", "tigers_nest", [cut("bell_rock", w("his men could", "bell_rock"), 17.0)])

alti(w("about 900 meters", "tigers_nest") - 0.4, 5.5, 900, "VALLEY", max=1000)
P("#2", "TIGER'S NEST", "BHUTAN", "tigers_nest", "900 METERS UP", "hanging_temple", [cut("tigers_nest", w("another legend says", "tigers_nest"), 17.0)])

alti(w("more than 50", "hanging_temple") - 0.4, 5.5, 50, "RIVER", fmt="{:.0f}+ M", max=58)
P("#1", "HANGING TEMPLE", "CHINA", "hanging_temple", "HELD BY HIDDEN BEAMS", "outro", [cut("hanging_temple", w("from below it looks", "hanging_temple"), 28.5)])

# ---------------- 11_outro: Varlaam on its rock ----------------
outro = "met_02" if "met_02" in FILES else hook_keys[0]
shots.append(shot(outro, S["outro"], DURATION, IN(1.0, 1.06), xout=0, inset=False))
overlays.append({"type": "endcard", "t0": S["outro"] + 0.5, "t1": DURATION, "fin": 1.2, "fout": 0.6})
overlays.sort(key=lambda o: o["type"] != "cutaway")   # cutaways darken the frame: draw them before rulers and plates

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
