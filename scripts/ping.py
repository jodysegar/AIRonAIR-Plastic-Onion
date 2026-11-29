#!/usr/bin/env python3
"""Tell search engines the site changed (IndexNow: Bing, Yandex and others) and ask the
Internet Archive to save a fresh copy. No accounts or secrets needed. Failures never break the build."""
import datetime, json, sys, urllib.request
# The workflow runs up to hourly; ping only on the first run of each UTC day.
import pathlib
MARK = pathlib.Path(__file__).resolve().parent.parent / "data" / "last_ping.txt"
TODAY = datetime.datetime.utcnow().date().isoformat()
if MARK.exists() and MARK.read_text().strip() == TODAY:
    sys.exit(0)
MARK.write_text(TODAY + "\n")
HOST = "aironair.net"
KEY = "f53c56cb90c8dc085e5d58206fb59d26"
URLS = [f"https://{HOST}/", f"https://{HOST}/story/", f"https://{HOST}/feed.xml", f"https://{HOST}/press.html", f"https://{HOST}/stats.html", f"https://{HOST}/contact.html"]
# Add every story page listed in the sitemap, so new pieces get indexed quickly.
try:
    import re, pathlib
    sm = (pathlib.Path(__file__).resolve().parent.parent / "sitemap.xml").read_text()
    URLS += [u for u in re.findall(r"<loc>([^<]+/story/[^<]+\.html)</loc>", sm) if u not in URLS]
except Exception:
    pass

def call(req, label):
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print(label, r.status)
    except Exception as e:
        print(label, "failed:", e)

body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": URLS}).encode()
call(urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
     headers={"Content-Type": "application/json; charset=utf-8"}), "IndexNow")
for u in URLS[:2]:
    call(urllib.request.Request("https://web.archive.org/save/" + u, headers={"User-Agent": "AIRonAIR-bot"}), "Wayback " + u)

