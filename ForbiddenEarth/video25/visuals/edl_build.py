"""Edit decision list for video25 "10 Ancient Places Built to Trap Sunlight".
Shot times follow the word timestamps of voice/full.mp3 (work/words_full.json, work/sentences.txt);
sections follow voice/timings.txt. Stills live in src/<place>/<key>.<ext>; schematic plates in src/diagrams.
python edl_build.py > edl.json      (fails if a still repeats within MIN_GAP seconds or a file is missing)
"""
import json, os, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_GAP = 120.0
DURATION = 640.45

FILES = {os.path.splitext(os.path.basename(p))[0]: os.path.relpath(p, HERE)
         for p in glob.glob(os.path.join(HERE, "src", "*", "*")) if p.endswith((".jpg", ".png"))}
BEAMS = json.load(open(os.path.join(HERE, "src", "diagrams", "beams.json")))
SKIP = (set(sys.argv[sys.argv.index("--skip") + 1].split(",")) if "--skip" in sys.argv else set()) | {l.split()[0] for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rejects.txt")) if l.strip()}
DRAFT = "--draft" in sys.argv     # missing stills -> grey placeholder cards in work/ph (layout check only)
PORTRAIT = {"new_01", "new_04", "new_05", "new_06", "ang_03"}     # shown as an inset over a blurred copy

IN = lambda s0=1.0, s1=1.10, c0=(0.5, 0.5), c1=None: {"s0": s0, "s1": s1, "c0": list(c0), "c1": list(c1 or c0)}
OUT = lambda s0=1.12, s1=1.0, c0=(0.5, 0.5), c1=None: {"s0": s0, "s1": s1, "c0": list(c0), "c1": list(c1 or c0)}
PAN = lambda a, b, s=1.15, y=0.5: {"s0": s, "s1": s, "c0": [a, y], "c1": [b, y]}
TILT = lambda a, b, s=1.15, x=0.5: {"s0": s, "s1": s, "c0": [x, a], "c1": [x, b]}
STILL = IN(1.0, 1.0)

def placeholder(key):
    p = os.path.join(HERE, "work", "ph", key + ".jpg")
    if not os.path.exists(p):
        from PIL import Image, ImageDraw, ImageFont
        os.makedirs(os.path.dirname(p), exist_ok=True)
        im = Image.new("RGB", (1920, 1080), (54, 58, 62)); d = ImageDraw.Draw(im)
        d.text((960, 540), key, font=ImageFont.truetype(os.path.join(HERE, "fonts", "Oswald-Bold.ttf"), 160), fill=(150, 156, 160), anchor="mm")
        im.save(p, quality=80)
    return os.path.relpath(p, HERE)

def shot(key, t0, t1, move=None, x=0.6, **kw):
    if DRAFT and key not in FILES: FILES[key] = placeholder(key)
    if key in PORTRAIT and "inset" not in kw: kw["inset"] = True
    return {"src": FILES.get(key, f"src/MISSING/{key}"), "t0": t0, "t1": t1, "move": move or IN(), "xin": x, "xout": x, **kw}

shots, overlays = [], []
ok = lambda k: k == "MAP" or ((k in FILES or DRAFT) and k not in SKIP)

def place(num, name, sub, frames, t_card, t_map, t_lower, t_end, items, badge=None):
    if badge:   # plate, bottom-left: appears with "Number ...", holds ~6 s (ends before the lower third)
        overlays.append({"type": "badge", "text": badge, "t0": t_card + 0.4, "t1": t_lower - 0.1, "fin": 0.5, "fout": 0.5})
    shots.append({"card": True, "bg_map": f"maps/{frames}", "num": num, "name": name, "sub": sub,
                  "t0": t_card, "t1": t_map, "xin": 0.5, "xout": 0.5})
    shots.append({"frames": f"maps/{frames}", "t0": t_map, "t1": t_lower, "xin": 0.5, "xout": 0.6})
    shots.extend(items)
    overlays.append({"type": "lower", "num": num, "text": f"{name}, {sub}", "t0": t_lower + 0.1, "t1": t_end})

MOVES = [IN(1.0, 1.10), IN(1.0, 1.08), PAN(0.35, 0.65, 1.12), IN(1.0, 1.10), TILT(0.35, 0.6, 1.1), IN(1.0, 1.08)]

def seq(keys, t0, t1, frames):
    keys = [k for k in keys if ok(k)]
    if not keys: return []
    n = len(keys); step = (t1 - t0) / n; out = []
    for i, k in enumerate(keys):
        a, b = t0 + i * step, (t1 if i == n - 1 else t0 + (i + 1) * step)
        if k == "MAP":
            out.append({"frames": f"maps/{frames}", "t0": a, "t1": b, "f0": 104, "xin": 0.6, "xout": 0.6})
        else:
            out.append(shot(k, a, b, OUT(1.12, 1.0) if i == n - 1 else MOVES[i % len(MOVES)]))
    return out

def beam(key, t0, t1, ovs):
    """A static plate / still with the beam drawn over it. ovs: overlays with t0/t1 relative to the shot."""
    for ov in ovs:
        o = dict(ov); o.setdefault("type", "beam")
        o["t0"] = t0 + o.pop("a", 0.4); o["t1"] = t1 - o.pop("b", 0.0)
        if o["type"] == "beam" and "beams" not in o: o["beams"] = BEAMS[key]
        overlays.append(o)
    return [shot(key, t0, t1, STILL)]

def P(num, name, sub, frames, card, nxt, parts, badge):
    """parts: key lists and fixed shots ("B", key, t0, t1, [overlays]) / ("S", key, t0, t1, move);
    key lists fill the gaps between fixed shots evenly."""
    t, items = card + 6.625, []
    for i, part in enumerate(parts):
        if part and part[0] in ("B", "S"):
            _, key, a, b, extra = part
            if part[0] == "B": items += beam(key, a, b, extra)
            elif ok(key): items.append(shot(key, a, b, extra))
            t = b
        else:
            end = next((p[2] for p in parts[i + 1:] if p and p[0] in ("B", "S")), nxt)
            items += seq(part, t, end, frames); t = end
    place(num, name, sub, frames, card, card + 3.125, card + 6.625, nxt - 0.8, items, badge=badge)

def lab(text, x, y): return {"text": text, "x": x, "y": y}
EQX, DEC, JUN = "MAR 20 · SEP 22", "DEC 21", "JUN 21"

# ---------------- 00_hook (0:00-0:29.8) ----------------
hook = [("ang_04", 0.00, 8.20, IN(1.0, 1.08)),      # people with no telescopes ... monuments like machines
        ("mna_01", 8.20, 13.82, IN(1.0, 1.10)),     # they catch the sun on exactly the right day
        ("abu_09", 13.82, 18.84, IN(1.0, 1.10)),    # sunlight reaches three gods but never the fourth
        ("chi_05", 18.84, 24.80, IN(1.0, 1.10)),    # a serpent of light crawls down the stairs
        ("new_01", 24.80, 29.80, IN(1.0, 1.06))]    # sun walks in for just 17 minutes a year
hook = [h for h in hook if ok(h[0])]
for i, (k, a, b, m) in enumerate(hook):
    shots.append(shot(k, a, b, m, 0.3, **({"xin": 0} if i == 0 else {})))
overlays.append({"type": "brand", "t0": 25.0, "t1": 29.4, "fin": 0.9, "fout": 0.5})

# #10 Goseck
P("#10", "GOSECK CIRCLE", "GERMANY", "frames_goseck", 29.8, 91.8, [
    ["gos_04", "gos_03", "gos_05", "gos_13", "gos_17", "gos_14"],
    ("B", "goseck_plan", 62.2, 70.6, [{"draw": 2.4, "stagger": 1.6, "date": DEC,
        "labels": [lab("SUNRISE", 0.80, 0.66), lab("SUNSET", 0.20, 0.66)]}]),
    ["gos_15", "MAP", "gos_12", "gos_08", "gos_01", "gos_02"],
], "7,000 YEARS OLD")

# #9 Modhera
P("#9", "MODHERA SUN TEMPLE", "GUJARAT, INDIA", "frames_modhera", 91.8, 149.85, [
    ["mod_01", "mod_14", "mod_12", "mod_10"],
    ("B", "modhera_plan", 116.0, 129.8, [{"draw": 3.2, "date": EQX, "labels": [lab("FIRST LIGHT", 0.10, 0.31)]}]),
    ["mod_08", "mod_07", "mod_09", "mod_06", "MAP", "mod_04", "mod_02"],
], "FIRST LIGHT ON THE GOD")

# #8 Mnajdra
P("#8", "MNAJDRA", "MALTA", "frames_mnajdra", 149.85, 208.875, [
    ["mna_03", "mna_07", "mna_08", "mna_04"],
    ("B", "mnajdra_plan", 171.5, 193.0, [
        {"beams": BEAMS["mnajdra_plan"][:1], "b": 10.8, "draw": 2.2, "date": EQX, "labels": [lab("EQUINOX", 0.40, 0.84)]},
        {"beams": BEAMS["mnajdra_plan"][1:], "a": 11.4, "draw": 2.0, "date": "JUN 21 · DEC 21",
         "labels": [lab("SOLSTICES", 0.62, 0.84)]}]),
    ["mna_05", "mna_02", "mna_09", "MAP", "mna_11", "mna_13"],
], "A CALENDAR IN STONE")

# #7 Fajada Butte (closed to the public: no climbing shots)
P("#7", "FAJADA BUTTE", "NEW MEXICO, USA", "frames_fajada", 208.875, 272.8, [
    ["faj_01", "faj_05", "faj_02", "faj_03", "faj_12"],
    ("B", "fajada_dagger", 239.3, 248.6, [{"draw": 3.0, "sun_r": 28, "date": JUN, "labels": [lab("NOON", 0.60, 0.10)]}]),
    ["faj_09", "MAP", "faj_08", "faj_11", "faj_10", "faj_07"],
], "DAGGER OF LIGHT")

# #6 Karnak
P("#6", "KARNAK", "LUXOR, EGYPT", "frames_karnak", 272.8, 328.2, [
    ["kar_11", "kar_05", "kar_08", "kar_09", "kar_14", "kar_04", "MAP"],
    ("B", "karnak_axis", 307.0, 320.6, [{"draw": 4.0, "date": DEC}]),
    ["kar_06", "kar_13"],
], "DEC 21 SUNRISE")

# #5 Angkor Wat
P("#5", "ANGKOR WAT", "CAMBODIA", "frames_angkor", 328.2, 379.375, [
    ["ang_09", "ang_11", "ang_13", "ang_07"],
    ("B", "angkor_axis", 351.7, 357.6, [{"draw": 1.6, "sun_r": 30, "date": EQX}]),
    ["ang_01", "ang_03", "ang_02", "ang_05", "MAP", "ang_06", "ang_14"],
], "SUN ON THE CROWN")

# #4 Chichén Itzá
P("#4", "CHICHÉN ITZÁ", "YUCATÁN, MEXICO", "frames_chichen_itza", 379.375, 437.475, [
    ["chi_06", "chi_10", "chi_14", "chi_12"],
    ("S", "chichen_serpent", 405.4, 411.2, STILL),
    ("B", "chichen_serpent_lit", 411.2, 418.3, [{"type": "datechip", "text": EQX, "a": -5.4, "fin": 0.5, "fout": 0.5}]),
    ["chi_01", "chi_02", "chi_05", "chi_03", "MAP", "chi_04", "chi_13"],
], "THE SERPENT DESCENDS")

# #3 Maeshowe
P("#3", "MAESHOWE", "ORKNEY, SCOTLAND", "frames_maeshowe", 437.475, 497.125, [
    ["mae_03", "mae_01", "mae_05", "mae_02", "mae_12"],
    ("B", "maeshowe_section", 467.1, 476.4, [{"draw": 2.6, "date": DEC, "labels": [lab("SUNSET", 0.08, 0.66)]}]),
    ["mae_07", "mae_15", "MAP", "mae_13", "mae_14", "mae_16"],
], "SUNSET IN THE TOMB")

# #2 Abu Simbel
P("#2", "ABU SIMBEL", "ASWAN, EGYPT", "frames_abu_simbel", 497.125, 563.75, [
    ["abu_01", "abu_18", "abu_04"],
    ("B", "abu_simbel_plan", 520.2, 535.9, [{"draw": 3.6, "date": "FEB 22 · OCT 22"}]),
    ["abu_09", "abu_07"],
    ("S", "abu_17", 546.6, 551.2, IN(1.0, 1.08)),
    ["abu_12", "abu_10", "abu_13", "MAP", "abu_14", "abu_02"],
], "PTAH STAYS IN THE DARK")

# #1 Newgrange
P("#1", "NEWGRANGE", "BOYNE VALLEY, IRELAND", "frames_newgrange", 563.75, 627.25, [
    ["new_03", "new_08", "new_13", "new_11", "new_18", "new_04", "MAP"],
    ("B", "newgrange_section", 597.7, 604.4, [{"draw": 2.6, "date": DEC}]),
    ("S", "new_07", 604.4, 610.4, IN(1.0, 1.08)),
    ["new_01", "new_15", "new_10", "new_12"],
], "17 MINUTES A YEAR")

# ---------------- 11_outro ----------------
shots.append(shot("ang_10" if ok("ang_10") else "new_14", 627.25, DURATION, IN(1.0, 1.06), xout=0))
overlays.append({"type": "endcard", "t0": 627.75, "t1": DURATION, "fin": 1.2, "fout": 0.6})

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
ts = sorted((s["t0"], s["t1"]) for s in shots)
for (a0, a1), (b0, b1) in zip(ts, ts[1:]):
    if b0 - a1 > 0.05: errors.append(f"gap {a1:.2f}-{b0:.2f}")
if errors and "--force" not in sys.argv:
    print("\n".join(errors), file=sys.stderr); sys.exit(1)
print(json.dumps({"duration": DURATION, "audio": "../voice/full.mp3", "shots": shots, "overlays": overlays}, indent=1))
