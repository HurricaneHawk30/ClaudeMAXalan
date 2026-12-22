"""Edit decision list for video32 "10 Places Where Animals Outnumber People".
Built like video31: stills from src/<place>/ (minus rejects.txt) fill each section. Main device "ANIMALS vs PEOPLE"
(scoreboard.py): a two-part board slides up on the number words, both counters run up from zero, and the board
collapses into one amber ratio line. Times come from work/words_full.json and voice/timings.txt.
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

CROPS = {"aos_01": [0.03, 0.06, 0.5, 0.86]}
INSET = {"aos_02", "aos_04", "aos_01", "stp_02"}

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




S = {k: SEC[k] for k in ("big_major_cay", "aoshima", "okunoshima", "sable_island", "mongolia", "congress_bridge",
                         "st_paul", "south_georgia", "midway", "christmas_island", "outro")}

def board(t, dur=9.0, **kw):
    overlays.append({"type": "board", "t0": t - 0.6, "t1": t - 0.6 + dur, "count": 0.6, **kw})

def ratio(t, text, dur=5.0):
    overlays.append({"type": "board", "t0": t - 0.3, "t1": t - 0.3 + dur, "count": 0, "collapse": 0.05, "ratio": text})

# ---------------- 00_hook: South Georgia -> albatrosses -> Wisdom -> Austin -> Christmas Island ----------------
t_birds, t_bats, t_one = wt("there is an island"), wt("there is a city"), wt("and at number one")
t_here = wt("here the animals")
shots.append(shot("sgi_01", 0.0, t_here, IN(1.0, 1.10), 0.3, xin=0))
shots.append(shot("mid_01", t_here, t_bats, IN(1.0, 1.12), 0.3))
shots.append(shot("con_01", t_bats, t_one, IN(1.0, 1.10), 0.3))
shots.append({"frames": "maps/frames_christmas_island", "t0": t_one, "t1": S["big_major_cay"], "f0": 50, "xin": 0.3, "xout": 0.6})
ratio(t_here + 0.4, "ANIMALS vs PEOPLE", t_birds - t_here - 0.2)
overlays.append({"type": "brand", "t0": t_one + 2.2, "t1": S["big_major_cay"] - 0.3, "fin": 0.6, "fout": 0.4})

def P(num, name, sub, folder, badge, nxt):
    place(num, name, sub, folder, S[folder], S[nxt], badge)

w = lambda ph, f: wt(ph, S[f])
board(w("people living on the island", "big_major_cay"), 7.0, animal="pig", people=0, animals=60, alabel="PIGS",
      ratio="0 PEOPLE : 50-60 PIGS", collapse=3.6)
P("#10", "BIG MAJOR CAY", "THE BAHAMAS", "big_major_cay", "ZERO RESIDENTS", "aoshima")

board(w("by the end of", "aoshima"), 9.5, animal="cat", people=4, animals=80, alabel="CATS", ratio="1 PERSON : 20 CATS",
      collapse=w("that is 20 cats", "aoshima") - w("by the end of", "aoshima") + 0.6)
P("#9", "AOSHIMA", "JAPAN", "aoshima", "THE LAST CATS", "okunoshima")

board(w("nobody lives here", "okunoshima"), 8.0, animal="rabbit", people=0, atext="HUNDREDS", alabel="WILD RABBITS",
      ratio="0 RESIDENTS : HUNDREDS OF RABBITS", collapse=4.4)
P("#8", "OKUNOSHIMA", "JAPAN", "okunoshima", "ERASED FROM THE MAP", "sable_island")

board(w("but the island has", "sable_island"), 6.5, animal="horse", ptext="A FEW", animals=500, alabel="WILD HORSES", collapse=99)
board(w("every winter more than", "sable_island"), 8.0, animal="seal", ptext="A FEW", animals=80000, alabel="SEAL PUPS A YEAR",
      ratio="~500 HORSES · 80,000 SEAL PUPS", collapse=4.6)
P("#7", "SABLE ISLAND", "CANADA", "sable_island", "GRAVEYARD OF THE ATLANTIC", "mongolia")

t = w("at the end of", "mongolia")
board(t, w("most surprising number", "mongolia") - t + 0.4, animal="horse", people=3.6, pfmt="{:.1f} M", animals=58,
      afmt="{:.0f} M", alabel="LIVESTOCK", ratio="3.6 M PEOPLE : 58 M ANIMALS", collapse=w("about 16 animals", "mongolia") - t + 0.6)
t = w("mongolia has about", "mongolia")
board(t, 8.0, animal="horse", people=3.6, pfmt="{:.1f} M", animals=5, afmt="{:.0f} M", alabel="HORSES",
      ratio="5 M HORSES > 3.6 M PEOPLE", collapse=w("that means there", "mongolia") - t + 0.6)
P("#6", "MONGOLIA", "", "mongolia", "MORE HORSES THAN PEOPLE", "congress_bridge")

board(w("today up to one", "congress_bridge"), 9.0, animal="bat", people=1000000, animals=1500000, alabel="BATS",
      ratio="1,000,000 PEOPLE : 1,500,000 BATS", collapse=5.4)
P("#5", "CONGRESS AVENUE BRIDGE", "AUSTIN, USA", "congress_bridge", "ONE BRIDGE, 1.5 MILLION BATS", "st_paul")

t = w("about 400 people", "st_paul")
board(t, w("several hundred seals", "st_paul") - t + 4.6, animal="seal", people=400, atext="HUNDREDS OF THOUSANDS",
      alabel="FUR SEALS", ratio="1 PERSON : SEVERAL HUNDRED SEALS", collapse=w("several hundred seals", "st_paul") - t + 0.4)
P("#4", "SAINT PAUL ISLAND", "ALASKA", "st_paul", "THE TOWN THE SEALS BUILT", "south_georgia")

t = w("only about 16", "south_georgia")
board(t, 11.0, animal="penguin", people=16, atext="MILLIONS", alabel="ANIMALS", ratio="16 PEOPLE : MILLIONS",
      collapse=w("number in the millions", "south_georgia") - t + 1.0)
P("#3", "SOUTH GEORGIA", "SOUTH ATLANTIC", "south_georgia", "16 PEOPLE, MILLIONS OF ANIMALS", "midway")

t = w("today about 40", "midway")
board(t, 14.5, animal="albatross", people=40, animals=3000000, alabel="SEABIRDS", ratio="1 PERSON : 75,000 BIRDS",
      collapse=w("that is roughly", "midway") - t + 0.6)
P("#2", "MIDWAY ATOLL", "USA", "midway", "THE OLDEST WILD BIRD", "christmas_island")

board(w("about 1 700 people", "christmas_island"), 9.0, animal="crab", people=1700, animals=100000000, afmt="{:,.0f}+",
      alabel="RED CRABS", collapse=99)
ratio(w("today there are roughly", "christmas_island"), "1 PERSON : 60,000 CRABS", S["outro"] - w("today there are roughly", "christmas_island") - 0.6)
P("#1", "CHRISTMAS ISLAND", "AUSTRALIA", "christmas_island", "THE ISLAND TURNS RED", "outro")

# ---------------- 11_outro: the Exuma shallows from orbit ----------------
shots.append(shot("big_01", S["outro"], DURATION, IN(1.06, 1.0, (0.5, 0.55)), xout=0, inset=False))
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
