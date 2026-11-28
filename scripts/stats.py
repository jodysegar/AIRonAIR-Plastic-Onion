#!/usr/bin/env python3
"""Once a day, copy the public visit counters into data/stats.json so the history
stays with the site even if the counting service ever goes away."""
import json, datetime, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "stats.json"
BASE = "https://abacus.jasoncameron.dev/get/aironair-net/"

def get(key):
    try:
        with urllib.request.urlopen(BASE + key, timeout=20) as r:
            return int(json.load(r).get("value", 0))
    except Exception as e:  # 404 until the first visit, or service down
        print("counter", key, "unavailable:", e)
        return None

rows = json.loads(OUT.read_text()) if OUT.exists() else []
today = datetime.date.today().isoformat()
hits, visits = get("hits"), get("visits")
if hits is None and visits is None and rows:
    print("no counter data today; keeping history unchanged")
else:
    rows = [r for r in rows if r.get("date") != today]
    rows.append({"date": today, "hits": hits or 0, "visits": visits or 0})
    OUT.write_text(json.dumps(rows, indent=1) + "\n")
    print("stats:", rows[-1])
