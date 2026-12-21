"""Edit decision list for video28 "10 Towns That Had to Move".
Built like video27 (edl_build.py there): stills from src/<place>/ (minus rejects.txt) fill each section; fixed windows
carry the main device: the "moving arrow" (OLD -> NEW with the distance) over the map close-up, said on the distance
words, and rising water over Curon / Mologa / Hasankeyf. Times follow work/sentences.txt.
python edl_build.py > edl.json      (fails if a still repeats within MIN_GAP seconds or a file is missing)
"""
import json, os, sys, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
MIN_GAP = 120.0
DURATION = 680.6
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

def shot(key, t0, t1, move=None, x=0.6, **kw):
    if portrait(key) and "inset" not in kw: kw["inset"] = True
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
        idx = [88, 96, 72, 100, 80, 92, 64, 84, 102, 76][(i - 1) % 10]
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
    overlays.append({"type": "badge", "text": badge, "t0": card + 0.4, "t1": t_lower - 0.1, "fin": 0.5, "fout": 0.5})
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


def move(new, dist, bend=0.2, old=(0.5, 0.5), old_label="OLD", new_label="NEW"):
    dx = -(40 + 11 * len(old_label) + 18)               # OLD pill left of the dot: the map label sits to its right
    return {"type": "move", "old": list(old), "new": list(new), "dist": dist, "bend": bend,
            "old_label": old_label, "new_label": new_label, "old_dx": dx}

def water(level, depth, rise=3.5, bar=0.6):
    return {"type": "water", "level": level, "depth": depth, "rise": rise, "bar": bar}

# section cards at "Number N ..." (voice segment starts)
S = {"adaminaby": 25.125, "curon": 84.875, "mologa": 142.6, "heuersdorf": 208.225, "gibellina": 274.65,
     "hibbing": 339.525, "philae": 401.1, "hasankeyf": 467.05, "newtok": 534.9, "kiruna": 595.275, "outro": 669.0}

# ---------------- 00_hook: Hibbing house off its foundation -> Philae temple -> Kiruna under the aurora ----------------
# (no free photo of the Heuersdorf church on its transporter, so the "12 kilometers" line stays on Philae)
HOOK = [("hibbing", "hib_03", 0.0), ("philae", "phi_02", 5.36), ("philae", "phi_01", 11.14), ("kiruna", "kir_01", 16.9)]
hook_keys = [k for f, k, _ in HOOK if k in keys_of(f)]
cuts = [c for f, k, c in HOOK if k in keys_of(f)] + [S["adaminaby"]]
if cuts[0] != 0.0: cuts[0] = 0.0
for i, k in enumerate(hook_keys):
    shots.append(shot(k, cuts[i], cuts[i + 1], IN(1.0, 1.10), 0.3, **({"xin": 0} if i == 0 else {})))
if not hook_keys: shots.append(_mapshot("frames_kiruna", 0.0, S["adaminaby"]))
overlays.append({"type": "brand", "t0": 20.0, "t1": 24.6, "fin": 0.9, "fout": 0.5})
hx = lambda f: [k for k in hook_keys if k in keys_of(f)]

place("#10", "ADAMINABY", "AUSTRALIA", "adaminaby", S["adaminaby"], S["curon"], "MOVED BY TRUCK",
      fixed=[(58.0, 65.3, "MAP", move((0.60, 0.24), "10 KM", -0.3))])
place("#9", "CURON", "ITALY", "curon", S["curon"], S["mologa"], "ONLY THE TOWER STAYED",
      fixed=[(107.6, 115.0, "STILL", water(0.42, "1950"))])
place("#8", "MOLOGA", "RUSSIA", "mologa", S["mologa"], S["heuersdorf"], "A TOWN UNDER THE VOLGA",
      fixed=[(176.0, 186.5, "STILL", water(0.30, "1946", rise=5.0))], skey="mol_01")
place("#7", "HEUERSDORF", "GERMANY", "heuersdorf", S["heuersdorf"], S["gibellina"], "750 TONS ON WHEELS",
      fixed=[(255.2, 263.6, "MAP", move((0.74, 0.66), "12 KM", 0.3, new_label="BORNA"))])
place("#6", "GIBELLINA", "ITALY", "gibellina", S["gibellina"], S["hibbing"], "A TOWN TURNED TO CONCRETE",
      fixed=[(296.4, 304.6, "map:frames_gibellina_move", move((0.34, 0.43), "11 KM", -0.3, new_label="GIBELLINA NUOVA"))])
place("#5", "HIBBING", "USA", "hibbing", S["hibbing"], S["philae"], "THE TOWN THAT MOVED",
      fixed=[(369.2, 377.6, "MAP", move((0.50, 0.84), "3 KM", 0.25))], exclude=hx("hibbing"))
place("#4", "PHILAE", "EGYPT", "philae", S["philae"], S["hasankeyf"], "40,000 BLOCKS",
      fixed=[(448.6, 457.6, "MAP", move((0.32, 0.28), "500 M", 0.2, new_label="AGILKIA"))], exclude=hx("philae"))
place("#3", "HASANKEYF", "TURKEY", "hasankeyf", S["hasankeyf"], S["newtok"], "1,100 TONS ON WHEELS",
      fixed=[(498.8, 506.6, "STILL", water(0.40, "2019")),
             (523.8, 531.0, "MAP", move((0.46, 0.20), "2 KM", -0.25, old_label="TOMB", new_label="NEW SITE"))])
place("#2", "NEWTOK", "USA", "newtok", S["newtok"], S["kiruna"], "THE GROUND GAVE WAY",
      fixed=[(566.4, 575.2, "MAP", move((0.56, 0.84), "15 KM", 0.2, new_label="MERTARVIK"))])
place("#1", "KIRUNA", "SWEDEN", "kiruna", S["kiruna"], S["outro"], "STILL MOVING",
      fixed=[(624.9, 632.6, "MAP", move((0.74, 0.66), "3 KM", 0.3, old_label="OLD CENTRE", new_label="NEW CENTRE")),
             (649.9, 657.6, "MAP", move((0.78, 0.70), "5 KM", 0.3, old_label="CHURCH", new_label="NEW SITE"))],
      exclude=hx("kiruna"))

# ---------------- 11_outro: Curon tower or Kiruna ----------------
outro = next((k for f in ("curon", "kiruna", "philae") for k in reversed(keys_of(f)) if k not in hook_keys),
             hook_keys[-1] if hook_keys else None)
if outro:
    shots.append(shot(outro, S["outro"], DURATION, IN(1.0, 1.06), xout=0, inset=False))
else:
    shots.append(_mapshot("frames_curon", S["outro"], DURATION))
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
