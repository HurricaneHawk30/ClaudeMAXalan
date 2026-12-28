"""Edit decision list for video36 "10 Deadliest Mountains on Earth".
Built like video35: stills from src/<place>/ (minus rejects.txt) fill each section. Main device "ALTIMETER + DANGER
SCALE" (altimeter.py): on the right a mountain outline grows under a feet counter next to a 0-30,000 ft scale with grey
ticks of the mountains already shown; an amber KILLER line; a death counter (Alps / USA) or a bar of 40 summit flags
with one amber flag per death (Himalaya / Karakoram). All numbers come from the table in visuals_plan.md.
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

ST = [0.085, 0.10, 0.475, 0.88]                          # left half of a stereo card
B3 = [0.03, 0.03, 0.97, 0.97]                          # white scan border
CROPS = {k: ST for k in ("eig_02", "mat_02", "mat_04", "mat_05", "mat_06", "mbl_03", "mbl_07", "mtw_05", "mtw_07")}
CROPS.update({k: B3 for k in ("mtw_01", "mtw_02", "mtw_03", "mtw_04", "mtw_06", "mbl_01", "mbl_06", "mat_07", "eig_04")})
CROPS.update({"kan_03": [0.1, 0.35, 1.0, 1.0], "kan_04": [0.12, 0.12, 0.88, 0.88], "nan_02": [0.0, 0.0, 0.62, 1.0],
              "k2_01": [0.1, 0.25, 1.0, 1.0]})
INSET = set()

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
        idx = [102, 98, 104, 100, 103, 99, 101, 97][(i - 1) % 8]   # near the final view: place left, label clear of the dossier
        key = f"map_{frames}_{idx}"; FILES[key] = os.path.join("maps", frames, "%04d.jpg" % idx)
        mv = [IN(1.0, 1.10, (0.33, 0.5)), OUT(1.10, 1.0, (0.33, 0.5)), IN(1.0, 1.08, (0.33, 0.45)), OUT(1.08, 1.0, (0.33, 0.55))][i % 4]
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




S = {k: SEC[k] for k in ("mount_washington", "mont_blanc", "matterhorn", "eiger", "denali", "everest", "kangchenjunga",
                         "nanga_parbat", "k2", "annapurna", "outro")}
w = lambda ph, f: wt(ph, S[f])
SHOWN = []

def alti(folder, name, feet, tgrow, killer, tkiller, t1=None, **kw):
    nxt = list(S)[list(S).index(folder) + 1]
    overlays.append({"type": "alti", "t0": tgrow - 0.3, "t1": t1 or S[nxt] - 0.5, "name": name, "feet": feet, "tgrow": tgrow,
                     "killer": killer, "tkiller": tkiller, "marks": list(SHOWN), **kw})
    SHOWN.append([name, feet])

def note(text, t0, t1):
    overlays.append({"type": "tag", "text": text, "t0": t0, "t1": t1, "fin": 0.4, "fout": 0.3})

def P(num, name, sub, folder, badge, nxt, **kw):
    place(num, name, sub, folder, S[folder], S[nxt], badge, **kw)

# ---------------- 00_hook: Everest from orbit -> Mount Washington clouds -> Himalaya -> Nepal ----------------
t_nh, t_pk, t_one = wt("there is a peak"), wt("there is a mountain in pakistan"), wt("and at number one")
shots.append(shot("eve_02", 0.0, t_nh, IN(1.0, 1.10), 0.3, xin=0))
shots.append(shot("mtw_03", t_nh, t_pk, IN(1.0, 1.08), 0.3))
shots.append(shot("nan_01", t_pk, t_one, IN(1.0, 1.10), 0.3))
shots.append(shot("ann_03", t_one, S["mount_washington"], IN(1.0, 1.10), 0.3))
overlays.append({"type": "blink", "t0": 0.6, "t1": t_nh - 0.3})
overlays.append({"type": "brand", "t0": wt("far deadlier") - 0.2, "t1": S["mount_washington"] - 0.3, "fin": 0.6, "fout": 0.4})

# ---------------- sections ----------------
alti("mount_washington", "washington", 6288, w("mount washington in new", "mount_washington"), "KILLER: WIND 231 MPH",
     w("the killer here is", "mount_washington"), count=["160+ DEAD SINCE 1849", w("since 1849", "mount_washington")])
note("APRIL 12, 1934 · 231 MPH", w("on april 12", "mount_washington"), w("in february 2023", "mount_washington") - 0.2)
note("WIND CHILL −108 °F · FEB 2023", w("in february 2023", "mount_washington"), w("the weather can turn", "mount_washington"))
P("#10", "MOUNT WASHINGTON", "USA", "mount_washington", "THE WORST WEATHER ON EARTH", "mont_blanc", exclude=("mtw_03",))

alti("mont_blanc", "montblanc", 15770, w("mont blanc is the highest", "mont_blanc"), "KILLER: FALLING ROCK",
     w("the killer here is", "mont_blanc"), count=["100+ IN ONE GULLY", w("between 1990 and", "mont_blanc")])
note("~20,000 ATTEMPTS A YEAR", w("every summer around", "mont_blanc"), w("most take the", "mont_blanc"))
note("ROCKFALL PEAK: LATE MORNING – AFTERNOON", w("most fall between", "mont_blanc"), w("the numbers back", "mont_blanc"))
note("HUT BOOKING REQUIRED · SINCE 2019", w("since 2019 climbers", "mont_blanc"), S["matterhorn"] - 0.6)
P("#9", "MONT BLANC", "FRANCE AND ITALY", "mont_blanc", "THE CORRIDOR OF DEATH", "matterhorn")

alti("matterhorn", "matterhorn", 14692, w("with its sharp pyramid", "matterhorn"), "KILLER: THE WAY DOWN",
     w("the killer is the descent", "matterhorn"), count=["500+ DEAD SINCE 1865", w("the killer is the descent", "matterhorn") + 1.6])
note("JULY 14, 1865 · 7 CLIMBED · 3 CAME HOME", w("on july 14", "matterhorn"), w("since then more than", "matterhorn"))
note("JULY 2003 · ~90 FLOWN OFF", w("in july 2003", "matterhorn"), S["eiger"] - 0.6)
P("#8", "THE MATTERHORN", "SWITZERLAND AND ITALY", "matterhorn", "THE FIRST CLIMB ENDED IN TRAGEDY", "eiger")

alti("eiger", "eiger", 5900, w("above the village of", "eiger"), "KILLER: THE MURDER WALL",
     w("the killer here is", "eiger"), sub="THE NORTH FACE ALONE", count=["70+ DEAD", w("in all more than 70", "eiger")])
note("NORDWAND · NORTH FACE", w("in german north face", "eiger"), w("climbers changed one", "eiger") + 0.8)
note("MORDWAND · MURDER WALL", w("climbers changed one", "eiger") + 0.9, w("the killer here is", "eiger") - 0.2)
note("1936 · 4 CLIMBERS LOST", w("in july 1936", "eiger"), w("in july 1938", "eiger") - 0.2)
note("1938 · FIRST ASCENT OF THE FACE", w("in july 1938", "eiger"), w("in all more than 70", "eiger"))
P("#7", "THE EIGER NORTH FACE", "SWITZERLAND", "eiger", "THE MURDER WALL", "denali")

alti("denali", "denali", 20310, w("denali in alaska is", "denali"), "KILLER: COLD + THIN AIR",
     w("the killer here is", "denali"), sub="~18,000 FT FROM BASE TO SUMMIT", count=["130+ DEAD", w("in all more than 130", "denali")])
note("THINNER AIR NEAR THE POLES", w("near the poles", "denali"), w("storms blow in", "denali") - 0.2)
note("DOWN TO −40°", w("storms blow in", "denali"), w("in july 1967", "denali") - 0.2)
note("JULY 1967 · 12 CLIMBERS · 7 LOST", w("in july 1967", "denali"), w("in all more than 130", "denali"))
P("#6", "DENALI", "USA", "denali", "COLD AT THE TOP OF THE WORLD", "everest")

alti("everest", "everest", 29032, w("at about 29", "everest"),
     "KILLER: THE DEATH ZONE", w("high up lies what", "everest"),
     danger={"t": w("there have been more than", "everest"), "per": 40, "label": "13,000+ SUMMITS · ~1 DEATH PER 40"},
     count=["330+ DEAD", w("more than 330", "everest")])
note("ABOVE ~26,000 FT · ~1/3 OF THE OXYGEN", w("near the summit each", "everest"), w("on the nepal side", "everest") - 0.2)
note("2014 · KHUMBU ICEFALL · 16 LOST", w("in 2014 an avalanche", "everest"), w("so why is everest", "everest") - 0.2)
P("#5", "MOUNT EVEREST", "NEPAL AND CHINA", "everest", "THE HIGHEST — BUT NOT THE DEADLIEST", "kangchenjunga", exclude=("eve_01",))

alti("kangchenjunga", "kangchenjunga", 28169, w("kanchanjunga is the third", "kangchenjunga"), "KILLER: AVALANCHES + WEATHER",
     w("the killers here are", "kangchenjunga"),
     danger={"t": w("even today roughly", "kangchenjunga"), "per": 11.5, "label": "~1 DEATH PER 10–13 SUMMITS"})
note("FIVE TREASURES OF THE GREAT SNOW", w("its name is usually", "kangchenjunga"), w("the killers here are", "kangchenjunga") - 0.2)
note("1905 · AVALANCHE · 4 LOST", w("the first serious attempt", "kangchenjunga"), w("even today roughly", "kangchenjunga") - 0.2)
note("1955 · STOPPED A FEW STEPS SHORT", w("in 1955 a british", "kangchenjunga"), S["nanga_parbat"] - 0.6)
P("#4", "KANGCHENJUNGA", "NEPAL AND INDIA", "kangchenjunga", "THE SUMMIT LEFT UNTOUCHED", "nanga_parbat")

alti("nanga_parbat", "nangaparbat", 26660, w("nangaparbat stands at", "nanga_parbat"), "KILLER MOUNTAIN",
     w("climbers call it the", "nanga_parbat"), sub="RUPAL FACE ~15,000 FT",
     count=["31 DEAD BEFORE THE FIRST SUMMIT", w("by the time anyone", "nanga_parbat")],
     danger={"t": w("about one climber died", "nanga_parbat"), "per": 5, "label": "~1 DEATH PER 5 SUMMITS · TO 2012"})
note("1934 · 10 LOST · 1937 · 16 LOST", w("in 1934 a german", "nanga_parbat"), w("by the time anyone", "nanga_parbat") - 0.2)
P("#3", "NANGA PARBAT", "PAKISTAN", "nanga_parbat", "THE KILLER MOUNTAIN", "k2")

alti("k2", "k2", 28251, w("k2 is the second highest", "k2"), "KILLER: THE BOTTLENECK", w("the killer here is", "k2"),
     danger={"t": w("for decades roughly one", "k2"), "per": 4, "label": "FOR DECADES · ~1 DEATH PER 4 SUMMITS",
             "t2": w("today it is closer", "k2") + 0.6, "per2": 10, "label2": "TODAY · ~1 DEATH PER 10 SUMMITS"})
note("2008 · 11 LIVES IN ABOUT TWO DAYS", w("in 2008 falling ice", "k2"), w("for decades roughly one", "k2") - 0.2)
note("FIRST WINTER ASCENT · JAN 16, 2021", w("then on january 16", "k2"), S["annapurna"] - 0.6)
P("#2", "K2", "PAKISTAN AND CHINA", "k2", "THE SAVAGE MOUNTAIN", "annapurna")

alti("annapurna", "annapurna", 26545, w("main summit in central", "annapurna"), "KILLER: AVALANCHES", w("the killer here is", "annapurna"),
     t1=S["outro"] + 3.0,
     danger={"t": w("roughly one death for every three", "annapurna"), "per": 3, "label": "2012 · ~1 DEATH PER 3 SUMMITS",
             "t2": w("about one for every seven", "annapurna"), "per2": 7.5, "label2": "2025 · ~1 DEATH PER 7–8 SUMMITS"},
     compare={"t": w("that is still more than", "annapurna"), "per": 40, "label": "EVEREST · ~1 PER 40", "tag": "5× EVEREST"})
note("1950 · FIRST 8,000 M PEAK CLIMBED", w("but in 1950", "annapurna"), w("the killer here is", "annapurna") - 0.2)
note("2012 · 191 SUMMITS", w("by 2012 only", "annapurna"), w("by early 2025", "annapurna") - 0.2)
note("2025 · 75 DEATHS · ~560 SUMMITS", w("by early 2025", "annapurna"), S["outro"] - 0.6)
P("#1", "ANNAPURNA", "NEPAL", "annapurna", "1 DEATH FOR EVERY 3 SUMMITS", "outro", exclude=("ann_03",))

# ---------------- 11_outro ----------------
OUTRO = "eve_01"
shots.append(shot(OUTRO, S["outro"], DURATION, IN(1.06, 1.0), xout=0, inset=False))
overlays.append({"type": "endcard", "t0": S["outro"] + 3.5, "t1": DURATION, "fin": 1.2, "fout": 0.6})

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
