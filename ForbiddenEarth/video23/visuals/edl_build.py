"""Edit decision list for video23 "10 Towns With Rules You Won't Believe".
Shot times follow the word timestamps of voice/full.mp3 (work/words_full.json, work/sentences.txt);
sections follow voice/timings.txt. Stills live in src/<place>/<key>.<ext> (task 31 candidates).
python edl_build.py > edl.json      (fails if a still repeats within MIN_GAP seconds or a file is missing)
"""
import json, os, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_GAP = 120.0
DURATION = 610.5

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

def rule(text, t0, t_end):
    """video23 main device: the rule as a big official sign in the centre for 3.5 s, then it shrinks into the top-left corner."""
    overlays.append({"type": "rule", "text": text, "t0": t0, "t1": min(t0 + 12.0, t_end), "hold": 3.5})

# ---------------- 00_hook (0:00-0:23.6) ----------------
shots += [
    shot("sar_01",  0.00,  5.90, IN(1.0, 1.08), 0.3, xin=0),   # some towns have strange rules
    shot("vle_01",  5.90,  9.40, IN(1.0, 1.10), 0.25),          # move in only if you've had surgery
    shot("lon_06",  9.40, 11.90, IN(1.0, 1.10), 0.25),          # won't let you be buried there
    shot("whi_04", 11.90, 15.30, IN(1.0, 1.10), 0.25),          # locks itself off every night
    shot("oki_01", 15.30, 23.625, IN(1.0, 1.10), 0.3, xout=0.5),  # an island so sacred ... only one man
]
overlays.append({"type": "brand", "t0": 18.9, "t1": 23.3, "fin": 0.9, "fout": 0.5})

SECTIONS = [
  ("#10", "MONOWI", "NEBRASKA, USA", "frames_monowi", 23.625, 79.125,
   ["mon_02", "mon_01", "mon_04", "mon_03", "mon_06", "mon_08", "mon_05", "mon_07", "mon_09", "MAP", "mon_10", "mon_11", "mon_12"], "POPULATION: 1", 38.4),
  ("#9", "KENNESAW", "GEORGIA, USA", "frames_kennesaw", 79.125, 130.9,
   ["ken_01", "ken_03", "ken_06", "ken_02", "ken_04", "ken_07", "ken_11", "ken_05", "ken_10", "ken_09", "MAP"], "MUST OWN A GUN", 91.5),
  ("#8", "SARK", "CHANNEL ISLANDS", "frames_sark", 130.9, 183.95,
   ["sar_02", "sar_04", "sar_06", "sar_05", "sar_03", "sar_08", "sar_09", "sar_07", "sar_10", "sar_14", "sar_11", "MAP"], "NO CARS", 140.0),
  ("#7", "KAMIKATSU", "JAPAN", "frames_kamikatsu", 183.95, 241.175,
   ["kam_03", "kam_02", "kam_07", "kam_04", "kam_06", "kam_01", "kam_08", "kam_09", "kam_05", "kam_10", "kam_11", "MAP"], "45 BINS", 208.1),
  ("#6", "MONACO", "MONTE CARLO", "frames_monaco", 241.175, 293.725,
   ["mco_07", "mco_02", "mco_01", "mco_12", "mco_05", "mco_04", "mco_13", "mco_03", "mco_11", "mco_10", "mco_09", "mco_08", "MAP"], "LOCALS CAN'T PLAY", 260.2),
  ("#5", "WHITTIER", "ALASKA, USA", "frames_whittier", 293.725, 348.475,
   ["whi_01", "whi_02", "whi_03", "whi_10", "whi_13", "whi_05", "whi_06", "whi_08", "MAP", "whi_09", "whi_12", "whi_07", "whi_11", "whi_14"], "TUNNEL CLOSED", 336.0),
  ("#4", "GREEN BANK", "WEST VIRGINIA, USA", "frames_green_bank", 348.475, 414.425,
   ["grb_02", "grb_03", "grb_04", "grb_12", "grb_07", "grb_09", "grb_06", "grb_10", "grb_08", "grb_05", "MAP"], "NO WI-FI", 380.3),
  ("#3", "VILLA LAS ESTRELLAS", "ANTARCTICA", "frames_villa_las_estrellas", 414.425, 470.0,
   ["vle_02", "vle_04", "vle_03", "vle_05", "vle_07", "vle_09", "vle_10", "vle_08", "vle_11", "MAP"], "APPENDIX REQUIRED", 439.2),
  ("#2", "LONGYEARBYEN", "SVALBARD, NORWAY", "frames_longyearbyen", 470.0, 526.65,
   ["lon_01", "lon_03", "lon_02", "lon_07", "lon_08", "lon_06", "lon_09", "lon_05", "lon_10", "lon_13", "lon_14", "lon_11", "lon_12", "MAP"], "NO BURIALS · NO CATS", 484.7),
  ("#1", "OKINOSHIMA", "JAPAN", "frames_okinoshima", 526.65, 596.9,
   ["oki_11", "oki_03", "oki_04", "oki_05", "oki_07", "oki_08", "oki_09", "oki_06", "oki_02", "oki_10", "oki_12", "oki_13", "MAP"], "ONLY ONE MAN", 587.4),
]
for num, name, sub, frames, a, b, keys, text, t_rule in SECTIONS:
    P(num, name, sub, frames, a, b, keys, None)
    rule(text, t_rule, b - 0.8)

# ---------------- 11_outro ----------------
shots.append(shot("oki_14", 596.9, DURATION, IN(1.0, 1.06), xout=0))
overlays.append({"type": "endcard", "t0": 597.4, "t1": DURATION, "fin": 1.2, "fout": 0.6})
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
