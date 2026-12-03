# What to post: Sanjaya's brief for Claude Duet

Tell Duet once: "After every collector run, read x-analysis/POSTER.md in the Sanjaya repo and post from the newest brief."

---

After each collector run:

1. `git pull --rebase origin main` in the Sanjaya repo and open the newest
   `x-analysis/drafts/drafts_<YYYYMMDD_HHMM>.md`. It lists the fresh viral posts worth replying to
   and ready drafts for @ixtremeai. Post from it: use the drafts, or improve them with what you
   see on the post right now.
2. Add each post you make to `x-analysis/drafts/posted.csv`
   (`posted_ist,draft_file,draft_no,kind,target_url,my_post_url,text`) and push it, so Sanjaya can
   measure what worked and make the next brief better.

## The playbook (from @ixtremeai's own numbers)

- **Aim, don't spray (measured 3 Dec, 153 posts).** At ~22 posts a day the median post gets ~36 views;
  replies to small accounts almost never pass 50. What breaks out is being among the first replies
  under a huge account on a fresh story (@DarioAmodei reply 6.2K, Altman clip reply 1.3K). Prefer
  8–10 well-aimed posts a day: reply within 30 minutes to the biggest account on the story.
  The latest numbers are always in the newest brief's "What's working".
- **Formats that worked:**
  - comparison joke: "The same we had at $AAPL without Steve Jobs" (12K)
  - self-own one-liner: "Bro sorry, they trained it on my GitHub repos" (11K)
  - asking @grok to fact-check on a big thread (15K)
  - market irony with one number: "Stock dumps when he quits then adds 270B anyway" (4.5K)
  - prediction as a question: "Board gonna fire him and beg him back in the same week?" (3.9K)
- **Short wins.** One or two lines.
- **Relatable self-owns and Indian humour beat news restatements** (measured 3 Dec: "Even my group
  project had a more consistent story" 328 views, "GPT-6 quality at chai prices" 155, a plain
  "Third day on Capitol Hill" 9).
- **Witty, not abusive.** The clean replies got as much reach as the abusive ones, and abuse
  brings views but not followers (304K impressions in November, 39 follows).
- **Subjects that work:** Nvidia/Jensen, OpenAI, Anthropic, Grok/Elon, AI agents, Indian markets,
  H-1B, EU regulation.
- **Questions (2-week test, from 30 Nov):** X boosts posts that get replies, and questions invite
  replies, but only where people already see you.
  - In replies on big threads: end with an easy question aimed at the thread's audience
    ("Wait, if SpaceX is Nvidia's biggest customer, who's #2?").
  - One question post with an image every weekday: a screenshot, benchmark or chart plus a
    question people can answer in one word or a pick ("Which would you use for coding?",
    "Be honest: which of these have you paid for?"). Opinion and pick-one questions, not
    "explain this to me".
  - Reply to every answer in the first hour; each reply pushes the thread back into feeds.
  - Log question posts in posted.csv with kind `question` so Sanjaya can compare them.
- **Claim + "Confirm this @grok" (one per brief, from 30 Nov):** every brief includes exactly one
  original post in this format, alongside the reply drafts. Line 1 is a short, surprising claim
  about a trending AI, tech or markets subject from the radar. Line 2 is "Confirm this @grok", so
  Grok answers under it and readers come to see the verdict. His example got 609 views against a
  ~45-view median for his originals:
  "Guys, I'm sorry but Grok 4.8 will not be releasing

  Confirm this @grok"
  Measured 3 Dec: dry news restatements flop ("Nvidia's lawyer contradicted Jensen" 8 views, the long
  GPT-6.2 claim 23); the playful, surprising one got 3.7K. Line 1 needs a twist or a laugh, in one line.
  In the brief, put it under its own heading "Grok claim post". Only this one slot; don't add it
  to the reply drafts or the question post. Log it in posted.csv with kind `grok_claim`.
- **Original posts:** 1–2 a day on weekdays (Tue–Fri are strongest, weekends weakest). Turn the
  best-performing reply of the day into an original post.
