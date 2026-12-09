"""Edit decision list for video21 "10 Towns Slowly Poisoned by Their Own Industry".
Shot times follow the word timestamps of voice/full.mp3 (work/words_full.json, work/sentences.txt);
sections follow voice/timings.txt. Stills live in src/<place>/<key>.<ext> (task 29 candidates).
python edl_build.py > edl.json      (fails if a still repeats within MIN_GAP seconds or a file is missing)
"""
import json, os, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_GAP = 120.0
DURATION = 641.5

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

def tag(key, text):
    """THEN / NOW tag over the shot that shows `key` (video21 main device: old photo -> the same town today)."""
    for s in reversed(shots):     # the section shot, not the hook
        if s.get("src", "").split("/")[-1].startswith(key + "."):
            overlays.append({"type": "tag", "text": text, "t0": s["t0"] + 0.35, "t1": s["t1"] - 0.25, "fin": 0.4, "fout": 0.35})
            return
    print(f"tag: {key} not in the EDL", file=sys.stderr)

# ---------------- 00_hook (0:00-0:24.7) ----------------
shots += [
    shot("oro_01",  0.00,  4.70, IN(1.0, 1.08), 0.3, xin=0),   # towns built around a factory or a mine
    shot("lib_03",  4.70,  9.40, IN(1.0, 1.10), 0.25),          # slowly poisoning them
    shot("pic_01",  9.40, 12.40, IN(1.0, 1.12), 0.25),          # children played on hills of toxic dust
    shot("lov_01", 12.40, 15.50, IN(1.0, 1.12), 0.25),          # a school built on a chemical dump
    shot("nor_05", 15.50, 17.10, IN(1.25, 1.35, (0.3, 0.62)), 0.25),          # rivers turned red
    shot("kal_05", 17.10, 24.725, IN(1.0, 1.12), 0.3, xout=0.5),  # a village where people fell asleep
]
overlays.append({"type": "brand", "t0": 19.6, "t1": 24.2, "fin": 0.9, "fout": 0.5})

P("#10", "ANNISTON", "ALABAMA, USA", "frames_anniston", 24.725, 84.025,
  ["ann_03", "ann_01", "ann_04", "MAP", "ann_08", "ann_11", "ann_05", "ann_06", "ann_09", "ann_10", "ann_02", "ann_07"],
  "PCB TOWN")
P("#9", "LIBBY", "MONTANA, USA", "frames_libby", 84.025, 140.125,
  ["lib_01", "lib_05", "lib_02", "lib_12", "lib_04", "lib_08", "lib_11", "lib_09", "lib_14", "MAP"],
  "FIRST EMERGENCY")
P("#8", "PICHER", "OKLAHOMA, USA", "frames_picher", 140.125, 201.75,
  ["pic_07", "pic_01", "pic_08", "pic_03", "pic_02", "pic_13", "pic_11", "pic_09", "pic_18", "pic_04", "pic_06", "pic_05", "pic_14", "pic_15", "pic_16"],
  "GHOST TOWN")
P("#7", "LOVE CANAL", "NEW YORK, USA", "frames_love_canal", 201.75, 266.8,
  ["lov_10", "lov_12", "lov_11", "MAP", "lov_06", "lov_03", "lov_04", "lov_05", "lov_01", "lov_07"],
  "SCHOOL ON A DUMP")
P("#6", "KABWE", "ZAMBIA", "frames_kabwe", 266.8, 323.775,
  ["kab_04", "kab_07", "MAP", "kab_01", "kab_02", "kab_05", "kab_03", "kab_06"],
  "95% OF CHILDREN")
P("#5", "LA OROYA", "PERU", "frames_la_oroya", 323.775, 382.875,
  ["oro_04", "oro_01", "oro_n1", "oro_n3", "oro_03", "oro_13", "oro_07", "oro_05", "oro_06", "oro_08", "oro_09", "oro_10", "oro_14", "oro_11"],
  "99%")
P("#4", "MINAMATA", "JAPAN", "frames_minamata", 382.875, 445.25,
  ["min_01", "min_06", "min_08", "MAP", "min_09", "min_10", "min_07", "min_11", "min_02", "min_03", "min_04", "min_12", "min_05"],
  "MERCURY BAY")
P("#3", "DZERZHINSK", "RUSSIA", "frames_dzerzhinsk", 445.25, 505.1,
  ["dze_01", "dze_06", "dze_04", "dze_08", "dze_02", "MAP", "dze_n2", "dze_09", "dze_03", "dze_07"],
  "MOST POLLUTED")
P("#2", "NORILSK", "RUSSIA", "frames_norilsk", 505.1, 561.375,
  ["nor_17", "nor_01", "nor_11", "nor_10", "nor_12", "nor_02", "nor_n1", "nor_04", "nor_06", "nor_07", "nor_n3", ("nor_05", IN(1.25, 1.4, (0.72, 0.62))), "nor_18", "nor_14"],
  "RIVERS TURNED RED")
P("#1", "KALACHI", "KAZAKHSTAN", "frames_kalachi", 561.375, 627.525,
  ["kal_13", "kal_05", "kal_07", "kal_09", "kal_08", "kal_02", "kal_03", "MAP", "kal_06", "kal_10", "kal_12", "kal_04"],
  "THEY FELL ASLEEP")

# then and now
tag("ann_03", "1888"); tag("ann_01", "TODAY")
tag("oro_04", "1921"); tag("oro_01", "TODAY")
tag("nor_17", "1940s"); tag("nor_01", "TODAY")

# ---------------- 11_outro ----------------
shots.append(shot("lov_02", 627.525, DURATION, IN(1.0, 1.06), xout=0))
overlays.append({"type": "endcard", "t0": 628.025, "t1": DURATION, "fin": 1.2, "fout": 0.6})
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
