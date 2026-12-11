---
name: youtube-automation
description: "Use when the user wants to run a YouTube channel end to end — research video topics, write retention-engineered scripts, produce videos, package thumbnails and metadata, review and approve, publish and schedule, and learn from analytics — or asks for YouTube automation, a faceless channel, an automated video pipeline, or 'make videos for my channel'. Triggers on 'plan my next video', 'script a video about', 'upload to YouTube', 'grow my channel', 'turn this topic into a video', 'what should I post next'. Do NOT use for downloading or re-uploading someone else's video, for a single video edit with no channel workflow around it (use claude-code-video-toolkit), for a one-off transcript (use video-transcript-downloader), or for posting to Instagram, Facebook, or TikTok (use social-publishing for those)."
---

# YouTube Automation (Muse)

Run a YouTube channel end to end: research, script, produce, package, review, publish, learn. One phase at a time, one dedicated agent per phase, with a real human approval gate before anything goes public.

This is a Muse-native rebuild of darkzOGx/youtube-automation-agent v2.11.0 (read in full 2026-11-16: 105 files, ~26,000 lines of code). The original is a self-hosted Node server with 7 agents and a dashboard. This version keeps its 7-stage pipeline and rebuilds it as an orchestrator over the 19 channel skills the user already owns — it adds only what is missing: YouTube-specific research, retention-engineered scripting, metadata and SEO packages, upload and scheduling through the YouTube Data API, and the learn-from-analytics loop.

## What this version fixes in the original

The original's README promises "you approve before anything is published", but its agent and scheduler code contains no explicit human-approval check: once a real MP4 exists, the daily flow auto-publishes it, and a single settings flag (`approval_required`) switches the whole gate off. This version makes approval a real human step in phase 5, and phase 6 cannot run without an APPROVED record plus the user's explicit go-ahead for that exact video. Other fixes: a YouTube quota budget (the original had none and silently degraded on quota exhaustion), no fabricated credibility lines or clickbait in template fallbacks, no placeholder links in descriptions, and credentials are never stored by the skill — the user connects his own Google account himself (see `references/connection.md`).

## The loop

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Research | `skills/research/SKILL.md` | Ranked topic brief with evidence, competitor scan, cadence |
| 2. Script | `skills/script/SKILL.md` | Retention-engineered script with a sourced claims ledger |
| 3. Produce | `skills/produce/SKILL.md` | Narration, visuals, assembled MP4, captions |
| 4. Package | `skills/package/SKILL.md` | Thumbnail, title, description, tags, chapters, SEO score |
| 5. Review | `skills/review/SKILL.md` | Quality checks, fact check, rights confirmation, approval gate |
| 6. Publish | `skills/publish/SKILL.md` | Upload and schedule through the YouTube Data API, quota-checked |
| 7. Learn | `skills/learn/SKILL.md` | Analytics, retention curves, experiments, approved-only lessons |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files on disk before the next phase starts. A run record lives at `~/workspace/youtube-automation-build/runs/<slug>-<YYYY-MM-DD>/` with one folder per video: `brief.md`, `script.md`, `claims.md`, `video.mp4`, `metadata.json`, `review.md`, `receipt.md`, `learn.md`.

## Rules that never bend

- **Nothing publishes without the user's explicit approval of the exact video plus the exact title, description, tags, and thumbnail for that run.** No auto-publish, no schedule without approval, no approval flag that can be switched off.
- **No connection, no upload, no analytics read.** Muse has no YouTube connector. Until the user connects his own Google account (OAuth, `references/connection.md`), phases 6–7 stop at a `not connected` gate with the exact unblock step. Never fake an upload, a view count, or an analytics read.
- **No invented facts.** Every factual claim in a script links to a source read in full. No fabricated statistics, no fake credibility lines ("I spent months researching this"), no placeholder links (`[Related Video 1]`, `[Your Channel URL]`).
- **No clickbait.** No "YOU WON'T BELIEVE", no "The Truth About X (Shocking Results)", no power-word stuffing. The title promises only what the video delivers.
- **Private by default.** Every upload starts private; the user chooses public or unlisted at approval time.
- **Synthetic media is disclosed.** AI-generated narration, visuals, or voice are recorded in the run record and declared in the upload metadata (`containsSyntheticMedia`).
- **Quota is budgeted before any call.** YouTube Data API v3 gives 10,000 units per day; an upload costs 1,600, a search costs 100, a list costs 1. Run `scripts/quota_check.py` before phases 6–7 and stop when the day's budget is gone.
- **Simulated is never publishable.** A placeholder, a slideshow stand-in, or a missing narration marks the video `simulated`, and simulated videos cannot pass review.
- **No re-uploads.** Never download, re-cut, or re-upload someone else's video. Competitor research reads public titles and statistics only.

## Examples

**Example 1 — one ShopExample video, end to end.** Input: "Make a video about ShopExample's 10-minute delivery in example-city." Research returns a brief (angle: quick vs express tiers, evidence: launch-cluster plan, competitor: Foodi 15-minute claim). Script returns a 6-minute script with a claims ledger (Tk 71 income/order, Tk 49 contribution — both sourced from the Claude import). Produce returns `video.mp4` with Bengali narration and captions. Package returns a thumbnail plus a metadata package (title ≤100 chars, tags ≤500 chars). Review returns APPROVED with the user's go-ahead. Publish stops at the `not connected` gate until the user connects YouTube, then uploads private with a receipt. Learn reads 24-hour analytics after publication and proposes one lesson for approval.

**Example 2 — Shorts from a published video.** Input: "Cut 3 Shorts from the ShopExample video." Produce reuses the approved long-form media (no new generation credits), Package writes 3 vertical metadata packages, Review approves each Short separately, Publish schedules them one per day. A Short is never cut from an unapproved video.

## What this skill is not

- It does not download, copy, or re-upload other creators' videos — that is out of scope by policy, not by tooling.
- It does not replace the 19 channel skills it orchestrates — research, writing, video production, design, publishing flow, and analytics each belong to the skill that owns them; this skill is the pipeline that runs them in order.
- It does not connect a YouTube account itself — the user connects his own Google account; the skill only names the exact steps and checks the connection.
- It does not run on a schedule by itself — a recurring run needs a cron the user approves, and every video in it still passes the phase-5 approval gate.
- It does not promise views, subscribers, or monetization — it promises a verified pipeline, and reports real analytics only.

## Communicating with the user

Explain in plain language, in the user's language (Bengali for the user). Report one video at a time: what was made, what is waiting for approval, what was published (with the YouTube link), and what the analytics actually say. Never claim a video is live without the upload receipt. Never present an estimate as a measured number.
