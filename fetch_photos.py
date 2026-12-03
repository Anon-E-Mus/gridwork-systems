"""Fetch CC-licensed photos from Openverse for the Gridwork site.
Downloads, verifies, resizes to web size, and writes credits.
License filter: commercial use allowed. Prefers CC0/PDM (no attribution required);
CC-BY/CC-BY-SA kept with attribution recorded in assets/PHOTO-CREDITS.md.
Usage: python fetch_photos.py
"""
import json, os, sys, time, urllib.request, urllib.parse
from PIL import Image
import io

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "photos")
os.makedirs(OUT, exist_ok=True)
CREDITS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "PHOTO-CREDITS.md")

# topic_key -> (filename, search query)
TOPICS = [
    ("desk_calc",      "calculator finance paper desk"),
    ("laptop_sheet",   "laptop spreadsheet working numbers"),
    ("wallet_empty",   "empty wallet coins"),
    ("jar_coins",      "coins jar savings budget"),
    ("paperwork",      "office paperwork documents stack"),
    ("handshake",      "business handshake agreement"),
    ("contractor",     "construction worker tools site"),
    ("materials",      "construction materials lumber warehouse"),
    ("calendar",       "desk calendar planning"),
    ("phone_call",     "phone call office desk"),
    ("price_tags",     "price tag shop market"),
    ("whiteboard",     "whiteboard planning business"),
    ("market_stall",   "market stall vendor selling"),
    ("home_office",    "home office desk freelancer"),
    ("cafe_work",      "cafe laptop working coffee"),
    ("receipts",       "receipts invoice pile"),
    ("notebook",       "notebook pen writing budget"),
    ("toolbox",        "toolbox tools workshop"),
]

OK_LICENSES = {"cc0", "pdm", "by", "by-sa"}  # commercial-compatible
NO_ATTR = {"cc0", "pdm"}

def ov(q):
    url = ("https://api.openverse.org/v1/images/?q=" + urllib.parse.quote(q)
           + "&page_size=12&license_type=commercial&size=large&mature=false")
    req = urllib.request.Request(url, headers={"User-Agent": "gridwork-site-builder/1.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r).get("results", [])

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "gridwork-site-builder/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def try_topic(key, q):
    for r in ov(q):
        lic = (r.get("license") or "").lower()
        if lic not in OK_LICENSES: continue
        w = r.get("width") or 0
        if w < 800: continue
        url = r.get("url") or ""
        if not url.lower().endswith((".jpg", ".jpeg", ".png")): continue
        try:
            data = fetch(url)
            img = Image.open(io.BytesIO(data)); img.load()
            if img.width < 800 or img.height < 500: continue
            # resize to max 1300 wide, save optimized jpg
            if img.mode != "RGB": img = img.convert("RGB")
            if img.width > 1300:
                img = img.resize((1300, round(img.height * 1300 / img.width)), Image.LANCZOS)
            path = os.path.join(OUT, key + ".jpg")
            img.save(path, "JPEG", quality=82, optimize=True)
            cred = (f"- `{key}.jpg` — “{r.get('title','Untitled')[:80]}” by {r.get('creator') or 'unknown'}"
                    f" — {r.get('license').upper()} via {r.get('provider','Openverse')} — {r.get('foreign_landing_url') or url[:100]}")
            return cred
        except Exception:
            continue
    return None

credits = ["# Photo credits", "",
           "Photos used under Creative Commons / public-domain licenses (commercial use permitted).", ""]
got = 0
for key, q in TOPICS:
    c = try_topic(key, q)
    if c: credits.append(c); got += 1; print("OK  ", key)
    else: print("MISS", key)
    time.sleep(1.5)

with open(CREDITS, "w", encoding="utf-8") as f:
    f.write("\n".join(credits) + "\n")
print(f"downloaded {got}/{len(TOPICS)} photos; credits -> {CREDITS}")
