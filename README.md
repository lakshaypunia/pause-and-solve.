# Pause & Solve

Everything behind the **Pause & Solve** short-video page (Instagram Reels + YouTube Shorts): the code that renders every
video, the finished videos, the catalog of titles/captions, the analytics we have, and the playbook for what to post next.

Every video is **generated procedurally** (Python + cairo + ffmpeg, synthesized sound): no stock footage, no editing app.
Any Claude chat or project can clone this repo and continue the work.

## What's inside

| Path | What it is |
|---|---|
| `CLAUDE.md` | Operating manual for any Claude session working on the page. **Read first.** |
| `docs/01-brand.md` | Page identity, audience, voice, caption/hashtag rules |
| `docs/02-formats.md` | Every video format we make, how its generator works and which knobs to turn |
| `docs/03-learnings.md` | What the data has taught us so far (what works, what doesn't) |
| `docs/04-render-pipeline.md` | Setup, rendering, quality checks, finishing and cataloguing a video |
| `docs/05-upload-strategy.md` | The posting strategy: proven vs. variant vs. new slots, thresholds, scaling |
| `docs/06-automation-mcp.md` | Design of the Instagram + YouTube MCP server and the daily automation loop |
| `docs/07-youtube-setup.md` | Checklist of the YouTube credentials to collect before building the server |
| `catalog/videos.json` | One entry per finished video: file, format, generator, YouTube title/description/tags, pinned comment, Instagram caption, answer, status |
| `catalog/videos.csv` | Same catalog as a spreadsheet |
| `analytics/metrics.csv` | Metric snapshots per video and platform (manual now, API later) |
| `videos/` | The 71 finished, loudness-normalised MP4s (1080x1920, 30 fps) |
| `generators/` | All render code: `gen/` (never-moves sketches), `p2/` (eye tests, odd emoji), `p3/` (IQ, hooks, pause challenges, knock-off reels), `tetris/` (slime Tetris), `fonts/` |
| `tools/` | `finish_video.sh` (normalise + copy into `videos/`), `contact_sheet.sh` (frame check), `build_catalog.py` (how the catalog was seeded) |

## Quick start (render a video)

```bash
./setup.sh                                   # pip deps + builds the tetris sim; needs ffmpeg + gcc
cd generators/p3
python3 make_critter.py bg_sky               # writes p_critter_bg_sky.py from the template
python3 p_critter_bg_sky.py                  # renders into generators/p3/out17/
cd ../.. && tools/finish_video.sh "generators/p3/out17/Pause 22 - plush cat egg SKY.mp4" pause-22-plush-cat-egg-sky
```

Then add/refresh the entry in `catalog/videos.json` (see `docs/04-render-pipeline.md`).

## Status (14 Dec 2026)

- 71 finished videos, 14 formats. Best so far: **odd emoji (Puzzle 8) ~15K views**, **cat egg HARD MODE ~2.6K**.
- Upload/analytics automation: designed (`docs/06-automation-mcp.md`), not built yet.
- Account setup still needed for automation: Instagram Professional account + Meta app token, Google Cloud project with YouTube APIs + OAuth.

**Never commit tokens or secrets.** They live only in the MCP server's environment variables.
