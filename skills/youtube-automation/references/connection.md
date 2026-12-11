# YouTube Connection (youtube-automation)

Muse has no YouTube connector. Uploads and analytics reads work only through the YouTube Data API v3 with the user's own Google account and OAuth credentials. The user connects them himself — the skill never asks for a password or token in chat, never signs in as him, and never stores a credential.

## Connect (one time, by the user)

1. Open Google Cloud Console (console.cloud.google.com) and create a project.
2. Enable **YouTube Data API v3**. For retention and outcome data, also enable **YouTube Analytics API**.
3. Create an OAuth 2.0 client of type **Desktop app** (not Web application). Download the JSON.
4. Under **Google Auth Platform → Audience**, add the Google account that owns the channel as a **test user**. Without this, sign-in fails with `Error 403: access_denied`. While the app is in Testing mode, Google expires the sign-in after 7 days, so the user re-authorizes weekly until the app is published.
5. Authorize once in the browser: the sign-in asks for the scopes below. The tokens stay on the user's own machine (or in his own credential store), never in chat and never in the skill.

## Scopes requested

| Scope | Why |
|---|---|
| `https://www.googleapis.com/auth/youtube.upload` | Upload videos |
| `https://www.googleapis.com/auth/youtube` | Manage videos, thumbnails, captions, playlists |
| `https://www.googleapis.com/auth/youtube.readonly` | Read channel and video data |
| `https://www.googleapis.com/auth/yt-analytics.readonly` | Read analytics and retention |
| `https://www.googleapis.com/auth/youtube.force-ssl` | Comment replies (phase 7, only with approval) |

## Quota (YouTube Data API v3)

- Daily budget: **10,000 units** per project per day.
- Costs: `videos.insert` (upload) 1,600 · `search.list` 100 · `thumbnails.set` 50 · `captions.insert` 400 · `videos.update` 50 · `playlistItems.insert` 50 · `videos.list` / `channels.list` / `commentThreads.list` 1.
- The Analytics API has its own separate quota.
- Run `scripts/quota_check.py` before phases 6–7. When the day's budget is gone, the run waits for the next day — never a partial upload.

## The `not connected` gate

When no connection exists, phases 6 (publish) and 7 (learn) stop with status `not connected` and this exact unblock step: "Connect your Google account: follow steps 1–5 above, then re-run the phase." Phases 1–5 (research, script, produce, package, review) do not need the connection and run fully without it. A run that stops at the gate keeps its files; nothing is lost.

## Checking the connection

- A connected run proves itself with one cheap call: `channels.list(part=snippet, mine=true)` (1 unit). When it returns the channel, the connection is live.
- When the call returns 401, the tokens expired — the user re-authorizes (step 5). When it returns 403 with `accessNotConfigured`, the API is not enabled (step 2). When it returns 403 with `quotaExceeded`, the day's budget is gone (see Quota).
