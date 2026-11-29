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
2. For each search below, open `https://x.com/search?q=<QUERY>&f=top` (URL-encode the query),
   wait for posts to load, scroll down twice, and read up to the first 15 posts.
   Wait about 30 seconds before the next search.

   - `nvidia OR jensen min_faves:200 lang:en`
   - `openai OR "sam altman" OR chatgpt min_faves:300 lang:en`
   - `anthropic OR claude min_faves:200 lang:en`
   - `grok OR xai OR "elon musk" min_faves:500 lang:en`
   - `"ai agents" OR cursor OR codex min_faves:200 lang:en`
   - `nifty OR sensex min_faves:100`
   - `"india" AI startup min_faves:200`
   - `h1b OR "h-1b" min_faves:200`
   - `"ai bubble" OR nasdaq min_faves:200 lang:en`

   Skip posts older than 24 hours, ads ("Promoted"), and duplicates.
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
   git add x-analysis/feed
   git commit -m "X feed <YYYYMMDD_HHMM>"
   git pull --rebase origin main
   git push origin HEAD:main
   ```
6. Reply with: number of posts saved, and the 3 posts with the most views.

Repeat every 3 hours between 8:00 and 23:00 IST (just before 8:00, 11:00, 14:00, 17:00, 20:00, 23:00).
If X blocks or rate-limits you, stop, push what you have, and skip the next run.
