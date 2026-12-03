"""Research loop: what content gets @ixtremeai impressions and followers, and what to post next.

Usage:  python research_x.py
Reads (whatever exists):
  metrics/own_*.csv          Duet's measurements of @ixtremeai's own posts (views, likes, ... per post)
  metrics/followers.csv      Duet's follower-count log (checked_ist, followers)
  drafts/posted.csv          what Duet posted, with its kind (reply / original / question / grok_claim)
  data/content-export.csv    past posts (private, from the profile export)
  data/account_overview_analytics.csv   daily totals incl. new follows (private)
  feed/viral_*.csv           viral posts in the niche (what wins for other accounts)
Writes:
  output/x_research.md       the findings (private)
  output/x_model.json        expected views per kind / topic / target, used to score drafts
Every run uses all data collected so far, so the findings sharpen as Duet keeps measuring.
"""
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
OUT = HERE / "output"
IST = timezone(timedelta(hours=5, minutes=30))

TOPICS = {
    "Nvidia / chips": r"nvidia|jensen|nvda|gpu|chip",
    "OpenAI / ChatGPT": r"openai|altman|chatgpt|gpt|dots",
    "Anthropic / Claude": r"anthropic|claude|dario",
    "Elon / Grok / SpaceX": r"\bgrok\b|xai|elon|musk|spacex|tesla|starlink",
    "Google / Gemini": r"google|gemini|deepmind",
    "AI agents & coding": r"agent|cursor|codex|coding|code\b|grok build",
    "Indian markets": r"nifty|sensex|tata|india|indian|rbi|₹|crore",
    "US stocks / AI bubble": r"nasdaq|bubble|stock|\$[a-z]{2,5}\b",
    "Policy / Congress": r"congress|senate|vance|trump|regulat|eu\b|h-?1b",
}


def topic_of(text):
    t = str(text).lower()
    for name, pat in TOPICS.items():
        if re.search(pat, t):
            return name
    return "Other"


def num(x):
    try:
        return float(str(x).replace(",", ""))
    except ValueError:
        return np.nan


def load_own():
    """One row per own post with its latest measured numbers."""
    rows = []
    ce = HERE / "data" / "content-export.csv"
    if ce.exists():
        d = pd.read_csv(ce)
        for r in d.itertuples():
            rows.append({"url": r.link, "posted": r.posted_ist, "text": r.text_as_shown,
                         "kind": "reply" if r.type == "reply" else "original",
                         "views": num(r.impressions_approx), "likes": num(r.likes),
                         "replies": num(r.replies), "measured": "content-export", "source": "past"})
    for f in sorted((HERE / "metrics").glob("own_*.csv")):
        d = pd.read_csv(f)
        for r in d.to_dict("records"):
            rows.append({"url": r.get("post_url"), "posted": r.get("posted_ist"), "text": r.get("text"),
                         "kind": "reply" if (str(r.get("is_reply", "")).strip().lower() in ("yes", "true", "1")
                                             or str(r.get("reply_to_handle", "") or "").strip().lower()
                                             not in ("", "nan", "ixtremeai")) else "original",
                         "views": num(r.get("views")), "likes": num(r.get("likes")),
                         "replies": num(r.get("replies")), "follows": num(r.get("new_follows", np.nan)),
                         "measured": f.stem[4:], "source": "duet-measured"})
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows).dropna(subset=["url"])
    df = df.sort_values("measured").drop_duplicates("url", keep="last")  # latest measurement wins
    # Official X analytics exports (Duet, daily): impressions and NEW FOLLOWS per post.
    ax = load_analytics_content()
    if len(ax):
        known = set(df["url"])
        extra = ax[~ax["url"].isin(known)]
        df = pd.concat([df, extra[["url", "posted", "text", "kind", "views", "likes", "replies", "measured", "source"]]],
                       ignore_index=True)
        ax_i = ax.set_index("url")
        for col in ["follows", "profile_visits"]:
            df[col] = df["url"].map(ax_i[col]) if col in ax_i else np.nan
        # the official export's impressions are exact; prefer them over profile counts
        df["views"] = df["url"].map(ax_i["views"]).fillna(df["views"])
    posted = HERE / "drafts" / "posted.csv"
    if posted.exists():
        p = pd.read_csv(posted)
        kinds = dict(zip(p["my_post_url"], p["kind"]))
        targets = dict(zip(p["my_post_url"], p["target_url"]))
        df["kind"] = [kinds.get(u, k) for u, k in zip(df["url"], df["kind"])]
        df["target_url"] = df["url"].map(targets)
        df["from_brief"] = df["url"].isin(set(p["my_post_url"]))
    else:
        df["from_brief"] = False
    df["posted_t"] = pd.to_datetime(df["posted"], errors="coerce")
    df["topic"] = df["text"].map(topic_of)
    df["ends_question"] = df["text"].astype(str).str.strip().str.endswith("?")
    df["chars"] = df["text"].astype(str).str.len()
    df["hour"] = df["posted_t"].dt.hour
    return df


def load_analytics_content():
    """Newest row per post from metrics/analytics_content_*.csv (X's own export, columns matched loosely)."""
    import analyze_x
    frames = []
    for f in sorted((HERE / "metrics").glob("analytics_content_*.csv")):
        d = analyze_x.canon(pd.read_csv(f))
        if "text" not in d or "impressions" not in d:
            continue
        d["measured"] = f.stem.split("_")[-1]
        frames.append(d)
    if not frames:
        return pd.DataFrame()
    d = pd.concat(frames).sort_values("measured")
    url = d["link"] if "link" in d else ("https://x.com/ixtremeai/status/" + d["id"].astype(str))
    out = pd.DataFrame({
        "url": url.astype(str).str.replace("twitter.com", "x.com"), "posted": d.get("date"),
        "text": d["text"], "views": d["impressions"], "likes": d.get("likes"), "replies": d.get("replies"),
        "follows": d.get("follows"), "profile_visits": d.get("profile_visits"),
        "measured": "analytics_" + d["measured"], "source": "x-analytics"})
    out["kind"] = np.where(out["text"].astype(str).str.match(r"^\s*@\w+"), "reply", "original")
    return out.drop_duplicates("url", keep="last")


def load_feed():
    frames = [pd.read_csv(f) for f in sorted((HERE / "feed").glob("viral_*.csv"))]
    if not frames:
        return pd.DataFrame()
    d = pd.concat(frames).drop_duplicates("post_url", keep="last")
    d["views"] = d["views"].map(num)
    d["t"] = pd.to_datetime(d["posted_ist"], errors="coerce")
    d["c"] = pd.to_datetime(d["collected_ist"], errors="coerce")
    d["age_h"] = ((d["c"] - d["t"]).dt.total_seconds() / 3600).clip(lower=0.25)
    d["vph"] = d["views"] / d["age_h"]
    d["topic"] = d["text"].map(topic_of)
    d["ends_question"] = d["text"].astype(str).str.strip().str.endswith("?")
    d["chars"] = d["text"].astype(str).str.len()
    return d


def table(df, col, val="views", min_n=2):
    g = df.groupby(col)[val].agg(["count", "median", "mean"]).sort_values("median", ascending=False)
    return g[g["count"] >= min_n]


def fmt(v):
    return "–" if pd.isna(v) else (f"{v / 1e6:.1f}M" if v >= 1e6 else f"{v / 1e3:.1f}K" if v >= 1e3 else f"{v:.0f}")


def main():
    OUT.mkdir(exist_ok=True)
    own, feed = load_own(), load_feed()
    L = [f"# X research run: {datetime.now(IST):%d %b %Y %H:%M IST}\n"]
    model = {"made": datetime.now(IST).isoformat(), "kind": {}, "topic": {}, "target_vph_tertile": {}}

    # ---- 1. own posts
    meas = own[own["views"].notna()] if len(own) else own
    L.append(f"## 1. Your posts ({len(meas)} measured; {int(own['from_brief'].sum()) if len(own) else 0} "
             "came from Sanjaya briefs)\n")
    if len(meas):
        base = meas["views"].median()
        L.append(f"Median views per post: **{fmt(base)}**.\n")
        for col, title in [("kind", "By kind"), ("topic", "By topic"), ("ends_question", "Ends with a question?")]:
            t = table(meas, col)
            if len(t):
                L.append(f"**{title}**\n\n| | Posts | Median views | Lift vs your median |\n|---|---|---|---|")
                for k, r in t.iterrows():
                    L.append(f"| {k} | {int(r['count'])} | {fmt(r['median'])} | {r['median'] / base:.1f}× |")
                    if col in ("kind", "topic"):
                        model[col][str(k)] = {"n": int(r["count"]), "median_views": float(r["median"])}
                L.append("")
        within = meas.groupby(["kind", "ends_question"])["views"].agg(["count", "median"])
        if len(within) > 2:
            L.append("**Question vs not, within the same kind** (fair comparison)\n\n| Kind | Ends with ? | Posts | Median views |\n|---|---|---|---|")
            for (kd, q), r in within.iterrows():
                L.append(f"| {kd} | {'yes' if q else 'no'} | {int(r['count'])} | {fmt(r['median'])} |")
            L.append("")
        # replies: does the target's speed predict our views?
        if len(feed) and "target_url" in meas:
            vph = dict(zip(feed["post_url"], feed["vph"]))
            rep = meas[meas["target_url"].notna()].copy()
            rep["target_vph"] = rep["target_url"].map(vph)
            rep = rep[rep["target_vph"].notna()]
            if len(rep) >= 6:
                rep["tier"] = pd.qcut(rep["target_vph"], 3, labels=["slow target", "medium target", "fast target"])
                t = table(rep, "tier", min_n=1)
                L.append("**Replies by how fast the target post was growing**\n\n| | Replies | Median views |\n|---|---|---|")
                for k, r in t.iterrows():
                    L.append(f"| {k} | {int(r['count'])} | {fmt(r['median'])} |")
                    model["target_vph_tertile"][str(k)] = float(r["median"])
                L.append(f"\nCorrelation between target speed and your reply's views: "
                         f"{np.corrcoef(np.log1p(rep['target_vph']), np.log1p(rep['views']))[0, 1]:.2f}\n")
        if "follows" in meas and meas["follows"].notna().sum() >= 5:
            fm = meas[meas["follows"].notna()].copy()
            fm["f_per_1k"] = 1000 * fm["follows"] / fm["views"].replace(0, np.nan)
            L.append(f"**Followers per post** ({len(fm)} posts with X analytics): "
                     f"{int(fm['follows'].sum())} follows from {fmt(fm['views'].sum())} views "
                     f"({1000 * fm['follows'].sum() / max(fm['views'].sum(), 1):.2f} per 1,000).\n")
            L.append("| | Posts | Follows | Follows per 1K views |\n|---|---|---|---|")
            for col in ["kind", "topic"]:
                g = fm.groupby(col).agg(n=("follows", "size"), f=("follows", "sum"), v=("views", "sum"))
                for k, r in g.sort_values("f", ascending=False).iterrows():
                    L.append(f"| {col}: {k} | {int(r.n)} | {int(r.f)} | {1000 * r.f / max(r.v, 1):.2f} |")
                    model.setdefault("follows", {})[f"{col}:{k}"] = {"n": int(r.n), "follows": int(r.f),
                                                                       "per_1k": 1000 * r.f / max(r.v, 1)}
            L.append("\n**Posts that brought the most followers**\n")
            for r in fm.nlargest(5, "follows").itertuples():
                L.append(f"- {int(r.follows)} follows · {fmt(r.views)} views · {r.kind} · {str(r.text)[:100]}")
            L.append("")
        top = meas.nlargest(5, "views")
        L.append("**Your 5 best posts**\n")
        for r in top.itertuples():
            L.append(f"- {fmt(r.views)} · {r.kind} · {r.topic} · {str(r.text)[:110]}")
        L.append("")
        unmeasured = own[own["views"].isna()]
        if len(unmeasured):
            L.append(f"*{len(unmeasured)} posts have no numbers yet.*\n")
    else:
        L.append("No measured posts yet.\n")
    pend = 0
    if (HERE / "drafts" / "posted.csv").exists():
        p = pd.read_csv(HERE / "drafts" / "posted.csv")
        pend = int((~p["my_post_url"].isin(set(meas["url"]) if len(meas) else set())).sum())
    if pend:
        L.append(f"⚠️ **{pend} posts from Sanjaya briefs have never been measured.** Duet records their "
                 "views in `metrics/own_*.csv` each collector run (COLLECTOR.md step 7); until then the "
                 "loop can't learn from them.\n")

    # ---- 2. followers
    L.append("## 2. Followers\n")
    fl = HERE / "metrics" / "followers.csv"
    if fl.exists():
        f = pd.read_csv(fl)
        f["t"] = pd.to_datetime(f["checked_ist"], errors="coerce")
        f = f.dropna(subset=["t"]).sort_values("t")
        if len(f) >= 2:
            gain = f["followers"].iloc[-1] - f["followers"].iloc[0]
            days = max((f["t"].iloc[-1] - f["t"].iloc[0]).total_seconds() / 86400, 0.1)
            L.append(f"{int(f['followers'].iloc[-1])} followers now; {gain:+.0f} over {days:.1f} days "
                     f"({gain / days:+.1f}/day).\n")
        else:
            L.append(f"{int(f['followers'].iloc[-1])} followers (first reading; growth shows from the next).\n")
    ovs = sorted((HERE / "metrics").glob("analytics_overview_*.csv"))
    ov = ovs[-1] if ovs else HERE / "data" / "account_overview_analytics.csv"
    if ov.exists():
        d = pd.read_csv(ov)
        d.columns = [c.lower().replace(" ", "_") for c in d.columns]
        d["day"] = pd.to_datetime(d["date"], format="%a, %b %d, %Y", errors="coerce")
        d = d[d["day"] >= d["day"].max() - pd.Timedelta(days=60)]
        d["f_per_1k"] = 1000 * d["new_follows"] / d["impressions"].replace(0, np.nan)
        cor = d[["impressions", "profile_visits", "replies", "new_follows"]].corr()["new_follows"]
        L.append(f"Last 60 days (daily export): {int(d['new_follows'].sum())} follows from "
                 f"{fmt(d['impressions'].sum())} impressions ({1000 * d['new_follows'].sum() / d['impressions'].sum():.2f} "
                 f"per 1,000). Daily follows move with profile visits ({cor['profile_visits']:.2f}) and replies "
                 f"received ({cor['replies']:.2f}) about as much as with impressions ({cor['impressions']:.2f}): "
                 "**reach alone doesn't bring followers; a reason to visit the profile and follow does.**\n")
        best = d.nlargest(3, "new_follows")
        L.append("Best follow days: " + "; ".join(
            f"{r.day:%d %b} ({int(r.new_follows)} follows, {fmt(r.impressions)} impressions)" for r in best.itertuples()) + "\n")

    # ---- 3. the niche
    L.append(f"## 3. What wins in the niche ({len(feed)} viral posts collected by Duet)\n")
    if len(feed):
        t = table(feed, "topic", "vph")
        L.append("| Topic | Posts | Median views/hour |\n|---|---|---|")
        for k, r in t.iterrows():
            L.append(f"| {k} | {int(r['count'])} | {fmt(r['median'])} |")
        q = feed.groupby("ends_question")["vph"].median()
        if len(q) == 2:
            L.append(f"\nPosts ending in a question: {fmt(q.get(True))}/h vs {fmt(q.get(False))}/h for the rest.")
        short = feed[feed["chars"] <= 100]["vph"].median()
        long_ = feed[feed["chars"] > 100]["vph"].median()
        L.append(f"Short posts (≤100 chars): {fmt(short)}/h vs longer: {fmt(long_)}/h.")
        authors = feed.groupby("author_handle")["vph"].agg(["count", "median"]).sort_values("median", ascending=False)
        L.append("\n**Accounts whose posts move fastest (best reply targets):** " + ", ".join(
            f"@{a} ({fmt(r['median'])}/h)" for a, r in authors.head(8).iterrows()) + "\n")
        model["best_targets"] = list(authors.head(15).index)
        model["topic_vph"] = {k: float(v) for k, v in t["median"].items()}

    # ---- 4. what to do
    L.append("## 4. What this run says to do\n")
    recs = []
    if len(meas) and model["kind"]:
        k = max(model["kind"].items(), key=lambda kv: kv[1]["median_views"])
        recs.append(f"Most reach per post: **{k[0]}** ({fmt(k[1]['median_views'])} median). Do more of it.")
    if model.get("topic"):
        named = {k: v for k, v in model["topic"].items() if k != "Other"}
        tp = max(named.items(), key=lambda kv: kv[1]["median_views"]) if named else ("–", {})
        recs.append(f"Your best topic so far: **{tp[0]}**.")
    if model.get("best_targets"):
        recs.append("Reply first to: " + ", ".join("@" + a for a in model["best_targets"][:5]) + ".")
    fol = {k: v for k, v in model.get("follows", {}).items() if v["n"] >= 3}
    if fol:
        bf = max(fol.items(), key=lambda kv: kv[1]["per_1k"])
        recs.append(f"Most followers per view: **{bf[0]}** ({bf[1]['per_1k']:.2f} follows per 1K views).")
    recs.append("For followers, not just views: pin your best post and keep the bio a one-line promise; "
                "every viral reply sends people to the profile.")
    if pend:
        recs.append("Measure every Duet post (COLLECTOR.md step 7): this is the single biggest gap in the loop.")
    for i, r in enumerate(recs, 1):
        L.append(f"{i}. {r}")

    (OUT / "x_research.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (OUT / "x_model.json").write_text(json.dumps(model, indent=1, default=str))
    print("\n".join(L))


def expected_views(kind, topic, target_vph=None, model_path=OUT / "x_model.json"):
    """Score a draft: expected views from what similar posts got. Used by the briefs."""
    m = json.loads(Path(model_path).read_text())
    parts = []
    if kind in m["kind"]:
        parts.append(m["kind"][kind]["median_views"])
    if topic in m.get("topic", {}):
        parts.append(m["topic"][topic]["median_views"])
    return float(np.exp(np.mean(np.log1p(parts)))) if parts else None


if __name__ == "__main__":
    main()
