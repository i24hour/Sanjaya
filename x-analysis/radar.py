"""Radar: find what is about to blow up in @ixtremeai's niche, and what to post about it.

Usage:  python radar.py
Writes: output/radar.md (the brief), output/radar.json (the scores)

Collect  Google News (per subject), Google Trends India, Hacker News front page, market moves.
Resolve  every headline is mapped to subjects in WATCH (Nvidia, OpenAI, Grok, Nifty, ...).
See      each subject gets a score: news velocity (last 3 h vs its usual hourly rate),
         Hacker News attention, Google Trends India, market move, and FIT: how well that
         subject has done for this account before (from your own best posts).
Act      the top subjects become opportunities, each with headlines and post/reply angles
         modelled on the patterns that worked for you.
"""
import html
import json
import math
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "output"
UA = {"User-Agent": "Mozilla/5.0 (Sanjaya radar)"}
IST = timezone(timedelta(hours=5, minutes=30))

# subject: (news query, aliases for matching, ticker or None, FIT 0-1 from your own data)
# FIT comes from x-analysis/output/report.md: your top replies were on Nvidia/Jensen,
# AI labs, Grok/Elon, EU regulation, India-US tech talent and Indian markets.
WATCH = {
    "Nvidia / Jensen Huang": ("Nvidia OR \"Jensen Huang\"", r"nvidia|jensen|nvda", "NVDA", 1.0),
    "OpenAI / Sam Altman": ("OpenAI OR \"Sam Altman\" OR ChatGPT", r"openai|altman|chatgpt", None, 0.9),
    "Anthropic / Claude": ("Anthropic OR Claude AI", r"anthropic|claude", None, 0.9),
    "xAI / Grok / Elon": ("Grok OR xAI OR \"Elon Musk\"", r"\bgrok\b|xai|elon|musk", "TSLA", 0.9),
    "Google / Gemini": ("Google Gemini OR DeepMind", r"gemini|deepmind|google ai", "GOOGL", 0.6),
    "Microsoft / Copilot": ("Microsoft AI OR Copilot OR \"Satya Nadella\"", r"microsoft|copilot|nadella|azure", "MSFT", 0.6),
    "Apple AI": ("Apple AI OR \"Tim Cook\"", r"\bapple\b|tim cook|iphone", "AAPL", 0.7),
    "Meta AI / Zuckerberg": ("Meta AI OR Zuckerberg OR Llama", r"\bmeta\b|zuckerberg|llama", "META", 0.5),
    "AI agents & coding tools": ("\"AI agents\" OR \"AI coding\" OR Cursor OR Codex", r"agent|cursor|codex|coding", None, 0.7),
    "EU / AI regulation": ("EU AI Act OR AI regulation", r"\beu\b|regulat|ai act|brussels", None, 0.8),
    "India AI & tech": ("India artificial intelligence OR IndiaAI OR Ashwini Vaishnaw", r"india|indian|vaishnaw|bengaluru", None, 0.8),
    "Indian markets (Nifty/Sensex)": ("Nifty OR Sensex", r"nifty|sensex|dalal", "^NSEI", 0.8),
    "US tech stocks / AI bubble": ("Nasdaq AI stocks OR \"AI bubble\"", r"nasdaq|ai bubble|tech stocks|selloff", "^IXIC", 0.7),
    "H-1B / US immigration (tech)": ("H-1B visa OR US immigration Indians", r"h-1b|h1b|visa|immigra", None, 0.8),
}

# Angles that worked for this account (from your own top posts), as templates.
ANGLES = [
    ("Comparison joke", "Compare it to a famous moment: \"The same we had at $AAPL without Steve Jobs\" (12K)."),
    ("Ask @grok on a big thread", "Reply \"@grok correct the numbers in this\" or ask it to fact-check: \"@grok correct the revenue…\" (15K)."),
    ("Self-own one-liner", "Short, funny, about yourself: \"Bro sorry, they trained it on my GitHub repos\" (11K)."),
    ("Market irony with a number", "Point out the contradiction with one number: \"Stock dumps when he quits then adds 270B anyway\" (4.5K)."),
    ("Prediction question", "A punchy prediction as a question: \"Board gonna fire him and beg him back in the same week?\" (3.9K)."),
    ("India angle", "What this means for India, builders, or Indian markets: your audience and your edge."),
]


def get(url, timeout=15):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def google_news(query):
    url = ("https://news.google.com/rss/search?q=" + urllib.parse.quote(query + " when:2d")
           + "&hl=en-IN&gl=IN&ceid=IN:en")
    s = get(url)
    items = []
    for block in re.findall(r"<item>(.*?)</item>", s, re.S):
        t = re.search(r"<title>(.*?)</title>", block, re.S)
        d = re.search(r"<pubDate>(.*?)</pubDate>", block)
        src = re.search(r"<source[^>]*>(.*?)</source>", block)
        link = re.search(r"<link>(.*?)</link>", block)
        if t and d:
            items.append({"title": html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", t.group(1))).strip(),
                          "when": parsedate_to_datetime(d.group(1)),
                          "source": html.unescape(src.group(1)) if src else "",
                          "link": link.group(1) if link else ""})
    return items


def google_trends_in():
    s = get("https://trends.google.com/trending/rss?geo=IN")
    out = []
    for block in re.findall(r"<item>(.*?)</item>", s, re.S):
        t = re.search(r"<title>(.*?)</title>", block)
        tr = re.search(r"<ht:approx_traffic>(.*?)</ht:approx_traffic>", block)
        news = re.findall(r"<ht:news_item_title>(.*?)</ht:news_item_title>", block)
        if t:
            out.append({"term": html.unescape(t.group(1)), "traffic": tr.group(1) if tr else "",
                        "news": [html.unescape(n) for n in news]})
    return out


def hacker_news():
    s = json.loads(get("https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage=40"))
    return [{"title": h.get("title") or "", "points": h.get("points") or 0,
             "comments": h.get("num_comments") or 0, "url": h.get("url") or ""} for h in s["hits"]]


def market_move(ticker):
    s = json.loads(get("https://query1.finance.yahoo.com/v8/finance/chart/"
                       + urllib.parse.quote(ticker) + "?range=5d&interval=1d"))
    m = s["chart"]["result"][0]
    closes = [c for c in m["indicators"]["quote"][0]["close"] if c is not None]
    price = m["meta"].get("regularMarketPrice") or closes[-1]
    prev = closes[-2] if len(closes) >= 2 else m["meta"].get("chartPreviousClose")
    return {"price": price, "change_pct": 100 * (price - prev) / prev if prev else 0.0}


FEED = HERE / "feed"


def load_feed(now, max_age_h=6):
    """Viral posts collected by Claude Duet on the Mac (see COLLECTOR.md). Newest files only."""
    import csv
    posts = []
    for f in sorted(FEED.glob("viral_*.csv"))[-4:]:
        try:
            made = datetime.strptime(f.stem[6:], "%Y%m%d_%H%M").replace(tzinfo=IST)
        except ValueError:
            continue
        if now - made > timedelta(hours=max_age_h):
            continue
        with f.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                try:
                    posted = datetime.strptime(r["posted_ist"].strip(), "%Y-%m-%d %H:%M").replace(tzinfo=IST)
                except (KeyError, ValueError):
                    continue
                num = lambda k: float(str(r.get(k) or 0).replace(",", "") or 0)
                age_h = max((now - posted).total_seconds() / 3600, 0.25)
                posts.append({"url": r.get("post_url", ""), "author": r.get("author_handle", ""),
                              "text": r.get("text", ""), "views": num("views"), "likes": num("likes"),
                              "replies": num("replies"), "age_h": age_h,
                              "views_per_h": num("views") / age_h, "likes_per_h": num("likes") / age_h})
    seen, out = set(), []
    for p in sorted(posts, key=lambda p: -p["views_per_h"]):
        if p["url"] not in seen:
            seen.add(p["url"])
            out.append(p)
    return out


def main():
    OUT.mkdir(exist_ok=True)
    now = datetime.now(timezone.utc)
    errors = []

    def safe(fn, *a, default=None):
        try:
            return fn(*a)
        except Exception as e:  # one dead source must not kill the brief
            errors.append(f"{fn.__name__}{a}: {e}")
            return default

    trends = safe(google_trends_in, default=[])
    hn = safe(hacker_news, default=[])
    feed = load_feed(now)
    rows = []
    for subject, (query, alias, ticker, fit) in WATCH.items():
        news = safe(google_news, query, default=[])
        time.sleep(0.6)
        pat = re.compile(alias, re.I)
        last3 = [n for n in news if now - n["when"] <= timedelta(hours=3)]
        last48 = [n for n in news if now - n["when"] <= timedelta(hours=48)]
        base_rate = max(len(last48) / 48, 0.25)              # articles per hour, usual
        velocity = (len(last3) / 3) / base_rate               # >1 means speeding up
        hn_hits = [h for h in hn if pat.search(h["title"])]
        hn_score = sum(h["points"] + 2 * h["comments"] for h in hn_hits)
        tr_hits = [t for t in trends if pat.search(t["term"] + " " + " ".join(t["news"]))]
        move = safe(market_move, ticker, default=None) if ticker else None
        mv = abs(move["change_pct"]) if move else 0.0
        x_hits = [p for p in feed if pat.search(p["text"])]
        x_heat = min(sum(p["views_per_h"] for p in x_hits[:5]) / 200000, 1) if feed else 0
        heat = (min(velocity, 4) / 4) * 0.45 + min(hn_score / 600, 1) * 0.2 \
            + min(len(tr_hits), 2) / 2 * 0.15 + min(mv / 4, 1) * 0.2
        if feed:  # X itself is the strongest signal when we have it
            heat = 0.6 * heat + 0.4 * x_heat
        score = round(100 * heat * (0.4 + 0.6 * fit), 1)
        rows.append({
            "subject": subject, "score": score, "fit": fit, "velocity": round(velocity, 2),
            "articles_3h": len(last3), "articles_48h": len(last48),
            "hn": [{"title": h["title"], "points": h["points"], "comments": h["comments"]} for h in hn_hits[:3]],
            "trends_in": [t["term"] for t in tr_hits[:3]],
            "market": move,
            "x_posts": x_hits[:3],
            "headlines": [{"title": n["title"], "source": n["source"],
                           "age_min": int((now - n["when"]).total_seconds() // 60)}
                          for n in sorted(last48, key=lambda n: n["when"], reverse=True)[:4]],
        })
    rows.sort(key=lambda r: r["score"], reverse=True)

    stamp = now.astimezone(IST).strftime("%d %b %Y, %H:%M IST")
    L = [f"# Radar: {stamp}\n",
         "What is heating up in your niche right now, ranked by **heat × fit** "
         "(how fast it is rising, and how well that subject has worked for you before).\n"]
    for k, r in enumerate(rows[:5], 1):
        why = [f"news {r['velocity']}× its usual pace ({r['articles_3h']} articles in 3 h)"]
        if r["market"]:
            why.append(f"stock {r['market']['change_pct']:+.1f}%")
        if r["hn"]:
            why.append(f"Hacker News: \"{r['hn'][0]['title']}\" ({r['hn'][0]['points']} pts)")
        if r["trends_in"]:
            why.append("trending in India: " + ", ".join(r["trends_in"]))
        L.append(f"## {k}. {r['subject']}: score {r['score']}\n")
        L.append("**Why now:** " + "; ".join(why) + ".\n")
        for h in r["headlines"][:3]:
            age = f"{h['age_min'] // 60} h" if h["age_min"] >= 60 else f"{h['age_min']} min"
            L.append(f"- {h['title']} ({age} ago)")
        for xp in r.get("x_posts", [])[:2]:
            L.append(f"- 🔥 X: @{xp['author']} · {xp['views_per_h'] / 1000:.0f}K views/h · "
                     f"{xp['text'][:110]} {xp['url']}")
        a1, a2 = ANGLES[(k - 1) % len(ANGLES)], ANGLES[(k + 2) % len(ANGLES)]
        L.append(f"\n**Do:** find the biggest account's post on this from the last hour and reply within "
                 f"15 minutes. Angles that worked for you: *{a1[0]}*: {a1[1]} Or *{a2[0]}*: {a2[1]}\n")
    if feed:
        L.append("## Reply to these now (fastest-growing posts on X in your niche)\n")
        L.append("Ranked by views per hour. Fewer than ~300 replies means your reply can still be seen.\n")
        for xp in [p for p in feed if p["replies"] < 300][:8]:
            L.append(f"- **{xp['views_per_h'] / 1000:.0f}K views/h** · @{xp['author']} · "
                     f"{int(xp['replies'])} replies · {xp['age_h']:.1f} h old · {xp['text'][:120]} {xp['url']}")
        L.append("")
    else:
        L.append("*No fresh X feed from Claude Duet in the last 6 hours, so this run uses news, "
                 "trends and markets only.*\n")
    L.append("## Everything on the radar\n")
    L.append("| Subject | Score | News pace | Market | Fit |\n|---|---|---|---|---|")
    for r in rows:
        mk = f"{r['market']['change_pct']:+.1f}%" if r["market"] else "–"
        L.append(f"| {r['subject']} | {r['score']} | {r['velocity']}× | {mk} | {r['fit']} |")
    big = [t for t in trends if re.search(r"\d", t["traffic"])][:8]
    if big:
        L.append("\n**Top Google searches in India right now** (off-niche, but huge if you have a real take): "
                 + ", ".join(f"{t['term']} ({t['traffic']})" for t in big))
    L.append("\n*Rule: witty and sharp, never abusive. Your clean replies got as much reach as the abusive ones.*")
    if errors:
        L.append("\n<sub>Sources that failed this run: " + "; ".join(errors)[:400] + "</sub>")
    (OUT / "radar.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (OUT / "radar.json").write_text(json.dumps({"made": now.isoformat(), "subjects": rows,
                                                "trends_in": trends[:20]}, default=str, indent=1))
    print("\n".join(L))


if __name__ == "__main__":
    main()
