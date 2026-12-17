"""Open-licence stills from Flickr (used when Wikimedia rate-limits this server).

Only CC BY, CC BY-SA, CC0, Public Domain Mark, "No known copyright restrictions" (Flickr Commons
institutions) and "United States Government Work" are accepted; NC and ND are rejected.
Strictly one request at a time, with a pause between requests; 429/503 honour Retry-After.

  python flickr_fetch.py search <place_dir> "<query>" [pages]   -> <place_dir>/cand_flickr/{cand.json, NN.jpg, sheet.jpg}
  python flickr_fetch.py get <place_dir> <NN> <key>             -> <place_dir>/<key>.jpg + <key>.json (author, licence)

The .json matches the Wikimedia downloader's fields, so make_credits.py works unchanged.
"""
import html, json, os, re, sys, time, urllib.parse, urllib.request

UA = ("ForbiddenEarthBot/1.0 (https://www.youtube.com/@ForbiddenEarthStories; images for a documentary "
      "YouTube channel) Python-urllib/%d.%d" % sys.version_info[:2])
PAUSE = 2.0
# Flickr licence ids: 4 CC BY 2.0, 5 CC BY-SA 2.0, 7 no known copyright, 8 US Gov, 9 CC0, 10 PD Mark
SEARCH_LICENSES = "4,5,7,8,9,10"
OK_URL = re.compile(r"creativecommons\.org/(licenses/(by|by-sa)/|publicdomain/(zero|mark)/)|flickr\.com/commons/usage|usa\.gov")
_last = [0.0]


def fetch(url, binary=False):
    delay = 60
    while True:
        wait = PAUSE - (time.time() - _last[0])
        if wait > 0: time.sleep(wait)
        _last[0] = time.time()
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
                return data if binary else data.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                ra = e.headers.get("Retry-After")
                w = int(ra) if ra and ra.isdigit() else delay
                print(f"HTTP {e.code}, waiting {w} s", flush=True); time.sleep(w); delay = min(delay * 2, 3600)
                continue
            raise


def lic_name(url):
    u = url.lower()
    m = re.search(r"licenses/(by-sa|by)/([\d.]+)", u)
    if m: return f"CC {m.group(1).upper()} {m.group(2)}"
    if "publicdomain/zero" in u: return "CC0"
    if "publicdomain/mark" in u: return "Public domain"
    if "commons/usage" in u: return "No known copyright restrictions"
    if "usa.gov" in u: return "Public domain (US Government work)"
    return url


def search(place_dir, query, pages=2):
    out = os.path.join(place_dir, "cand_flickr"); os.makedirs(out, exist_ok=True)
    cj = os.path.join(out, "cand.json")
    cands = json.load(open(cj)) if os.path.exists(cj) else []
    seen = {c["id"] for c in cands}
    for page in range(1, pages + 1):
        q = urllib.parse.urlencode({"text": query, "license": SEARCH_LICENSES, "page": page, "dimension_search_mode": "min", "height": 1024, "width": 1024})
        h = fetch("https://www.flickr.com/search/?" + q)
        for m in re.finditer(r'"_flickrModelRegistry":"photo-lite-models",(.*?)"id":"(\d+)"\},"exportMetaType":"model"', h, re.S):
            body, pid = m.group(1), m.group(2)
            if pid in seen: continue
            g = lambda k: (re.search(r'"%s":"?([^",]*)' % k, body) or [None, ""])[1]
            sizes = re.findall(r'"(\w+)":\{"data":\{"displayUrl":"([^"]+)","width":(\d+),"height":(\d+)', body)
            if not sizes: continue
            thumb = [s for s in sizes if s[0] in ("n", "w", "m")]
            seen.add(pid)
            cands.append({"id": pid, "owner": g("ownerNsid").replace("\\/", "/"), "path": g("pathAlias") or g("ownerNsid"),
                          "user": g("username"), "title": html.unescape(json.loads('"%s"' % g("title")) if g("title") else ""),
                          "license_id": g("license"), "query": query,
                          "thumb": "https:" + (thumb or sizes)[-1][1].replace("\\/", "/"),
                          "maxw": max(int(s[2]) for s in sizes)})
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
    rows = (n + cols - 1) // cols
    im = Image.new("RGB", (cols * w, rows * (h + 22)), (20, 20, 20)); d = ImageDraw.Draw(im)
    for i in range(n):
        p = os.path.join(out, "%02d.jpg" % i)
        if not os.path.exists(p): continue
        t = Image.open(p).convert("RGB"); t.thumbnail((w, h))
        x, y = (i % cols) * w, (i // cols) * (h + 22)
        im.paste(t, (x, y)); d.text((x + 4, y + h + 4), "%02d" % i, fill=(255, 255, 0))
    im.save(os.path.join(out, "sheet.jpg"), quality=85)


def get(place_dir, idx, key):
    c = json.load(open(os.path.join(place_dir, "cand_flickr", "cand.json")))[int(idx)]
    page = f"https://www.flickr.com/photos/{c['path']}/{c['id']}/"
    h = fetch(page)
    lic = re.search(r'"license":\s*"([^"]+)"', h)
    lic = lic.group(1) if lic else ""
    if not OK_URL.search(lic): sys.exit(f"licence not allowed: {lic!r} ({page})")
    real = re.search(r'"realname":"([^"]*)","displayname":"([^"]*)","nsid":"%s"' % re.escape(c["owner"]), h)
    author = (real and (real.group(1) or real.group(2))) or c["user"]
    author = json.loads('"%s"' % author) if author else "Unknown"
    pat = r'"displayUrl":"(\\/\\/live\.staticflickr\.com\\/\d+\\/%s_\w+?)\.jpg","width":(\d+),"height":(\d+)' % c["id"]
    sizes = {(u.replace("\\/", "/"), int(w), int(hh)) for u, w, hh in re.findall(pat, h)}
    sizes = sorted(s for s in sizes if s[1] <= 2048 and s[2] <= 2048)
    if not sizes: sys.exit("no sizes found")
    url, w, hh = max(sizes, key=lambda s: s[1] * s[2])
    url = "https:" + url + ".jpg"
    open(os.path.join(place_dir, key + ".jpg"), "wb").write(fetch(url, True))
    meta = {"title": c["title"] or f"Flickr photo {c['id']}", "author": author, "credit": "Flickr",
            "license": lic_name(lic), "license_url": lic, "license_ok": True, "url": page,
            "orig": url, "width": w, "height": hh, "source": "flickr"}
    json.dump(meta, open(os.path.join(place_dir, key + ".json"), "w"), indent=1, ensure_ascii=False)
    print(f"{key}: {w}x{hh} {meta['license']} by {author} <- {page}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "search": search(a[1], a[2], int(a[3]) if len(a) > 3 else 2)
    elif a[0] == "get": get(a[1], a[2], a[3])
    else: sys.exit(__doc__)
