"""Edit decision list for video37 "10 Dirtiest Cities on Earth".
Built like video36: stills from src/<place>/ (minus rejects.txt) fill each section. Main device "FILTER + WHO LIMIT"
(airfilter.py): a round air filter on the right gets dirty under a tag naming the kind of dirt, with a WHO scale (xN)
or amber fact plates under it; for Delhi, Byrnihat and Loni the scales stay stacked. Numbers from visuals_plan.md.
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
B3 = [0.03, 0.03, 0.97, 0.97]                          # white scan border
CROPS = {k: B3 for k in ("ria_01", "ria_02", "ria_04", "ria_06", "lah_03", "lah_04", "lah_05", "lah_06", "del_07")}
CROPS.update({"del_01": [0.2, 0.0, 0.47, 1.0], "por_01": [0.0, 0.05, 0.27, 0.95], "agb_03": [0.0, 0.05, 0.27, 0.95],
              "ria_03": [0.02, 0.02, 0.98, 0.98]})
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




S = {k: SEC[k] for k in ("linfen", "port_harcourt", "riachuelo", "citarum", "agbogbloshie", "dhaka", "lahore", "delhi",
                         "byrnihat", "loni", "outro")}
w = lambda ph, f: wt(ph, S[f])

def filt(folder, label, tdirty, t1=None, **kw):
    nxt = list(S)[list(S).index(folder) + 1]
    overlays.append({"type": "filt", "t0": S[folder] + 6.8, "t1": t1 or S[nxt] - 0.5, "label": label, "tdirty": tdirty, **kw})

def note(text, t0, t1):
    overlays.append({"type": "tag", "text": text, "t0": t0, "t1": t1, "fin": 0.4, "fout": 0.3})

def P(num, name, sub, folder, badge, nxt, **kw):
    place(num, name, sub, folder, S[folder], S[nxt], badge, **kw)

def notes(folder, items):
    nxt = list(S)[list(S).index(folder) + 1]
    for k, (txt, ph) in enumerate(items):
        t0 = w(ph, folder)
        t1 = w(items[k + 1][1], folder) - 0.2 if k + 1 < len(items) else S[nxt] - 0.6
        note(txt, t0, min(t1, t0 + 9.0))

# ---------------- 00_hook: haze -> smoky West Africa -> Java river -> Delhi lights ----------------
t_soot, t_riv, t_one = wt("there is a city where"), wt("there is a river"), wt("and at number one")
shots.append(shot("lin_04", 0.0, t_soot, IN(1.0, 1.10), 0.3, xin=0))
shots.append(shot("lin_05", t_soot, t_riv, IN(1.0, 1.08), 0.3))
shots.append(shot("cit_06", t_riv, t_one, IN(1.0, 1.10), 0.3))
shots.append(shot("lon_01", t_one, S["linfen"], IN(1.0, 1.10), 0.3))
overlays.append({"type": "blink", "t0": 0.6, "t1": t_soot - 0.3})
overlays.append({"type": "brand", "t0": wt("air even worse") - 0.2, "t1": S["linfen"] - 0.3, "fin": 0.6, "fout": 0.4})

# ---------------- sections ----------------
filt("linfen", "AIR", w("mines coke ovens", "linfen"), density=650,
     facts=[["WORST AIR IN CHINA", w("china's own environment", "linfen")], ["100+ TAMPERING CASES", w("investigators found", "linfen")],
            ["2018: LAST OF 169 CITIES", w("still ranked last", "linfen")]])
notes("linfen", [("2007 · ON THE WORST-POLLUTED LIST", "in 2007 it appeared"), ("FROM APRIL 2017 · MONITORS TAMPERED", "from april 2017"),
                 ("16 PEOPLE PUNISHED", "people were punished")])
P("#10", "LINFEN", "CHINA", "linfen", "WORST AIR IN CHINA · 100+ TAMPERING CASES", "port_harcourt", exclude=("lin_04", "lin_05"))

filt("port_harcourt", "SOOT", w("people woke up", "port_harcourt"), density=550, style="soot",
     facts=[["BLACK SOOT SINCE NOV 2016", w("people woke up", "port_harcourt") + 1.5], ["STILL FALLING IN 2021", w("years later in 2021", "port_harcourt")]])
notes("port_harcourt", [("\u201cTHE GARDEN CITY\u201d", "was once known"), ("2013 · TOP-10 TOXIC THREATS", "in 2013 the niger"),
                        ("ILLEGAL REFINING · GAS FLARES", "where does it come")])
P("#9", "PORT HARCOURT", "NIGERIA", "port_harcourt", "BLACK SOOT SINCE 2016", "riachuelo")

filt("riachuelo", "RIVER", w("for more than a century", "riachuelo"), density=450,
     facts=[["TOP 10 MOST POLLUTED · 2013", w("in 2013 it was", "riachuelo")], ["LEAD + MERCURY ABOVE LIMITS", w("tests found heavy", "riachuelo")]])
notes("riachuelo", [("~40 MILES LONG", "along its southern edge"), ("1993 PLAN · NEVER STARTED", "in 1993 the government"),
                    ("2008 · SUPREME COURT ORDER", "then in 2008")])
P("#8", "THE RIACHUELO", "BUENOS AIRES, ARGENTINA", "riachuelo", "ONE OF THE 10 MOST POLLUTED PLACES (2013)", "citarum")

filt("citarum", "RIVER", w("factories many of them", "citarum"), density=420, style="dye",
     facts=[["~2,000 FACTORIES", w("factories many of them", "citarum") + 1.0], ["\u201cWORLD'S DIRTIEST RIVER\u201d", w("and called the", "citarum")],
            ["2018: ~7,000 SOLDIERS", w("and sent about", "citarum")]])
notes("citarum", [("~170 MILES · 3 DAMS", "is the longest river"), ("2008 · ADB · $500 MILLION", "in 2008 the asian"),
                  ("FEB 2018 · 7-YEAR CLEANUP", "ten years later in february")])
P("#7", "THE CITARUM RIVER", "INDONESIA", "citarum", "\u201cTHE WORLD'S DIRTIEST RIVER\u201d", "agbogbloshie", exclude=("cit_06",))

filt("agbogbloshie", "E-WASTE", w("to get the copper", "agbogbloshie"), density=600,
     facts=[["~15,000 TONS A YEAR", w("one study estimated", "agbogbloshie")], ["220× SAFE DIOXINS IN ONE EGG", w("one egg held", "agbogbloshie")]])
notes("agbogbloshie", [("2019 · EGGS TESTED", "in 2019 scientists"), ("CLEARING BEGAN · JULY 2021", "in july 2021"),
                       ("2023 · CABLES STILL BURNED", "workers were still burning")])
P("#6", "AGBOGBLOSHIE", "ACCRA, GHANA", "agbogbloshie", "220× SAFE DIOXIN LEVEL IN ONE EGG", "dhaka", exclude=("agb_03",))

filt("dhaka", "AIR", w("dhaka is one of", "dhaka"), density=600, labels=[[w("most famous pollution", "dhaka"), "TANNERY WASTE"]],
     facts=[["#2 DIRTIEST CAPITAL · 2025", w("only delhi had", "dhaka")], ["~150 TANNERIES · 50 ACRES", w("in the neighborhood of", "dhaka")],
            ["8 OLYMPIC POOLS OF WASTE A DAY", w("that is more than eight", "dhaka")]])
notes("dhaka", [("UP TO 95% OF THE COUNTRY'S TANNERIES", "up to 95"), ("21,600 M³ A DAY · UNTREATED", "every day the tanneries"),
                ("2017 · MOVED TO SAVAR", "in 2017 the tanneries")])
P("#5", "DHAKA", "BANGLADESH", "dhaka", "8 OLYMPIC POOLS OF WASTE A DAY", "lahore")

filt("lahore", "AIR", w("but every autumn", "lahore"), density=700,
     facts=[["~1,900 AQI · ONE MONITOR", w("one monitor in lahore", "lahore")], ["300+ = HAZARDOUS", w("on that scale", "lahore")],
            ["2025: MOST POLLUTED COUNTRY", w("and in 2025 pakistan", "lahore")]])
notes("lahore", [("~13 MILLION PEOPLE", "second largest city"), ("NOVEMBER 2024", "in early november"),
                 ("SCHOOLS · PARKS · ZOOS SHUT", "schools were closed")])
P("#4", "LAHORE", "PAKISTAN", "lahore", "~1,900 AQI · 300+ = HAZARDOUS", "delhi")

filt("delhi", "AIR", w("delhi is home to", "delhi"), density=700, labels=[[w("another kind of dirt", "delhi"), "LANDFILL"]],
     who={"t": w("in 2025 it held", "delhi"), "mult": 16, "label": "DELHI 2025"},
     facts=[["8 YEARS IN A ROW", w("in 2025 it held", "delhi") + 2.5], ["GHAZIPUR · 213 FT · 2019", w("by 2019 the pile", "delhi")]])
notes("delhi", [("~30 MILLION PEOPLE", "delhi is home to"), ("STUBBLE FIRES · TRAFFIC · DUST", "farmers in nearby"),
                ("OPENED 1984 · FULL BY 2002", "it opened in"), ("QUTUB MINAR ~73 M · LANDFILL ~65 M", "almost as tall")])
P("#3", "DELHI", "INDIA", "delhi", "MOST POLLUTED CAPITAL · 8 YEARS IN A ROW", "byrnihat",
  fixed=[(w("by 2019 the pile", "delhi"), S["byrnihat"] - 0.8, "diag:del_04", None)], exclude=("del_04",))

filt("byrnihat", "AIR", w("then the factories arrived", "byrnihat"), density=750, stack=[["DELHI 2025", 16]],
     who={"t": w("its air was more than", "byrnihat"), "mult": 25, "label": "BYRNIHAT 2024"},
     facts=[["#1 IN 2024 · #3 IN 2025", w("but in 2025 it", "byrnihat")]])
notes("byrnihat", [("MEGHALAYA / ASSAM BORDER", "it sits on the border"), ("~80 INDUSTRIES", "since the late"),
                   ("FIGURE DISPUTED BY LOCAL OFFICIALS", "local officials disputed"), ("RESPIRATORY INFECTIONS +77%", "local health records")])
P("#2", "BYRNIHAT", "INDIA", "byrnihat", "WORLD'S MOST POLLUTED CITY, 2024", "loni")

filt("loni", "AIR", w("around 700", "loni"), density=800, stack=[["DELHI 2025", 16], ["BYRNIHAT 2024", 25]],
     who={"t": w("that is more than", "loni"), "mult": 22, "label": "LONI 2025 · #1"},
     facts=[["AVG 112.5 · WHO LIMIT 5", w("its average level", "loni")]], clean=w("but cities that once", "loni"))
notes("loni", [("LESS THAN 1 HOUR FROM DELHI", "is a fast"), ("+23% VS 2024", "almost a quarter higher"),
               ("FACTORIES · TRAFFIC · DUST · UNPAVED ROADS", "factory fumes traffic")])
P("#1", "LONI", "INDIA", "loni", "#1 IN 2025 · 22× THE SAFE LIMIT", "outro", exclude=("lon_01",))

# ---------------- 11_outro ----------------
OUTRO = "lah_01"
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
