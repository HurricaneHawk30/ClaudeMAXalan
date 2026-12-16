"""Globe -> country -> point map animation from Natural Earth data (public domain).

python globe_zoom.py --lon -5.4743 --lat 57.8943 --country "United Kingdom" \
    --label "GRUINARD ISLAND" --sub "SCOTLAND" --out frames_gruinard [--secs 3.5]
Writes PNG frames 1920x1080 @30fps.
"""
import argparse, json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager, patheffects as pe
STROKE = [pe.withStroke(linewidth=6, foreground='#070b0f')]
import cartopy.crs as ccrs
from shapely.geometry import shape, box

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
R = 6371000.0
W, H, DPI = 1920, 1080, 100
OCEAN, LAND, BORDER, HIL, ACCENT = "#070b0f", "#56676c", "#93a3a7", "#8a5a30", "#e0a84a"
SEA = "#132632"

def load(path, keep=None, clip=None):
    feats = json.load(open(path))["features"]
    out = []
    for f in feats:
        name = f["properties"].get("ADMIN")
        if keep and name not in keep: continue
        g = shape(f["geometry"])
        if clip is not None:
            if not g.intersects(clip): continue
            g = g.intersection(clip)
        out.append((name, g))
    return out

def smooth(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--lon", type=float, required=True); a.add_argument("--lat", type=float, required=True)
    a.add_argument("--country", required=True); a.add_argument("--label", required=True)
    a.add_argument("--sub", default=""); a.add_argument("--out", required=True)
    a.add_argument("--secs", type=float, default=3.5); a.add_argument("--end_km", type=float, default=120)
    a.add_argument("--start_lon", type=float, default=None)
    a.add_argument("--country_label", default=None)
    a.add_argument("--extra", default="", help='more points: "lon,lat,LABEL;lon,lat,LABEL"')
    a.add_argument("--label_side", default="auto")
    a.add_argument("--dashed", action="store_true", help="place that never existed: dashed hollow marker")
    a.add_argument("--source", default="", help='pollution source next to the town: "lon,lat,LABEL,kind" (kind: mine|plant)')
    a.add_argument("--center", default=None, help="final view centre lon,lat (default: the main point)")
    o = a.parse_args()
    os.makedirs(o.out, exist_ok=True)
    countries = [c.strip() for c in o.country.split(",") if c.strip()]
    extra = [(float(x.split(",")[0]), float(x.split(",")[1]), x.split(",", 2)[2]) for x in o.extra.split(";") if x.strip()]
    tlon, tlat = (float(o.center.split(",")[0]), float(o.center.split(",")[1])) if o.center else (o.lon, o.lat)

    oswald = font_manager.FontProperties(fname=os.path.join(FONTS, "Oswald-Bold.ttf"))
    inter = font_manager.FontProperties(fname=os.path.join(FONTS, "Inter-Bold.ttf"))
    coarse = load(os.path.join(HERE, "ne_50m_admin_0_countries.geojson"))
    region = box(o.lon - 25, o.lat - 15, o.lon + 25, o.lat + 15) if not o.center else \
        box(float(o.center.split(",")[0]) - 30, float(o.center.split(",")[1]) - 15, float(o.center.split(",")[0]) + 30, float(o.center.split(",")[1]) + 15)
    fine = load(os.path.join(HERE, "ne_10m_admin_0_countries.geojson"), clip=region)
    pc = ccrs.PlateCarree()
    lakes = [shape(f["geometry"]) for f in json.load(open(os.path.join(HERE, "ne_10m_lakes.geojson")))["features"]
             if (f["properties"].get("scalerank") or 9) <= 6 or shape(f["geometry"]).intersects(region)]
    outside = [(nm, g.difference(region)) for nm, g in coarse]
    outside = [(nm, g) for nm, g in outside if not g.is_empty]
    n = int(round(o.secs * 30))
    start_lon = o.start_lon if o.start_lon is not None else o.lon - 70
    # half-height of view in metres: full globe -> country -> point (log interpolation)
    keys = [(0.0, 1.18 * R), (0.35, 1.05 * R), (0.70, 900e3), (1.0, o.end_km * 1e3)]
    def half_h(t):
        for (t0, h0), (t1, h1) in zip(keys, keys[1:]):
            if t <= t1:
                s = smooth((t - t0) / (t1 - t0))
                return math.exp(math.log(h0) + (math.log(h1) - math.log(h0)) * s)
        return keys[-1][1]
    for i in range(n):
        t = i / (n - 1)
        rot = smooth(t / 0.6)
        clon = start_lon + (tlon - start_lon) * rot
        clat = 15 + (tlat - 15) * rot
        hh = half_h(t)
        proj = ccrs.Orthographic(central_longitude=clon, central_latitude=clat)
        fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=OCEAN)
        ax = fig.add_axes([0, 0, 1, 1], projection=proj)
        ax.set_facecolor(OCEAN if hh > 0.5 * R else SEA)
        ax.spines["geo"].set_visible(False)
        hw = hh * W / H
        ax.set_xlim(-hw, hw); ax.set_ylim(-hh, hh)
        if hh > 0.5 * R:  # globe disc + atmosphere glow
            ga = smooth((hh / R - 0.5) / 0.5)
            for k, al in [(1.07, .07), (1.04, .11), (1.018, .16)]:
                ax.add_patch(plt.Circle((0, 0), R * k, transform=proj, color="#4d7085", alpha=al * ga, zorder=0))
            ax.add_patch(plt.Circle((0, 0), R, transform=proj, color=SEA, zorder=0.5))
            ax.add_patch(plt.Circle((0, 0), R, transform=proj, fill=False, edgecolor=ACCENT, linewidth=2.2,
                                    alpha=0.9 * ga, zorder=3))
        ax.gridlines(color="#2a4150", linewidth=0.7, alpha=0.8 if hh > 2e6 else 0.3)
        geoms = coarse if hh > 2.5e6 else outside + fine
        hl_alpha = smooth((0.75 - (hh / R)) / 0.5) if hh < R else 0.0
        for name, g in geoms:
            is_hl = name in countries
            col = HIL if is_hl and hl_alpha > 0 else LAND
            ax.add_geometries([g], pc, facecolor=col, edgecolor=col, linewidth=1.2, zorder=1)   # same-colour edge hides seams
            bedge = g.boundary.difference(region.exterior.buffer(0.05)) if (g.bounds[2] - g.bounds[0]) < 300 else g.boundary
            if not bedge.is_empty:
                ax.add_geometries([bedge], pc, facecolor="none", edgecolor=BORDER, linewidth=0.8, zorder=1.2)
            if is_hl and hl_alpha > 0 and (g.bounds[2] - g.bounds[0]) < 300:   # skip outline across the antimeridian
                # outline only the real border: drop the artificial edges where the detailed data was clipped
                edge = g.boundary.difference(region.exterior.buffer(0.05))
                if edge.is_empty: continue
                ax.add_geometries([edge], pc, facecolor="none", edgecolor=ACCENT, linewidth=1.4,
                                  alpha=hl_alpha, zorder=2)
        ax.add_geometries(lakes, pc, facecolor=SEA, edgecolor=BORDER, linewidth=0.5, zorder=1.5)
        # country label while at country scale
        cl = smooth((t - 0.55) / 0.12) * (1 - smooth((t - 0.86) / 0.08))
        if cl > 0.01:
            ax.text(0.5, 0.86, (o.country_label or o.country).upper(), transform=ax.transAxes, ha="center",
                    fontproperties=inter, fontsize=26, color="#cfd6d8", alpha=cl, path_effects=STROKE)
        # point marker + label in final phase
        pl = smooth((t - 0.72) / 0.12)
        if pl > 0.01:
            pulse = (t * o.secs * 1.6) % 1.0
            if o.dashed:    # invented place: same point, but a dashed outline instead of a solid dot
                cx0, cy0 = proj.transform_point(o.lon, o.lat, pc)
                ax.add_patch(plt.Circle((cx0, cy0), hw * 0.022, fill=False, edgecolor=ACCENT, linewidth=2.6,
                                        linestyle=(0, (3, 2.2)), alpha=pl, zorder=5))
                ax.add_patch(plt.Circle((cx0, cy0), hw * (0.022 + 0.05 * pulse), fill=False, edgecolor=ACCENT,
                                        linewidth=1.6, linestyle=(0, (3, 2.2)), alpha=pl * (1 - pulse), zorder=5))
            else:
                ax.plot(o.lon, o.lat, "o", transform=pc, ms=14, color=ACCENT, alpha=pl, zorder=5)
                ax.plot(o.lon, o.lat, "o", transform=pc, ms=14 + 46 * pulse, mfc="none", mec=ACCENT,
                        mew=2, alpha=pl * (1 - pulse), zorder=5)
            x, y = proj.transform_point(o.lon, o.lat, pc)
            # main label goes on the side away from the extra points
            left = (o.label_side == "left") or (o.label_side == "auto" and bool(extra) and sum(e[0] for e in extra) / len(extra) > o.lon)
            lx, ha = (x - hw * 0.06, "right") if left else (x + hw * 0.06, "left")
            ly, sy = y + hh * 0.03, y - hh * 0.01
            if o.label_side == "below":      # centred under the point (extras on both sides)
                lx, ha, ly = x, "center", y - hh * 0.07
                sy = ly - hh * 0.17
                ax.text(lx, ly, o.label, fontproperties=oswald, fontsize=46, ha=ha,
                        color="white", alpha=pl, va="top", zorder=6, path_effects=STROKE)
            else:
                ax.text(lx, ly, o.label, fontproperties=oswald, fontsize=46, ha=ha,
                        color="white", alpha=pl, va="bottom", zorder=6, path_effects=STROKE)
            if o.sub:
                ax.text(lx, sy, o.sub, fontproperties=inter, fontsize=22, ha=ha,
                        color=ACCENT, alpha=pl, va="top", zorder=6, path_effects=STROKE)
        if pl > 0.01 and o.source:
            sp = o.source.split(","); s_lon, s_lat, s_lab = float(sp[0]), float(sp[1]), sp[2]
            kind = sp[3] if len(sp) > 3 else "plant"
            sx, sy_ = proj.transform_point(s_lon, s_lat, pc)
            mx, my = proj.transform_point(o.lon, o.lat, pc)
            mk = "^" if kind == "mine" else "s"     # triangle = mine, square = plant / smelter
            ax.plot(s_lon, s_lat, mk, transform=pc, ms=34, color="#d9503b", mec="white", mew=3, alpha=pl, zorder=6)
            if sx >= mx: tx, tha = sx + hw * 0.03, "left"
            else: tx, tha = sx - hw * 0.03, "right"
            ty = sy_ - hh * 0.045 if abs(sy_ - my) < hh * 0.06 and sy_ <= my else (sy_ + hh * 0.045 if abs(sy_ - my) < hh * 0.06 else sy_)
            ax.text(tx, ty, s_lab, fontproperties=inter, fontsize=22, color="#f2d6cf", alpha=pl,
                    va="center", ha=tha, zorder=6, path_effects=STROKE)
        if pl > 0.01:
            for ex_lon, ex_lat, ex_lab in extra:
                ex, ey = proj.transform_point(ex_lon, ex_lat, pc)
                mx, my = proj.transform_point(o.lon, o.lat, pc)
                ax.plot([mx, mx + (ex - mx) * pl], [my, my + (ey - my) * pl], color=ACCENT, lw=2.4,
                        ls=(0, (4, 3)), alpha=pl, zorder=4)      # dashed line from the volcano, drawn in
                ax.plot(ex_lon, ex_lat, "o", transform=pc, ms=12, color=ACCENT, alpha=pl, zorder=5)
                # label on the side of the dot facing away from the volcano
                if ex >= mx: tx, tha = ex + hw * 0.025, "left"
                else: tx, tha = ex - hw * 0.025, "right"
                ax.text(tx, ey, ex_lab, fontproperties=oswald, fontsize=30, color="white", alpha=pl,
                        va="center", ha=tha, zorder=6, path_effects=STROKE)
        fig.savefig(os.path.join(o.out, f"{i:04d}.png"), dpi=DPI, facecolor=OCEAN)
        plt.close(fig)
    print("frames:", n)

if __name__ == "__main__":
    main()
