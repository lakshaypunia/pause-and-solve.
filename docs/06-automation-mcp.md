# 06 · Automation: the Pause & Solve MCP server

## The loop we're building
```
            ┌──────────── daily scheduled Claude task ────────────┐
            │ 1. fetch metrics   (MCP: get_*_insights)             │
            │ 2. score + decide  (docs/05 rules, analytics/*.csv)  │
            │ 3. render videos   (clone repo, generators/, check)  │
            │ 4. push to GitHub  (videos/ + catalog)               │
            │ 5. publish         (MCP: publish_*; trial or normal) │
            │ 6. log + report    (catalog status, metrics, summary)│
            └──────────────────────────────────────────────────────┘
  GitHub repo  ◄──────── reads videos/catalog, writes status/metrics ────────  MCP server (Render)
                                                                                 │          │
                                                                       Instagram API   YouTube APIs
```
Claude (in a scheduled task) does the thinking and the rendering. The MCP server only does what needs secrets: talking to
Instagram, YouTube and GitHub. The repo holds all state, so any chat can see what happened.

Why the video goes through GitHub: Claude's sandbox can push to GitHub, but it can't reach arbitrary websites. The
server downloads the file from the repo with its own token and uploads it to Meta/Google.

## Server
- **Stack:** TypeScript, the official MCP SDK, Streamable HTTP transport. One process, stateless.
- **Host:** Render (same as the Pinterest MCP). The free plan sleeps after inactivity, so the first call can take about a
  minute. The paid starter plan avoids that.
- **Connect to Claude:** claude.ai → Settings → Connectors → Add custom connector → the server URL. For a one-person
  server, the simplest protection is a long random secret in the URL path (`https://…/mcp/<secret>`), plus the option to
  add OAuth later.
- **Secrets** (Render environment variables only, never in the repo):
  `IG_USER_ID`, `IG_ACCESS_TOKEN`, `META_APP_SECRET`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`,
  `GITHUB_TOKEN` (fine-grained, this repo only, Contents read/write), `MCP_PATH_SECRET`.

## Tools
| Tool | What it does |
|---|---|
| `list_videos(filter?)` | Reads `catalog/videos.json` from GitHub; filter by status/format. |
| `get_video(id)` | One catalog entry. |
| `publish_instagram_reel(id, trial?: "MANUAL"\|"SS_PERFORMANCE", caption?)` | Creates a REELS container with resumable upload, uploads the MP4 bytes from GitHub to `rupload.facebook.com`, polls `status_code` until FINISHED, publishes, then writes the media id + time into the catalog. |
| `publish_youtube_short(id, privacy?, publish_at?)` | Resumable `videos.insert` with title/description/tags/category from the catalog, `selfDeclaredMadeForKids=false`; writes the video id into the catalog. |
| `post_comment(platform, media_id, text)` | Posts the catalog's pinned-comment text (IG `/{media-id}/comments`, YT `commentThreads.insert`). **Pinning has no API on either platform, so it's done by hand.** |
| `get_instagram_insights(ids? \| since?)` | `views, reach, likes, comments, shares, saved, total_interactions, ig_reels_avg_watch_time, ig_reels_video_view_total_time, reels_skip_rate`. |
| `get_youtube_stats(ids? \| since?)` | YouTube Analytics: `views, engagedViews, averageViewDuration, averageViewPercentage, likes, comments, shares, subscribersGained`. |
| `sync_metrics()` | Pulls both and appends snapshot rows to `analytics/metrics.csv` in the repo. |
| `get_limits()` | Instagram `content_publishing_limit`, YouTube quota left today, token expiry dates. |

Every publish tool takes `dry_run: true` to validate everything except the final publish call.

## Platform facts it relies on (checked Dec 2026)
**Instagram (Instagram API with Instagram Login; no Facebook Page needed):**
- Professional account (Creator or Business). Scopes: `instagram_business_basic`, `instagram_business_content_publish`,
  `instagram_business_manage_insights`, `instagram_business_manage_comments`.
- Publishing: `POST /{ig-user-id}/media` with `media_type=REELS`, `upload_type=resumable` (+ `trial_params`) → upload bytes
  to `rupload.facebook.com/ig-api-upload/{version}/{container-id}` → poll `/{container-id}?fields=status_code` →
  `POST /{ig-user-id}/media_publish`. At least 50 API posts per rolling 24 h.
- Trial reels: `trial_params.graduation_strategy` = `MANUAL` or `SS_PERFORMANCE`; only with `media_type=REELS`.
- Long-lived token lasts 60 days; the server refreshes it (`refresh_access_token`) when fewer than 10 days are left
  and `get_limits` reports the expiry.
- Metrics like `reels_skip_rate` (share of views that skipped within the first 3 s) come from `/{media-id}/insights`.
- In development mode an app can be used by people with a role on it, which is enough for our own account.

**YouTube (Data API v3 + Analytics API):**
- Brand Account channel; Google Cloud project with YouTube Data API v3 and YouTube Analytics API enabled; OAuth client
  (web), scopes `youtube.upload`, `youtube.force-ssl` (comments), `yt-analytics.readonly`.
- Put the OAuth consent screen in **Production**. In Testing, refresh tokens expire after 7 days.
- **Uploads from an unverified API project are locked to private** until the project passes YouTube's API compliance
  audit. Until then: upload as private and the owner flips it to public in YouTube Studio (analytics still work).
- `videos.insert` has its own upload quota (about 100 uploads a day).

## Build plan
1. **Accounts (owner, about 30–45 min):** Instagram Professional account; Meta app with the Instagram use case and the page
   as tester → long-lived token; Google Cloud project → OAuth client → one-time consent to get a refresh token
   (a small `scripts/get_youtube_token` helper will do this); a fine-grained GitHub token for this repo.
2. **Server (Claude):** `mcp-server/` in this repo: tools above, unit tests against recorded responses, a `dry_run` path.
3. **Deploy:** Render web service from this repo's `mcp-server/` folder, env vars set, health check.
4. **Connect** in claude.ai as a custom connector; run `get_limits` and a `dry_run` publish.
5. **First live run:** one proven video to Instagram (normal) + YouTube (private), owner approves.
6. **Scheduled task:** a daily Claude task (14:00 IST) running the loop with the owner's approval step; after two good
   weeks, auto-publish proven-slot videos and keep approval for new formats.
7. Submit the YouTube API audit form in parallel, so YouTube uploads can go public automatically later.

## Daily task prompt (draft)
> Clone `pause-and-solve`. Read CLAUDE.md and docs/05. Call `sync_metrics`. Score everything at its review age, update the
> catalog status and learnings. Plan today's 3 posts (proven / variant / new) from the queue, rendering any that are missing,
> check their frames, push them, and send me the list with titles for approval. After approval, publish with
> `publish_instagram_reel` (trial for variant/new) and `publish_youtube_short`, post the pinned-comment text, and report.
