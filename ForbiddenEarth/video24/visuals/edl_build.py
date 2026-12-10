"""Edit decision list for video24 "10 Borders So Strange They Seem Fake".
Shot times follow the word timestamps of voice/full.mp3 (work/words_full.json, work/sentences.txt);
sections follow voice/timings.txt. Stills live in src/<place>/<key>.<ext> (task 32 candidates).
python edl_build.py > edl.json      (fails if a still repeats within MIN_GAP seconds or a file is missing)
"""
import json, os, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_GAP = 120.0
DURATION = 591.65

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
# video24 main device: the border itself is drawn over a still (static) frame as an animated dashed line, with the two
# sides tinted amber / blue and labelled. Each place has one or two such border shots, timed to the line about the border.
MOVES = [IN(1.0, 1.10), IN(1.0, 1.08), PAN(0.35, 0.65, 1.12), IN(1.0, 1.10), TILT(0.35, 0.6, 1.1), IN(1.0, 1.08)]
STILL = IN(1.0, 1.0)

def seq(keys, t0, t1, frames):
    keys = [k for k in keys if k == "MAP" or (k[0] if isinstance(k, tuple) else k) in FILES]
    if not keys: return []
    n = len(keys); step = (t1 - t0) / n; out = []
    for i, k in enumerate(keys):
        a, b = t0 + i * step, (t1 if i == n - 1 else t0 + (i + 1) * step)
        if k == "MAP":
            out.append({"frames": f"maps/{frames}", "t0": a, "t1": b, "f0": 104, "xin": 0.6, "xout": 0.6})
        elif isinstance(k, tuple):
            out.append(shot(k[0], a, b, k[1]))
        else:
            out.append(shot(k, a, b, OUT(1.12, 1.0) if i == n - 1 else MOVES[i % len(MOVES)]))
    return out

def border(key, t0, t1, **ov):
    """A static shot with the border drawn over it (from t0 + 0.4 s, the line takes `draw` seconds)."""
    overlays.append({"type": "border", "t0": t0 + 0.4, "t1": t1, **ov})
    return [shot(key, t0, t1, STILL)]

def P(num, name, sub, frames, card, nxt, parts, badge):
    """parts: a list of key lists and border shots [("B", key, t0, t1, overlay)]; key lists fill the gaps evenly."""
    t, items = card + 6.625, []
    for i, part in enumerate(parts):
        if part and part[0] == "B":
            _, key, a, b, ov = part
            items += border(key, a, b, **ov); t = b
        else:
            end = next((p[2] for p in parts[i + 1:] if p and p[0] == "B"), nxt)
            items += seq(part, t, end, frames); t = end
    place(num, name, sub, frames, card, card + 3.125, card + 6.625, nxt - 0.8, items, badge=badge)

A, Bs = "A", "B"
def lab(text, x, y, side): return {"text": text, "x": x, "y": y, "side": side}

# ---------------- 00_hook (0:00-0:25.7) ----------------
shots += [
    shot("bir_01",  0.00,  7.20, IN(1.0, 1.08), 0.3, xin=0),   # borders are supposed to be simple
    shot("has_02",  7.20, 12.00, IN(1.0, 1.10), 0.25),          # a library in two countries
    shot("dio_09", 12.00, 15.10, IN(1.0, 1.10), 0.25),          # look across at tomorrow
    shot("phe_01", 15.10, 18.50, IN(1.0, 1.10), 0.25),          # changes country every six months
    shot("baa_02", 18.50, 25.675, IN(1.0, 1.10), 0.3, xout=0.5),  # the border runs through houses
]
overlays.append({"type": "brand", "t0": 20.6, "t1": 25.3, "fin": 0.9, "fout": 0.5})

# #10 Point Roberts
P("#10", "POINT ROBERTS", "WASHINGTON, USA", "frames_point_roberts", 25.675, 74.9, [
    ["prt_02", "prt_03", "prt_10"],
    ("B", "prt_01", 42.7, 55.4, {"lines": [[(0.985, 0.525), (0.66, 0.525), (0.283, 0.525), (0.47, 0.83)]], "draw": 2.2,
        "tint": [{"side": A, "pts": [(0, 0), (1, 0), (1, 0.525), (0, 0.525)]}],
        "labels": [lab("CANADA", 0.62, 0.30, A), lab("USA", 0.53, 0.68, Bs)]}),
    ["prt_05", "prt_13", "prt_12", "prt_09", "prt_06", "MAP", "prt_07", "prt_08"],
], "USA, BUT VIA CANADA")

# #9 Märket
P("#9", "MÄRKET", "BALTIC SEA", "frames_market", 74.9, 128.625, [
    ["mar_09"],
    ("B", "mar_01", 85.3, 96.2, {"lines": [[(0.52, 0.12), (0.52, 0.92)]], "draw": 1.4,
        "labels": [lab("SWEDEN", 0.18, 0.22, Bs), lab("FINLAND", 0.84, 0.22, A)]}),
    ["mar_06", "mar_07", "mar_05", "mar_08", "MAP", "mar_02"],
    ("B", "mar_04", 112.7, 123.3, {"lines": [[(0.36, 1.0), (0.36, 0.63), (0.565, 0.55), (0.565, 0.36)]], "draw": 2.0,
        "tint": [{"side": A, "pts": [(0.36, 1.0), (0.36, 0.63), (0.565, 0.55), (0.565, 0.36), (1, 0.36), (1, 1)]},
                 {"side": Bs, "pts": [(0, 0.36), (0.565, 0.36), (0.565, 0.55), (0.36, 0.63), (0.36, 1.0), (0, 1)]}],
        "labels": [lab("SWEDEN", 0.17, 0.80, Bs), lab("FINLAND", 0.80, 0.80, A)]}),
    ["mar_03"],
], "BUILT ON THE WRONG SIDE")

# #8 Llívia
P("#8", "LLÍVIA", "CERDANYA, SPAIN", "frames_llivia", 128.625, 179.3, [
    ["lli_02", "lli_04", "lli_12", "lli_10", "lli_06"],
    ("B", "lli_01", 156.3, 167.6, {"lines": [[(0.02, 0.36), (0.33, 0.28), (0.62, 0.30), (0.79, 0.42), (0.71, 0.63),
                                              (0.40, 0.66), (0.04, 0.62), (0.02, 0.36)]], "draw": 2.4,
        "tint": [{"side": A, "pts": [(0.02, 0.36), (0.33, 0.28), (0.62, 0.30), (0.79, 0.42), (0.71, 0.63), (0.40, 0.66), (0.04, 0.62)]}],
        "labels": [lab("SPAIN", 0.40, 0.47, A), lab("FRANCE", 0.86, 0.20, Bs)]}),
    ["lli_08", "MAP", "lli_03", "lli_07", "lli_09"],
], "SPAIN INSIDE FRANCE")

# #7 Büsingen
P("#7", "BÜSINGEN", "GERMANY, INSIDE SWITZERLAND", "frames_busingen", 179.3, 224.7, [
    ("B", "bus_03", 185.925, 196.3, {"lines": [[(0.62, 0.31), (0.98, 0.27), (0.99, 0.66), (0.80, 0.70), (0.72, 0.52), (0.62, 0.31)]],
        "draw": 2.2, "tint": [{"side": A, "pts": [(0.62, 0.31), (0.98, 0.27), (0.99, 0.66), (0.80, 0.70), (0.72, 0.52)]}],
        "labels": [lab("GERMANY", 0.84, 0.45, A), lab("SWITZERLAND", 0.30, 0.42, Bs)]}),
    ["bus_02", "bus_01", "bus_09", "bus_04", "bus_05", "bus_06", "MAP", "bus_11", "bus_10", "bus_12", "bus_07"],
], "GERMANY INSIDE SWITZERLAND")

# #6 Haskell Free Library and Opera House
P("#6", "HASKELL LIBRARY", "DERBY LINE / STANSTEAD", "frames_haskell", 224.7, 287.9, [
    ["has_03", "has_13", "has_01", "has_04"],
    ("B", "has_05", 246.4, 254.0, {"lines": [[(0.04, 0.85), (0.66, 0.64)]], "draw": 1.6,
        "labels": [lab("USA", 0.72, 0.84, Bs), lab("CANADA", 0.22, 0.60, A)]}),
    ["has_12", "has_10", "has_02", "has_08", "MAP", "has_14", "has_09"],
], "ONE BUILDING, TWO COUNTRIES")

# #5 Diomede Islands
P("#5", "DIOMEDE ISLANDS", "BERING STRAIT", "frames_diomede", 287.9, 345.4, [
    ["dio_13", "dio_11", "dio_05", "dio_10"],
    ("B", "dio_01", 308.5, 321.6, {"lines": [[(0.525, 0.02), (0.525, 0.98)]], "draw": 1.6,
        "tint": [{"side": Bs, "pts": [(0, 0), (0.525, 0), (0.525, 1), (0, 1)]}, {"side": A, "pts": [(0.525, 0), (1, 0), (1, 1), (0.525, 1)]}],
        "labels": [lab("RUSSIA · TUESDAY", 0.25, 0.08, Bs), lab("USA · MONDAY", 0.78, 0.08, A)]}),
    ["dio_02", "dio_03", "dio_06", "MAP", "dio_07", "dio_08"],
], "21 HOURS APART")

# #4 Bir Tawil (no flags of self-declared "kingdoms", no people)
P("#4", "BIR TAWIL", "BETWEEN EGYPT AND SUDAN", "frames_bir_tawil", 345.4, 400.125, [
    ["bir_14", "bir_02"],
    ("B", "bir_01", 359.2, 374.5, {"lines": [[(0.0, 0.265), (1.0, 0.265)], [(0.94, 0.265), (0.86, 0.69), (0.40, 0.765), (0.005, 0.265)]],
        "draw": 2.6, "tint": [{"side": A, "pts": [(0.005, 0.265), (0.94, 0.265), (0.86, 0.69), (0.40, 0.765)]}],
        "labels": [lab("1899 LINE", 0.50, 0.17, A), lab("1902 LINE", 0.72, 0.82, Bs), lab("BIR TAWIL", 0.55, 0.47, A)]}),
    ["bir_04", "bir_03", "MAP", "bir_06", "bir_09", "bir_08", "bir_07", "bir_11", "bir_12"],
], "NOBODY'S LAND")

# #3 Dahala Khagrabari
P("#3", "DAHALA KHAGRABARI", "INDIA / BANGLADESH (UNTIL 2015)", "frames_dahala", 400.125, 457.975, [
    ["dah_05", "dah_02", "MAP"],
    ("B", "dah_01", 423.8, 440.0, {"lines": [[(0.468, 0.50), (0.535, 0.43), (0.545, 0.52), (0.48, 0.565), (0.468, 0.50)]], "draw": 1.6,
        "labels": [lab("ENCLAVE INSIDE AN ENCLAVE INSIDE AN ENCLAVE", 0.66, 0.07, A)]}),
    ["dah_03", "dah_06", "dah_04", "dah_07", "dah_08", "dah_09"],
], "ENCLAVE³")

# #2 Pheasant Island (Louis XIV only as a 17th-century engraving, general view)
P("#2", "PHEASANT ISLAND", "BIDASOA RIVER", "frames_pheasant", 457.975, 510.5, [
    ["phe_03", "phe_12", "phe_02", "phe_06", "phe_07", "phe_08", "phe_11", "MAP"],
    ("B", "phe_01", 496.8, 504.6, {"lines": [[(0.05, 0.67), (0.30, 0.70), (0.62, 0.68), (0.80, 0.63), (0.78, 0.40), (0.62, 0.28),
                                              (0.47, 0.27), (0.38, 0.36), (0.30, 0.52), (0.10, 0.60), (0.05, 0.67)]], "draw": 1.8,
        "tint": [{"side": A, "pts": [(0.05, 0.67), (0.30, 0.70), (0.62, 0.68), (0.80, 0.63), (0.78, 0.40), (0.62, 0.28), (0.47, 0.27), (0.38, 0.36), (0.30, 0.52), (0.10, 0.60)]}],
        "labels": [lab("FEB–JUL · SPAIN", 0.26, 0.10, A), lab("AUG–JAN · FRANCE", 0.74, 0.10, Bs)]}),
    ["phe_09", "phe_10"],
], "6 MONTHS SPAIN, 6 MONTHS FRANCE")

# #1 Baarle
P("#1", "BAARLE", "BELGIUM / NETHERLANDS", "frames_baarle", 510.5, 578.85, [
    ["baa_13", "baa_14", "baa_11", "MAP", "baa_09"],
    ("B", "baa_04", 537.7, 546.9, {"lines": [[(0.46, 0.0), (0.49, 1.0)]], "draw": 1.6,
        "tint": [{"side": A, "pts": [(0, 0), (0.46, 0), (0.49, 1), (0, 1)]}, {"side": Bs, "pts": [(0.46, 0), (1, 0), (1, 1), (0.49, 1)]}],
        "labels": [lab("BELGIUM", 0.22, 0.30, A), lab("NETHERLANDS", 0.76, 0.30, Bs)]}),
    ["baa_07", "baa_03", "baa_08", "baa_06", "baa_12", "baa_05", "baa_01"],
], "WHERE'S YOUR FRONT DOOR?")

# ---------------- 11_outro ----------------
shots.append(shot("phe_04", 578.85, DURATION, IN(1.0, 1.06), xout=0))
overlays.append({"type": "endcard", "t0": 579.35, "t1": DURATION, "fin": 1.2, "fout": 0.6})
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
