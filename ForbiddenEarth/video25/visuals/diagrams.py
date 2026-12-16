"""Generated schematic diagrams for video25 (our own drawings, no third-party credit: "generated": true).
python diagrams.py   -> src/diagrams/*.png + .json
The beam itself is NOT drawn here: render.py animates it over these plates (overlay "beam"), so the plates
show only the structure; positions used by edl_build.py are listed in BEAMS below each drawing.
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "src", "diagrams")
W, H = 1920, 1080
BG, INK, DIM, AMB = (12, 15, 19), (214, 218, 214), (120, 128, 130), (242, 169, 59)
F = lambda n, s: ImageFont.truetype(os.path.join(HERE, "fonts", n), s)

def base(title):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([x, 0, x, H], fill=(18, 22, 27))
    for y in range(0, H, 60): d.line([0, y, W, y], fill=(18, 22, 27))
    t = F("Oswald-Bold.ttf", 44); d.text((96, 70), title, font=t, fill=DIM)
    return im, d

def save(im, name, desc):
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, name + ".png"))
    json.dump({"title": desc, "author": "Forbidden Earth", "credit": "", "license": "own work", "license_url": "",
               "license_ok": True, "url": "", "generated": True}, open(os.path.join(OUT, name + ".json"), "w"), indent=1)
    print("saved", name)

def label(d, x, y, text, size=34, fill=INK, anchor="mm"):
    d.text((x, y), text, font=F("Inter-Bold.ttf", size), fill=fill, anchor=anchor)

def ring(d, cx, cy, r, w, fill, gaps=(), gw=10):
    """circle drawn as arcs, leaving gaps (degrees, 0 = east, counter-clockwise on screen = up)."""
    marks = sorted(gaps)
    if not marks: d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fill, width=w); return
    for i, g in enumerate(marks):
        a0 = g + gw; a1 = marks[(i + 1) % len(marks)] - gw
        if a1 <= a0: a1 += 360
        # PIL angles are clockwise from east; ours counter-clockwise -> negate
        d.arc([cx - r, cy - r, cx + r, cy + r], -a1, -a0, fill=fill, width=w)

def goseck():
    im, d = base("GOSECK CIRCLE · PLAN")
    cx, cy = 960, 560
    gates = (90, -40, -140)      # north, south-east, south-west gates (screen degrees, up = north)
    ring(d, cx, cy, 360, 26, (70, 58, 40), gates, 8)      # ditch
    ring(d, cx, cy, 300, 7, INK, gates, 7)                 # outer palisade
    ring(d, cx, cy, 250, 7, INK, gates, 7)                 # inner palisade
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=INK)
    for g, txt in ((90, "NORTH GATE"), (-40, "SOUTH-EAST GATE"), (-140, "SOUTH-WEST GATE")):
        x = cx + 540 * math.cos(math.radians(g)); y = cy - 445 * math.sin(math.radians(g))
        label(d, x, y, txt, 30, DIM)
    label(d, 96, H - 90, "Ditch ~75 m across · two wooden palisades · built c. 4900 BC", 28, DIM, "lm")
    save(im, "goseck_plan", "Goseck Circle plan (schematic)")
    # beams: sunrise from SE gate to centre, sunset from centre out through SW gate (screen fractions)
    pt = lambda g, r: ((cx + r * math.cos(math.radians(g))) / W, (cy - r * math.sin(math.radians(g))) / H)
    return {"goseck_plan": [[pt(-40, 520), pt(-40, 300), (cx / W, cy / H)], [(cx / W, cy / H), pt(-140, 300), pt(-140, 520)]]}

def fajada():
    im, d = base("FAJADA BUTTE · SUN DAGGER")
    # cliff face
    d.rectangle([520, 150, 1400, 980], fill=(52, 44, 38))
    for i in range(30):
        y = 170 + i * 27; d.line([540, y, 1380, y + (i % 3 - 1) * 6], fill=(62, 53, 46), width=3)
    # spiral petroglyph
    cx, cy = 960, 600; pts = []
    for k in range(0, 9 * 60):
        a = k / 60 * math.pi * 2 / 1.0 * 0.5; r = 8 + k * 0.42
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.line(pts, fill=(196, 176, 150), width=6)
    # three slabs (foreground, semi-transparent)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for poly in ([(380, 1000), (520, 120), (740, 140), (700, 1000)], [(760, 1000), (790, 90), (900, 110), (880, 1000)],
                 [(1040, 1000), (1060, 100), (1330, 130), (1500, 1000)]):
        od.polygon(poly, fill=(28, 26, 26, 205), outline=(150, 140, 130, 255))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"); d = ImageDraw.Draw(im)
    label(d, 960, 1030, "THREE SLABS LEAN AGAINST THE CLIFF · SPIRAL CARVED BEHIND THEM", 28, DIM)
    save(im, "fajada_dagger", "Fajada Butte sun dagger (schematic)")
    return {"fajada_dagger": [[(0.495, 0.0), (0.4985, 0.12), (0.50, 0.556)]]}

def mnajdra():
    im, d = base("MNAJDRA · LOWER TEMPLE")
    cx = 960
    # two kidney-shaped apses on each side of a central passage (plan), entrance at the bottom (east)
    for sx in (-1, 1):
        for (y0, y1, rx) in ((640, 900, 300), (330, 610, 260)):
            x0 = cx + sx * 60; x1 = cx + sx * (60 + rx)
            d.ellipse([min(x0, x1) - 40, y0, max(x0, x1) + 40, y1], outline=INK, width=8)
    d.rectangle([cx - 60, 300, cx + 60, 960], fill=BG)
    for sx in (-1, 1):
        d.line([cx + sx * 60, 300, cx + sx * 60, 960], fill=INK, width=8)
        d.rectangle([cx + sx * 60 - 8, 620, cx + sx * 60 + 8, 660], fill=AMB)   # the two marked slabs
    label(d, cx, 1000, "MAIN DOORWAY (FACES EAST)", 28, DIM)
    label(d, cx, 270, "INNER NICHE", 28, DIM)
    save(im, "mnajdra_plan", "Mnajdra lower temple plan (schematic)")
    f = lambda x, y: (x / W, y / H)
    return {"mnajdra_plan": [[f(cx, 1080), f(cx, 960), f(cx, 330)],                      # equinox: straight down the axis
                             [f(cx + 240, 1080), f(cx + 30, 960), f(cx - 60, 640)],       # solstice -> left slab edge
                             [f(cx - 240, 1080), f(cx - 30, 960), f(cx + 60, 640)]]}      # solstice -> right slab edge

def karnak():
    im, d = base("KARNAK · TEMPLE OF AMUN-RA (MAIN AXIS)")
    y = 560
    d.line([140, y, 1780, y], fill=(60, 66, 70), width=3)
    xs = [380, 560, 760, 980, 1180, 1360]
    for i, x in enumerate(xs):
        h = 300 - i * 30
        d.rectangle([x - 34, y - h, x + 34, y - 60], fill=(70, 74, 78)); d.rectangle([x - 34, y + 60, x + 34, y + h], fill=(70, 74, 78))
    d.rectangle([560 + 60, y - 190, 760 - 60, y + 190], outline=DIM, width=3)
    label(d, 660, y + 240, "HYPOSTYLE HALL", 26, DIM)
    d.rectangle([1500, y - 70, 1640, y + 70], outline=INK, width=6)
    label(d, 1570, y + 120, "SANCTUARY", 28, INK)
    label(d, 380, y + 340, "GATE AFTER GATE ALONG ONE LINE", 28, DIM)
    save(im, "karnak_axis", "Karnak main axis (schematic)")
    return {"karnak_axis": [[(150 / W, y / H), (1570 / W, y / H)]]}

def abu_simbel():
    im, d = base("ABU SIMBEL · GREAT TEMPLE (PLAN)")
    y = 560
    d.rectangle([180, y - 260, 330, y + 260], fill=(66, 62, 56))                 # facade
    d.rectangle([330, y - 40, 420, y + 40], fill=BG); d.line([330, y - 40, 420, y - 40], fill=INK, width=5); d.line([330, y + 40, 420, y + 40], fill=INK, width=5)
    d.rectangle([420, y - 180, 980, y + 180], outline=INK, width=6)               # great hall
    for x in (520, 680, 840):
        for s in (-1, 1): d.rectangle([x - 22, y + s * 100 - 22, x + 22, y + s * 100 + 22], fill=(90, 86, 80))
    d.rectangle([980, y - 30, 1080, y + 30], outline=INK, width=5)
    d.rectangle([1080, y - 120, 1360, y + 120], outline=INK, width=6)            # vestibule
    d.rectangle([1360, y - 30, 1420, y + 30], outline=INK, width=5)
    d.rectangle([1420, y - 110, 1680, y + 110], outline=INK, width=6)            # sanctuary
    names = ["PTAH", "AMUN", "RAMESSES", "RA"]
    for i, n in enumerate(names):
        yy = y - 72 + i * 48
        d.ellipse([1610, yy - 18, 1646, yy + 18], fill=(60, 64, 70) if n == "PTAH" else (150, 140, 120))
        label(d, 1700, yy, n, 26, DIM if n == "PTAH" else INK, "lm")
    label(d, 255, y + 320, "ENTRANCE", 28, DIM); label(d, 1550, y + 170, "SANCTUARY ~60 M IN", 26, DIM)
    save(im, "abu_simbel_plan", "Abu Simbel great temple plan (schematic)")
    return {"abu_simbel_plan": [[(60 / W, (y + 30) / H), (375 / W, (y + 10) / H), (1628 / W, (y - 24 + 4) / H)]]}

def chichen():
    im, d = base("EL CASTILLO · NORTH STAIRCASE AT EQUINOX")
    # side view of the stepped pyramid: 9 terraces; staircase balustrade as a diagonal band
    x0, y0, x1, top = 260, 980, 1660, 250
    for i in range(9):
        h = (y0 - top - 120) / 9; yb = y0 - i * h; inset = i * 62
        d.rectangle([x0 + inset, yb - h, x1 - inset, yb], fill=(92, 86, 74) if i % 2 else (100, 94, 80), outline=(60, 56, 48))
    d.rectangle([x0 + 9 * 62 + 40, top, x1 - 9 * 62 - 40, top + 120], fill=(110, 102, 88))
    # balustrade (diagonal) in shadow
    bal = [(1060, 980), (1110, 980), (1010, 300), (965, 300)]
    d.polygon(bal, fill=(40, 38, 34))
    d.ellipse([1040, 900, 1150, 990], fill=(120, 112, 96)); label(d, 1180, 950, "SERPENT HEAD", 26, INK, "lm")
    save(im, "chichen_serpent", "El Castillo serpent of light (schematic)")
    # the same plate with the seven triangles of light on the balustrade (crossfaded in the edit)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for k in range(7):
        yb = 940 - k * 92; xb = 1060 - (980 - yb) * (95 / 680)
        od.polygon([(xb + 4, yb), (xb + 44, yb - 40), (xb + 4, yb - 80)], fill=(255, 196, 96, 235))
    glow = ov.filter(ImageFilter.GaussianBlur(10))
    lit = Image.alpha_composite(Image.alpha_composite(im.convert("RGBA"), glow), ov).convert("RGB")
    save(lit, "chichen_serpent_lit", "El Castillo serpent of light (schematic)")
    return {}

def modhera():
    im, d = base("MODHERA SUN TEMPLE · EAST-WEST AXIS (PLAN)")
    y = 560
    d.rectangle([150, y - 230, 520, y + 230], outline=DIM, width=4)                  # Surya Kund (east)
    for k in range(1, 5): d.rectangle([150 + k * 40, y - 230 + k * 40, 520 - k * 40, y + 230 - k * 40], outline=(60, 66, 70), width=3)
    label(d, 335, y + 290, "SURYA KUND", 26, DIM)
    d.rectangle([640, y - 170, 980, y + 170], outline=INK, width=6)                  # sabha mandapa
    for x in (700, 810, 920):
        for s in (-1, 1): d.ellipse([x - 16, y + s * 100 - 16, x + 16, y + s * 100 + 16], fill=(90, 86, 80))
    label(d, 810, y + 230, "ASSEMBLY HALL", 26, DIM)
    d.rectangle([1100, y - 150, 1400, y + 150], outline=INK, width=6)                # gudha mandapa
    label(d, 1250, y + 210, "PILLARED HALL", 26, DIM)
    d.rectangle([1400, y - 80, 1580, y + 80], outline=INK, width=6)                  # sanctum
    d.ellipse([1500, y - 20, 1540, y + 20], fill=(150, 140, 120))
    label(d, 1490, y + 130, "SANCTUM", 28, INK)
    label(d, 96, H - 90, "EAST  ←", 30, DIM, "lm"); label(d, W - 96, H - 90, "→  WEST", 30, DIM, "rm")
    save(im, "modhera_plan", "Modhera Sun Temple axis (schematic)")
    return {"modhera_plan": [[(60 / W, y / H), (1100 / W, y / H), (1520 / W, y / H)]]}

def angkor():
    im, d = base("ANGKOR WAT · VIEW FROM THE WESTERN ENTRANCE")
    gy = 820
    d.rectangle([0, gy, W, H], fill=(22, 26, 30))
    d.polygon([(900, H), (1020, H), (975, gy), (945, gy)], fill=(44, 48, 52))       # causeway
    d.rectangle([420, gy - 120, 1500, gy], fill=(58, 56, 52))                        # galleries
    for x, h, w in ((560, 300, 70), (1360, 300, 70), (760, 360, 80), (1160, 360, 80), (960, 520, 110)):
        d.polygon([(x - w, gy - 110), (x + w, gy - 110), (x + w * 0.55, gy - h), (x, gy - h - 70), (x - w * 0.55, gy - h)], fill=(70, 68, 62))
    label(d, 960, gy + 200, "CAUSEWAY", 26, DIM)
    save(im, "angkor_axis", "Angkor Wat equinox sunrise over the central tower (schematic)")
    top = gy - 520 - 70
    return {"angkor_axis": [[(960 / W, (top - 40) / H), (960 / W, (gy + 150) / H)]]}

def maeshowe():
    im, d = base("MAESHOWE · SECTION THROUGH THE MOUND")
    gy = 800
    d.rectangle([0, gy, W, H], fill=(26, 30, 26))
    d.pieslice([520, gy - 420, 1720, gy + 420], 180, 360, fill=(46, 58, 42))        # mound
    d.rectangle([1040, gy - 260, 1360, gy], fill=BG, outline=INK, width=6)            # chamber
    d.rectangle([560, gy - 70, 1040, gy], fill=BG); d.line([560, gy - 70, 1040, gy - 70], fill=INK, width=5)
    label(d, 800, gy + 50, "PASSAGE ~10 M", 26, DIM); label(d, 1200, gy - 300, "CHAMBER", 28, INK)
    label(d, 1600, gy + 50, "BACK WALL", 26, DIM)
    save(im, "maeshowe_section", "Maeshowe section (schematic)")
    return {"maeshowe_section": [[(150 / W, (gy - 120) / H), (560 / W, (gy - 40) / H), (1350 / W, (gy - 110) / H)]]}

def newgrange():
    im, d = base("NEWGRANGE · SECTION THROUGH THE PASSAGE")
    gy = 820
    d.rectangle([0, gy, W, H], fill=(26, 30, 26))
    d.pieslice([360, gy - 380, 1860, gy + 380], 180, 360, fill=(58, 64, 56))         # mound
    d.rectangle([360, gy - 140, 420, gy], fill=(220, 220, 214))                       # white quartz facade
    d.polygon([(420, gy - 40), (1340, gy - 70), (1340, gy - 10), (420, gy)], fill=BG)  # passage rises inward
    d.line([(420, gy - 40), (1340, gy - 70)], fill=INK, width=5); d.line([(420, gy), (1340, gy - 10)], fill=INK, width=5)
    d.rectangle([1340, gy - 260, 1560, gy - 10], fill=BG, outline=INK, width=6)       # chamber
    d.rectangle([420, gy - 120, 480, gy - 80], fill=BG, outline=AMB, width=4)          # roof box
    label(d, 450, gy - 175, "ROOF BOX", 26, AMB); label(d, 880, gy + 50, "PASSAGE 19 M", 26, DIM)
    label(d, 1450, gy - 300, "CHAMBER", 28, INK)
    save(im, "newgrange_section", "Newgrange section (schematic)")
    return {"newgrange_section": [[(110 / W, (gy - 230) / H), (450 / W, (gy - 100) / H), (1450 / W, (gy - 80) / H)]]}

if __name__ == "__main__":
    beams = {}
    for fn in (goseck, fajada, mnajdra, karnak, abu_simbel, chichen, modhera, angkor, maeshowe, newgrange): beams.update(fn())
    json.dump(beams, open(os.path.join(OUT, "beams.json"), "w"), indent=1)
