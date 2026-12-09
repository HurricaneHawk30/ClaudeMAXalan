"""Edit decision list for video22 "10 Places Where People Vanished Without a Trace".
Shot times follow the word timestamps of voice/full.mp3 (work/words_full.json, work/sentences.txt);
sections follow voice/timings.txt. Stills live in src/<place>/<key>.<ext> (task 30 candidates).
python edl_build.py > edl.json      (fails if a still repeats within MIN_GAP seconds or a file is missing)
"""
import json, os, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_GAP = 120.0
DURATION = 620.1

FILES = {os.path.splitext(os.path.basename(p))[0]: os.path.relpath(p, HERE)
         for p in glob.glob(os.path.join(HERE, "src", "*", "*")) if not p.endswith(".json")}

IN = lambda s0=1.0, s1=1.10, c0=(0.5, 0.5), c1=None: {"s0": s0, "s1": s1, "c0": list(c0), "c1": list(c1 or c0)}
OUT = lambda s0=1.12, s1=1.0, c0=(0.5, 0.5), c1=None: {"s0": s0, "s1": s1, "c0": list(c0), "c1": list(c1 or c0)}
PAN = lambda a, b, s=1.15, y=0.5: {"s0": s, "s1": s, "c0": [a, y], "c1": [b, y]}
TILT = lambda a, b, s=1.15, x=0.5: {"s0": s, "s1": s, "c0": [x, a], "c1": [x, b]}

def shot(key, t0, t1, move=None, x=0.6, **kw):
    return {"src": FILES.get(key, f"src/MISSING/{key}"), "t0": t0, "t1": t1, "move": move or IN(), "xin": x, "xout": x, **kw}

def inset(key, t0, t1, **kw):
    return shot(key, t0, t1, None, inset=True, **kw)

shots, overlays = [], []

def place(num, name, sub, frames, t_card, t_map, t_lower, t_end, items, lower=None, badge=None):
    if badge:   # age plate, bottom-left: appears with "Number ...", holds ~6 s (ends before the lower third)
        overlays.append({"type": "badge", "text": badge, "t0": t_card + 0.4, "t1": t_lower - 0.1, "fin": 0.5, "fout": 0.5})
    shots.append({"card": True, "bg_map": f"maps/{frames}", "num": num, "name": name, "sub": sub,
                  "t0": t_card, "t1": t_map, "xin": 0.5, "xout": 0.5})
    shots.append({"frames": f"maps/{frames}", "t0": t_map, "t1": t_lower, "xin": 0.5, "xout": 0.6})
    shots.extend(items)
    overlays.append({"type": "lower", "num": num, "text": lower or f"{name}, {sub}", "t0": t_lower + 0.1, "t1": t_end})

# Shots inside each place are spread evenly between the lower third and the next section, in the order of the narration.
# "MAP" repeats the end frame of that place's map zoom.
MOVES = [IN(1.0, 1.10), IN(1.0, 1.08), PAN(0.35, 0.65, 1.12), IN(1.0, 1.10), TILT(0.35, 0.6, 1.1), IN(1.0, 1.08)]

def seq(keys, t0, t1, frames):
    keys = [k for k in keys if k == "MAP" or (k[0] if isinstance(k, tuple) else k) in FILES]
    n = len(keys); step = (t1 - t0) / n; out = []
    for i, k in enumerate(keys):
        a, b = t0 + i * step, (t1 if i == n - 1 else t0 + (i + 1) * step)
        if k == "MAP":
            out.append({"frames": f"maps/{frames}", "t0": a, "t1": b, "f0": 104, "xin": 0.6, "xout": 0.6})
        elif isinstance(k, tuple):   # (key, move): a fixed crop, e.g. the river in a satellite pair with a caption on top
            out.append(shot(k[0], a, b, k[1]))
        else:
            out.append(shot(k, a, b, OUT(1.12, 1.0) if i == n - 1 else MOVES[i % len(MOVES)]))
    return out

def P(num, name, sub, frames, card, nxt, keys, badge):
    place(num, name, sub, frames, card, card + 3.125, card + 6.625, nxt - 0.8, seq(keys, card + 6.625, nxt, frames), badge=badge)

def last_seen(date, t1, left=True):
    """video22 main device: the section ends on its map, zoomed to the last known place, with a LAST SEEN cross-hair."""
    for s in reversed(shots):
        if s.get("frames") and s["t1"] <= t1 + 0.01 and not s.get("card"):
            overlays.append({"type": "lastseen", "text": date, "x": 0.5, "y": 0.5, "left": left,
                             "t0": s["t0"] + 0.5, "t1": s["t1"] - 0.2, "fin": 0.5, "fout": 0.4})
            return
    print(f"last_seen: no map before {t1}", file=sys.stderr)

# ---------------- 00_hook (0:00-0:27.2) ----------------
shots += [
    shot("ben_11",  0.00,  9.50, IN(1.0, 1.08), 0.3, xin=0),   # people go missing every day
    shot("cam_08",  9.50, 12.40, IN(1.0, 1.10), 0.25),          # a man who went for a walk
    shot("bas_09", 12.40, 15.80, IN(1.0, 1.10), 0.25),          # a pilot: "it's not an aircraft"
    shot("fla_09", 15.80, 20.20, IN(1.0, 1.10), 0.25),          # three lighthouse keepers gone from a tiny island
    shot("roa_08", 20.20, 27.15, IN(1.0, 1.12, (0.5, 0.35)), 0.3, xout=0.5),  # one word carved into a post
]
overlays.append({"type": "brand", "t0": 22.3, "t1": 26.8, "fin": 0.9, "fout": 0.5})

SECTIONS = [
  ("#10", "THE BENNINGTON TRIANGLE", "VERMONT, USA", "frames_bennington", 27.15, 86.475,
   ["ben_07", "ben_08", "ben_04", "ben_05", "ben_10", "ben_09", "ben_06", "ben_03", "ben_13", "ben_14", "ben_12", "MAP"], "1945–1950", "1 DEC 1946"),
  ("#9", "CAMERON HIGHLANDS", "MALAYSIA", "frames_cameron_highlands", 86.475, 144.2,
   ["cam_02", "cam_01", "cam_12", "cam_03", "cam_13", "cam_04", "cam_09", "cam_05", "MAP"], "WENT FOR A WALK", "26 MAR 1967"),
  ("#8", "BASS STRAIT", "AUSTRALIA", "frames_bass_strait", 144.2, 201.5,
   ["bas_13", "bas_11", "bas_02", "bas_10", "bas_03", "bas_06", "bas_04", "bas_05", "bas_01", "bas_08", "MAP"], '"NOT AN AIRCRAFT"', "21 OCT 1978"),
  ("#7", "DIAMOND SHOALS", "NORTH CAROLINA, USA", "frames_diamond_shoals", 201.5, 260.225,
   ["dia_01", "dia_05", "dia_02", "dia_11", "dia_06", "dia_07", "dia_10", "dia_09", "dia_08", "dia_04", "dia_12", "MAP"], "NO ONE ON BOARD", "JAN 1921"),
  ("#6", "THE BERMUDA TRIANGLE", "ATLANTIC OCEAN", "frames_bermuda_triangle", 260.225, 318.4,
   ["ber_04", "ber_01", "ber_02", "ber_07", "ber_05", "ber_03", "ber_06", "ber_08", "ber_09", "MAP"], "27 MEN, 6 PLANES", "5 DEC 1945"),
  ("#5", "MATO GROSSO", "BRAZIL", "frames_mato_grosso", 318.4, 370.8,
   ["mat_09", "mat_10", "mat_03", "mat_08", "mat_01", "mat_04", "mat_07", "mat_05", "mat_06", "mat_12", "MAP"], "LOST CITY OF Z", "MAY 1925"),
  ("#4", "HOWLAND ISLAND", "CENTRAL PACIFIC", "frames_howland", 370.8, 431.075,
   ["how_09", "how_10", "how_07", "how_08", "how_01", "how_02", "how_04", "how_06", "how_14", "how_03", "how_11", "how_12", "how_13", "MAP"], "NEVER FOUND", "2 JUL 1937"),
  ("#3", "THE FLANNAN ISLES", "SCOTLAND", "frames_flannan", 431.075, 487.5,
   ["fla_02", "fla_01", "fla_09", "fla_05", "fla_03", "fla_11", "fla_06", "fla_10", "fla_08", "fla_07", "MAP"], "THE LIGHT WENT DARK", "15 DEC 1900"),
  ("#2", "NORSE GREENLAND", "EASTERN SETTLEMENT", "frames_greenland", 487.5, 546.225,
   ["gre_09", "gre_10", "gre_12", "gre_13", "gre_01", "gre_03", "gre_07", "gre_02", "gre_08", "gre_05", "gre_06", "gre_11", "gre_14", "MAP"], "LAST RECORD: 1408", "1408"),
  ("#1", "ROANOKE ISLAND", "NORTH CAROLINA, USA", "frames_roanoke", 546.225, 606.0,
   ["roa_05", "roa_06", "roa_07", "roa_04", "roa_14", "roa_01", "roa_02", "roa_11", "roa_08", "roa_12", "roa_10", "roa_09", "roa_13", "MAP"], "CROATOAN", "AUG 1587"),
]
for num, name, sub, frames, a, b, keys, badge, seen in SECTIONS:
    P(num, name, sub, frames, a, b, keys, badge)
    # the map label sits left of the point when the route runs east of it -> LAST SEEN goes right
    last_seen(seen, b, left=frames not in ("frames_bass_strait", "frames_howland", "frames_roanoke"))

# ---------------- 11_outro ----------------
shots.append(shot("fla_04", 606.0, DURATION, IN(1.0, 1.06), xout=0))
overlays.append({"type": "endcard", "t0": 606.5, "t1": DURATION, "fin": 1.2, "fout": 0.6})
# ---------------- checks ----------------
errors, last = [], {}
for s in sorted(shots, key=lambda s: s["t0"]):
    src = s.get("src") if not s.get("card") else None
    if not src: continue
    if not os.path.exists(os.path.join(HERE, src)): errors.append(f"missing {src}")
    if src in last and s["t0"] - last[src] < MIN_GAP:
        errors.append(f"repeat {src}: {last[src]:.1f}s -> {s['t0']:.1f}s")
    last[src] = s["t1"]
for s in shots:
    if "frames" in s and not os.path.isdir(os.path.join(HERE, s["frames"])): errors.append(f"missing {s['frames']}")
if errors and "--force" not in sys.argv:
    print("\n".join(errors), file=sys.stderr); sys.exit(1)
print(json.dumps({"duration": DURATION, "audio": "../voice/full.mp3", "shots": shots, "overlays": overlays}, indent=1))
