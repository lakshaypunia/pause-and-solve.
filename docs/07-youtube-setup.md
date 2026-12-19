# 07 · YouTube setup checklist (do this before building the MCP server)

Everything here is free: no Google Cloud billing or credits are needed for the YouTube APIs.
**Never paste these values into a chat, a commit or a file in this repo.** Keep them in a password manager or private note;
they go straight into the server host's environment variables (and a git-ignored `.env` for local testing).

## What to collect

| # | Value | Where it comes from | Env var |
|---|---|---|---|
| 1 | OAuth Client ID | Google Cloud → Google Auth Platform → Clients | `YT_CLIENT_ID` |
| 2 | OAuth Client secret | same | `YT_CLIENT_SECRET` |
| 3 | Refresh token | OAuth Playground (step 5) | `YT_REFRESH_TOKEN` |
| 4 | Channel ID (starts with `UC…`) | YouTube Studio → Settings → Channel → Advanced settings, or youtube.com/account_advanced | `YT_CHANNEL_ID` |
| 5 | GitHub fine-grained token | github.com/settings/personal-access-tokens | `GITHUB_TOKEN` |
| 6 | Render account | render.com (sign in with GitHub) | n/a |
| 7 | A long random secret for the MCP URL | generated during the build | `MCP_PATH_SECRET` |

## Steps

**1. Project.** console.cloud.google.com → new project `pause-and-solve`. Skip any free-trial / billing prompt.

**2. APIs.** APIs & Services → Library → enable **YouTube Data API v3** and **YouTube Analytics API**.

**3. Google Auth Platform** (left menu; this is the old "OAuth consent screen"):
- **Branding:** app name `Pause & Solve uploader`, your email as support and developer contact.
- **Audience:** User type **External**. Add the Google account that owns the channel as a test user.
  Then click **Publish app** so the status is **In production**. (In Testing mode the refresh token dies after 7 days.)
  You don't need to submit for verification: for your own account you just click through a warning once.
- **Data Access → Add or remove scopes:**
  - `https://www.googleapis.com/auth/youtube.upload`
  - `https://www.googleapis.com/auth/youtube.force-ssl` (comments, video details)
  - `https://www.googleapis.com/auth/yt-analytics.readonly`

**4. Client.** Clients → Create client → **Web application**, name `pause-and-solve-mcp`.
Authorized redirect URI: `https://developers.google.com/oauthplayground` → Create → copy the **Client ID** and **Client secret**.

**5. Refresh token** (OAuth Playground, about 2 minutes):
1. Open developers.google.com/oauthplayground.
2. Gear icon (top right) → tick **Use your own OAuth credentials** → paste the Client ID and secret.
3. Step 1: paste the three scopes above into the box (space-separated) → **Authorize APIs**.
4. Sign in with the account that owns the channel. If it asks which account or channel, pick **Pause & Solve**.
5. "Google hasn't verified this app" → **Advanced** → **Go to Pause & Solve uploader (unsafe)** → Continue / Allow.
6. Step 2: **Exchange authorization code for tokens** → copy the **Refresh token**.

**6. Channel ID.** YouTube Studio → Settings → Channel → Advanced settings (or youtube.com/account_advanced while the
channel is selected). Starts with `UC`.

**7. GitHub token.** github.com/settings/personal-access-tokens → Generate new token (fine-grained) →
Repository access: **Only select repositories** → this repo → Permissions: **Contents: Read and write** → expiry 1 year.

**8. Render.** Create an account at render.com with GitHub. Nothing to deploy yet.

## Later (doesn't block the build)
- **YouTube API audit:** until it passes, videos uploaded through the API are locked to private. Submit the
  "YouTube API Services – Audit and Quota Extension Form" once the server works; it needs a short description of the
  app and a privacy-policy page (we'll write one). Until then, flip uploads to Public in YouTube Studio.
- Default quota: 100 uploads/day (`videos.insert` bucket) + 10,000 units/day for everything else. Resets at midnight
  Pacific (about 1:30 PM IST).

## Then
Open this repo in the desktop session and say "build the YouTube MCP server from docs/06 and docs/07".
The first build: TypeScript MCP server in `mcp-server/`, tools `upload_short`, `get_short_stats`, `list_my_shorts`,
`post_comment`, `get_limits`, each with `dry_run`; tested locally with `.env`, then deployed to Render and added in
Claude as a custom connector.
