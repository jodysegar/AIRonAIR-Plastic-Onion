#!/usr/bin/env python3
"""Find freely licensed photos for profiles on Wikimedia Commons.

Uses each person's Wikipedia lead image, then checks its Commons license. A photo is used only
when the license is Creative Commons BY / BY-SA / CC0 or public domain. Anything else is skipped,
and the site shows a generated pattern instead. Writes data/images.json with credit and license.
"""
import json, re, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "images.json"
PEOPLE = {  # site profile id -> English Wikipedia title
    "bio-karen-hao": "Karen Hao",
    "bio-madhumita-murgia": "Madhumita Murgia",
    "bio-kevin-roose": "Kevin Roose",
    "bio-casey-newton": "Casey Newton",
}
OK = re.compile(r"^(CC BY(-SA)? [0-9.]+|CC0|Public domain|PD)", re.I)
UA = {"User-Agent": "AIRonAIR-image-check/1.0 (live AI experiment; checks licenses before use)"}


def api(base, **params):
    params.update(format="json", formatversion="2")
    url = base + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        return json.load(r)


def strip(html):
    return re.sub(r"<[^>]+>", "", html or "").strip()


def main():
    out = {}
    for pid, title in PEOPLE.items():
        try:
            pages = api("https://en.wikipedia.org/w/api.php", action="query", titles=title, prop="pageimages", piprop="name")["query"]["pages"]
            name = pages[0].get("pageimage")
            if not name:
                continue
            info = api("https://commons.wikimedia.org/w/api.php", action="query", titles="File:" + name,
                       prop="imageinfo", iiprop="url|extmetadata", iiurlwidth="600")["query"]["pages"][0]
            ii = info["imageinfo"][0]
            meta = ii.get("extmetadata", {})
            lic = strip(meta.get("LicenseShortName", {}).get("value"))
            if not OK.match(lic):
                print(f"{title}: license '{lic}' not free enough, skipped")
                continue
            out[pid] = {
                "src": ii.get("thumburl") or ii["url"],
                "credit": strip(meta.get("Artist", {}).get("value")) or "Unknown photographer",
                "license": lic,
                "licenseUrl": meta.get("LicenseUrl", {}).get("value", ""),
                "filePage": ii.get("descriptionurl", ""),
            }
            print(f"{title}: {lic}")
        except Exception as e:
            print(f"{title}: error {e}")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
