"""Generated schematic plates for video27 (own drawings, "generated": true, no third-party credit).
python diagrams.py -> src/diagrams/*.png + .json, and maps/frames_peigneur_drain/ (lake -> funnel animation, 90 frames)
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "src", "diagrams")
W, H = 1920, 1080
BG, INK, DIM, AMB = (12, 15, 19), (214, 218, 214), (120, 128, 130), (224, 168, 74)
SALT, EARTH, WATER = (196, 200, 204), (58, 50, 42), (40, 120, 150)
F = lambda n, s: ImageFont.truetype(os.path.join(HERE, "fonts", n), s)

def base(title):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([x, 0, x, H], fill=(18, 22, 27))
    for y in range(0, H, 60): d.line([0, y, W, y], fill=(18, 22, 27))
    d.text((96, 70), title, font=F("Oswald-Bold.ttf", 44), fill=DIM)
    return im, d

def label(d, x, y, text, size=30, fill=INK, anchor="mm"):
    d.text((x, y), text, font=F("Inter-Bold.ttf", size), fill=fill, anchor=anchor)

def save(im, name, desc):
    os.makedirs(OUT, exist_ok=True); im.save(os.path.join(OUT, name + ".png"))
    json.dump({"title": desc, "author": "Forbidden Earth", "credit": "", "license": "own work", "license_url": "",
               "license_ok": True, "url": "", "generated": True}, open(os.path.join(OUT, name + ".json"), "w"), indent=1)
    print("saved", name)

def salt_dome():
    im, d = base("BAYOU CORNE · SALT DOME (SECTION, NOT TO SCALE)")
    gy = 300
    d.rectangle([0, gy, W, H], fill=EARTH)
    d.rectangle([0, gy - 14, W, gy], fill=(48, 70, 52)); label(d, 260, gy - 50, "SWAMP", 28, DIM)
    d.polygon([(700, H), (760, 620), (820, 480), (960, 430), (1100, 480), (1160, 620), (1220, H)], fill=SALT)
    label(d, 960, 520, "SALT DOME", 32, (40, 44, 48))
    d.ellipse([1110, 760, 1260, 1000], fill=BG, outline=INK, width=5)      # the cavern on the flank
    label(d, 1420, 880, "BRINE CAVERN", 30, INK)
    label(d, 1420, 920, "~1.5 KM DOWN", 26, DIM)
    d.line([1185, gy, 1185, 760], fill=(150, 150, 150), width=4)            # well
    save(im, "salt_dome", "Bayou Corne salt dome and cavern (schematic)")
    # second state: cavern wall collapsed, a sinkhole at the surface
    d.polygon([(1110, 860), (1040, 700), (1080, 520), (1120, 400), (1140, gy), (1260, gy), (1270, 400), (1290, 600), (1260, 860)], fill=(30, 34, 40))
    d.polygon([(1100, gy), (1300, gy), (1260, gy + 60), (1140, gy + 60)], fill=WATER)
    label(d, 1520, gy - 50, "SINKHOLE", 30, AMB)
    save(im, "salt_dome_collapse", "Bayou Corne cavern collapse (schematic)")

def berezniki():
    im, d = base("BEREZNIKI · CITY ABOVE POTASH MINES (SECTION, NOT TO SCALE)")
    gy = 420
    d.rectangle([0, gy, W, H], fill=EARTH)
    for i, (x, h) in enumerate([(200, 90), (330, 140), (470, 110), (640, 170), (820, 120), (1000, 150), (1180, 100), (1360, 160), (1540, 120), (1700, 90)]):
        d.rectangle([x, gy - h, x + 110, gy], fill=(70, 74, 80))
    d.rectangle([0, 760, W, 900], fill=(150, 120, 110))
    for x in range(120, W - 100, 230): d.rectangle([x, 790, x + 160, 870], fill=BG)
    label(d, 960, 950, "POTASH SALT LAYERS · MINED-OUT CAVERNS", 30, INK)
    label(d, 960, gy + 40, "CITY OF ~150,000 PEOPLE", 28, DIM)
    save(im, "berezniki_mines", "Berezniki mines under the city (schematic)")

def peigneur_frames():
    """Lake Peigneur seen from above: a blue lake with an island; a whirlpool opens in the middle and the water
    drains into it within the clip. 90 frames (3 s at 30 fps); the edit holds the last frame."""
    out = os.path.join(HERE, "maps", "frames_peigneur_drain"); os.makedirs(out, exist_ok=True)
    land = (56, 66, 50)
    lake = [(560, 300), (900, 220), (1300, 260), (1460, 470), (1400, 760), (1060, 880), (680, 830), (500, 580)]
    cx, cy = 1000, 560
    for k in range(90):
        p = k / 89; e = p * p * (3 - 2 * p)
        im = Image.new("RGB", (W, H), land); d = ImageDraw.Draw(im)
        for i in range(0, W, 90): d.line([i, 0, i - 200, H], fill=(60, 70, 54), width=2)
        d.line([1440, 520, 1900, 470], fill=(40, 120, 150) if e < 0.6 else (60, 60, 56), width=26)   # Delcambre canal
        shrink = [(cx + (x - cx) * (1 - e), cy + (y - cy) * (1 - e)) for x, y in lake]
        d.polygon(lake, fill=(78, 70, 58))                                    # exposed lake bed
        if e < 0.995: d.polygon(shrink, fill=(40, 120, 150))
        d.polygon([(1240, 300), (1340, 280), (1400, 380), (1300, 420)], fill=land)   # Jefferson Island
        r = 40 + 110 * min(1, p * 1.6)
        for j in range(5):
            rr = r * (1 - j / 5); a0 = (k * 14 + j * 70) % 360
            d.arc([cx - rr, cy - rr, cx + rr, cy + rr], a0, a0 + 240, fill=(18, 24, 30), width=8)
        d.text((W - 96, 70), "LAKE PEIGNEUR · NOVEMBER 20, 1980", font=F("Oswald-Bold.ttf", 44), fill=(214, 218, 214), anchor="ra")  # right: the 3 HOURS tag sits top-left
        d.text((1320, 220), "JEFFERSON ISLAND", font=F("Inter-Bold.ttf", 26), fill=(214, 218, 214))
        d.text((1540, 430), "DELCAMBRE CANAL", font=F("Inter-Bold.ttf", 26), fill=(214, 218, 214))
        im.save(os.path.join(out, f"f{k:03d}.jpg"), quality=92)
    print("frames_peigneur_drain 90")

def peigneur_mine():
    im, d = base("LAKE PEIGNEUR · SALT MINE UNDER THE LAKE (SECTION, NOT TO SCALE)")
    gy = 440
    d.rectangle([0, gy, W, H], fill=EARTH)
    d.rectangle([520, gy - 40, 1500, gy], fill=WATER); label(d, 1010, gy - 70, "LAKE (~3 M DEEP)", 28, INK) if False else label(d, 700, gy - 70, "LAKE (~3 M DEEP)", 28, INK)
    d.rectangle([0, gy - 14, 520, gy], fill=(48, 70, 52)); d.rectangle([1500, gy - 14, W, gy], fill=(48, 70, 52))
    d.polygon([(560, H), (620, 620), (720, 540), (900, 510), (1080, 530), (1200, 600), (1260, H)], fill=SALT)
    label(d, 910, 575, "SALT DOME", 32, (40, 44, 48))
    for y in (690, 820, 950):                                              # mine levels
        d.rectangle([660, y, 1180, y + 34], fill=BG)
        for x in range(700, 1180, 110): d.rectangle([x, y - 40, x + 50, y + 74], fill=BG)
    label(d, 1480, 840, "SALT MINE TUNNELS", 30, INK)
    d.line([1180, 837, 1330, 840], fill=DIM, width=3)
    d.rectangle([1018, gy - 120, 1032, gy - 40], fill=INK); d.polygon([(990, gy - 120), (1060, gy - 120), (1025, gy - 190)], outline=INK, width=4)
    label(d, 1025, gy - 220, "OIL RIG", 26, AMB)
    d.line([1025, gy - 40, 1025, 680], fill=(150, 150, 150), width=4)
    label(d, 1100, 640, "DRILL", 26, DIM)
    save(im, "peigneur_mine", "Lake Peigneur salt mine and drill (schematic)")

if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["mine"]: peigneur_mine()
    else: salt_dome(); berezniki(); peigneur_frames(); peigneur_mine()
