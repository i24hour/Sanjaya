# X collector: instructions for Claude Duet

Give this to Claude Duet (its own computer, logged into X as @ixtremeai, with the Sanjaya repo connected).
Short version to tell Duet: "Read x-analysis/COLLECTOR.md in the Sanjaya repo and follow it every 3 hours."
It collects public posts that are going viral in the niche and pushes them to the repo,
where `radar.py` turns them into "reply to these now".

Read-only and gentle: no likes, follows, reposts or replies; one search every ~30 s; stop
if X shows a rate-limit or "something went wrong" page.

---

You are collecting public X posts for my research repo. Use my logged-in browser on x.com.
Only read: do not like, follow, repost, reply or post anything.

1. In a terminal, go to your clone of the Sanjaya repo (called `SANJAYA` below) and run `git pull --rebase origin main`.
2. Run EVERY search below (all 9, even if one is slow). For each, open
   `https://x.com/search?q=<QUERY>&f=live` (the "Latest" tab; URL-encode the query),
   wait for posts to load, scroll down 3 times, and read up to 15 posts that pass the rules
   in step 3. Wait about 30 seconds before the next search. If a search shows nothing,
   retry it once with `&f=top` instead.

   - `nvidia OR jensen min_faves:50 lang:en`
   - `openai OR "sam altman" OR chatgpt min_faves:100 lang:en`
   - `anthropic OR claude min_faves:50 lang:en`
   - `grok OR xai OR "elon musk" min_faves:200 lang:en`
   - `"ai agents" OR cursor OR codex min_faves:50 lang:en`
   - `nifty OR sensex min_faves:30`
   - `india AI min_faves:50`
   - `h1b OR "h-1b" min_faves:50`
   - `"ai bubble" OR nasdaq min_faves:50 lang:en`

   Keep a post only if ALL of these are true:
   - posted in the last 6 hours (fresh posts are where a reply still gets seen)
   - at least 2,000 views
   - not an ad ("Promoted"), not a duplicate
   It is fine to save fewer than 15 for a search; do not pad with weak posts.
3. For every post, record:
   `collected_ist, query, post_url, author_handle, author_name, verified, posted_ist,
   text (first 280 characters, newlines as spaces), views, likes, reposts, replies,
   has_media (yes/no), is_reply (yes/no)`
   Write counts as plain numbers (12.3K → 12300, 1.2M → 1200000). Times in IST,
   format `YYYY-MM-DD HH:MM`.
4. Save as CSV (header row first) to
   `SANJAYA/x-analysis/feed/viral_<YYYYMMDD_HHMM>.csv` (IST timestamp of now).
5. Push it:
   ```
   cd SANJAYA
   git add x-analysis/feed x-analysis/metrics
   git commit -m "X feed <YYYYMMDD_HHMM>"
   git pull --rebase origin main
   git push origin HEAD:main
   ```
6. Reply with: number of posts saved, and the 3 posts with the most views.

7. MEASURE @ixtremeai's OWN POSTS (this is how Sanjaya learns what works; never skip it).
   Open `https://x.com/ixtremeai/with_replies`, scroll until you reach posts older than 7 days,
   and record every post and reply by @ixtremeai from the last 7 days:
   `measured_ist, post_url, posted_ist, text (first 280 chars), is_reply (yes/no),
   reply_to_handle, views, likes, replies, reposts, bookmarks`
   Same number rules as above. Save to `SANJAYA/x-analysis/metrics/own_<YYYYMMDD_HHMM>.csv`.
   Also read the follower count on `https://x.com/ixtremeai` and append one line
   `<measured_ist>,<followers>` to `SANJAYA/x-analysis/metrics/followers.csv`
   (create it with the header `checked_ist,followers` if missing).
   Push both together with the feed file (`git add x-analysis/feed x-analysis/metrics`).

8. ANALYTICS EXPORT (once a day, on the first run of the day, around 7:40).
   This is the only source that shows which post brought new followers.
   - Open `https://x.com/i/account_analytics`, go to the **Content** tab, set the range to the
     last 28 days, click **Export data**, and save the CSV as
     `SANJAYA/x-analysis/metrics/analytics_content_<YYYYMMDD>.csv`.
   - Go to the **Overview** tab, same range, **Export data**, and save it as
     `SANJAYA/x-analysis/metrics/analytics_overview_<YYYYMMDD>.csv`.
   - Keep X's own column names; don't edit the files. Push them with the run's other files.
   If the export button isn't there or fails, skip it for today and say so in your report.

Repeat every 3 hours between 8:00 and 23:00 IST (just before 8:00, 11:00, 14:00, 17:00, 20:00, 23:00).
If X blocks or rate-limits you, stop, push what you have, and skip the next run.
