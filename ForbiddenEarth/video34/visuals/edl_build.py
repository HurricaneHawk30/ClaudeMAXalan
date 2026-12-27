"""Edit decision list for video34 "10 Places Where Time Is Broken".
Built like video33: stills from src/<place>/ (minus rejects.txt) fill each section. Main device "BROKEN CLOCKS"
(brokenclock.py): a strip of two dials in the upper third; on the key words the right dial jumps, slips by 15 or 45
minutes, moves only half a step, splits in two, spins through 24 hours, or a calendar sheet is torn off; then the strip
collapses into one amber line. All offsets come from visuals_plan.md (they match the narration).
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
CROPS = {"rju_02": ST}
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




S = {k: SEC[k] for k in ("arizona", "nepal", "eucla", "chatham_islands", "lord_howe", "xinjiang", "rjukan",
                         "utqiagvik", "south_pole", "samoa", "outro")}
w = lambda ph, f: wt(ph, S[f])

def clocks(t0, t1, tamber, amber, left, lkeys, right, rkeys=None, **kw):
    o = {"type": "clocks", "t0": t0, "t1": t1, "tamber": tamber, "amber": amber, "left": left,
         "left_keys": [[0, lkeys]] if not isinstance(lkeys, list) else lkeys, "right": right, **kw}
    if rkeys is not None: o["right_keys"] = [[0, rkeys]] if not isinstance(rkeys, list) else rkeys
    overlays.append(o)

def note(text, t0, t1):
    overlays.append({"type": "tag", "text": text, "t0": t0, "t1": t1, "fin": 0.4, "fout": 0.3})

def P(num, name, sub, folder, badge, nxt, **kw):
    place(num, name, sub, folder, S[folder], S[nxt], badge, **kw)

# ---------------- 00_hook: Arctic ice -> Himalaya -> Rjukan falls -> Samoa ----------------
t_bent, t_country, t_town, t_one = wt("in these 10 places"), wt("there is a whole country"), wt("there is a town"), wt("and at number one")
shots.append(shot("utq_03", 0.0, t_country, IN(1.0, 1.10), 0.3, xin=0))
shots.append(shot("nep_03", t_country, t_town, IN(1.0, 1.10), 0.3))
shots.append(shot("rju_01", t_town, t_one, IN(1.0, 1.08), 0.3))
shots.append(shot("sam_02", t_one, S["arizona"], IN(1.0, 1.10), 0.3))
overlays.append({"type": "dials3", "t0": t_bent - 0.6, "t1": t_country - 0.1, "tb": wt("bent"), "ts": wt("split"), "tc": wt("or broken") + 0.3})
overlays.append({"type": "brand", "t0": wt("it simply never") - 0.2, "t1": S["arizona"] - 0.3, "fin": 0.6, "fout": 0.4})

# ---------------- sections ----------------
t = w("one drive across", "arizona")
clocks(w("here is the twist", "arizona"), S["nepal"] - 0.5, w("locals plan meetings", "arizona"), "NAVAJO +1 · HOPI +0",
       "HOPI · ARIZONA", 12.0, "ON THE ROAD", [[0, 12.0], [t + 1.6, 13.0], [t + 3.2, 12.0], [t + 4.8, 13.0]],
       chips=[[t + 1.0, "SUMMER DRIVE"]])
P("#10", "ARIZONA", "USA", "arizona", "THE TIME-ZONE DONUT", "nepal")

clocks(w("when it is noon", "nepal"), S["eucla"] - 0.5, w("it is already the year", "nepal") + 1.6, "UTC +5:45 · YEAR 2083",
       "LONDON", 12.0, "KATHMANDU", [[0, 17.75], [w("for decades nepal", "nepal") + 0.6, 17.5], [w("15 minutes to a time", "nepal") + 0.6, 17.75]],
       chips=[[w("for decades nepal", "nepal"), "INDIA · UTC +5:30"], [w("in 1986", "nepal"), "NEPAL · UTC +5:45"],
              [w("while most of the world", "nepal"), "2027"], [w("it is already the year", "nepal"), "2083"]])
P("#9", "NEPAL", "", "nepal", "FIFTEEN MINUTES OF ITS OWN", "eucla", exclude=("nep_03",))

tb = w("drive west and", "eucla")
clocks(w("in winter the two", "eucla"), w("telegraph station opened", "eucla") + 0.5, tb + 7.4, "UTC +8:45 · UNOFFICIAL",
       "SOUTH AUSTRALIA", 12.0, "EYRE HIGHWAY", [[0, 12.0], [tb + 2.0, 11.25], [w("then another 45", "eucla") + 1.6, 10.5]],
       chips=[[w("they keep their own", "eucla"), "EUCLA: UTC +8:45"], [tb + 1.4, "BORDER · −45 MIN"], [w("then another 45", "eucla") + 1.0, "CAIGUNA · −45 MIN"]])
note("TELEGRAPH STATION · 1877", w("telegraph station opened", "eucla") + 1.0, w("the town moved", "eucla"))
P("#8", "EUCLA", "AUSTRALIA", "eucla", "A TIME ZONE NO LAW CREATED", "chatham_islands")

clocks(w("the islands keep their own clock", "chatham_islands"), w("it is one of the strangest", "chatham_islands") + 2.8,
       w("chatham time runs", "chatham_islands") + 2.4, "45 MINUTES AHEAD",
       "NEW ZEALAND", 12.0, "CHATHAM ISLANDS", 12.75, chips=[[w("in summer with daylight", "chatham_islands"), "SUMMER · UTC +13:45"]])
P("#7", "CHATHAM ISLANDS", "NEW ZEALAND", "chatham_islands", "ONE OF THE FIRST TO SEE TOMORROW", "lord_howe")

ja, jb, jw, js = w("jump forward a full hour", "lord_howe"), w("moves its clocks forward by", "lord_howe"), w("in winter the island", "lord_howe"), w("in summer the two", "lord_howe")
note("400 VISITORS MAX", w("and only 400", "lord_howe"), w("nearby a spire", "lord_howe"))
clocks(w("the island's clock is", "lord_howe"), S["xinjiang"] - 0.5, w("twice a year lord", "lord_howe"), "+30 MIN, NOT +60",
       "SYDNEY", [[0, 12.0], [ja + 1.0, 13.0], [jw + 0.6, 12.0], [js + 0.6, 13.0]],
       "LORD HOWE", [[0, 12.5], [jb + 1.6, 13.0], [jw + 0.6, 12.5], [js + 0.6, 13.0]],
       chips=[[ja + 0.4, "SUMMER: SYDNEY +60"], [jb + 1.0, "LORD HOWE +30"], [jw, "WINTER"], [js, "SUMMER · IN STEP"]])
P("#6", "LORD HOWE ISLAND", "AUSTRALIA", "lord_howe", "HALF A DAYLIGHT SAVING", "xinjiang")

note("SUNRISE AFTER 10:00", w("in the westernmost corner", "xinjiang"), w("so in xinjiang many", "xinjiang") - 0.2)
clocks(w("so in xinjiang many", "xinjiang"), S["rjukan"] - 0.4, w("which nine", "xinjiang") - 0.2, "WHICH NINE?",
       "UTC", 2.0, "URUMQI", 10.0, kind="split", tsplit=w("official business runs", "xinjiang"),
       split_labels=["BEIJING", "LOCAL"], split_hours=[10.0, 8.0], tq=w("they may need", "xinjiang"))
P("#5", "XINJIANG", "CHINA", "xinjiang", "TWO CLOCKS, ONE CITY", "rjukan")

clocks(w("the mountains are so steep", "rjukan"), w("they turned to follow", "rjukan") + 5.6, w("they turned to follow", "rjukan"),
       "SUN DELIVERED BY MIRROR", "UTC", 12.0, "RJUKAN", kind="bar",
       months=["AUG", "SEP", "OCT", "NOV", "DEC", "JAN", "FEB", "MAR", "APR"], band=[1.8, 7.5], tband=w("from late september", "rjukan") + 0.4,
       band_label="NO DIRECT SUN", dot=[4.65, "2013"], tdot=w("in 2013 three", "rjukan"),
       chips=[[w("in 1913", "rjukan"), "1913 · THE IDEA"], [w("instead in 1928", "rjukan"), "1928 · CABLE CAR"],
              [w("in 2013 three", "rjukan"), "3 MIRRORS · ~450 M UP"]])
P("#4", "RJUKAN", "NORWAY", "rjukan", "SIX MONTHS IN SHADOW", "utqiagvik")

clocks(w("every year around the", "utqiagvik"), w("then the year flips", "utqiagvik") - 0.1, w("then the year flips", "utqiagvik") - 3.0,
       "NO SUNRISE: NOV 18 – JAN 23", "UTC", 12.0, "UTQIAGVIK", kind="bar",
       months=["OCT", "NOV", "DEC", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG"], band=[1.57, 3.71],
       tband=w("every year around the", "utqiagvik") + 0.8, band_label="NO SUNRISE")
clocks(w("then the year flips", "utqiagvik"), w("and there is one more", "utqiagvik") - 0.2, 1e9, "",
       "UTC", 12.0, "UTQIAGVIK", kind="bar",
       months=["OCT", "NOV", "DEC", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG"], band=[1.57, 3.71], tband=0,
       band_label="NO SUNRISE", band2=[7.32, 10.0], tband2=w("from around the 10th", "utqiagvik"), band2_label="NO SUNSET · 80+ DAYS")
P("#3", "UTQIAGVIK", "ALASKA, USA", "utqiagvik", "65 DAYS WITHOUT A SUNRISE", "south_pole")

clocks(w("walk a small circle", "south_pole"), w("that is about six months", "south_pole") + 2.6, w("at the pole the sun", "south_pole") + 4.6,
       "1 SUNRISE · 1 SUNSET / YEAR", "UTC", 0.0, "SOUTH POLE", [[0, 12.0]], kind="spin", tspin=w("you pass through", "south_pole"),
       spin_label="NZ TIME", chips=[[w("new zealand time", "south_pole"), "CHRISTCHURCH · McMURDO · POLE"],
                                    [w("at the pole the sun", "south_pole"), "SUNRISE ~SEP · SUNSET ~MAR"]])
note("ICE MOVES ~10 M / YEAR", w("which slides about", "south_pole"), w("so every new year's", "south_pole") + 2.0)
P("#2", "THE SOUTH POLE", "ANTARCTICA", "south_pole", "EVERY TIME ZONE AT ONCE", "samoa")

clocks(w("to make the switch", "samoa"), w("but by 2011", "samoa") - 0.6, 1e9, "", "UTC", 12.0, "SAMOA · 1892", kind="calendar",
       pages=["MON 4", "MON 4"], flips=[w("happened two times", "samoa")], chips=[[w("monday the 4th", "samoa"), "JULY 1892 · SAME DAY TWICE"]])
ts_ = w("the clocks went straight", "samoa")
clocks(w("so samoa jumped back", "samoa"), w("its tiny neighbor", "samoa") - 0.2, w("friday the 30th", "samoa") + 1.0,
       "DEC 30, 2011: DELETED", "UTC", 10.0, "SAMOA · DEC 2011", kind="calendar",
       pages=["THU 29", "FRI 30", "SAT 31"], flips=[ts_ + 0.2, ts_ + 1.4], tear=1)
note("DEC 31, 1994: SKIPPED", w("at the end of 1994", "samoa"), w("today samoa and", "samoa") - 0.3)
clocks(w("today samoa and", "samoa"), S["outro"] - 0.5, 1e9, "", "AMERICAN SAMOA", 18.0, "SAMOA", 18.0,
       chips=[[w("today samoa and", "samoa") + 0.5, "SAME TIME"], [w("yet 24 hours", "samoa") + 0.6, "DIFFERENT DAY"]])
P("#1", "SAMOA", "", "samoa", "THE DAY THAT NEVER HAPPENED", "outro")

# ---------------- 11_outro ----------------
OUTRO = "nep_03"
shots.append(shot(OUTRO, S["outro"], DURATION, IN(1.06, 1.0), xout=0, inset=False))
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
