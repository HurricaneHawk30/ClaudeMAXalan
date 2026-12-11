#!/usr/bin/env python3
"""Download the stills for Forbidden Earth videos from Wikimedia Commons (standard library only, Python 3.8+).

Run from the repository root (the folder that contains ForbiddenEarth/):
    python3 ForbiddenEarth/tools/download_images.py                 # everything in images_manifest.json
    python3 ForbiddenEarth/tools/download_images.py video25         # only one video
    python3 ForbiddenEarth/tools/download_images.py video25 --pass 1   # only the 6-8 best per place

What it does (Wikimedia User-Agent and API etiquette):
- identifies itself with a descriptive User-Agent (channel URL + purpose + library version);
- reads titles, licences and authors with ONE API request per 50 files (prop=imageinfo|extmetadata, iiurlwidth=1920);
- downloads the 1920 px thumbnails the API returns (not the originals), strictly one at a time;
- on HTTP 429/503 waits exactly what Retry-After says (if missing: 60 s, then doubling) before trying again;
- skips files that are already there and licences that are not PD / CC0 / CC BY / CC BY-SA / OGL v3,
  so it can be stopped and started again at any time.
Each still is saved as <dir>/<key>.<jpg|png> next to <key>.json (title, author, credit, licence, URL) - the
credits for the video description are built from those .json files.
"""
import html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                           # .../ForbiddenEarth
API = "https://commons.wikimedia.org/w/api.php"
UA = ("ForbiddenEarthBot/1.0 (https://www.youtube.com/@ForbiddenEarthStories; images for a documentary YouTube channel) "
      "Python-urllib/%d.%d" % sys.version_info[:2])
OK_LIC = re.compile(r"^(public domain|pd\b|pd-|cc0|cc[- ]by(-sa)?[- ]?\d|cc[- ]by(-sa)?$|ogl ?v?3|attribution$|copyrighted free use|no restrictions)", re.I)
BAD_LIC = re.compile(r"\b(nc|nd)\b|non-?commercial|noderiv|fair use", re.I)
GAP = 2.0          # seconds between two successful requests (one thread only)

def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def strip(x): return html.unescape(re.sub(r"<[^>]+>", "", x or "")).strip()

_last = [0.0]
def fetch(url, data=None):
    """One request at a time; on 429/503 (and other 5xx) wait Retry-After, else 60 s doubling, then repeat."""
    backoff = 60
    while True:
        w = _last[0] + GAP - time.time()
        if w > 0: time.sleep(w)
        _last[0] = time.time()
        req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read(), r.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                ra = e.headers.get("Retry-After")
                wait = int(ra) if ra and ra.strip().isdigit() else backoff
                if not (ra and ra.strip().isdigit()): backoff = min(backoff * 2, 3600)
                log(f"HTTP {e.code}, waiting {wait} s (Retry-After: {ra})")
                time.sleep(wait); _last[0] = time.time(); continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            log(f"network error {e}, waiting {backoff} s"); time.sleep(backoff); backoff = min(backoff * 2, 3600)

def api_batch(titles):
    q = {"action": "query", "format": "json", "formatversion": "2", "prop": "imageinfo",
         "iiprop": "url|size|mime|extmetadata", "iiurlwidth": "1920", "titles": "|".join(titles)}
    body, _ = fetch(API, urllib.parse.urlencode(q).encode())          # POST: 50 titles do not fit a GET line comfortably
    d = json.loads(body)
    norm = {n["from"]: n["to"] for n in d.get("query", {}).get("normalized", [])}
    pages = {p["title"]: p for p in d.get("query", {}).get("pages", [])}
    out = {}
    for t in titles:
        p = pages.get(norm.get(t, t))
        if not p or not p.get("imageinfo"): out[t] = None; continue
        ii = p["imageinfo"][0]; em = ii.get("extmetadata", {})
        v = lambda k: strip(em.get(k, {}).get("value", ""))
        lic = v("LicenseShortName") or v("License")
        out[t] = {"title": p["title"].replace("File:", ""), "author": v("Artist"), "credit": v("Credit"), "license": lic,
                  "license_url": v("LicenseUrl"), "license_ok": bool(OK_LIC.search(lic)) and not BAD_LIC.search(lic),
                  "url": ii.get("descriptionurl"), "thumb": ii.get("thumburl") or ii.get("url")}
    return out

def exists(path_noext): return any(os.path.exists(path_noext + e) for e in (".jpg", ".png"))

def main():
    a = sys.argv[1:]
    only = [x for x in a if x.startswith("video")]
    pas = int(a[a.index("--pass") + 1]) if "--pass" in a else None
    man = json.load(open(os.path.join(HERE, "images_manifest.json"), encoding="utf-8"))
    todo = [m for m in man if (not only or m["dir"].split("/")[0] in only) and (pas is None or m["pass"] == pas)
            and not exists(os.path.join(ROOT, m["dir"], m["key"]))]
    log(f"{len(todo)} files to download; User-Agent: {UA}")
    done = bad = 0
    for i in range(0, len(todo), 50):
        chunk = todo[i:i + 50]
        meta = api_batch(sorted({m["title"] for m in chunk}))
        for m in chunk:
            c = meta.get(m["title"]); base = os.path.join(ROOT, m["dir"], m["key"])
            if not c: log("not found:", m["title"]); bad += 1; continue
            if not c["license_ok"]: log("SKIP licence", c["license"], m["title"]); bad += 1; continue
            data, ctype = fetch(c["thumb"])
            ext = ".png" if ("png" in ctype or c["thumb"].lower().endswith(".png")) else ".jpg"
            os.makedirs(os.path.dirname(base), exist_ok=True)
            with open(base + ext, "wb") as f: f.write(data)
            meta_out = {k: c[k] for k in ("title", "author", "credit", "license", "license_url", "license_ok", "url")}
            with open(base + ".json", "w", encoding="utf-8") as f: json.dump(meta_out, f, ensure_ascii=False, indent=1)
            done += 1; log(f"saved {m['dir']}/{m['key']}{ext}  {len(data) // 1024} KB  {c['license']}  [{done}/{len(todo)}]")
    log(f"DONE: {done} saved, {bad} skipped")

if __name__ == "__main__":
    main()
