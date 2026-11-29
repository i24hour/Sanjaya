# @ixtremeai X analysis (project 2)

Finds what gets the account more impressions, from the X Premium analytics export.

1. On x.com open **Premium → Analytics** (`x.com/i/account_analytics`).
2. **Content** tab → longest date range → **Export data**. Do the same on the **Overview** tab.
3. Put both CSVs in `x-analysis/data/`, then run `python analyze_x.py` (needs pandas).

Output: `output/report.md` (post types, formats, features, time of day, winners vs the rest,
replies vs originals, month by month) and `output/posts.csv` (each post with its features).

## Radar (`python radar.py`)

Every run scores 14 subjects in the niche (Nvidia, OpenAI, Anthropic, Grok/Elon, Indian markets, H-1B, ...)
on news velocity (Google News, last 3 h vs usual pace), Hacker News attention, Google Trends India and
market moves, weighted by how well each subject has worked for the account. Output: `output/radar.md`,
the top 5 opportunities with headlines and reply angles taken from the account's best posts.

## Posting loop (Claude Duet)

- `COLLECTOR.md`: Duet collects fresh viral niche posts into `feed/` every 3 hours.
- The radar (cloud, scheduled) writes reply and post drafts to `drafts/drafts_<stamp>.md`.
- `POSTER.md`: Duet shows the drafts to Priyanshu, posts only approved ones, logs them to `drafts/posted.csv`.
  Approval is required: X forbids automated keyword-based replies.
