"""Edit decision list for video35 "10 Places With Curses People Still Fear".
Built like video34: stills from src/<place>/ (minus rejects.txt) fill each section. Main device "LEGEND / EVIDENCE
dossier" (dossier.py): a cracked amber LEGEND stamp drops in on "legend says / the story goes", a grey STILL OBEYED
plate, a white EVIDENCE card on the twist, then one amber VERDICT line. Card texts are the table in visuals_plan.md.
Props drawn in code (chair, epitaph, radar, letters, parcel, spores, headline, zero-year row) sit on the left.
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
CROPS = {"pel_07": ST, "sha_03": ST, "sha_04": ST, "val_04": ST, "waw_02": ST, "whi_06": ST,
         "gur_01": [0.03, 0.0, 0.97, 1.0], "val_03": [0.05, 0.0, 1.0, 1.0]}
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




S = {k: SEC[k] for k in ("busby_chair", "shakespeare_grave", "petrified_forest", "pele_rocks", "uluru", "white_house",
                         "hope_diamond", "wawel", "valley_of_kings", "gur_e_amir", "outro")}
w = lambda ph, f: wt(ph, S[f])

def dossier(tleg, tstill, tevi, tver, t1, legend, still, evidence, verdict, **kw):
    overlays.append({"type": "dossier", "t0": tleg - 0.1, "t1": t1, "tleg": tleg, "tstill": tstill, "tevi": tevi,
                     "tver": tver, "legend": legend, "still": still, "evidence": evidence, "verdict": verdict, **kw})

def prop(kind, t0, t1, **kw):
    overlays.append({"type": "prop", "kind": kind, "t0": t0, "t1": t1, **kw})

def note(text, t0, t1):
    overlays.append({"type": "tag", "text": text, "t0": t0, "t1": t1, "fin": 0.4, "fout": 0.3})

def P(num, name, sub, folder, badge, nxt, **kw):
    place(num, name, sub, folder, S[folder], S[nxt], badge, **kw)

FILES["war_1941"] = os.path.join("maps", "war_1941.jpg")

# ---------------- 00_hook: Valley of the Kings -> chair -> parcel -> Gur-e-Amir -> 22 June 1941 ----------------
t_mus, t_dia, t_one = wt("there is a museum"), wt("there is a cursed diamond"), wt("and at number one")
t_days = wt("just days before")
shots.append(shot("val_01", 0.0, t_mus, IN(1.0, 1.10), 0.3, xin=0))
shots.append(shot("val_03", t_mus, t_dia, IN(1.0, 1.06), 0.3))
shots.append(shot("hop_02", t_dia, t_one, IN(1.0, 1.06), 0.3))
shots.append(shot("gur_03", t_one, t_days, IN(1.0, 1.10), 0.3))
shots.append(shot("war_1941", t_days, S["busby_chair"], IN(1.0, 1.05), 0.3, inset=False))
overlays.append({"type": "stamp", "t0": wt("break the rule") - 0.2, "t1": t_mus - 0.2, "tleg": wt("break the rule")})
prop("chair", t_mus + 0.1, t_dia - 0.2)
prop("parcel", t_dia + 0.1, t_one - 0.2, tstamp=t_dia + 1.2, labels=[["$2.44", t_dia + 2.4, (40, 30)]])
overlays.append({"type": "brand", "t0": wt("one of the biggest") - 0.2, "t1": S["busby_chair"] - 0.3, "fin": 0.6, "fout": 0.4})

# ---------------- sections ----------------
prop("chair", w("it hangs high up", "busby_chair"), w("the story goes back", "busby_chair") - 0.2, text="OUT OF REACH")
prop("chair", w("he gave the chair", "busby_chair"), w("but a furniture expert", "busby_chair") - 0.1, text="HUNG UP · 1978")
dossier(w("legend says that before", "busby_chair"), w("he gave the chair", "busby_chair"), w("its spindles had been", "busby_chair"),
        w("that is more than a hundred", "busby_chair"), S["shakespeare_grave"] - 0.5,
        "SIT IN IT AND DIE", "HUNG ON A MUSEUM WALL SINCE 1978", "MACHINE-TURNED SPINDLES · MADE c.1840", "VERDICT: THE CHAIR IS TOO YOUNG")
note("1702 · WWII · 1970s · 1978", w("locals said airmen", "busby_chair"), w("he gave the chair", "busby_chair") - 0.3)
P("#10", "BUSBY'S STOOP CHAIR", "THIRSK, ENGLAND", "busby_chair", "THE CHAIR NOBODY SITS IN", "shakespeare_grave")

prop("epitaph", w("it does not carry", "shakespeare_grave"), w("it was probably meant", "shakespeare_grave") - 0.1,
     lines=["GOOD FREND FOR IESVS SAKE FORBEARE,", "TO DIGG THE DVST ENCLOASED HEARE.", "BLESTE BE Y MAN Y SPARES THES STONES,",
            "AND CVRST BE HE Y MOVES MY BONES."], cps=26)
prop("radar", w("in 2016 archaeologists", "shakespeare_grave"), w("that fits an old", "shakespeare_grave") + 3.0,
     tpatch=w("at the head end", "shakespeare_grave"))
dossier(w("and cursed be he", "shakespeare_grave"), w("for 400 years nobody", "shakespeare_grave"), w("at the head end", "shakespeare_grave"),
        w("but radar cannot see", "shakespeare_grave"), S["petrified_forest"] - 0.5,
        "CURSED BE HE THAT MOVES MY BONES", "GRAVE NEVER OPENED", "2016 RADAR: DISTURBANCE AT HEAD END", "VERDICT: UNSOLVED")
P("#9", "SHAKESPEARE'S GRAVE", "STRATFORD-UPON-AVON, ENGLAND", "shakespeare_grave", "DO NOT MOVE MY BONES", "petrified_forest")

prop("letters", w("every year the park", "petrified_forest"), w("for years people repeated", "petrified_forest") - 0.2,
     target="CONSCIENCE PILE", caption="CONSCIENCE LETTERS", n=30, every=0.45, stone=True)
dossier(w("some visitors do it", "petrified_forest"), w("every year the park", "petrified_forest"), w("for years people repeated", "petrified_forest"),
        w("park scientists later", "petrified_forest") + 1.2, S["pele_rocks"] - 0.5,
        "TAKE A STONE, LOSE YOUR LUCK", "CONSCIENCE LETTERS EVERY YEAR", '"A TON A MONTH" = MYTH', "VERDICT: GUILT, NOT A CURSE")
P("#8", "PETRIFIED FOREST", "ARIZONA, USA", "petrified_forest", "THE CONSCIENCE PILE", "pele_rocks", exclude=("pet_02",))

prop("letters", w("so many rocks arrive", "pele_rocks"), w("but pele is a sacred", "pele_rocks") - 0.2, target="HILO", caption="ROCKS MAILED BACK",
     n=16, every=0.35, stone=True)
dossier(w("the story goes that", "pele_rocks"), w("so many rocks arrive", "pele_rocks"), w("park staff say", "pele_rocks"),
        w("for many native", "pele_rocks"), S["uluru"] - 0.5,
        "PELE PUNISHES ROCK THIEVES", "ROCKS MAILED BACK TO HILO", "NOT IN THE OLD ORAL TRADITIONS", "VERDICT: A MODERN LEGEND")
P("#7", "HAWAII VOLCANOES", "HAWAII, USA", "pele_rocks", "PELE'S ROCKS", "uluru")

prop("letters", w("many later mailed", "uluru"), w("the curse story spread", "uluru") - 0.2, target="ULURU", caption="SORRY ROCKS",
     n=20, every=0.35, stone=True)
dossier(w("rangers call them", "uluru"), w("at one point rangers", "uluru"), w("on the 26th of october", "uluru"),
        w("today visitors walk", "uluru"), S["white_house"] - 0.5,
        "SORRY ROCKS", "ONE PACKAGE A DAY", "CLIMB CLOSED · 26 OCT 2019", "VERDICT: RESPECT, NOT A CURSE")
note("1985 · LAND HANDED BACK", w("on the anniversary", "uluru"), w("today visitors walk", "uluru"))
P("#6", "ULURU", "AUSTRALIA", "uluru", "SORRY ROCKS", "white_house")

tl = w("then came lincoln", "white_house")
names = [(1840, "HARRISON", w("william henry harrison", "white_house")), (1860, "LINCOLN", tl + 0.3), (1880, "GARFIELD", tl + 1.0),
         (1900, "McKINLEY", tl + 1.8), (1920, "HARDING", tl + 2.6), (1940, "F. ROOSEVELT", tl + 3.4), (1960, "KENNEDY", tl + 5.2)]
items = [[y, n_, t_, "red"] for y, n_, t_ in names] + [[1980, "REAGAN", w("then came ronald", "white_house") + 1.2, "green"],
         [2000, "FINISHED TERM", w("the presidents elected in 2000", "white_house") + 1.4, "green"],
         [2020, "FINISHED TERM", w("the presidents elected in 2000", "white_house") + 2.2, "green"]]
overlays.append({"type": "years", "t0": w("starting in 1840", "white_house"), "t1": S["hope_diamond"] - 0.6, "items": items})
dossier(w("starting in 1840", "white_house"), w("seven presidents elected", "white_house"), w("but there is no record", "white_house"),
        w("he survived and served", "white_house"), S["hope_diamond"] - 0.5,
        "ELECTED IN A ZERO YEAR = DIES IN OFFICE", "7 PRESIDENTS · 1840–1960", "NO RECORD FROM 1811 · RIPLEY'S 1931", "VERDICT: PATTERN BROKEN 3 TIMES")
note("TIPPECANOE · 1811", w("harrison defeated their", "white_house"), w("but there is no record", "white_house") - 0.2)
P("#5", "THE WHITE HOUSE", "WASHINGTON, D.C., USA", "white_house", "THE ZERO-YEAR CURSE", "hope_diamond")

tm = w("he simply sent it", "hope_diamond")
prop("parcel", tm - 0.2, w("today millions of", "hope_diamond") - 0.2, tstamp=tm + 0.6,
     labels=[["INSURED $1,000,000", w("wrapped in brown", "hope_diamond") + 1.4, (40, 30)], ["POSTAGE $2.44", w("the postage was", "hope_diamond") + 0.6, (40, 440)]])
dossier(w("the legend says it", "hope_diamond"), w("today millions of", "hope_diamond"), tm,
        w("today millions of", "hope_diamond") + 1.8, S["wawel"] - 0.4,
        "RUIN FOR EVERY OWNER", "MILLIONS WALK PAST IT EVERY YEAR", "MAILED 1958 · POSTAGE $2.44", "VERDICT: A SALES STORY")
note("45.52 CARATS", w("a deep blue diamond", "hope_diamond"), w("the legend says it", "hope_diamond") - 0.2)
P("#4", "THE HOPE DIAMOND", "WASHINGTON, USA", "hope_diamond", "MAILED FOR $2.44", "wawel")

prop("spores", w("found a fungus", "wawel") - 0.3, w("no one has proven", "wawel") + 1.0, caption="ASPERGILLUS FLAVUS")
dossier(w("people began to whisper", "wawel"), w("people began to whisper", "wawel") + 1.5, w("found a fungus", "wawel"),
        w("but it is a far more", "wawel"), w("and in 2025", "wawel") - 0.2,
        "CURSE OF THE JAGIELLONS", "TOMB OPENED 1973", "ASPERGILLUS FLAVUS FOUND", "VERDICT: A FUNGUS, NOT A KING")
note("2025 · LEUKEMIA CELLS · LAB ONLY", w("and in 2025", "wawel"), S["valley_of_kings"] - 0.6)
P("#3", "WAWEL CATHEDRAL", "KRAKÓW, POLAND", "wawel", "THE CURSE OF THE JAGIELLONS", "valley_of_kings")

prop("headline", w("newspapers around the world", "valley_of_kings") - 0.2, w("but the evidence tells", "valley_of_kings") - 0.1)
dossier(w("newspapers around the world", "valley_of_kings"), w("newspapers around the world", "valley_of_kings") + 1.5,
        w("howard carter who led", "valley_of_kings"), w("no sign of a curse", "valley_of_kings"), S["gur_e_amir"] - 0.5,
        "THE PHARAOH'S CURSE", "CARNARVON DIED APRIL 1923", "CARTER LIVED TO 1939 · AVG AGE ~70", "VERDICT: NO EXCESS DEATHS")
note("NOV 1922 · APR 1923 · 1939", w("in november 1922", "valley_of_kings"), w("he died in cairo", "valley_of_kings") + 2.0)
P("#2", "THE VALLEY OF THE KINGS", "EGYPT", "valley_of_kings", "THE PHARAOH'S CURSE", "gur_e_amir")

t22 = w("on the 22nd of june", "gur_e_amir")
dossier(w("legend says local elders", "gur_e_amir"), w("the team opened the coffin", "gur_e_amir"), w("the warning story grew", "gur_e_amir"),
        w("still under that turquoise", "gur_e_amir"), S["outro"] - 0.5,
        "WHOEVER OPENS IT UNLEASHES WAR", "OPENED ~20 JUNE 1941", "INVASION 22 JUNE 1941 · PLANNED FOR MONTHS", "VERDICT: A COINCIDENCE IN TIME",
        tleg2=t22)
note("LATE 1942 · REBURIED · STALINGRAD", w("in late 1942", "gur_e_amir"), w("but historians say", "gur_e_amir") - 0.2)
P("#1", "GUR-E-AMIR", "SAMARKAND, UZBEKISTAN", "gur_e_amir", "DON'T OPEN THE TOMB", "outro",
  fixed=[(t22 - 0.1, w("in late 1942", "gur_e_amir") - 0.1, "diag:war_1941", None)], exclude=("gur_03",))

# ---------------- 11_outro ----------------
OUTRO = "gur_03"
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
