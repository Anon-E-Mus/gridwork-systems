"""Checks the generated site for the Quick-Fix and Starter Pack corrections. Run from website/."""
import html, re


def text(path):
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"<(script|style)[\s\S]*?</\1>", " ", t)
    t = html.unescape(re.sub(r"<[^>]+>", " | ", t))
    return re.sub(r"\s+", " ", t)


ok = True

q = "products/quick-fix.html"
raw = open(q, encoding="utf-8").read()
tx = text(q)
checks = [
    ("title", re.search(r"<title>(.*?)</title>", raw, re.S).group(1).strip()),
    # 2026-12-03: the wake-175 buy box deliberately links the owner's live-session listing
    # (created Nov 17, curl-verified live). The old blanket ban predates it. The wording is
    # allowed ONLY as that listing's anchor text.
    ("live session only as the linked listing", bool(re.search(
        r'<a href="https://whop\.com/gridwork-systems/products/spreadsheet-quick-fix-30-min-live-session/">[^<]*live session',
        raw)) or "live session" not in tx),
    # 2026-12-03: the $25 buy box (wake 175) is now REQUIRED - the promise is deliverable.
    ("Whop $25 buy box present", "whop.com/gridwork-systems/products/quick-spreadsheet-fix-30-minute-expert-repair/" in raw),
    ("request form posts to the activated alias", 'action="https://formsubmit.co/91383ec2d6464a1d2121d5f374124a8b"' in raw),
    ("'Buy now' button left on page", "Buy now" in tx),
]
m = re.search(r'"@type":"(\w+)","name":"([^"]+)"', raw)
checks.append(("structured data type/name", m.groups() if m else None))
checks.append(("structured data price", re.search(r'"price":"([^"]+)"', raw).group(1)))
print("Quick-Fix page")
for label, val in checks:
    print("  %-44s %s" % (label, val))
ok &= checks[1][1] and checks[2][1] and checks[3][1] and not checks[4][1]

sp = "products/starter-pack.html"
links = sorted(set(re.findall(r"https://whop\.com/gridwork-systems/products/[a-z0-9-]+/", open(sp, encoding="utf-8").read())))
print("Starter Pack page buy link:", links)
ok &= links == ["https://whop.com/gridwork-systems/products/gridwork-starter-pack-invoice-tracker-excel-template/"]

idx = text("index.html")
i = idx.find("Spreadsheet Quick-Fix")
print("homepage card:", idx[i:i + 110])
ok &= "First fix free" in idx[i:i + 110] and "Ask for a free fix" in idx[i:i + 160]

# no OTHER page may advertise a live session any more (quick-fix.html is covered by its own
# block above - the wake-175 buy box links the owner's live-session listing on purpose)
left = [f for f in __import__("os").listdir("products") if f != "quick-fix.html" and re.search(r"screen-share|you keep the recording|fixed live", text("products/" + f), re.I)]
print("pages still advertising a live session:", left)
ok &= not left
print("\nsite checks:", "PASS" if ok else "FAIL")
