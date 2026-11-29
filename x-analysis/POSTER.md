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

- **Replies are the engine.** Replies on big accounts' threads got a median of 7,700 impressions;
  original posts got 85. Reply early: posts under 6 hours old with fewer than ~300 replies.
- **Formats that worked:**
  - comparison joke: "The same we had at $AAPL without Steve Jobs" (12K)
  - self-own one-liner: "Bro sorry, they trained it on my GitHub repos" (11K)
  - asking @grok to fact-check on a big thread (15K)
  - market irony with one number: "Stock dumps when he quits then adds 270B anyway" (4.5K)
  - prediction as a question: "Board gonna fire him and beg him back in the same week?" (3.9K)
- **Short wins.** One or two lines.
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
- **Original posts:** 1–2 a day on weekdays (Tue–Fri are strongest, weekends weakest). Turn the
  best-performing reply of the day into an original post.
