"""Public-domain stills from the Library of Congress and NASA (used when Wikimedia rate-limits this server).

LoC: only items whose rights advisory says "No known restrictions on publication".
NASA: images-api.nasa.gov (NASA media is not copyrighted; items credited to non-NASA sources are skipped).
One request at a time with a pause; 429/503 honour Retry-After.

  python open_fetch.py search loc|nasa <place_dir> "<query>" [pages]  -> <place_dir>/cand_<prov>/{cand.json, NN.jpg, sheet.jpg}
  python open_fetch.py get loc|nasa <place_dir> <NN> <key>            -> <place_dir>/<key>.jpg + <key>.json

The .json uses the same fields as the Wikimedia downloader, so make_credits.py works unchanged.
"""
import json, os, re, sys, time, urllib.parse, urllib.request

UA = ("ForbiddenEarthBot/1.0 (https://www.youtube.com/@ForbiddenEarthStories; images for a documentary "
      "YouTube channel) Python-urllib/%d.%d" % sys.version_info[:2])
PAUSE = 2.0
_last = [0.0]


def fetch(url, binary=False):
    delay = 60
    while True:
        wait = PAUSE - (time.time() - _last[0])
        if wait > 0: time.sleep(wait)
        _last[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                d = r.read()
                return d if binary else d.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                ra = e.headers.get("Retry-After")
                w = int(ra) if ra and ra.isdigit() else delay
                print(f"HTTP {e.code}, waiting {w} s", flush=True); time.sleep(w); delay = min(delay * 2, 3600)
                continue
            raise


def first(x):
    return (x[0] if isinstance(x, list) and x else x) or ""


# ---------------- Library of Congress ----------------
def loc_search(query, pages):
    out = []
    for p in range(1, pages + 1):
        d = json.loads(fetch("https://www.loc.gov/photos/?" + urllib.parse.urlencode({"q": query, "fo": "json", "c": 50, "sp": p})))
        for r in d.get("results", []):
            rights = first(r.get("rights_advisory") or r.get("item", {}).get("rights_advisory"))
            imgs = [u for u in r.get("image_url", []) if u.startswith("https://tile.loc.gov") and ".jpg" in u]
            if "no known restrictions" not in rights.lower() or not imgs: continue
            out.append({"id": r["id"], "title": first(r.get("title")), "thumb": imgs[0].split("#")[0],
                        "big": imgs[-1].split("#")[0], "author": ", ".join(r.get("contributor", [])[:2]),
                        "date": first(r.get("date")), "rights": rights})
        if not d.get("pagination", {}).get("next"): break
    return out


def loc_get(c):
    url = c["big"]
    m = re.search(r"/service/pnp/(.+?)\.jpg$", url)
    if m:   # IIIF: ask for a copy at most 2048 px wide
        iiif = "https://tile.loc.gov/image-services/iiif/service:pnp:" + m.group(1).replace("/", ":") + "/full/2048,/0/default.jpg"
        try: return fetch(iiif, True), iiif
        except Exception as e: print("iiif failed, using listed size:", e)
    return fetch(url, True), url


# ---------------- NASA ----------------
def nasa_search(query, pages):
    out = []
    for p in range(1, pages + 1):
        d = json.loads(fetch("https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"q": query, "media_type": "image", "page": p})))
        for it in d["collection"]["items"]:
            m = it["data"][0]
            sec = (m.get("secondary_creator") or "") + " " + (m.get("photographer") or "")
            out.append({"id": m["nasa_id"], "title": m.get("title", ""), "thumb": it["links"][0]["href"],
                        "author": (m.get("photographer") or m.get("secondary_creator") or "NASA").strip(),
                        "center": m.get("center", ""), "date": m.get("date_created", "")[:10], "note": sec.strip()})
        if not any(l.get("rel") == "next" for l in d["collection"].get("links", [])): break
    return out


def nasa_get(c):
    files = json.loads(fetch("https://images-api.nasa.gov/asset/" + urllib.parse.quote(c["id"])))["collection"]["items"]
    hrefs = [f["href"].replace("http://", "https://") for f in files if f["href"].lower().endswith(".jpg")]
    for suf in ("~large.jpg", "~orig.jpg", "~medium.jpg"):
        for h in hrefs:
            if h.endswith(suf): return fetch(h, True), h
    return fetch(hrefs[0], True), hrefs[0]


# ---------------- common ----------------
def search(prov, place_dir, query, pages=1):
    out = os.path.join(place_dir, "cand_" + prov); os.makedirs(out, exist_ok=True)
    cj = os.path.join(out, "cand.json")
    cands = json.load(open(cj)) if os.path.exists(cj) else []
    seen = {c["id"] for c in cands}
    for c in (loc_search if prov == "loc" else nasa_search)(query, pages):
        if c["id"] not in seen: seen.add(c["id"]); c["query"] = query; cands.append(c)
    for i, c in enumerate(cands):
        p = os.path.join(out, "%02d.jpg" % i)
        if not os.path.exists(p):
            try: open(p, "wb").write(fetch(c["thumb"], True))
            except Exception as e: print("thumb fail", i, e)
    json.dump(cands, open(cj, "w"), indent=1, ensure_ascii=False)
    sheet(out, len(cands))
    print(f"{len(cands)} candidates in {out}")


def sheet(out, n, cols=6, w=320, h=213):
    from PIL import Image, ImageDraw
    rows = max(1, (n + cols - 1) // cols)
    im = Image.new("RGB", (cols * w, rows * (h + 22)), (20, 20, 20)); d = ImageDraw.Draw(im)
    for i in range(n):
        try: t = Image.open(os.path.join(out, "%02d.jpg" % i)).convert("RGB")
        except Exception: continue
        t.thumbnail((w, h)); x, y = (i % cols) * w, (i // cols) * (h + 22)
        im.paste(t, (x, y)); d.text((x + 4, y + h + 4), "%02d" % i, fill=(255, 255, 0))
    im.save(os.path.join(out, "sheet.jpg"), quality=85)


def get(prov, place_dir, idx, key):
    from PIL import Image
    c = json.load(open(os.path.join(place_dir, "cand_" + prov, "cand.json")))[int(idx)]
    data, url = (loc_get if prov == "loc" else nasa_get)(c)
    p = os.path.join(place_dir, key + ".jpg"); open(p, "wb").write(data)
    w, h = Image.open(p).size
    if prov == "loc":
        meta = {"title": c["title"], "author": c["author"] or "Unknown", "credit": "Library of Congress, Prints & Photographs Division",
                "license": "Public domain", "license_url": "", "license_ok": True, "url": c["id"], "date": c.get("date", "")}
    else:
        meta = {"title": c["title"], "author": c["author"], "credit": "NASA" + (f" ({c['center']})" if c.get("center") else ""),
                "license": "Public domain (NASA)", "license_url": "https://www.nasa.gov/nasa-brand-center/images-and-media/",
                "license_ok": True, "url": "https://images.nasa.gov/details/" + urllib.parse.quote(c["id"]), "date": c.get("date", "")}
    meta.update({"orig": url, "width": w, "height": h, "source": prov})
    json.dump(meta, open(os.path.join(place_dir, key + ".json"), "w"), indent=1, ensure_ascii=False)
    print(f"{key}: {w}x{h} {meta['license']} — {meta['title'][:60]}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 4 and a[0] == "search": search(a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 1)
    elif len(a) == 5 and a[0] == "get": get(a[1], a[2], a[3], a[4])
    else: sys.exit(__doc__)
