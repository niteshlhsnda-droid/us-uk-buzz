#!/usr/bin/env python3
"""Hollywood Buzz | US & UK — story collector and genuineness scorer.

Mirrors ~/workspace/bollywood-buzz/generate.py and
~/workspace/india-world-news/generate.py (same clustering, genuineness
badges, brief builder, thumbnail step). US/UK entertainment buzz:
film / tv / music / sport / celebrity, each story badged US, UK or US+UK.

Feed audit 13 Dec 2026 (live-tested, status/items/newest-age):
  LIVE direct: Variety, Deadline, Hollywood Reporter, BBC Entertainment
  & Arts, BBC Sport, Sky Sports, Billboard, Rolling Stone, ESPN,
  Entertainment Tonight (only 3 items, newest ~50h — kept, will expire
  naturally), Sky News Entertainment (10 items but newest ~102h stale —
  kept as a slow lane, BBC carries fresh UK entertainment).
  DEAD direct -> Google News site: route (verified live instead):
  People (direct 402), NFL (direct malformed XML), NBA (direct 404),
  Premier League (direct 404). ET site: query returned 1 item/41h, so
  the direct ET feed is used. Sky News site: entertainment query was
  polluted with business stories, so the direct Sky feed is used.
  Google News topic feeds (US + UK entertainment, US + UK sport),
  Hollywood/celebrity searches, official-trailer search and a UK TV
  search (Strictly / Bake Off / Doctor Who) all live, newest <2h.

Genuineness = independent-outlet corroboration heuristic ONLY:
    3+ outlets -> "verified"   2 -> "corroborated"   1 -> "single"
This is NOT absolute truth — see README.md and the on-site disclaimer.
RSS-only stories need >=2 outlets to publish (single-source curated
items may still appear, badged as such).

Usage: python3 generate.py [--no-rss] [--no-images]
Requires only the Python standard library (+ Pillow via tools/).
Writes are EPERM-safe: temp file in same dir + os.replace.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from email.utils import parsedate_to_datetime

BASE = dt.datetime.now(dt.timezone.utc)
FIVE_DAYS_AGO = BASE - dt.timedelta(days=5)
HERE = os.path.dirname(os.path.abspath(__file__))
MAX_STORIES = 90
MAX_PER_FEED = 40        # newest N per feed: keeps clustering fast/honest
MIN_RSS_OUTLETS = 2

# (feed name, url, region hint "US"|"UK", category hint)
RSS_FEEDS = [
    ("Google News — US Entertainment",
     "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=en-US&gl=US&ceid=US%3Aen", "US", "celebrity"),
    ("Google News — UK Entertainment",
     "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=en-GB&gl=GB&ceid=GB%3Aen", "UK", "celebrity"),
    ("Google News — Hollywood",
     "https://news.google.com/rss/search?q=Hollywood+OR+celebrity+when%3A2d&hl=en-US&gl=US&ceid=US%3Aen", "US", "film"),
    ("Google News — UK celebrity",
     "https://news.google.com/rss/search?q=UK+celebrity+OR+BBC+entertainment+when%3A2d&hl=en-GB&gl=GB&ceid=GB%3Aen", "UK", "celebrity"),
    ("Variety", "https://variety.com/feed/", "US", "film"),
    ("Deadline", "https://deadline.com/feed/", "US", "film"),
    ("Hollywood Reporter", "https://www.hollywoodreporter.com/feed/", "US", "film"),
    ("BBC Entertainment & Arts",
     "https://feeds.bbci.co.uk/news/entertainment_and_arts/rss.xml", "UK", "tv"),
    ("Sky News Entertainment",
     "https://feeds.skynews.com/feeds/rss/entertainment.xml", "UK", "celebrity"),
    ("People",
     "https://news.google.com/rss/search?q=site%3Apeople.com+when%3A2d&hl=en-US&gl=US&ceid=US%3Aen", "US", "celebrity"),
    ("Entertainment Tonight", "https://www.etonline.com/news/rss", "US", "celebrity"),
    ("Billboard", "https://www.billboard.com/feed/", "US", "music"),
    ("Rolling Stone", "https://www.rollingstone.com/feed/", "US", "music"),
    ("Google News — Trailers",
     "https://news.google.com/rss/search?q=%22official+trailer%22+when%3A2d&hl=en-US&gl=US&ceid=US%3Aen", "US", "film"),
    ("Google News — UK TV",
     "https://news.google.com/rss/search?q=Strictly+OR+%22Great+British+Bake+Off%22+OR+%22Doctor+Who%22+when%3A3d&hl=en-GB&gl=GB&ceid=GB%3Aen", "UK", "tv"),
    ("NFL",
     "https://news.google.com/rss/search?q=site%3Anfl.com+when%3A2d&hl=en-US&gl=US&ceid=US%3Aen", "US", "sport"),
    ("NBA",
     "https://news.google.com/rss/search?q=site%3Anba.com+when%3A2d&hl=en-US&gl=US&ceid=US%3Aen", "US", "sport"),
    ("Premier League",
     "https://news.google.com/rss/search?q=site%3Apremierleague.com+when%3A2d&hl=en-GB&gl=GB&ceid=GB%3Aen", "UK", "sport"),
    ("BBC Sport", "https://feeds.bbci.co.uk/sport/rss.xml", "UK", "sport"),
    ("Sky Sports", "https://www.skysports.com/rss/12040", "UK", "sport"),
    ("ESPN", "https://www.espn.com/espn/rss/news", "US", "sport"),
    ("Google News — US Sport",
     "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=en-US&gl=US&ceid=US%3Aen", "US", "sport"),
    ("Google News — UK Sport",
     "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=en-GB&gl=GB&ceid=GB%3Aen", "UK", "sport"),
]

STOPWORDS = set("""
a an the and or of to in on for with at by from as is are was were be been has
have had will would can could should who what when where how why this that these
those it its into over after before between during under news today live s
""".split())

CATEGORY_KEYWORDS = {
    "sport": ["nfl", "nba", "premier league", "football", "soccer", "touchdown",
              "quarterback", "patriots", "lakers", "warriors", "arsenal",
              "manchester", "liverpool", "chelsea", "tottenham", "goal",
              "match", "league", "championship", "super bowl", "playoffs",
              "tennis", "golf", "formula 1", "f1", "boxing", "ufc", "olympic",
              "cricket", "ashes", "rugby", "win ", "wins", "beat", "defeat",
              "scores", "injury", "transfer", "signing", "coach", "manager"],
    "music": ["album", "song", "singer", "rapper", "tour", "concert", "grammy",
              "billboard", "chart", "single", "music video", "band", "drummer",
              "guitarist", "vocalist", "spotify", "streaming record", "gig",
              "festival", "coachella", "glastonbury", "brit awards", "mtv"],
    "tv": ["strictly", "bake off", "doctor who", "series", "season", "episode",
           "netflix", "hbo", "disney+", "streaming", "sitcom", "drama series",
           "reality show", "love island", "bbc one", "itv", "channel 4",
           "emmy", "finale", "renewed", "cancelled", "canceled", "spin-off",
           "spinoff", "snl", "saturday night live", "talk show"],
    "film": ["film", "movie", "trailer", "box office", "sequel", "prequel",
             "director", "oscar", "bafta", "premiere", "cinema", "franchise",
             "marvel", "disney film", "casting", "cast as", "starring",
             "opens in theaters", "theatres", "blockbuster"],
    "celebrity": ["dies", "dead", "death", "married", "wedding", "divorce",
                  "pregnant", "baby", "dating", "split", "engaged", "arrested",
                  "lawsuit", "red carpet", "royal", "prince", "princess",
                  "king charles", "taylor swift", "kardashian"],
}
CATEGORY_ORDER = ["sport", "music", "tv", "film", "celebrity"]


def atomic_write_json(path, data):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path) or ".",
                               prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def _local(tag):
    return tag.split("}")[-1]


def _parse_pub(txt):
    if not txt:
        return None
    txt = txt.strip()
    try:
        pub = parsedate_to_datetime(txt)
    except Exception:
        try:
            pub = dt.datetime.fromisoformat(txt.replace("Z", "+00:00"))
        except Exception:
            return None
    if pub is not None and pub.tzinfo is None:
        pub = pub.replace(tzinfo=dt.timezone.utc)
    return pub


def _fetch_one(feed):
    """Fetch one feed; returns (items, health). Never raises."""
    feed_name, url, region, category = feed
    health = {"feed": feed_name, "ok": False, "items": 0,
              "undated_dropped": 0, "newest_ist": None,
              "newest_age_hours": None, "error": None}
    items = []
    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0 us-uk-buzz/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            root = ET.fromstring(resp.read())
        for it in root.iter():
            if _local(it.tag) not in ("item", "entry"):
                continue
            title = link = outlet = ""
            pub = None
            for ch in it:
                tag = _local(ch.tag)
                if tag == "title" and ch.text:
                    title = ch.text.strip()
                elif tag == "link":
                    link = (ch.text or ch.get("href") or "").strip()
                elif tag == "source" and ch.text:
                    outlet = ch.text.strip()
                elif tag in ("pubDate", "date", "updated", "published"):
                    pub = _parse_pub(ch.text) or pub
            if not (title and link):
                continue
            if pub is None:
                health["undated_dropped"] += 1
                continue
            items.append({
                "title": title, "link": link, "published": pub,
                "outlet": outlet or feed_name.replace("Google News — ", ""),
                "feed": feed_name, "region": region, "category": category})
        items.sort(key=lambda x: x["published"], reverse=True)
        health["ok"] = True
        health["items"] = len(items)
        if items:
            newest = items[0]["published"]
            health["newest_ist"] = (
                newest.astimezone(dt.timezone.utc)
                + dt.timedelta(hours=5, minutes=30)
            ).strftime("%d %b %Y, %I:%M %p IST")
            health["newest_age_hours"] = round(
                (BASE - newest).total_seconds() / 3600, 1)
        items = items[:MAX_PER_FEED]
    except Exception as exc:
        health["error"] = f"{type(exc).__name__}: {exc}"[:160]
    return items, health


def fetch_rss():
    """Return (items, feed_health). Parallel fetch, feed order preserved;
    a dead/slow feed is logged and skipped, never fatal."""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(_fetch_one, RSS_FEEDS))
    items, health = [], []
    for feed_items, h in results:
        items.extend(feed_items)
        health.append(h)
        if h["ok"]:
            print(f"  RSS ok: {h['feed']} ({h['items']} items, "
                  f"newest {h['newest_ist']}, {len(items)} total)",
                  file=sys.stderr)
        else:
            print(f"  RSS failed: {h['feed']}: {h['error']}", file=sys.stderr)
    return items, health


def tokens(text):
    words = re.findall(r"[a-zA-Z]{4,}", text.lower())
    return {w for w in words if w not in STOPWORDS}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def cluster_items(items):
    """Single-link clustering of RSS items by headline token overlap."""
    toks = [tokens(i["title"]) for i in items]
    clusters, used = [], [False] * len(items)
    for i, item in enumerate(items):
        if used[i]:
            continue
        used[i] = True
        cluster_idx = [i]
        changed = True
        while changed:
            changed = False
            for j in range(len(items)):
                if used[j]:
                    continue
                if any(jaccard(toks[j], toks[m]) >= 0.25
                       for m in cluster_idx):
                    used[j] = True
                    cluster_idx.append(j)
                    changed = True
        clusters.append([items[k] for k in cluster_idx])
    return clusters


OUTLET_ALIASES = {
    "bbc news": "bbc", "bbc sport": "bbc", "bbc entertainment": "bbc",
    "the hollywood reporter": "hollywood reporter",
    "sky news": "sky", "sky sports": "sky",
    "associated press": "ap news", "ap": "ap news",
    "entertainment tonight": "etonline",
}


def outlet_key(outlet):
    o = outlet.lower()
    o = re.sub(r"\s*\(.*?\)\s*", " ", o)
    o = re.sub(r"[^a-z0-9 ]", "", o)
    o = re.sub(r"\s+", " ", o).strip()
    o = re.sub(r"^the ", "", o)
    return OUTLET_ALIASES.get(o, o)


def type_for_url(url, declared="news"):
    u = (url or "").lower()
    if "facebook.com" in u or "fb.watch" in u:
        return "facebook"
    if "instagram.com" in u:
        return "instagram"
    if "youtube.com" in u or "youtu.be" in u:
        return "youtube"
    if "x.com" in u or "twitter.com" in u:
        return "x"
    if "threads.com" in u or "threads.net" in u:
        return "threads"
    return declared or "news"


def genuineness(source_count):
    if source_count >= 3:
        return "verified", "Verified"
    if source_count == 2:
        return "corroborated", "Corroborated"
    return "single", "Single source"


def _strip_outlet_suffix(h: str) -> str:
    h = h.strip()
    for sep in (" | ", " — ", " – "):
        if sep in h:
            h = h.rsplit(sep, 1)[0].strip()
    m = re.search(r"\s+-\s+([A-Z][A-Za-z. ]{1,40})$", h)
    if m and len(h) - m.start() < 45:
        h = h[: m.start()].strip()
    return h


def build_brief(story: dict) -> str:
    """Brief derived ONLY from collected data — never copies source text,
    never invents facts."""
    core = _strip_outlet_suffix(story.get("headline", "").strip())
    if core and not core.endswith((".", "!", "?")):
        core += "."
    if core:
        core = core[0].upper() + core[1:]
    parts = [core] if core else []
    outlets = list(dict.fromkeys(
        s.get("outlet", "").strip() for s in story.get("sources", [])
        if s.get("outlet", "").strip()))
    n = len(outlets)
    if n == 1:
        parts.append(f"So far carried by {outlets[0]}.")
    elif n == 2:
        parts.append(f"Covered by {outlets[0]} and {outlets[1]}.")
    elif n >= 3:
        parts.append(f"Covered by {n} outlets, including "
                     f"{outlets[0]} and {outlets[1]}.")
    return " ".join(parts)


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:60] or "story"


def categorize(headline: str, feed_categories: list) -> str:
    low = " " + headline.lower() + " "
    scores = {c: sum(1 for k in kws if k in low)
              for c, kws in CATEGORY_KEYWORDS.items()}
    best = max(CATEGORY_ORDER, key=lambda c: scores[c])
    if scores[best] > 0:
        return best
    if feed_categories:
        return Counter(feed_categories).most_common(1)[0][0]
    return "celebrity"


def region_for(feed_regions: list) -> str:
    counts = Counter(feed_regions)
    if counts.get("US") and counts.get("UK"):
        # Both sides carried it: badge both unless one side is a lone
        # stray against 3+ from the other.
        if min(counts["US"], counts["UK"]) >= 2 or \
                max(counts["US"], counts["UK"]) <= 2:
            return "US+UK"
    return counts.most_common(1)[0][0] if counts else "US"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-rss", action="store_true")
    ap.add_argument("--no-images", action="store_true")
    args = ap.parse_args()

    curated_path = os.path.join(HERE, "curated.json")
    curated = []
    if os.path.exists(curated_path):
        curated = json.load(open(curated_path, encoding="utf-8"))
    print(f"Loaded {len(curated)} curated items", file=sys.stderr)

    rss_items, feed_health = ([], []) if args.no_rss else fetch_rss()
    fresh = [i for i in rss_items if i["published"] >= FIVE_DAYS_AGO]
    seen_keys, deduped = set(), []
    for i in fresh:
        keys = {("link", i["link"]),
                ("title", outlet_key(i["outlet"]),
                 re.sub(r"[^a-z0-9]+", " ", i["title"].lower()).strip())}
        if keys & seen_keys:
            continue
        seen_keys |= keys
        deduped.append(i)
    print(f"{len(fresh)} RSS items within 5 days, "
          f"{len(deduped)} after exact-duplicate collapse", file=sys.stderr)
    fresh = deduped

    stories = []
    for c in curated:
        stories.append({
            "headline": c["headline"], "summary": c.get("summary", ""),
            "date": c["date"], "region": c.get("region", "US"),
            "category": c.get("category") or categorize(c["headline"], []),
            "sources": [{"outlet": s["outlet"],
                         "type": type_for_url(s["url"], s.get("type")),
                         "url": s["url"]} for s in c["sources"]],
            "curated_tokens": tokens(c["headline"]), "is_curated": True,
            "published_ts": None,
        })

    matched = [False] * len(fresh)
    for s in stories:
        for i, r in enumerate(fresh):
            if matched[i]:
                continue
            if jaccard(s["curated_tokens"], tokens(r["title"])) >= 0.25:
                if not any(src["url"] == r["link"] for src in s["sources"]):
                    s["sources"].append({"outlet": r["outlet"], "type": "news",
                                         "url": r["link"]})
                matched[i] = True

    unmatched = [r for i, r in enumerate(fresh) if not matched[i]]
    for cluster in cluster_items(unmatched):
        rep = max(cluster, key=lambda x: len(x["title"]))
        pub_dates = [x["published"] for x in cluster if x["published"]]
        stories.append({
            "headline": rep["title"], "summary": "",
            "date": (max(pub_dates).date().isoformat() if pub_dates
                     else BASE.date().isoformat()),
            "region": region_for([x["region"] for x in cluster]),
            "category": categorize(rep["title"],
                                   [x["category"] for x in cluster]),
            "sources": [{"outlet": x["outlet"], "type": "news",
                         "url": x["link"]} for x in cluster],
            "curated_tokens": tokens(rep["title"]), "is_curated": False,
            "published_ts": (max(pub_dates).timestamp() if pub_dates
                             else None),
        })

    def outlet_count(s):
        return len({outlet_key(x["outlet"]) for x in s["sources"]})
    before = len(stories)
    stories = [s for s in stories
               if s["is_curated"] or outlet_count(s) >= MIN_RSS_OUTLETS]
    print(f"  filtered {before} -> {len(stories)} stories "
          f"(RSS-only need >={MIN_RSS_OUTLETS} outlets)", file=sys.stderr)

    out_stories = []
    for s in stories:
        seen_urls, uniq_sources = set(), []
        for src in s["sources"]:
            if src["url"] in seen_urls:
                continue
            seen_urls.add(src["url"])
            uniq_sources.append(src)
        outlets = {outlet_key(x["outlet"]) for x in uniq_sources}
        g_key, g_label = genuineness(len(outlets))
        story_out = {
            "id": slugify(s["headline"]),
            "headline": s["headline"],
            "summary": s["summary"],
            "date": s["date"],
            "region": s["region"],
            "category": s["category"],
            "topics": [s["category"]],
            "is_trailer_launch": "trailer" in s["headline"].lower(),
            "sources": uniq_sources,
            "source_count": len(outlets),
            "genuineness": g_key,
            "genuineness_label": g_label,
            "published_at_ist": (
                dt.datetime.fromtimestamp(s["published_ts"], dt.timezone.utc)
                + dt.timedelta(hours=5, minutes=30)
            ).strftime("%d %b %Y, %I:%M %p IST") if s.get("published_ts")
            else None,
            "_published_ts": s.get("published_ts") or 0,
        }
        story_out["brief"] = build_brief(story_out)
        out_stories.append(story_out)

    # Newest first (be first); corroboration breaks ties.
    out_stories.sort(key=lambda x: (x["_published_ts"], x["source_count"]),
                     reverse=True)
    out_stories = out_stories[:MAX_STORIES]

    by_id: dict[str, list[dict]] = {}
    for st in out_stories:
        by_id.setdefault(st["id"], []).append(st)
    for base, group in by_id.items():
        if len(group) < 2:
            continue
        group.sort(key=lambda st: st["headline"])
        for st in group[1:]:
            digest = hashlib.sha1(st["headline"].encode("utf-8")).hexdigest()[:6]
            st["id"] = f"{base}-{digest}"
    used: dict[str, int] = {}
    for st in out_stories:
        if st["id"] in used:
            used[st["id"]] += 1
            st["id"] = f"{st['id']}-{used[st['id']]}"
        else:
            used[st["id"]] = 1
    for st in out_stories:
        st.pop("_published_ts", None)

    data = {
        "generated_at": BASE.strftime("%Y-%m-%d %H:%M UTC"),
        "feeds_ok": sum(1 for h in feed_health if h["ok"]),
        "feeds_failed": [h["feed"] for h in feed_health if not h["ok"]],
        "feed_health": feed_health,
        "generated_at_ist": (BASE + dt.timedelta(hours=5, minutes=30)
                             ).strftime("%d %b %Y, %I:%M %p IST"),
        "story_count": len(out_stories),
        "us_count": sum(1 for s in out_stories if s["region"] == "US"),
        "uk_count": sum(1 for s in out_stories if s["region"] == "UK"),
        "us_uk_count": sum(1 for s in out_stories if s["region"] == "US+UK"),
        "category_counts": dict(Counter(s["category"] for s in out_stories)),
        "method": ("RSS (Google News US/UK + direct outlet feeds) + "
                   "hand-verified collection; genuineness = count of "
                   "independent outlets per story; region badge from "
                   "carrying feeds"),
        "stories": out_stories,
    }
    data_path = os.path.join(HERE, "data.json")
    prev_images = {}
    try:
        for s in json.load(open(data_path, encoding="utf-8")).get("stories", []):
            if s.get("image"):
                prev_images[s["id"]] = (s["image"], s.get("image_kind", "photo"),
                                        s.get("image_credit", ""))
    except Exception:
        pass
    for s in out_stories:
        if s["id"] in prev_images and os.path.exists(
                os.path.join(HERE, prev_images[s["id"]][0])):
            s["image"], s["image_kind"], s["image_credit"] = prev_images[s["id"]]
    atomic_write_json(data_path, data)
    counts = {}
    for st in out_stories:
        counts[st["genuineness"]] = counts.get(st["genuineness"], 0) + 1
    print(f"Wrote data.json: {len(out_stories)} stories {counts} "
          f"(US {data['us_count']}, UK {data['uk_count']}, "
          f"US+UK {data['us_uk_count']}) {data['category_counts']}",
          file=sys.stderr)

    if not args.no_images:
        try:
            sys.path.insert(0, os.path.join(HERE, "tools"))
            from fetch_story_images import ensure_images
            img_counts = ensure_images(out_stories)
            atomic_write_json(data_path, data)
            print(f"Story images: {img_counts}", file=sys.stderr)
        except Exception as e:
            print(f"Story images skipped: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
