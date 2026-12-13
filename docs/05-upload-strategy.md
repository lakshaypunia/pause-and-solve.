# 05 · Upload strategy

Goal: grow views and followers by **exploiting what works** while **always testing something new**, and letting the
numbers, not guesses, decide what gets more volume.

## 1. Every post belongs to one of three slots

| Slot | Share | What it is | Instagram | YouTube |
|---|---|---|---|---|
| **Proven** | ~50 % | A new video in a format that has already beaten the baseline (fresh emoji pair, new object, new seed). Same format, never the same file. | Normal reel | Short |
| **Variant** | ~30 % | A proven format with **exactly one variable changed** (character, object, background, art style, speed, difficulty, title hook). | Trial reel | Short |
| **New** | ~20 % | A new concept or a big style change (new puzzle type, new series). | Trial reel | Short |

Changing one variable at a time is what makes the results readable. Every catalog entry records the variable it tests in `notes`.

**Starting cadence:** 3 posts a day on each platform (1 proven, 1 variant, 1 new), spaced through the day. Move to 4–5 a
day once at least two formats are proven. Never more than 5 a day per platform.

**Posting times (IST) to start with:** about 1 PM, 6 PM and 9 PM. After two weeks, compare views by hour and shift.

## 2. Scoring a video

Measure each video at a fixed age so they're comparable:
- **Instagram:** at 48 hours (`views`, `reach`, `reels_skip_rate`, `ig_reels_avg_watch_time`, `comments`, `shares`, `saved`, `likes`).
- **YouTube Shorts:** at 7 days (`views`, `engagedViews`, `averageViewPercentage`, `averageViewDuration`, `comments`, `shares`, `subscribersGained`).

**Baseline** = median views of all non-trial posts on that platform in the last 14 days, at the same age. Trial reels have
their own baseline (they reach non-followers only, so their views run lower).

| Verdict | Rule | Action |
|---|---|---|
| **Winner** | views ≥ 2× baseline **and** skip rate not worse than baseline | Promote to Proven. Make 3–5 more next week. Test the next variable on top of it. |
| **Promising** | 1–2× baseline, or a strong signal (comments per 1K views, shares, avg watch % or loops well above normal) | Make one more with a different seed/object to confirm. |
| **Flat** | 0.5–1× baseline | Keep the knowledge, try a different variable next time. |
| **Loser** | < 0.5× baseline twice in a row | Retire the concept and write down why in `docs/03-learnings.md`. |
| **Fatigue** | A proven format's last 3 posts all below baseline | Cut its volume in half and test a refresh (new style, background or hook). |

Signals matter for short videos: **skip rate** tells us if the hook works, **average watch % / loops** if the video holds,
**comments per 1K views** if people engage with the puzzle, **shares** if it spreads.

## 3. Instagram trial reels
Trial reels are shown only to non-followers first, so a flop doesn't touch the main profile. Use them for **Variant** and
**New** slots. The API supports trials via `trial_params.graduation_strategy`:
- `MANUAL` while we're learning (we decide what to promote).
- `SS_PERFORMANCE` once the thresholds above are trusted (Instagram promotes trials that perform).

## 4. Shifting with trends
- **Volume follows results.** Each week, give each format a share of next week's slots in proportion to its median
  score over the last 2 weeks, with a floor of one post a week for anything still being tested.
- **Ride the winner's details.** When something wins, ask which detail won (difficulty, character, object, scene) and
  test that detail in other formats (for example, the plush style on the odd-emoji grid).
- **Seasonal and Indian hooks:** cricket matches, exams, festivals, monsoon, mango season, viral foods. Turn the current
  thing into an object or a hook ("Pause before the laddoo drops").
- **Trending audio** can't be added through the API. If a trending sound seems worth it, post that one by hand with the
  sound at low volume under our effects.

## 5. The weekly review (Sundays)
1. Pull metrics for everything posted in the last 2–3 weeks (`analytics/metrics.csv`).
2. Recompute baselines and verdicts, and update the catalog status.
3. Write what changed into `docs/03-learnings.md`.
4. Plan next week: slots per format, the variables to test, posting times.
5. Render the batch (about 21 videos for 3 a day), check them, add them to the catalog and queue them.

## 6. Guardrails
- Never repost the same file to the same platform. Make a fresh render (new seed/object) instead.
- Keep every pause challenge at 4–5 s and every puzzle hook-first. Never reveal answers.
- Respect the API limits (Instagram: at least 50 API posts per 24 h; YouTube: about 100 uploads per day on the upload quota).
  We'll never get near them at 3–5 a day.
- A human checks new formats before they go out. Only proven-format posts can be fully automatic.

## 7. Plan for the first two weeks (from 15 Dec 2026)
- **Proven:** odd emoji in the 15K format (Odd Emoji 5–7 first, then new pairs), cat egg HARD MODE family (Cat 7, 8, 10, 11).
- **Variant:** plush cat (Pause 19–21), the sky background (Pause 22) vs the dark room, other backgrounds (Pause 23–26),
  fruit/veg objects (Pause 15–18), new characters (Pause 10–14), grey cat (Cat 12).
- **New:** slime Tetris, IQ matrix series (No. 13–16, No. 2), matchsticks, momos logic chat, chalkboard style ported from
  the other chat.
- At the end of week 2: first proper verdicts, then reshape the slot shares.
