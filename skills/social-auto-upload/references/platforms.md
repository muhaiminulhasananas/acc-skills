# Platforms (social-auto-upload)

Supported destinations, their limits, their upload route, and their connection state here. A limit marked "verified" was read in the original project's code or in youtube-automation; a limit marked "confirm at publish" was not verified and must be confirmed on the platform's upload page in phase 4 — never guessed.

Instagram and Facebook are NOT in this table. They are excluded for this user: never route to them, never suggest connecting them.

## Destinations

| Platform | Video route | Scheduling | Connection here |
|---|---|---|---|
| YouTube | youtube-automation phases 4–6 (YouTube Data API v3, user's own Google OAuth) | Yes, via the API | Not connected — user connects his own Google account (see `references/connection.md`) |
| TikTok | TikTok Studio (tiktok.com/tiktokstudio) | Yes, in TikTok Studio | Not connected — no TikTok connector exists here |
| Douyin | Douyin creator site (browser, user logged in) | Yes, immediate or scheduled | Not connected — user logs in himself |
| Bilibili | Bilibili creator site (browser, user logged in) | Yes | Not connected — user logs in himself |
| Xiaohongshu | Xiaohongshu creator site (browser, user logged in) | Yes | Not connected — user logs in himself |
| Kuaishou | Kuaishou creator site (browser, user logged in) | Yes | Not connected — user logs in himself |
| WeChat Channels (视频号) | WeChat Channels creator site (browser, user logged in) | Yes | Not connected — user logs in himself |
| Weibo | Weibo creator site (browser, user logged in) | No (publish now only, per the original) | Not connected — user logs in himself |

## Per-platform metadata limits

| Platform | Title | Description / caption | Tags / hashtags | Source |
|---|---|---|---|---|
| YouTube | ≤100 chars | Full description, chapters allowed | ≤500 chars total, tags | Verified (youtube-automation) |
| TikTok | Caption holds title + text together | Caption length: confirm at publish | Hashtags inside the caption | Confirm at publish |
| Douyin | ≤30 chars (the original truncates to 30) | Description written separately from tags | `#` topics after the description | Verified (original `uploader/douyin_uploader/main.py`) |
| Bilibili | Confirm at publish | Confirm at publish | Confirm at publish | Confirm at publish |
| Xiaohongshu | Confirm at publish | Confirm at publish | Confirm at publish | Confirm at publish |
| Kuaishou | Confirm at publish | Confirm at publish | Confirm at publish | Confirm at publish |
| WeChat Channels | Confirm at publish | Confirm at publish | Confirm at publish | Confirm at publish |
| Weibo | ≤30 chars | Confirm at publish | Confirm at publish | Verified (original README) |
| Hupu | 4–40 chars | Confirm at publish | Confirm at publish | Verified (original README, video only) |

## Scheduling rules (all platforms)

- Minimum lead time: 2 hours from now (taken from the original `uploader/base_video.py`). A slot inside 2 hours is `unschedulable`.
- TikTok Studio rounds schedule minutes to 5-minute steps (read in the original `uploader/tk_uploader/main.py`): a slot of 18:03 becomes 18:05 on TikTok, and the rounded time is written into `schedule.md`.
- Stagger platforms by at least one day unless the user asked for the same day and approved it.
- Every slot is written with its timezone (Asia/Dhaka unless the user says otherwise).

## Quotas

- YouTube Data API v3: 10,000 units per day per project; upload 1,600, thumbnail set 50, captions insert 400, list 1. Checked by youtube-automation `scripts/quota_check.py` before the YouTube leg.
- TikTok, Douyin, Bilibili, Xiaohongshu, Kuaishou, WeChat Channels, Weibo: no API quota applies to the creator-site route. Each platform has its own daily upload limits and review rules on its upload page — confirm at publish, never assume a number.

## Video specs

- Supported containers (from the original `uploader/base_video.py`): mp4, mov, avi, mkv, m4v, webm, flv, wmv. Prefer mp4 (h264 + aac).
- Vertical video (9:16) is the native format for TikTok, Douyin, Kuaishou, and Xiaohongshu. A horizontal 16:9 video (for example the ShopExample test video, 1280×720) can still be uploaded there, but the platform will pillarbox it — the prepare phase flags this in `prepare.md` so the user can choose a vertical cut instead.
- Cover/thumbnail: YouTube takes a thumbnail image; TikTok takes a cover frame; other platforms take a cover where the upload page offers one. A cover is never invented — it comes from the video or from a file the user approved.

## What the original covered that this skill does not

- The original also publishes articles and image-text posts (Dayu, Xueqiu, Zhihu articles; Douyin/Kuaishou/Xiaohongshu image-text). This skill publishes video only. Articles and image-text posts belong to social-publishing.
- The original's Facebook, Facebook Page, and Instagram uploaders are excluded here in full, including their trash and delete flows. This skill has no delete flow on any platform.
