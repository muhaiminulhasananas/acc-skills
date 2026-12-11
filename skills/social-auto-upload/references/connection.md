# Connections (social-auto-upload)

Muse has no TikTok connector and no YouTube connector here. Each platform needs its own connection, made by the user himself. The skill never asks for a password or token in chat, never signs in as the user, and never stores a credential.

## The `not connected` gate

When a platform has no connection, its publish leg stops with status `not connected` and the exact unblock step below. The other platforms continue. A run that stops at the gate keeps its files; nothing is lost, and the leg re-runs when the user connects that platform.

## YouTube

Connect with the user's own Google account, following youtube-automation `references/connection.md`, steps 1–5: create a Google Cloud project, enable YouTube Data API v3, create a Desktop-app OAuth client, add the channel's Google account as a test user, authorize once in the browser. Then re-run the YouTube leg.

Unblock step (exact text for the report): "Connect your Google account: follow youtube-automation references/connection.md steps 1–5, then re-run the YouTube leg."

Check the connection with one cheap call: `channels.list(part=snippet, mine=true)` (1 unit). When it returns the channel, the connection is live.

## TikTok

No TikTok connector exists here. The user connects TikTok himself in the browser: open TikTok Studio (tiktok.com/tiktokstudio), sign in to the TikTok account that owns the channel, and keep that sign-in for the publish leg. The publish leg runs in the user's live browser through the parent agent; this skill never drives the browser itself and never stores the session.

Unblock step (exact text for the report): "Connect TikTok yourself: sign in to TikTok Studio (tiktok.com/tiktokstudio) in your browser, then re-run the TikTok leg."

## Douyin, Bilibili, Xiaohongshu, Kuaishou, WeChat Channels, Weibo

Each of these platforms needs the user to sign in to its creator site in his own browser, on the account that owns the channel. The publish leg runs in the user's live browser through the parent agent. The skill never stores the login session and never asks for a password or a cookie file.

Unblock step (exact text for the report, per platform): "Connect <platform> yourself: sign in to the <platform> creator site in your browser, then re-run the <platform> leg."

## Instagram and Facebook

Excluded. There is no unblock step for them, because the user does not want them connected. When the user names one, the skill refuses the destination and names the exclusion. It never gives connection steps for Instagram or Facebook.
