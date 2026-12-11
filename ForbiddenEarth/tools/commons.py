"""Wikimedia Commons helper for Forbidden Earth (candidate search, contact sheets, download with metadata).

  python commons.py search OUT_DIR "query one" "query two" ... [--n 12] [--cat]   -> OUT_DIR/cand.json + cand.jpg (numbered sheet)
  python commons.py get OUT_DIR PREFIX idx idx ...                               -> OUT_DIR/PREFIX_01.jpg + .json ...
  python commons.py file OUT_DIR KEY "File:Name.jpg"                              -> OUT_DIR/KEY.jpg + .json

Licences allowed: PD, CC0, CC BY, CC BY-SA, OGL v3 (no NC/ND). Downloads use the 1920 px thumbnail
(standard size); requests are spaced out and 429 answers are waited out, never worked around.
"""
import json, os, re, sys, time, io, html
import requests
from PIL import Image, ImageDraw, ImageFont, ImageOps

API = "https://commons.wikimedia.org/w/api.php"
S = requests.Session()
S.headers["User-Agent"] = ("ForbiddenEarthBot/1.0 (https://www.youtube.com/@ForbiddenEarthStories; images for a documentary YouTube channel) "
                           "python-requests/" + requests.__version__)
OK_LIC = re.compile(r"^(public domain|pd\b|pd-|cc0|cc[- ]by(-sa)?[- ]?\d|cc[- ]by(-sa)?$|ogl ?v?3|attribution$|copyrighted free use|no restrictions)", re.I)
BAD_LIC = re.compile(r"\b(nc|nd)\b|non-?commercial|noderiv|fair use", re.I)
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

def strip(x): return html.unescape(re.sub(r"<[^>]+>", "", x or "")).strip()

def get(params, tries=8):
    params = {"action": "query", **params, "format": "json", "formatversion": 2}
    for i in range(tries):
        r = S.get(API, params=params, timeout=60)
        if r.status_code == 429 or r.status_code >= 500:
            w = int(r.headers.get("Retry-After", 0) or 0) or 30 * (i + 1)
            print(f"  wait {w}s (HTTP {r.status_code})", file=sys.stderr); time.sleep(w); continue
        r.raise_for_status(); return r.json()
    raise SystemExit("Commons API keeps refusing; try later")

def meta_of(p):
    ii = p["imageinfo"][0]; em = ii.get("extmetadata", {})
    v = lambda k: strip(em.get(k, {}).get("value", ""))
    lic = v("LicenseShortName") or v("License")
    ok = bool(OK_LIC.search(lic)) and not BAD_LIC.search(lic)
    return {"title": p["title"].replace("File:", ""), "author": v("Artist"), "credit": v("Credit"), "license": lic,
            "license_url": v("LicenseUrl"), "license_ok": ok, "url": ii.get("descriptionurl"),
            "thumb": ii.get("thumburl"), "orig": ii.get("url"), "width": ii.get("width"), "height": ii.get("height"),
            "desc": v("ImageDescription")[:300], "date": v("DateTimeOriginal")[:40], "mime": ii.get("mime")}

IIP = {"prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 1920}

def search(q, n, cat=False):
    if cat:
        d = get({"generator": "categorymembers", "gcmtitle": q if q.startswith("Category:") else "Category:" + q,
                 "gcmtype": "file", "gcmlimit": n, **IIP})
    else:
        d = get({"generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": n, **IIP})
    pages = d.get("query", {}).get("pages", [])
    pages.sort(key=lambda p: p.get("index", 0))
    return [meta_of(p) for p in pages if p.get("imageinfo")]

PACE = float(os.environ.get("FE_PACE", "8"))   # seconds between file downloads (upload.wikimedia.org is rate limited)
_last = [0.0]
def thumb_bytes(url, tries=12):
    for i in range(tries):
        w = _last[0] + PACE - time.time()
        if w > 0: time.sleep(w)
        _last[0] = time.time()
        r = S.get(url, timeout=120)
        if r.status_code == 429 or r.status_code >= 500:
            w = max(int(r.headers.get("Retry-After", 0) or 0), 20 * (i + 1)) * (1.5 if r.status_code == 429 else 1)
            print(f"  wait {w}s (HTTP {r.status_code})", file=sys.stderr, flush=True); time.sleep(w); continue
        r.raise_for_status(); return r.content
    raise SystemExit("download keeps failing; try later")

def sheet(cands, out):
    TW, TH, CAP, PAD, cols = 400, 250, 46, 8, 5
    rows = (len(cands) + cols - 1) // cols
    im = Image.new("RGB", (cols * (TW + PAD) + PAD, rows * (TH + CAP + PAD) + PAD), (20, 20, 22))
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 15)
    for i, c in enumerate(cands):
        x = PAD + (i % cols) * (TW + PAD); y = PAD + (i // cols) * (TH + CAP + PAD)
        try:
            u = c["thumb"].replace("/1920px-", "/330px-") if c["width"] and c["width"] > 1920 else c["thumb"]
            t = Image.open(io.BytesIO(thumb_bytes(u))).convert("RGB"); time.sleep(0.2)
            t.thumbnail((TW, TH)); im.paste(t, (x + (TW - t.width) // 2, y + (TH - t.height) // 2))
        except Exception as e:
            d.text((x + 5, y + 5), str(e)[:40], font=f, fill=(255, 80, 80))
        col = (120, 230, 120) if c["license_ok"] else (255, 90, 90)
        d.text((x + 2, y + TH + 3), f"{i} {c['width']}x{c['height']} {c['license'][:22]}", font=f, fill=col)
        d.text((x + 2, y + TH + 23), c["title"][:46], font=f, fill=(215, 215, 210))
    im.save(out, quality=85)

def save(c, path_noext):
    data = thumb_bytes(c["thumb"] or c["orig"])
    im = Image.open(io.BytesIO(data)).convert("RGB")
    if im.width > 1920: im = im.resize((1920, round(im.height * 1920 / im.width)), Image.LANCZOS)
    im.save(path_noext + ".jpg", quality=92)
    m = {k: c[k] for k in ("title", "author", "credit", "license", "license_url", "license_ok", "url")}
    json.dump(m, open(path_noext + ".json", "w"), ensure_ascii=False, indent=1)
    print("saved", path_noext + ".jpg", im.size, c["license"], "|", c["author"][:40])

def main():
    cmd, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    a = sys.argv[3:]
    if cmd == "search":
        n = int(a[a.index("--n") + 1]) if "--n" in a else 12
        cat = "--cat" in a
        qs = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] != "--n")]
        old = os.path.join(out, "cand.json")
        cands = json.load(open(old)) if "--add" in a and os.path.exists(old) else []
        seen = {c["title"] for c in cands}
        for q in qs:
            for c in search(q, n, cat or q.startswith("Category:")):
                if c["title"] in seen or not c["mime"] in ("image/jpeg", "image/png", "image/tiff"): continue
                seen.add(c["title"]); cands.append(c)
            time.sleep(0.5)
        json.dump(cands, open(os.path.join(out, "cand.json"), "w"), ensure_ascii=False, indent=1)
        if "--sheet" in a: sheet(cands, os.path.join(out, "cand.jpg"))
        for i, c in enumerate(cands):
            print(i, "OK " if c["license_ok"] else "BAD", c["width"], c["height"], c["license"][:14], "|", c["title"][:75], "|", c["desc"][:70].replace("\n", " "))
    elif cmd == "sheet":
        sheet(json.load(open(os.path.join(out, "cand.json"))), os.path.join(out, "cand.jpg"))
    elif cmd == "get":
        prefix, idx = a[0], [int(x) for x in a[1:]]
        cands = json.load(open(os.path.join(out, "cand.json")))
        n0 = len([f for f in os.listdir(out) if re.match(rf"{prefix}_\d+\.jpg$", f)])
        for k, i in enumerate(idx, n0 + 1):
            c = cands[i]
            if not c["license_ok"]: print("SKIP licence", c["license"], c["title"]); continue
            save(c, os.path.join(out, f"{prefix}_{k:02d}")); time.sleep(1.0)
    elif cmd == "file":
        key, title = a[0], a[1]
        d = get({"titles": title if title.startswith("File:") else "File:" + title, **IIP})
        c = meta_of(d["query"]["pages"][0]); print(c["license"], c["license_ok"])
        if c["license_ok"]: save(c, os.path.join(out, key))

if __name__ == "__main__":
    main()
