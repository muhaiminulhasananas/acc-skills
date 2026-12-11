---
name: video-transcript-downloader
description: "Download a video transcript (also called youtube-transcript) and, where permitted, the video, audio or subtitles from YouTube and other video sites for study use — official captions first, yt-dlp fallback. Use when the user asks for a video's transcript, subtitles, captions, or a study-ready text of a lecture, tutorial or their own video. Do NOT use for re-uploading, sharing or redistributing someone else's video, or for bypassing DRM, paywalls or login walls."
---

# Video Transcript Downloader (Muse)

Turn a video link into a clean, trustworthy transcript — and, only when the user asks for it, the video, audio, or subtitle file itself. Built from the GitHub original `steipete/agent-scripts` skill `video-transcript-downloader` (read in full 2026-11-16: `SKILL.md`, `scripts/vtd.js`, `scripts/html-entities.js`, `scripts/vtd.test.mjs`, `package.json`) and rebuilt Muse-native: the original is a single flat Node CLI with no scope guardrail, no language fallback, no verification, and macOS/Homebrew paths. This version adds a scope/ToS gate, a fetch ladder with verification, cleaning with a no-invention rule, and study-ready delivery in the user's language.

## Scope guardrail — read first, never skip

This skill is for **the user's own content and study material only**.

- **Allowed:** the user's own uploaded videos; lectures, tutorials, and study material the user is learning from, for private study; captions/subtitles the platform itself publishes.
- **Not allowed:** downloading to re-upload, share, or redistribute someone else's video or transcript; bypassing DRM, paywalls, age gates, or login walls; bulk-harvesting a channel; anything the user asks to pass off as their own work.
- **If the request is unclear** (e.g. "download this channel's videos"), ask one question: is this your own content, or study material for private use? Do not proceed until the answer is one of those two. If the answer is redistribution, re-upload, or resale — refuse that part plainly and offer the allowed alternative (a transcript for private study, or a summary with a link to the original).
- **Never use credentials, logins, or cookies** to fetch anything. If a video needs a login, stop and say so.
- **Warn once, briefly:** downloading a video may breach the site's terms of service and, for copyrighted material, copyright law — even for private use, the risk is the user's. Prefer the platform's own captions/transcript feature whenever it exists.
- **No redistribution, ever.** Transcripts and files produced here stay in the user's workspace for their private study. Never email, post, or send them to anyone else without the user's explicit instruction — and even then, only their own content.

## When to use

- The user asks for a video's transcript, captions, or subtitles ("get me the transcript of this YouTube video", "youtube-transcript").
- The user wants a lecture/tutorial as text to study from, search, or summarise.
- The user wants the audio (to listen offline) or the video file of their own upload.
- The user pastes a video URL and asks what it says.

## When NOT to use

- A single quick fact about a video — use `browser.search` / `browser.open` directly.
- Any request to re-upload, share, sell, or mass-download someone else's videos.
- A video behind a login, paywall, or DRM — stop and say so; do not work around it.

## Routes — pick one before fetching

| Route | When | What happens |
|---|---|---|
| **A — in-VM fetch** | Default when the VM block is not already known | Scope → fetch ladder (official captions → transcript API → yt-dlp subs) → clean → deliver |
| **B — live browser / own machine** | The VM block is already known, or the probe fails with the block signature | No ladder. The agent hands over the Route B package: live-browser transcript-panel steps, own-machine commands, and paste-back instructions — and writes a browser brief when a live-browser proof is wanted |
| **C — paste-back** | The user pasted transcript text from the browser panel or their own machine | The pasted text is saved verbatim, cleaned by the normal clean phase, and delivered with its source marked `pasted_by_user` — never as a fetched transcript |

Route B exists because live YouTube traffic is blocked from this VM (verified 2026-11-16 on three videos): it is the route that actually gets the user his captions, not a footnote to a failure. A text fetch (`browser.open`) of a YouTube watch page is **not** Route B — it returns only the title and description, no transcript text (verified 2026-11-16 on S2OWFiJ3Ybc).

## Effort tiers — scale to the request

| Tier | When | What runs |
|---|---|---|
| transcript | The default: user wants the words | scope → fetch (captions ladder) → clean → deliver |
| media | User also wants audio/video/subtitle files | transcript tier + one yt-dlp download per requested file type |
| playlist | User names a playlist or several videos explicitly | transcript or media tier per video, max 10 videos by default; above 10, ask first |

Never run the media tier when only a transcript was asked. Never run the playlist tier on a single-video request.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files on disk before the next phase starts. Do not poll for results; results arrive as handoffs.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope | `skills/scope/SKILL.md` | Eligibility gate, what to fetch (transcript / audio / video / subs), language, output shape, budget, **route (A / B / C)** |
| 2. Fetch | `skills/fetch/SKILL.md` | Pre-flight probe, fetch ladder (official captions → transcript API → yt-dlp subtitles → yt-dlp media) **or Route B package**, temp-file hygiene, stop conditions |
| 3. Clean | `skills/clean/SKILL.md` | SRT/VTT/JSON/**pasted .txt** → clean paragraph or timestamped text, dedup, entity decode, verification gate — never invent text |
| 4. Deliver | `skills/deliver/SKILL.md` | Save to workspace, study notes/summary in the user's language, **Route B how-to-fetch (browser steps + paste-back) when blocked**, return schema, what was not fetched |

## Budgets and stop conditions (never bend)

- **1 video per request** unless the user explicitly names a playlist or several videos. Playlist default cap: **10 videos**; ask before more.
- **Fetch ladder: at most 2 attempts per rung**, then move to the next rung. Never retry the same failing command endlessly.
- **Languages:** try the requested language first, then the video's original language, then English — at most 3 language attempts. Report which language the transcript is actually in.
- **Stop and report (do not fake it):** no captions/subtitles exist; the video is private, deleted, age-gated, or login-walled; the tool reports an error twice; the transcript comes back empty after cleaning. An empty result is a result — report it, never invent transcript text.
- **Do not re-prove a known block.** Once the VM block signature has been seen in a session, the fetch phase runs one probe per video and goes Route B on a probe failure — no second rung, no repeated failing calls.
- **Honest VM limits (verified 2026-11-16, three videos):** `yt-dlp` is NOT preinstalled in this VM and `youtube-transcript-api` is NOT installed; `ffmpeg` IS present (`/usr/bin/ffmpeg`). Both Python tools install cleanly via pip (yt-dlp 2026.10.26 verified), but **live YouTube traffic from this VM is blocked** — yt-dlp fails with `SSL: CERTIFICATE_VERIFY_FAILED` (self-signed certificate in chain) and the transcript API fails with a proxy disconnect. If a fetch fails that way here, say so plainly, do NOT claim a transcript was fetched, and hand the user the Route B package from `references/setup.md` (live-browser panel steps + own-machine commands + paste-back), where the fetch normally works. Never present a transcript that was not actually fetched and read. `/tmp` here is a 512 MB tmpfs and can fill up (verified 2026-11-16: venv install failed with `No space left on device`); if it does, use the workspace-venv fallback in `references/setup.md` — never delete other files to make room.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, in order.
- `muse.exec` — tool checks (`yt-dlp --version`, `ffmpeg -version`), pip installs into a venv, yt-dlp / transcript-API commands, the bundled cleaner script. Never run a download command with a URL the scope phase has not cleared.
- `muse.read` / `muse.write` — read fetched subtitle files, write the cleaned transcript and study notes under `~/workspace/`.
- `browser.open` — read a video page's title/description to confirm the video exists and matches the request. A page fetch returns no transcript text and never replaces a fetched transcript; the live-browser transcript panel (Route B) is a different thing and needs an agent with live-browser access.
- Artifact tools — deliver the transcript as a document only when the user asked for a file.

## Worked examples

**Example 1 — transcript for study.** User (in Bengali): "এই chemistry lecture-টার transcript দাও" + a YouTube link. Scope clears it as study material, language: English captions (lecture is in English), output: clean paragraph + Bengali summary. Fetch tries the transcript API, falls back to yt-dlp subtitles. Clean verifies segment count and duration look sane. Deliver saves `~/workspace/transcripts/<video-id>.md` and gives a Bengali summary with timestamps for the key sections — the transcript itself stays in English.

**Example 2 — own video, audio only.** User: "my own YouTube upload, download the audio only". Scope confirms it is the user's own content. Fetch skips the transcript ladder, runs yt-dlp audio extraction (ffmpeg is present). Deliver returns the MP3 path in the workspace.

**Example 3 — blocked.** User asks for a whole channel's videos to re-upload. Scope refuses the redistribution part, offers a private-study transcript of one video instead, and waits for the user to choose.

**Example 4 — blocked in the VM, Route B.** User (in Bengali) asks for the transcript of an HSC qualitative-chemistry lecture. Scope clears it as private study and plans Route B, because the VM block is already known. Fetch runs one probe, sees the `SSL: CERTIFICATE_VERIFY_FAILED` signature, stops the ladder, and returns `blocked_by_vm_proxy: true`. Deliver writes `<video-id>-how-to-fetch.md` with the exact error, the own-machine commands, the live-browser panel steps (`...more` → **Show transcript**), and the paste-back instruction. The user copies the visible transcript from the panel and pastes it back; the agent saves it verbatim to `pasted.txt`, runs the cleaner, and delivers the transcript with `via browser_panel_paste` in its header. No transcript text is ever invented at any step.

## Rules that never bend

- Scope gate first. No fetch runs before scope clears the request.
- Prefer official captions / the platform's own transcript over scraping. yt-dlp subtitles are the fallback, not the first try.
- Never invent transcript text. Every line delivered must come from a fetched caption file or API response that was read from disk. If cleaning empties the text, the run fails — say so.
- Temp files live under `/tmp` and are deleted after the run. Final transcripts and media live under `~/workspace/transcripts/` (or the output dir the user named) — never in `/tmp` as the deliverable.
- No secrets, tokens, logins, or cookies in any command, file, or chat message, ever.
- Report what was not fetched. Every delivery ends with the source URL, the language actually fetched, the method that worked, and what was skipped or failed.
