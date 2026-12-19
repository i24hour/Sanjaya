# Next-episode brief: FO603

*Prepared from the Sanjaya ontology: 576 episodes, 553 transcripts, 485 guests, 40 tracked entities. Every number below can be traced back to episode rows in `output/sanjaya.db`.*

## The call

- **Most likely topic:** Psychology & Self-Growth (20%), then Business & Startups (13%) and Health & Fitness (11%).
- **Language:** Hindi, 73% likely.
- **Guest type:** Expert / other (39%), then Doctor / health expert (15%).

**Three most likely episode profiles** (likely topic + the guest type and entities that go with it in recent episodes; these are hypotheses, not leaks):

1. **Psychology & Self-Growth** (20%): guest most likely outside the usual categories, in Hindi, likely touching on Marriage, AI, Anxiety / depression, USA.
2. **Business & Startups** (13%): guest most likely a founder / business leader, in Hindi, likely touching on USA, AI, Startup funding, China.
3. **Health & Fitness** (11%): guest most likely a doctor / health expert, in Hindi, likely touching on Dopamine, Anxiety / depression, Diabetes / sugar, AI.

## Live track record

Each forecast is logged in `output/prediction_log.csv` and scored once the episode is out. Language is scored once its transcript is downloaded. FO591's forecast was made after its release, but from data that stopped at FO590 (it never saw FO591); later forecasts are made before release.

| Episode | Predicted top 3 | Actual | In top 3? | Language right? |
|---|---|---|---|---|
| FO591 | Psychology & Self-Growth, Business & Startups, Health & Fitness | Money & Investing | no | not known yet |
| FO593 | Psychology & Self-Growth, Business & Startups, Health & Fitness | Politics & Governance | no | not known yet |
| FO594 | Psychology & Self-Growth, Business & Startups, Health & Fitness | Psychology & Self-Growth | yes | not known yet |
| FO595 | Psychology & Self-Growth, Business & Startups, Health & Fitness | Money & Investing | no | not known yet |
| FO596 | Psychology & Self-Growth, Business & Startups, Money & Investing | Psychology & Self-Growth | yes | not known yet |
| FO597 | Psychology & Self-Growth, Business & Startups, Health & Fitness | Geopolitics & Defence | no | not known yet |
| FO598 | Psychology & Self-Growth, Business & Startups, Health & Fitness | Business & Startups | yes | not known yet |
| FO599 | Psychology & Self-Growth, Business & Startups, Health & Fitness | Other | no | not known yet |
| FO600 | Psychology & Self-Growth, Business & Startups, Health & Fitness | Crime & Dark Side | no | not known yet |
| FO601 | Psychology & Self-Growth, Business & Startups, Health & Fitness | Tech & AI | no | not known yet |
| FO602 | Psychology & Self-Growth, Business & Startups, Health & Fitness | Tech & AI | no | not known yet |


## Confidence: how this model did on past episodes

Last 120 episodes, each predicted only from earlier ones; the blend weight (0% signals model) was chosen on the 80 episodes before that.

| Method | Right first guess | Right in top 3 |
|---|---|---|
| Combined model (signals + trend) | 17% | 39% |
| Signals model alone | 10% | 28% |
| Trend model (previous forecast) | 17% | 39% |
| Always the most common topic | 10% | 42% |

**What this shows:** the extra signals (views, how long since a topic last appeared, what came last) did not beat the simple recent-trend model when tested on past episodes, so the validation step gave them no weight. The forecast below is the trend model's, and the signals are shown as context, not as drivers.

Language of the next episode: right 74% of the time, vs 71% for "same language as last episode".

## Signals behind the call

**1. Topic momentum** (share of the last 20 episodes vs the last 100)

| Topic | Last 20 | Last 100 |
|---|---|---|
| Psychology & Self-Growth | 30% | 24% |
| Tech & AI | 20% | 8% |
| Business & Startups | 15% | 10% |
| Money & Investing | 10% | 11% |
| Other | 10% | 2% |
| Health & Fitness | 5% | 11% |
| Politics & Governance | 5% | 7% |
| Geopolitics & Defence | 5% | 15% |

**2. What's drawing views** (last 60 episodes, median views vs the channel's median of 1.40M)

| Topic | Episodes | Median views | vs channel |
|---|---|---|---|
| Health & Fitness | 3 | 1.80M | 1.29× |
| Money & Investing | 3 | 1.40M | 1.00× |
| Business & Startups | 6 | 1.25M | 0.89× |
| Geopolitics & Defence | 6 | 1.25M | 0.89× |
| Psychology & Self-Growth | 11 | 1.10M | 0.79× |
| Tech & AI | 3 | 1.00M | 0.71× |

Topics with fewer than 3 recent episodes are left out: one episode is not a trend.

**3. Topics that are "due"** (episodes since it last appeared vs its usual gap)

| Topic | Episodes since last | Usual gap | Overdue factor |
|---|---|---|---|
| Entertainment & Celebrities | 62 | 8 | 7.3× |
| Sports | 52 | 16 | 3.4× |
| Crime & Dark Side | 27 | 16 | 1.7× |
| Education & Career | 28 | 19 | 1.5× |
| Health & Fitness | 12 | 8 | 1.4× |
| Geopolitics & Defence | 5 | 4 | 1.2× |

**4. Rising in the conversations** (mentions per 1,000 words, last 30 transcribed episodes vs the 120 before; only entities that come up in at least 10% of recent episodes)

| Entity | Recent | Before | Change |
|---|---|---|---|
| Anxiety / depression | 0.11 | 0.05 | 1.5× |
| Dopamine | 0.09 | 0.05 | 1.5× |
| Startup funding | 0.08 | 0.08 | 1.0× |
| War | 0.26 | 0.27 | 1.0× |
| AI | 0.54 | 0.69 | 0.8× |
| Marriage | 0.12 | 0.17 | 0.8× |
| Europe | 0.12 | 0.21 | 0.7× |
| USA | 0.37 | 0.64 | 0.6× |
| Russia | 0.13 | 0.29 | 0.5× |
| Pakistan | 0.04 | 0.16 | 0.4× |

**Fading**

- China: 0.75 → 0.26 per 1,000 words
- Pakistan: 0.16 → 0.04 per 1,000 words
- Russia: 0.29 → 0.13 per 1,000 words
- USA: 0.64 → 0.37 per 1,000 words
- Europe: 0.21 → 0.12 per 1,000 words

**5. Guest types, last 30 episodes**

- Expert / other: 19
- Military / intelligence: 4
- Investor / finance expert: 2
- Doctor / health expert: 2
- Founder / business leader: 2
- Politician / official / diplomat: 1

## Last 10 episodes (the most recent context)

- FO602 · Tech & AI · ? · views n/a · Get Rich With AI: Skills, Agents & Million-Dollar Opportunities | Vaibhav Sisinty
- FO601 · Tech & AI · ? · 0.34M · Inside The AI Revolution: AMD, Nvidia & The Future Of Computing | Vinay Sinha
- FO600 · Other · ? · views n/a · UFC Fighter Carlos Prates On His Deadly Punch, Street Fights & Fear
- FO599 · Psychology & Self-Growth · ? · 1.40M · Criminal Psychologist: Spot a Toxic or Violent Partner Early | Gaurav Gill
- FO598 · Business & Startups · ? · 1.50M · The Business Lessons I Learned From Scaling Major Startups | Varun Jha
- FO597 · Geopolitics & Defence · ? · 1.10M · CIA’s Most Dangerous Missions: Bin Laden, Iraq & Terr*rism | Tracy Walder
- FO596 · Psychology & Self-Growth · ? · views n/a · You Can Change Your Emotional Patterns In 30 Days | Mitesh & Indu
- FO595 · Other · ? · views n/a · Corporate Is Becoming The Villain For The Youth | Sandeep Das
- FO594 · Psychology & Self-Growth · ? · 1.10M · The 3 Voice Techniques That Make People Listen to You | Roger Love
- FO593 · Politics & Governance · ? · views n/a · What's Next For The World: Heatwaves, Water Crisis & Pollution | Sunita Narain

## Limits

- Topic choice is mostly the guest's availability, which no public data shows; even the best model is right on its first guess only about one time in 6.
- Topics and guest types are tagged automatically (about 2 in 3 agree with a title-only reading); a wrong tag in the history adds noise to the forecast.
- No upload dates are used (the channel listing doesn't give them from this server), so seasonality and news events aren't modelled.
