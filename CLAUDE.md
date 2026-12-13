# Operating manual for Claude

You are helping run **Pause & Solve**, a puzzle / pause-challenge short-video page on Instagram and YouTube, owned by
Lakshay (Delhi NCR). This repo is the single source of truth. Read `README.md`, then the doc that fits your task.

## Talking to the owner
- Reply in **English** (never Hinglish), short and direct. He reviews on his phone.
- He decides what goes live unless the automation is explicitly switched to auto-publish.

## Hard rules for every video
1. **Hook-first:** the full puzzle / scene is visible on frame 0, with sound from t=0. No slow intros (exception: the odd-emoji
   format keeps its 0.7 s pop-in intro, because that exact format is our best performer).
2. **Never reveal the answer** at the end. Viewers must guess and comment. Keep answers in the catalog only.
3. **Pause challenges are short:** 4–5 s, so a failed attempt loops straight into a replay. Instruction on screen from the start.
4. **Difficulty: hard but fair.** Fair beats impossible-looking (see `docs/03-learnings.md`, odd emoji 15K vs 2K).
5. Audience is **21–25**. No kid-level puzzles (fruit math was rejected).
6. 1080x1920, 30 fps, loudness -14 LUFS (`tools/finish_video.sh`).
7. Captions: **max 5 hashtags**, always include `#pauseandsolve` on Instagram and `#shorts` on YouTube.
8. No copyrighted characters, logos or music. Original characters only.

## Standard workflow for a new video
1. Pick the format and variable to test (`docs/05-upload-strategy.md`), find the generator in `docs/02-formats.md`.
2. Render, then look at frames with `tools/contact_sheet.sh` before calling it done (check frame 0, the key moment, the end).
3. `tools/finish_video.sh <render> <slug>` → `videos/<slug>.mp4`.
4. Add a catalog entry (copy a sibling entry in `catalog/videos.json`; keep `id` = slug; write title, description, tags,
   pinned comment, answer, and which single variable this video tests in `notes`).
5. Commit with a message like `video: pause-27-fox-cupcake-garden (tests fox character)`.

## Analytics
- `analytics/metrics.csv` gets one row per (snapshot, platform, video). Never overwrite old rows; append.
- Judge Instagram at ~48 h and YouTube at ~7 days (`docs/05-upload-strategy.md`).
- After each review, update `docs/03-learnings.md` with what changed and why.

## Secrets
Never commit tokens, `.env` files or API keys. The MCP server keeps them in its host's environment variables.
