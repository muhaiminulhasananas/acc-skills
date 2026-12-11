---
name: social-auto-upload
description: "Use when the user wants to publish or schedule one video on multiple platforms in a single run — cross-post a video to YouTube and TikTok together (crosspost), upload one video to every platform, or schedule the same video across platforms — with a separate metadata package and a separate approval for each platform. Triggers on 'publish this video on YouTube and TikTok', 'schedule this video on every platform', 'post this video everywhere', 'cross-post this video'. Do NOT use for a YouTube-only video end to end (use youtube-automation), for a single text or image post with no video (use social-publishing), for downloading or re-uploading someone else's video, or for Instagram or Facebook in any form — those two platforms are excluded for this user and this skill refuses them."
---

# Social Auto-Upload (Muse)

The scheduled multi-platform video publisher: one video, many platforms, scheduled, with per-platform metadata and a per-platform approval. It is the PUBLISHER. It does not research topics, write scripts, or produce video — that work belongs to youtube-automation (YouTube end to end) and the video skills it orchestrates. This skill starts from a finished video and ends with a receipt per platform, or a clear `not connected` stop per platform.

This is a Muse-native rebuild of dreammis/social-auto-upload (read in full 2026-11-16: 318 files, ~20,900 lines of Python). The original is a Python CLI plus a Flask web backend that drives each platform's creator site with a headless browser and saved login cookies. This version keeps its one-video-many-platforms shape and its per-platform upload rules, and rebuilds it as an orchestrator over Muse's real tools, with a real approval gate the original never had.

## What this version fixes in the original

- **No approval gate in the original.** The original publishes the moment its CLI runs: `sau douyin --title ... --file ...` uploads with no human check anywhere in the code, and `myUtils/postVideo.py` schedules whole batches of videos the same way. This version publishes nothing without the user's explicit approval of the exact video plus the exact metadata for that platform and that run (phase 3). Approval is recorded with video and metadata hashes; any later change voids it. No flag can switch the gate off.
- **No credential handling here.** The original logs in with saved browser cookies (`cookies/<platform>/` storage-state files), QR-code login, and a local signing server on `http://127.0.0.1:11901`. This version stores no cookies, no tokens, and no passwords. Each platform needs its own connection, made by the user himself; an unconnected platform stops at a `not connected` gate with the exact unblock step (phase 4).
- **No bot-detection evasion.** The original hides automation (`--disable-blink-features=AutomationControlled`, `--disable-web-security`, `--no-sandbox`, plus a puppeteer-extra stealth script) so platform sites cannot tell a script is driving the browser. This version never hides automation: it publishes through each platform's own upload route (API or creator studio) or stops at the gate. Hiding automation risks the account; the skill does not do it.
- **No unauthenticated web backend.** The original ships a Flask backend (`sau_backend.py`) with `CORS(app)` allowing all origins and no authentication on any route, accepting 160 MB file uploads. This version has no web server and no upload endpoint.
- **No silent binary download.** The original's Bilibili runtime downloads the `biliup` binary from GitHub releases at run time. This version downloads nothing at run time.
- **No destructive flows.** The original's Meta uploaders include trash, permanent-delete, and delete-post flows for Facebook and Instagram. This version has no delete flow at all, and Instagram and Facebook are excluded entirely (see below).
- **Quota and lead times are checked before publishing.** The original has no quota handling and only a 2-hour minimum schedule lead time in `uploader/base_video.py`. This version runs `scripts/schedule_check.py` before phase 4 and stops a platform whose lead time or quota is gone.

## Excluded platforms — Instagram and Facebook

the user does not want Instagram or Facebook connected. This skill NEVER routes to Instagram or Facebook, NEVER suggests connecting them, and NEVER lists them as destinations. When the user names Instagram or Facebook as a destination, the skill refuses that destination, names the exclusion, and continues with the remaining platforms. When the user asks to post "everywhere", the skill reads "everywhere" as every supported platform in `references/platforms.md`, never Instagram or Facebook.

## The loop

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Prepare | `skills/prepare/SKILL.md` | Validate the video, adapt one metadata package per platform, run the metadata check |
| 2. Schedule | `skills/schedule/SKILL.md` | Build the schedule plan: per-platform lead times, cadence, timezone, quota checks |
| 3. Approve | `skills/approve/SKILL.md` | Present the exact video and exact metadata per platform, record hash-bound approval |
| 4. Publish | `skills/publish/SKILL.md` | Per-platform connection gate, then upload or schedule through that platform's own route |
| 5. Verify | `skills/verify/SKILL.md` | Read each post back, write one receipt per platform, report live / scheduled / not connected |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files on disk before the next phase starts. A run record lives at `~/workspace/youtube-automation-build/social-auto-upload/runs/<slug>-<YYYY-MM-DD>/` with one folder per video: `video.mp4`, `platforms/<platform>/metadata.json`, `platforms/<platform>/approval.md`, `platforms/<platform>/receipt.md`, `schedule.md`, `report.md`.

## Rules that never bend

- **Nothing is ever published, posted, uploaded, or scheduled without the user's explicit approval of the exact video plus the exact metadata for that platform and that run.** Per-platform approval, hash-recorded, void on change. No auto-publish, no switch-off.
- **No connection, no upload.** Muse has no TikTok connector and no YouTube connector here. Until the user connects a platform himself, that platform stops at a `not connected` gate with the exact unblock step. Never fake a post, a schedule, or a receipt.
- **One platform failing never blocks the others, and never duplicates a success.** Each platform is tracked separately (social-publishing rule): when a result is uncertain, look the post up first — never retry a publish blindly.
- **The YouTube leg belongs to youtube-automation.** This skill never duplicates its pipeline: the YouTube metadata package, quota budget, and upload route come from youtube-automation phases 4–6, and this skill calls them. The TikTok leg and the other platforms follow the same approval and receipt shape.
- **Private by default.** Every upload starts private (or the platform's most restricted visibility) unless the user chose otherwise at approval time for that platform.
- **Synthetic media is disclosed.** AI-generated narration, visuals, or voice are recorded in the run record and declared in each platform's metadata where the platform asks for it.
- **No re-uploads.** Never download, re-cut, or re-upload someone else's video. Competitor research reads public titles and statistics only.
- **No invented facts.** Every factual claim in a title or description links to a source read in full. No fabricated statistics, no fake credibility lines, no placeholder links.
- **No clickbait.** No "YOU WON'T BELIEVE", no "The Truth About X (Shocking Results)", no power-word stuffing. The title promises only what the video delivers.
- **Instagram and Facebook are excluded.** Never route to them, never suggest connecting them.

## Examples

**Example 1 — one ShopExample video to YouTube and TikTok.** Input: "Publish the ShopExample 10-minute delivery video on YouTube and TikTok." Prepare validates `video.mp4` (43.8 s, 1280×720) and writes two metadata packages: YouTube (title ≤100 chars, full description with chapters, 8 tags) and TikTok (short caption, 2 hashtags, vertical note). Schedule plans YouTube for 2026-11-20 18:00 Dhaka and TikTok for 2026-11-21 18:00 Dhaka, both past the 2-hour minimum lead. Approve presents each package separately and records APPROVED with hashes. Publish: YouTube stops at `not connected` (no YouTube connection here) and TikTok stops at `not connected` (no TikTok connector here) — nothing is uploaded, and the report says so plainly. When the user connects a platform later, only that platform's leg re-runs.

**Example 2 — user adds a platform mid-run.** Input: "Also put it on Bilibili." Prepare adds a Bilibili package (title and description adapted, no tags the platform does not take), Schedule adds its slot, Approve presents it separately. Bilibili has no connection here either, so it also stops at `not connected` with its exact unblock step. The YouTube and TikTok legs are untouched.

**Example 3 — user names an excluded platform.** Input: "Post it on Instagram too." The skill refuses the Instagram destination, names the exclusion ("Instagram is excluded — the user does not want it connected"), and continues with YouTube and TikTok. It never suggests connecting Instagram.

## What this skill is not

- It does not make videos — research, script, production, and packaging belong to youtube-automation and the video skills.
- It does not connect any platform account itself — the user connects each platform; the skill only names the exact steps and checks the connection.
- It does not post to Instagram or Facebook, ever.
- It does not run on a schedule by itself — a recurring run needs a cron the user approves, and every video in it still passes the phase-3 approval gate.
- It does not promise views, followers, or monetization — it promises a verified publish, and reports real receipts only.

## Communicating with the user

Explain in plain language, in the user's language (Bengali for the user). Report one video at a time, one platform at a time: what is ready for approval, what is live (with the link), what is scheduled (with the time and timezone), and what stopped at `not connected` (with the exact unblock step). Never claim a video is live without the receipt. Never present an estimate as a measured number.
