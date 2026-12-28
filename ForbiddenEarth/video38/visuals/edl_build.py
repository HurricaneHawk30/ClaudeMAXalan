"""Edit decision list for video38 "10 Most Extreme Amusement Parks on Earth".
Built like video37: stills from src/<place>/ (minus rejects.txt) fill each section. Main device "COASTER PROFILE +
RECORD TICKET" (coaster.py): a white ride profile on the right with a running car and a speed / year counter, a shared
0-700 ft height ruler keeping grey ticks of earlier rides, and an amber ticket on "the killer fact". Numbers from visuals_plan.md.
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
CROPS = {k: B3 for k in ("act_01", "act_02", "act_03", "ced_01", "ced_02", "ced_03", "ced_04", "ced_05", "ced_06", "ced_07")}
CROPS.update({"bla_08": [0.0, 0.0, 0.985, 1.0]})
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




S = {k: SEC[k] for k in ("bakken", "blackpool", "action_park", "energylandia", "nagashima", "great_adventure", "cedar_point",
                         "the_strat", "ferrari_world", "qiddiya", "outro")}
w = lambda ph, f: wt(ph, S[f])
MARKS = []                                               # grey ticks of rides already shown (ft)

def prof(folder, shape, feet, tgrow, t1=None, t0=None, **kw):
    nxt = list(S)[list(S).index(folder) + 1]
    overlays.append({"type": "prof", "t0": t0 or S[folder] + 6.8, "t1": t1 or S[nxt] - 0.5, "shape": shape, "feet": feet,
                     "tgrow": tgrow, "marks": [["", m] for m in MARKS], **kw})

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

# ---------------- 00_hook: an old coaster -> the Vegas tower -> New Jersey -> the desert, a line drops off a cliff ----------------
t_nj, t_tow, t_one = wt("there is a park in"), wt("there is a tower"), wt("and at number one")
shots.append(shot("ced_06", 0.0, t_nj, IN(1.0, 1.10), 0.3, xin=0))
shots.append({"frames": "maps/frames_action_park", "t0": t_nj, "t1": t_tow, "f0": 0, "xin": 0.6, "xout": 0.6})
shots.append(shot("str_03", t_tow, t_one, IN(1.0, 1.10), 0.3))
shots.append(shot("qid_05", t_one, S["bakken"], IN(1.0, 1.10), 0.3))
overlays.append({"type": "blink", "t0": t_one + 0.3, "t1": S["bakken"] - 0.3})
overlays.append({"type": "brand", "t0": wt("this list is for") - 0.2, "t1": t_nj - 0.3, "fin": 0.6, "fout": 0.4})

# ---------------- sections ----------------
f = "bakken"
prof(f, "wood", 80, w("its biggest thrill", f), notick=True, ftlabel="RUTSCHEBANEN · 1932", trun=w("still rattles through", f), dur=4.0,
     counter=[1583, 2026, "{:.0f}", w("it all began in", f), 4.0], sub="YEARS OPEN",
     ticket=["OLDEST PARK ON EARTH · SINCE 1583", w("more than 440", f)],
     facts=[["FREE ENTRY · ~2.5 MILLION A YEAR", w("entry to the park", f)]])
notes(f, [("~6 MILES NORTH OF COPENHAGEN", "lies in a forest"), ("1583 · A SPRING IN THE FOREST", "found a natural spring"),
          ("JUGGLERS · MUSICIANS · STALLS", "jugglers musicians and")])
P("#10", "BAKKEN", "DENMARK", f, "OLDEST PARK ON EARTH · SINCE 1583", "blackpool")

f = "blackpool"; t94 = w("in 1994 it opened", f)
prof(f, "carousel", 120, w("designed a ride here", f), t1=t94 - 0.2, notick=True, ftlabel="FLYING MACHINE · 1904",
     counter=[1904, 2026, "{:.0f}", w("more than 120 years", f) - 1.5, 3.0], sub="STILL SPINNING",
     ticket=["FLYING MACHINE · STILL SPINNING SINCE 1904", w("more than 120 years", f)],
     facts=[["4 WOODEN COASTERS", w("the park also has", f)]])
prof(f, "hyper", 213, t94 + 0.5, t0=t94, trun=t94 + 2.5, dur=4.0, counter=[0, 74, "{:.0f} MPH", t94 + 2.5, 3.0], sub="THE BIG ONE · 1994",
     facts=[["TALLEST IN THE WORLD · 1994", w("when it opened it", f)]])
notes(f, [("OPENED 1896", "its pleasure beach opened"), ("HIRAM MAXIM · INVENTOR", "the inventor hiram"),
          ("BIG DIPPER · 1923", "including the big dipper")])
P("#9", "BLACKPOOL PLEASURE BEACH", "ENGLAND", f, "FLYING MACHINE · SINCE 1904", "action_park")
MARKS.append(213)

f = "action_park"
prof(f, "loop", 300, w("then there was the", f), notick=True, ftlabel="CANNONBALL LOOP", trun=w("a doctor later", f), dur=3.0,
     counter=[0, 9, "UP TO {:.0f} G", w("a doctor later", f), 2.5], sub="ESTIMATED BY A DOCTOR",
     ticket=["NICKNAME: CLASS ACTION PARK", w("the killer fact is its", f)],
     facts=[["CLOSED BY THE STATE · 1985", w("the state closed it", f)]])
notes(f, [("1978 · A SKI RESORT", "a new kind of"), ("TRACTION PARK → CLASS ACTION PARK", "locals called it"),
          ("ALPINE SLIDE: SLOW / FAST", "on the alpine slide"), ("WAVES 3+ FT", "the wave pool sent"),
          ("1978–1996 · NOW MOUNTAIN CREEK", "today the site is")])
P("#8", "ACTION PARK", "USA", f, "NICKNAME: CLASS ACTION PARK", "energylandia")

f = "energylandia"
prof(f, "hyper", 250, w("its tallest is", f), ftlabel="HYPERION", fttick="~250 FT", trun=w("riders hit about", f) - 2.0, dur=3.5,
     counter=[1, 19, "{:.0f} COASTERS", w("the killer fact is the", f), 3.0], sub="AS OF 2026",
     ticket=["19 ROLLER COASTERS", w("has 19 operating", f)],
     facts=[["DROP ~270 FT · ~88 MPH", w("riders hit about", f)], ["ZADRA · 90° DROP", w("another coaster", f)]])
notes(f, [("~30 MILES FROM KRAKÓW", "in southern poland"), ("ZATOR · CARP PONDS", "known mainly for"),
          ("OPENED 2014", "then in 2014"), ("200+ ACRES · 7 ZONES", "the park covers"), ("~2 MILLION VISITORS · 2024", "in 2024 about")])
P("#7", "ENERGYLANDIA", "POLAND", f, "19 ROLLER COASTERS", "nagashima")
MARKS.append(250)

f = "nagashima"
prof(f, "long", 318, w("its star is", f), ftlabel="STEEL DRAGON 2000", fttick="~318 FT", trun=w("it climbs about", f), dur=8.0,
     counter=[0, 95, "{:.0f} MPH", w("it climbs about", f), 3.0], sub="8,000+ FT OF TRACK",
     ticket=["LONGEST COASTER · 2000–2025", w("from 2000 until", f)],
     facts=[["EXTRA STEEL FOR EARTHQUAKES", w("japan is a land", f)]])
notes(f, [("KUWANA · ~20 MILES FROM NAGOYA", "is in the city"), ("JAPAN'S LARGEST HOT-SPRING PARK", "next to the rides"),
          ("OPENED AUG 1, 2000", "it opened on"), ("~1.5 MILES OF TRACK", "and it is long"), ("COST: 7+ BILLION YEN", "that extra steel")])
P("#6", "NAGASHIMA SPA LAND", "JAPAN", f, "LONGEST COASTER · 2000–2025", "great_adventure")
MARKS.append(318)

f = "great_adventure"; tshot = w("the train shot from", f)
prof(f, "tower", 456, w("in 2005 it opened", f), ftlabel="KINGDA KA", trun=tshot, dur=3.5,
     counter=[0, 128, "{:.0f} MPH", tshot, 3.5], sub="IN 3.5 SECONDS", collapse=w("demolition experts", f) + 1.0,
     ticket=["TALLEST FOR 19½ YEARS · THEN DEMOLISHED", w("the killer fact for", f)],
     facts=[["EL TORO · 76° WOODEN DROP", w("the park still runs", f)]])
notes(f, [("JACKSON, NEW JERSEY", "in jackson new"), ("LIGHTNING · 2009 · CLOSED 3 MONTHS", "it even survived"),
          ("CLOSED · NOVEMBER 2024", "but in november"), ("FEB 28, 2025 · BROUGHT DOWN", "on february 28"),
          ("NEXT RECORD COASTER: AFTER 2026", "a new record breaking")])
P("#5", "SIX FLAGS GREAT ADVENTURE", "USA", f, "TALLEST FOR 19½ YEARS", "cedar_point")
MARKS.append(456)

f = "cedar_point"; t03 = w("and in 2003", f)
prof(f, "launch", 420, t03, ftlabel="TOP THRILL 2", trun=w("it launches riders", f), dur=6.0,
     counter=[0, 120, "{:.0f} MPH", w("it launches riders", f), 5.0], sub="3 LAUNCHES",
     steps=[[25, "1892", w("in 1892 it", f)], [200, "1989", w("in 1989 magnum", f)], [300, "2000", w("in 2000 millennium", f)]],
     ticket=["FIRST OVER 200 FT · 300 FT · 420 FT", w("the killer fact this", f)])
notes(f, [("SANDUSKY, OHIO · LAKE ERIE", "sits on a narrow"), ("OPENED 1870", "it opened in"), ("1892 · 25 FT · ~10 MPH", "in 1892 it"),
          ("18 ROLLER COASTERS", "today it calls"), ("TALLEST AGAIN · ~1 YEAR", "it was once again")])
P("#4", "CEDAR POINT", "USA", f, "18 COASTERS · SINCE 1870", "the_strat")
MARKS.append(420)

f = "the_strat"; tbig = w("then they are fired", f)
prof(f, "needle", 1149, S[f] + 7.5, ftlabel="THE STRAT TOWER", trun=tbig, scale=[S[f] + 7.0, S["ferrari_world"] - 1.8, 1200],
     counter=[921, 1081, "{:,.0f} FT", tbig, 2.0], sub="BIG SHOT · 45 MPH",
     ticket=["RIDES 1,081 FT ABOVE THE STRIP", w("the killer fact is the", f)],
     facts=[["SKYJUMP · 855 FT", w("on sky jump", f)]])
notes(f, [("TALLEST OBSERVATION TOWER IN THE US", "the tallest observation"), ("900+ FT ABOVE THE STREET", "at the very top"),
          ("COASTER ON TOP · UNTIL 2005", "until 2005 a")])
P("#3", "THE STRAT", "USA", f, "RIDES 1,081 FT ABOVE THE STRIP", "ferrari_world")

f = "ferrari_world"; tl = w("goes from 0", f) if False else w("the killer fact is the", f) + 2.0
prof(f, "launch", 160, w("its most famous ride", f), notick=True, ftlabel="FORMULA ROSSA", trun=tl, dur=5.0,
     counter=[0, 240, "{:.0f} KM/H", tl, 4.9], sub="IN 4.9 SECONDS",
     ticket=["0–240 KM/H IN 4.9 S", w("the killer fact is the", f)],
     facts=[["~149 MPH · GOGGLES ON", w("it is so fast", f)], ["UP TO ~4.8 G", w("riders feel forces", f)]])
notes(f, [("YAS ISLAND, ABU DHABI", "on yas island"), ("OPENED 2010", "whole park built"),
          ("FASTEST FOR ~15 YEARS", "for about 15"), ("GUINNESS 2026 · TOP LAUNCH SPEED", "and in 2026")])
P("#2", "FERRARI WORLD", "UNITED ARAB EMIRATES", f, "0–240 KM/H IN 4.9 S", "qiddiya")

f = "qiddiya"; tl, ted, ttun = w("launches send the train", f), w("near the top the", f) + 1.5, w("into a tunnel", f) - 1.6
prof(f, "cliff", 640, w("this coaster uses the", f), ftlabel="FALCONS FLIGHT", fttick="~640 FT", trun=tl, dur=(ted - tl) / 0.38,
     stop=[0.38, ted, ttun], dur2=3.0, counter=[0, 155, "{:.0f} MPH", w("it is also the", f), 3.0], sub="2.5+ MILES · 3+ MIN",
     ticket=["TALLEST · FASTEST · LONGEST", w("the tallest roller coaster", f)],
     facts=[["+180 FT VS KINGDA KA", w("feet higher than", f)], ["BIGGEST DROP ~519 FT", w("its biggest drop", f)]])
notes(f, [("~40 MIN FROM RIYADH", "about 40 minutes"), ("OPENED DEC 31, 2025", "a brand new park"),
          ("FIRST SIX FLAGS OUTSIDE N. AMERICA", "it is the first")])
P("#1", "SIX FLAGS QIDDIYA CITY", "SAUDI ARABIA", f, "TALLEST · FASTEST · LONGEST", "outro")

# ---------------- 11_outro ----------------
OUTRO = "bla_08"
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
