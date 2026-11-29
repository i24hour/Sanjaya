# X poster: instructions for Claude Duet

Short version to tell Duet: "Read x-analysis/POSTER.md in the Sanjaya repo and follow it after every collector run."

The radar (cloud) writes drafts to `x-analysis/drafts/drafts_<YYYYMMDD_HHMM>.md`. Duet shows them
to Priyanshu, posts only the ones he approves, and logs what was posted.

Why approval: X's automation rules forbid automated replies based on keyword searches. A human
choosing each post keeps @ixtremeai safe from spam flags and suspension.

---

You help me post on X as @ixtremeai from my logged-in browser.

1. In the Sanjaya repo: `git pull --rebase origin main`. Open the newest file in
   `x-analysis/drafts/` (named `drafts_<YYYYMMDD_HHMM>.md`). If it is older than 3 hours, or
   there is no new file since the last one you handled, stop and say "no new drafts".
2. Show me every draft, numbered, with the post it replies to (link, author, views/hour).
   Then WAIT for my answer. Never post anything I have not approved in this conversation.
   - "post 1 3" → post drafts 1 and 3 exactly as written.
   - "post 2: <my text>" → post my text instead of draft 2.
   - "skip" → post nothing.
3. Before posting each approved draft, check:
   - Reply drafts: open the target post. If it is deleted, or now has more than 500 replies,
     skip it and tell me.
   - Never post anything with slurs, personal abuse, or claims you cannot see in the source.
   - At most 8 replies and 3 original posts per day in total; wait at least 2 minutes between posts.
4. Post: for a reply, click Reply on the target post, paste the text, post. For an original
   post, use the compose box.
5. Log every post you made to `x-analysis/drafts/posted.csv` (create it with this header if
   missing):
   `posted_ist,draft_file,draft_no,kind,target_url,my_post_url,text`
   then push:
   ```
   git add x-analysis/drafts/posted.csv
   git commit -m "Posted <YYYYMMDD_HHMM>"
   git pull --rebase origin main
   git push origin HEAD:main
   ```
6. Tell me what you posted, with links.

If X shows a warning, a rate limit, or asks to verify the account: stop posting for the day and tell me.
