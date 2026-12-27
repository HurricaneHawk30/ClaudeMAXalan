"""Europe, 22 June 1941: coastlines only (Natural Earth, PD), three invasion arrows drawn in code. -> maps/war_1941.jpg"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
LON0, LON1, LAT0, LAT1 = -2.0, 58.0, 40.0, 66.0
def xy(lon, lat):
    # simple equirectangular with cos(lat) correction around 53N
    k = math.cos(math.radians(53))
    sx = W / ((LON1 - LON0) * k); sy = H / (LAT1 - LAT0); s = min(sx, sy)
    return ((lon - LON0) * k * s + (W - (LON1 - LON0) * k * s) / 2, (LAT1 - lat) * s)
im = Image.new("RGB", (W, H), (18, 32, 46)); d = ImageDraw.Draw(im)
gj = json.load(open(os.path.join(HERE, "ne_50m_admin_0_countries.geojson")))
for f in gj["features"]:
    g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    for p in polys:
        d.polygon([xy(*c[:2]) for c in p[0]], fill=(150, 100, 56))
F = lambda s: ImageFont.truetype(os.path.join(HERE, "..", "fonts", "Oswald-Bold.ttf"), s)
A = (242, 169, 59)
def arrow(pts, w=26):
    P = [xy(*p) for p in pts]
    d.line(P, fill=(200, 40, 34), width=w, joint="curve")
    (x0, y0), (x1, y1) = P[-2], P[-1]; ang = math.atan2(y1 - y0, x1 - x0)
    L = w * 2.2
    d.polygon([(x1 + math.cos(ang) * L * 0.6, y1 + math.sin(ang) * L * 0.6),
               (x1 + math.cos(ang + 2.4) * L, y1 + math.sin(ang + 2.4) * L),
               (x1 + math.cos(ang - 2.4) * L, y1 + math.sin(ang - 2.4) * L)], fill=(200, 40, 34))
arrow([(21.0, 54.6), (26.5, 57.5), (30.3, 59.6)])          # north: towards Leningrad
arrow([(22.5, 52.3), (28.0, 53.9), (35.5, 55.2)])          # centre: towards Moscow
arrow([(23.5, 50.2), (28.5, 49.2), (35.0, 48.4)])          # south: towards Ukraine
for lon, lat, t in [(30.3, 59.94, "LENINGRAD"), (37.62, 55.75, "MOSCOW"), (44.5, 48.7, "STALINGRAD")]:
    x, y = xy(lon, lat); d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(240, 236, 226))
    d.text((x + 16, y - 26), t, font=F(34), fill=(240, 236, 226))
d.rounded_rectangle([96, 70, 760, 166], 14, fill=(10, 12, 16), outline=A, width=3)
d.text((124, 84), "INVASION · 22 JUNE 1941", font=F(54), fill=A)
im.save(os.path.join(HERE, "war_1941.jpg"), quality=92)
print("ok")
