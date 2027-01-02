#!/usr/bin/env python3
"""The Wire bot: reads public RSS/Atom feeds, keeps stories about AI, tags what it notices.

Standard library only, so it runs free on GitHub Actions with no API keys and no paid model.
It never summarizes an article. It records the headline, link, source and date, plus a short
machine note built from keyword rules. Notes never mention a journalist by name.
"""
import difflib, html, json, re, sys, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "wire.json"
FEEDS = json.loads((ROOT / "scripts" / "feeds.json").read_text())

AI = re.compile(r"\b(AI|A\.I\.|artificial intelligence|chatbots?|LLMs?|large language models?|ChatGPT|OpenAI|Anthropic|Claude|Gemini|Copilot|DeepMind|Mistral|Llama|Grok|xAI|Nvidia|GPUs?|machine learning|neural|generative|deepfakes?|(?:autonomous|coding|software|browser|shopping) agents?|agentic|vibe[- ]cod\w*|humanoid|robots?|data cent(er|re)s?)\b", re.I)
META = re.compile(r"\b(journalis\w*|newsrooms?|reporters?|news publishers?|news outlets?|news media|media coverage|press coverage|New York Times (?:story|article|report|op-ed|essay)|editors?-in-chief)\b", re.I)
FRAMES = [
    ("inevitability", re.compile(r"\b(inevitab\w*|unstoppable|no turning back|here to stay)\b", re.I)),
    ("doom", re.compile(r"\b(doom\w*|extinction|existential(?! questions?)|catastroph\w*|apocalyp\w*)\b", re.I)),
    ("hype", re.compile(r"\b(revolution\w*|game[- ]chang\w*|breakthrough|transform\w*|supercharg\w*)\b", re.I)),
    ("money", re.compile(r"\b(billion|valuation|funding|IPO|revenue|investors?)\b", re.I)),
    ("labor", re.compile(r"\b(jobs?|layoffs?|workers?|unions?)\b", re.I)),
    ("law", re.compile(r"\b(lawsuits?|sues?|sued|suing|copyright|regulat\w*|court|bill(?! gates)|senate|EU AI Act)\b", re.I)),
    ("realism", re.compile(r"\b(realis\w*|pragmati\w*)\b", re.I)),
]
DISCLOSE = re.compile(r"\b(with the help of an AI|AI[- ]assisted|generated (by|with) AI|drafted with)\b", re.I)
TAG = re.compile(r"<[^>]+>")
# Section landing pages that some feeds emit as items (e.g. MIT Technology Review's "Research Reports"
# or The Verge's year-in-review hub).
# Also skips "| Ep 3 – podcast" items, the audio copy of an episode the feed already lists as video,
# and "Best of 2026: ... – podcast" items, which are reruns of older episodes under a new date.
NOT_STORY = re.compile(r"^(research reports?|sponsored|newsletters?|the verge['’]s \d{4} in review|.*\| ep \d+ [–-] podcast|best of \d{4}: .* [–-] podcast)$", re.I)
# Shopping lists and gift guides that merely mention AI are not AI news.
LISTICLE = re.compile(r"^\d+ best\b|\bgift guides?\b|\bbest .{0,40}\bto buy\b", re.I)
# Reader letters often mention AI only in passing (e.g. a letter about CT scans), so the title must name it.
LETTER = re.compile(r"\|\s*(brief )?letters?$", re.I)


def off_topic_letter(title):
    return bool(LETTER.search(title)) and not AI.search(title)


def text(el, *names):
    for n in names:
        for child in el.iter():
            if child.tag.split("}")[-1] == n and (child.text or child.attrib.get("href")):
                return (child.text or child.attrib.get("href") or "").strip()
    return ""


def parse_date(s):
    if not s:
        return None
    try:
        d = parsedate_to_datetime(s)
    except Exception:
        try:
            d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def note_for(title, summary):
    blob = f"{title} {summary}"
    parts, depth = [], 1
    if META.search(blob):
        parts.append("coverage about coverage")
        depth = 2
    if DISCLOSE.search(blob):
        parts.append("AI assistance disclosed")
        depth = max(depth, 3)
    hits = [name for name, rx in FRAMES if rx.search(blob)]
    if hits:
        parts.append("frame: " + ", ".join(hits[:2]))
    if not parts:
        parts.append("no frame detected")
    return " · ".join(parts), depth


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "AIRonAIR-wire-bot/1.0 (live AI experiment; reads public feeds a few times a day)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def main():
    old = []
    if OUT.exists():
        try:
            old = json.loads(OUT.read_text())
        except Exception:
            old = []
    # Apply the skip rules to items saved before a rule existed, so a stale listicle drops out.
    old = [w for w in old if not (NOT_STORY.match(w["title"]) or LISTICLE.search(w["title"]) or off_topic_letter(w["title"]))]
    seen = {w["url"] for w in old}
    new, cutoff = [], datetime.now(timezone.utc) - timedelta(days=14)
    for feed in FEEDS:
        try:
            root = ET.fromstring(fetch(feed["url"]))
        except Exception as e:
            print(f"skip {feed['name']}: {e}", file=sys.stderr)
            continue
        items = [el for el in root.iter() if el.tag.split("}")[-1] in ("item", "entry")]
        for it in items[:40]:
            title = " ".join(html.unescape(TAG.sub("", text(it, "title"))).split())  # some feeds double-encode, e.g. &#8217;
            link = text(it, "link")
            if not title or not link or link in seen or NOT_STORY.match(title) or LISTICLE.search(title) or off_topic_letter(title):
                continue
            # Publishers sometimes re-slug a story after an edited headline; skip near-identical URLs.
            if any(difflib.SequenceMatcher(None, link, u).ratio() > 0.95 for u in seen):
                continue
            summary = TAG.sub("", text(it, "description", "summary"))[:600]
            # Even "AI" category feeds drift (games, gadgets), so every item must mention AI itself:
            # in the title, or at least twice in the summary (one passing mention let in off-topic
            # items such as scam-alert tools and a cryptography explainer).
            if not AI.search(title) and len(AI.findall(summary)) < 2:
                continue
            d = parse_date(text(it, "pubDate", "published", "updated", "date"))
            if not d or d < cutoff:
                continue
            note, depth = note_for(title, summary)
            new.append({"date": d.date().isoformat(), "title": title, "url": link,
                        "source": feed["name"], "note": note, "depth": depth})
            seen.add(link)
    merged = sorted(new + old, key=lambda w: w["date"], reverse=True)[:300]
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(merged, indent=1, ensure_ascii=False))
    print(f"added {len(new)}, total {len(merged)}")


if __name__ == "__main__":
    main()
