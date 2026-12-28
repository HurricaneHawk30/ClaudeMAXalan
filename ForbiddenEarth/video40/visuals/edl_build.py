"""Edit decision list for video40 "10 Most Dangerous Prisons in the World".
Built like video39: stills from src/<place>/ (minus rejects.txt) fill each section. Main device "ESCAPE ROUTE" (escape.py):
a white line scheme of the place on the right; a dashed escape line leaves the cell, runs into the main obstacle, stops,
and an amber BLOCKED: ... plate names it. Numbers from visuals_plan.md. No prisoners, no people close, no plans of real prisons.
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
CROPS = {"alc_05": ST, "alc_06": ST, "adx_03": ST, "adx_04": ST, "por_01": ST, "rob_01": ST,
         "ban_04": [0.2, 0.08, 0.8, 0.92], "ban_05": [0.2, 0.08, 0.8, 0.92], "alc_07": [0.0, 0.0, 0.985, 1.0], "alc_08": [0.015, 0.0, 0.985, 1.0], "alc_09": [0.015, 0.0, 1.0, 1.0],
         "pet_01": [0.0, 0.0, 0.965, 1.0], "dev_01": [0.03, 0.04, 0.97, 0.86], "cec_02": [0.03, 0.04, 0.97, 0.96]}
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
        idx = [102, 98, 104, 100, 103, 99, 101, 97, 95, 92, 96, 93, 90, 94][(i - 1) % 14]   # near the final view: place left, label clear of the dossier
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

S = {k: SEC[k] for k in ("port_arthur", "robben_island", "rikers_island", "bang_kwang", "devils_island", "petak_island",
                         "black_dolphin", "alcatraz", "cecot", "adx_florence", "outro")}
w = lambda ph, f: wt(ph, S[f])

def route(folder, kind, blocked, **kw):
    nxt = list(S)[list(S).index(folder) + 1]
    overlays.append({"type": "route", "t0": S[folder] + 6.8, "t1": S[nxt] - 0.5, "kind": kind, "blocked": blocked, **kw})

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

# ---------------- 00_hook: walls -> water -> far from any road -> Tasmania -> Russia -> the ADX map ----------------
t_oth, t_every, t_pen = wt("others because of"), wt("every prison on this"), wt("there is a peninsula")
t_rus, t_one = wt("there is a prison in russia"), wt("and at number one")
shots.append(shot("alc_07", 0.0, t_oth, IN(1.0, 1.10), 0.3, xin=0))
shots.append(shot("alc_04", t_oth, t_every, IN(1.0, 1.08), 0.3))
shots.append(shot("adx_05", t_every, t_pen, IN(1.0, 1.10), 0.3))
shots.append({"frames": "maps/frames_port_arthur", "t0": t_pen, "t1": t_rus, "f0": 62, "xin": 0.6, "xout": 0.6})   # Tasmania on the globe
shots.append({"frames": "maps/frames_petak_island", "t0": t_rus, "t1": t_one, "f0": 60, "xin": 0.6, "xout": 0.6})   # Russia on the globe
shots.append({"frames": "maps/frames_adx_florence", "t0": t_one, "t1": S["port_arthur"], "f0": 0, "xin": 0.6, "xout": 0.6})
overlays.append({"type": "route", "t0": t_oth + 0.2, "t1": t_every - 0.2, "kind": "island", "seed": 11, "dir": 90, "reach": 200,
                 "tgo": t_oth + 0.9, "tstop": t_oth + 2.6, "water": "COLD WATER", "blocked": ["BLOCKED", t_oth + 3.0]})
overlays.append({"type": "brand", "t0": t_every + 0.1, "t1": t_pen - 0.3, "fin": 0.6, "fout": 0.4})

# ---------------- sections ----------------
f = "port_arthur"
tg = w("the peninsula is joined", f)
route(f, "neck", ["BLOCKED: A LINE OF DOGS", w("platforms built out", f)], seed=3, tgo=tg, tstop=w("by 1834 guards", f),
      water="< 100 FT NECK", dogs=[9, 18, w("the line grew from", f), 2.5],
      facts=[["\"THE WATER IS FULL OF SHARKS\"", w("officials even told", f)]])
note("HOBART, TASMANIA · 1908", S[f] + 7.0, S[f] + 13.5)
notes(f, [("1833–1877 · CONVICT ERA", "from 1833 to"), ("SEPARATE PRISON · SILENCE & HOODS", "later port arthur built"),
          ("UNESCO WORLD HERITAGE SITE", "today the settlement is")])
P("#10", "PORT ARTHUR", "AUSTRALIA", f, "A LINE OF DOGS", "robben_island", skey="por_01")

f = "robben_island"
route(f, "island", ["BLOCKED: THE COLD SEA", w("the real wall was", f)], seed=7, dir=200, reach=230,
      tgo=w("it is surrounded by", f), tstop=w("since the late", f), water="COLD ATLANTIC · ~7 MI",
      facts=[["ESCAPED · DROWNED BEFORE THE MAINLAND", w("but drowned before", f)]])
notes(f, [("SINCE THE LATE 1600s", "since the late"), ("FROM 1961 · POLITICAL PRISONERS", "from 1961 it"),
          ("CELL ~7 × 9 FT", "his cell measured"), ("13 YEARS IN A LIMESTONE QUARRY", "for 13 years"),
          ("LAST PRISONERS LEFT · 1996", "the last prisoners left"), ("1997 MUSEUM · 1999 UNESCO", "a year later the")])
P("#9", "ROBBEN ISLAND", "SOUTH AFRICA", f, "THE COLD SEA", "rikers_island")

f = "rikers_island"
tb = w("the only road onto", f)
route(f, "island", ["BLOCKED: ONE BRIDGE", tb + 2.6], seed=5, dir=30, reach=210, tgo=tb, tstop=tb + 2.2, water="ONE BRIDGE",
      counter=[0, 413, "{:.0f} ACRES", w("it covers about", f), 2.0], sub="BRIDGE ~4,200 FT")
notes(f, [("OPENED AS A JAIL · 1932", "rikers opened as"), ("MOST HELD HERE: NOT YET TRIED", "most people held here"),
          ("MAY 2025 · OUTSIDE OFFICIAL IN CONTROL", "in may 2025"), ("MUST CLOSE BY AUG 2027", "by law rikers must"),
          ("SOME NEW JAILS: NOT UNTIL 2032", "some may not open")])
P("#8", "RIKERS ISLAND", "USA", f, "ONE BRIDGE", "bang_kwang")

f = "bang_kwang"
tc = w("for many years new", f)
route(f, "walls", ["BLOCKED: CHAINS UNTIL 2013", w("that changed in 2013", f)], walls=2, dir=0, reach=112, tgo=tc, tstop=tc + 2.4,
      counter=[0, 500, "{:.0f}+", w("guards removed the chains", f), 2.0], sub="CHAINS REMOVED · 2013")
notes(f, [("~7 MILES NORTH OF BANGKOK", "about 7 miles north"), ("OPENED EARLY 1930s", "it opened in the"),
          ("2018: ~6,000 MEN", "in 2018 it"), ("MAIN DEATH ROW FOR MEN", "it is also home")])
P("#7", "BANG KWANG", "THAILAND", f, "CHAINS UNTIL 2013", "devils_island")

f = "devils_island"
tch = w("the channels around it", f)
route(f, "island", ["BLOCKED: THE CURRENTS", tch + 2.8], seed=9, r=95, dir=0, reach=200, tgo=tch, tstop=tch + 2.2, water="CURRENTS",
      counter=[0, 80000, "{:,.0f}+", w("more than 80", f), 2.5], sub="SHIPPED ACROSS THE OCEAN")
note("KOUROU, 1770 · ARTIST'S IMPRESSION", S[f] + 7.0, S[f] + 13.5)
notes(f, [("~35 ACRES", "it covers only"), ("1852–1953", "from 1852 to"), ("\"THE DRY GUILLOTINE\"", "a former prisoner later"),
          ("DREYFUS · 1895–1899", "from 1895 to"), ("SINCE 1965 · GUIANA SPACE CENTER", "since 1965 the")])
P("#6", "DEVIL'S ISLAND", "FRENCH GUIANA", f, "THE CURRENTS", "petak_island", skey="dev_01")

f = "petak_island"
tl = w("the island is surrounded", f)
route(f, "island", ["BLOCKED: A LAKE ON ALL SIDES", tl + 2.8], seed=13, r=120, dir=315, reach=200, tgo=tl, tstop=tl + 2.2, water="LAKE",
      counter=[0, 22, "{:.0f} H / DAY", w("a report from 2004", f), 2.0], sub="INSIDE THE CELL")
note("VOLOGDA REGION · KIRILLO-BELOZERSKY MONASTERY, 1909", S[f] + 7.0, S[f] + 13.5)
notes(f, [("~250 MI NORTH OF MOSCOW", "about 250 miles"), ("1517 · A MONASTERY", "in 1517 a"), ("\"FIRE ISLAND\"", "the islands name still"),
          ("SINCE 1997 · LIFE SENTENCES ONLY", "since 1997 it"), ("CELLS FOR TWO", "the old monastery walls")])
P("#5", "PETAK ISLAND", "RUSSIA", f, "A LAKE ON ALL SIDES", "black_dolphin", skey="pet_01")

f = "black_dolphin"
td = w("each cell sits behind", f)
route(f, "walls", ["BLOCKED: 3 STEEL DOORS", td + 2.6], walls=3, dir=0, reach=40, tgo=td, tstop=td + 2.0, doors=[3, td],
      blind=w("they are blindfolded", f), counter=[0, 15, "EVERY {:.0f} MIN", w("guards check on", f), 1.5], sub="CELL CHECKS")
note("ORENBURG REGION FROM SPACE", S[f] + 7.0, S[f] + 13.5)
notes(f, [("A FEW MILES FROM KAZAKHSTAN", "just a few miles"), ("PRISONERS SINCE AT LEAST 1745", "it has held prisoners"),
          ("SINCE 2000 · ~700 LIFERS", "since 2000 black")])
P("#4", "BLACK DOLPHIN", "RUSSIA", f, "3 STEEL DOORS", "alcatraz", skey="bla_01")

f = "alcatraz"
tw_ = w("the water around it", f)
route(f, "island", ["BLOCKED: COLD WATER", w("officially none succeeded", f)], seed=11, dir=90, reach=200, tgo=tw_, tstop=tw_ + 2.2,
      water="50–55 °F · 1¼ MI", counter=[0, 36, "{:.0f} MEN", w("over 29 years", f), 2.0], sub="14 TRIES",
      facts=[["1962 · NEVER SEEN AGAIN", w("they were never seen", f)]])
notes(f, [("1934–1963 · FEDERAL PRISON", "from 1934 to"), ("CLOSED MARCH 21, 1963", "alcatraz closed on"),
          ("2025 · STUDY REOPENING", "in 2025 the"), ("2026 · ~$150M ASKED OF CONGRESS", "the white house asked"),
          ("STILL A MUSEUM", "for now it is")])
P("#3", "ALCATRAZ", "USA", f, "COLD WATER", "cecot")

f = "cecot"
tt = w("and 19 guard", f)
route(f, "walls", ["BLOCKED: TWO WALLS · 19 TOWERS", tt + 1.2], walls=2, dir=0, reach=112, tgo=w("it is surrounded by", f), tstop=tt,
      towers=[19, tt], counter=[0, 40000, "{:,.0f}", w("the government says it", f), 2.5], sub="CAPACITY · GOVERNMENT FIGURE")
note("SAN SALVADOR · 1909", S[f] + 7.0, S[f] + 13.5)
notes(f, [("~45 MI EAST OF THE CAPITAL", "about 45 miles"), ("OPENED 2023", "it opened in"), ("~57 ACRES", "the prison covers"),
          ("NO VISITORS ALLOWED", "inmates are not allowed"), ("2025 · 200+ MEN SENT BY THE US", "in 2025 the"),
          ("STILL IN USE · 2026", "as of 2026")])
P("#2", "CECOT", "EL SALVADOR", f, "TWO WALLS · 19 TOWERS", "adx_florence", skey="cec_03")

f = "adx_florence"
tdoor, tcrit, tnone = w("controlled steel doors", f), w("critics say such", f), w("no one has ever escaped", f)
route(f, "walls", ["BLOCKED: EVERYTHING · 0 ESCAPES", tnone - 0.3], walls=3, slit=w("each cell has one", f),
      all4=[tcrit, 6.0], grid=[140, tdoor - 1.5, 3.0, ""], counter=[0, 1400, "{:,.0f} DOORS", tdoor - 1.5, 3.0], end=["0 ESCAPES", tnone])
notes(f, [("~100 MI SOUTH OF DENVER", "about 100 miles"), ("\"ALCATRAZ OF THE ROCKIES\"", "people call it"), ("COMPLETED 1994", "it was completed"),
          ("23 H / DAY ALONE", "most inmates spend"), ("CELL ~7 × 12 FT · CONCRETE", "the bed and"), ("WINDOW ~4 IN WIDE", "each cell has one"),
          ("BUILT FOR ~474 · HOLDS ~400", "was built for about")])
P("#1", "ADX FLORENCE", "USA", f, "NO ONE HAS EVER ESCAPED", "outro")

# ---------------- 11_outro ----------------
OUTRO = "alc_03"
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

