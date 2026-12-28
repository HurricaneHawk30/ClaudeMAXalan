"""Edit decision list for video39 "10 Most Poisonous Animals on Earth".
Built like video38: stills from src/<place>/ (minus rejects.txt) fill each section. Main device "TOXIN TAG" (toxintag.py):
a museum-label card on the right with the animal's name, a hand (POISONOUS) and a fang (VENOMOUS) switch, the way it gets
you (TOUCH / EAT / BITE / STING) and an amber key fact; a thin 10 -> 1 scale on the left. Numbers from visuals_plan.md.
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
CROPS = {"dur_02": ST, "dur_03": ST, "dur_01": [0.04, 0.0, 0.96, 1.0], "syd_03": [0.04, 0.03, 0.96, 0.97],
         "kru_04": [0.15, 0.02, 0.97, 0.98], "sao_06": [0.02, 0.06, 0.55, 0.86], "shi_05": [0.0, 0.0, 1.0, 0.86]}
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

S = {k: SEC[k] for k in ("varirata", "durango", "sao_paulo", "shimonoseki", "agumbe", "kruger", "sydney", "channel_country",
                         "darwin", "choco", "outro")}
w = lambda ph, f: wt(ph, S[f])

def ttag(folder, num, name, kind, how, fact, facts=(), **kw):
    nxt = list(S)[list(S).index(folder) + 1]
    overlays.append({"type": "ttag", "t0": S[folder] + 6.8, "t1": S[nxt] - 0.5, "name": name, "kind": kind, "how": how,
                     "num": num, "fact": [fact[0], w(fact[1], folder)], "facts": [[a, w(b, folder)] for a, b in facts], **kw})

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

# ---------------- 00_hook: snakes print -> outback (hand / fang) -> New Guinea -> Durango -> the Chocó map ----------------
t_pois, t_ven, t_both = wt("poisonous animals harm"), wt("venomous animals inject"), wt("this list has both")
t_for, t_city, t_one = wt("there is a forest"), wt("there is a city"), wt("and at number one")
shots.append(shot("kru_04", 0.0, t_pois, IN(1.0, 1.10), 0.3, xin=0))
shots.append(shot("cha_01", t_pois, t_for, IN(1.0, 1.06), 0.3))
shots.append(shot("var_04", t_for, t_city, IN(1.0, 1.10), 0.3))
shots.append(shot("dur_02", t_city, t_one, IN(1.0, 1.10), 0.3))
shots.append({"frames": "maps/frames_choco", "t0": t_one, "t1": S["varirata"], "f0": 0, "xin": 0.6, "xout": 0.6})
overlays.append({"type": "hand", "t0": t_pois, "t1": t_for - 0.1, "tv": t_ven, "tshrink": t_both})
overlays.append({"type": "brand", "t0": t_for + 0.1, "t1": t_city - 0.3, "fin": 0.6, "fout": 0.4})

# ---------------- sections ----------------
f = "varirata"
ttag(f, 10, "HOODED PITOHUI", "poison", "TOUCH", ("A POISONOUS BIRD", "birds can be poisonous"),
     [("NUMB FOR HOURS", "went numb for"), ("BATRACHOTOXIN", "skin and feathers carry")])
notes(f, [("~15 MILES FROM PORT MORESBY", "about fifteen miles"), ("FIRST NATIONAL PARK · 1969", "declared in 1969"),
          ("~9 IN LONG", "is about nine"), ("1989 · A SCRATCH", "in 1989 a"), ("1992 · THE ANSWER", "in 1992 his"),
          ("\"RUBBISH BIRD\"", "is said to mean")])
P("#10", "VARIRATA NATIONAL PARK", "PAPUA NEW GUINEA", f, "A POISONOUS BIRD", "durango", exclude=("var_04",))

f = "durango"
ttag(f, 9, "DURANGO BARK SCORPION", "venom", "STING", ("300,000 STINGS A YEAR IN MEXICO", "stings than any"),
     [("1910: ~140 PER 100,000", "in 1910 scorpions"), ("1998: < 1 IN A MILLION", "by 1998 the")])
notes(f, [("600,000+ PEOPLE", "a city of more"), ("\"THE SCORPION CITY\"", "its nickname is"), ("1749 · SAINT GEORGE", "back in 1749"),
          ("LATE 1920s · ANTIVENOM FROM HORSES", "then in the late")])
P("#9", "DURANGO", "MEXICO", f, "THE SCORPION CITY", "sao_paulo", exclude=("dur_02",))

f = "sao_paulo"
ttag(f, 8, "WANDERING SPIDER", "venom", "BITE", ("\"MURDERESS\"", "a greek word meaning"),
     [("LEG SPAN ~7 IN", "that can span"), ("2 IN 100 BITES NEED ANTIVENOM", "only about two")])
notes(f, [("11 MILLION+ PEOPLE", "with more than 11"), ("NO WEB · HUNTS AT NIGHT", "it does not build"),
          ("BUTANTAN INSTITUTE · 1901", "institute founded in")])
P("#8", "SÃO PAULO", "BRAZIL", f, "\"MURDERESS\"", "shimonoseki")

f = "shimonoseki"
ttag(f, 7, "PUFFERFISH · FUGU", "poison", "EAT", ("NO KNOWN ANTIDOTE", "no known antidote"),
     [("CHEFS TRAIN FOR YEARS", "must train for"), ("1592 BAN → 1888 LIFTED", "and helped lift")])
notes(f, [("FUGU CAPITAL OF JAPAN", "it calls itself"), ("FUKU = GOOD LUCK", "people call it"),
          ("LARGEST PUFFERFISH MARKET", "has the largest"), ("1592 · BANNED", "in 1592 eating"), ("1888 · ITO HIROBUMI", "then in 1888")])
P("#7", "SHIMONOSEKI", "JAPAN", f, "FUGU CAPITAL OF JAPAN", "agumbe")

f = "agumbe"
ttag(f, 6, "KING COBRA", "venom", "BITE", ("LONGEST VENOMOUS SNAKE", "the longest venomous"),
     [("UP TO 18 FT", "up to 18"), ("INDIA: ~58,000 A YEAR", "india lost about")])
notes(f, [("WESTERN GHATS · KARNATAKA", "is a small village"), ("270+ IN OF RAIN A YEAR", "with more than 270"),
          ("THE ONLY SNAKE THAT BUILDS A NEST", "the only snake known"), ("2005 · RESEARCH STATION", "in 2005 the"),
          ("~HALF OF WORLD SNAKEBITE DEATHS", "nearly half of")])
P("#6", "AGUMBE", "INDIA", f, "LONGEST VENOMOUS SNAKE", "kruger")

f = "kruger"
ttag(f, 5, "BLACK MAMBA", "venom", "BITE", ("AFRICA'S LONGEST VENOMOUS SNAKE", "the longest venomous"),
     [("~10 MPH", "it can move"), ("ANTIVENOM SINCE 1962", "since 1962 south")])
notes(f, [("~220 MILES NORTH TO SOUTH", "about 220 miles"), ("1926 · FIRST NATIONAL PARK", "it became south"),
          ("100+ REPTILE SPECIES", "among more than"), ("GREY OR BROWN · BLACK MOUTH", "the snake is gray"),
          ("6–10 FT", "usually 6 to"), ("ONE STUDY: 21 OF 75 BITES FATAL", "in one south african")])
P("#5", "KRUGER NATIONAL PARK", "SOUTH AFRICA", f, "AFRICA'S LONGEST VENOMOUS SNAKE", "sydney")

f = "sydney"
ttag(f, 4, "SYDNEY FUNNEL-WEB", "venom", "BITE", ("NO DEATHS SINCE 1981", "since then no confirmed"),
     [("13 DEATHS BEFORE 1981", "before 1981 13"), ("~70 MILKINGS = 1 DOSE", "it takes about")])
notes(f, [("5 MILLION+ PEOPLE", "home to more than"), ("WITHIN ~60 MILES OF THE CITY", "within about 60"),
          ("SUMMER & AUTUMN · MALES WANDER", "the danger comes in"), ("AUSTRALIAN REPTILE PARK", "the australian reptile park")])
P("#4", "SYDNEY", "AUSTRALIA", f, "NO DEATHS SINCE 1981", "channel_country")

f = "channel_country"
ttag(f, 3, "INLAND TAIPAN", "venom", "BITE", ("MOST TOXIC SNAKE VENOM", "the most toxic venom"),
     [("1 BITE ≈ 100 ADULTS (ESTIMATE)", "by some estimates"), ("NO RECORDED DEATHS", "no deaths have")])
notes(f, [("SW QUEENSLAND · NE SOUTH AUSTRALIA", "in the far southwest"), ("BRAIDED CHANNELS · RARE FLOODS", "crossed by braided"),
          ("1882 … 1972 · 90 YEARS UNSEEN", "the last known specimen"), ("WINDORAH · 13 LIVE SNAKES", "near the town of"),
          ("DARKER IN WINTER · PALER IN SUMMER", "changes colour with")])
P("#3", "THE CHANNEL COUNTRY", "AUSTRALIA", f, "MOST TOXIC SNAKE VENOM", "darwin")

f = "darwin"
ttag(f, 2, "BOX JELLYFISH", "venom", "STING", ("MOST VENOMOUS ANIMAL IN THE SEA", "the most venomous animal"),
     [("4 × 15 TENTACLES · UP TO 10 FT", "from each of its"), ("24 EYES", "it has 24")])
notes(f, [("THE TOP END", "a region called"), ("STINGER SEASON · OCT → JUN", "from october to"),
          ("AUSTRALIA: 64+ DEATHS SINCE 1884", "at least 64"), ("BADLY STUNG? NEEDS EMERGENCY HELP", "anyone badly stung")])
P("#2", "DARWIN", "AUSTRALIA", f, "MOST VENOMOUS ANIMAL IN THE SEA", "choco")

f = "choco"
ttag(f, 1, "GOLDEN POISON FROG", "poison", "TOUCH", ("1 MG ≈ 10 PEOPLE", "enough to kill 10"),
     [("~20× MORE TOXIC THAN RELATIVES", "about 20 times"), ("ENDANGERED", "is endangered")],
     ref=["SAME TOXIN AS #10", w("the same family of", f)])
notes(f, [("ONE OF THE RAINIEST FORESTS ON EARTH", "one of the rainiest"), ("RANGE < 2,000 SQ MI", "less than 2"),
          ("~2 IN · DESCRIBED 1978", "described it in"), ("BRIGHT COLOR = WARNING", "its bright color"),
          ("CAPTIVE FROGS LOSE THEIR POISON", "frogs raised in")])
P("#1", "THE CHOCÓ RAINFOREST", "COLOMBIA", f, "1 MG ≈ 10 PEOPLE", "outro")

# ---------------- 11_outro ----------------
OUTRO = "var_01"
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

