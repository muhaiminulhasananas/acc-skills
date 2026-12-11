---
name: youtube-agent-skill
description: "Use when the user wants the creator's craft for a YouTube video — write a script with scored hooks, test titles and thumbnail text as one pairing, tighten a recording from its transcript, read a retention export to find where viewers leave, cut Shorts from a long video, reply to comments, plan a week of uploads, research what is working in the niche, or audit a channel and name the one fix that matters. Triggers on 'write my video script', 'give me hooks', 'title ideas', 'my CTR is bad', 'why do people stop watching', 'cut this into Shorts', 'reply to my comments', 'plan my week', 'what is working in my niche', 'audit my channel'. Do NOT use for running a channel end to end or uploading anything (use youtube-automation, which calls this skill for the craft phases), for downloading or re-uploading someone else's video, for a single video edit with no transcript (use claude-code-video-toolkit), or for posting to Instagram, Facebook, or TikTok."
---

# YouTube Agent Skill (Muse)

The creator's craft layer for YouTube: scripts, hooks, titles, editing notes, retention, Shorts, comments, planning. It writes. The user publishes. Nothing in this skill uploads, posts, schedules, or touches a YouTube account.

This is a Muse-native rebuild of Jakeschincariol/youtube-agent-skill v1.0.0 (read in full 2026-11-16: 11 skills, 6 Python tools, 21 hook formulas, MIT licence). The original is eleven Claude Code skills with slash commands (`/yt-script`, `/yt-package`, …) and a `~/.claude/youtube/voice.md` file. This version keeps the craft, consolidates the eleven skills into six phases, replaces the Claude Code paths with Muse paths, and fixes two defects found in the original's tools (see `improvements.md`).

## The loop

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Script | `skills/script/SKILL.md` | Five hooks off 21 formulas, scored with `scripts/hookscore.py`, then the spoken script with retention beats marked |
| 2. Package | `skills/package/SKILL.md` | Title and thumbnail linted as one pairing (`scripts/title.py`), description and tags, chapters (`scripts/chapters.py`) |
| 3. Edit | `skills/edit/SKILL.md` | Edit decision list from a transcript (`scripts/deadair.py`) and retention diagnosis from a Studio export (`scripts/retention.py`) |
| 4. Shorts | `skills/shorts/SKILL.md` | Shorts hiding inside a long video, each with a new first line scored by `scripts/hookscore.py` |
| 5. Engage | `skills/engage/SKILL.md` | Comments triaged into four piles, replies in the creator's voice, one pin |
| 6. Plan | `skills/plan/SKILL.md` | A week that fits the hours available, niche research ranked by own-channel multiple (`scripts/swipe.py`), channel audit ending in one fix |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in the order the task needs, not in a fixed sequence — a title-only task runs phase 2 alone, a script task runs phase 1 and hands its output to phase 2. A phase's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Voice profile

Every phase reads the creator's voice profile first. The profile lives at `~/workspace/youtube-agent-skill/voice.md` (template: `references/voice.md`). If it does not exist, the first phase asks for three of the user's own videos, reads or transcribes them, infers the voice, and writes the file. A script in the wrong voice is worse than no script, because the creator has to read it out loud. The profile records: who the creator talks to, how they talk, words they never use, words they do use, what they will not claim, and their format.

## Rules that never bend

- **Nothing publishes.** This skill has no upload phase, no publish step, no account connection, and no API call. Every run ends in a block the user copies, and the last line of every run is the question: ship it, or change it? Hand-off to youtube-automation (phases 5–6) is the only path to publishing, and that path has its own approval gate.
- **No invented numbers.** Every factual claim in a script, title, or description links to a source read in full. A figure with no source is cut or the line is written without it. No fake credibility lines ("I spent months researching this"), no fabricated statistics, no placeholder links.
- **No clickbait.** A title or hook promises only what the video delivers. A hook that misrepresents the video is rejected even when it scores high. Two all-caps words is the ceiling before a title reads as spam.
- **Scores are guides, not predictions.** `hookscore.py` was calibrated on 74 real short-form hooks and separates deliberately bad hooks from real ones well; it separates one creator's hits from their own misses barely at all. A low score is a reason to look again; a high score is not a promise of views. The same holds for the title score and the swipe multiple: the formula line is a judgement about the words on screen, not a claim about why a video worked.
- **Bengali scripts score by hand.** The hook scorer's patterns are English. For a Bengali hook, apply the five properties by hand (specificity, address, stakes, curiosity, brevity) and record the verdict with the reason for each property. Never report an English-pattern score for a Bengali line as if it measured the Bengali.
- **Read, do not scrape.** Niche research reads public listings only — a public page, a manual list, or `yt-dlp --flat-playlist -J` against a channel URL. Never a logged-in session, never the user's credentials.
- **Tags barely matter.** Tags are a weak signal. Use them for disambiguation (spellings, tool names, abbreviations people type) and stop at fifteen. Stuffing unrelated tags breaks YouTube's terms.
- **No re-uploads.** Never download, re-cut, or re-upload someone else's video. Competitor research reads public titles and statistics only.

## Composition

- youtube-automation owns the end-to-end pipeline (research → script → produce → package → review → publish → learn) and calls this skill for the craft phases: phase 1 (script) for its script phase, phase 2 (package) for its package phase, phase 4 (shorts) for Shorts, phase 6 (plan) for its research input.
- writing-skills owns draft structure and the review checklist; humanizer owns removing AI tells from a draft without changing any claim; content-research-writer owns citation discipline (every claim traced to a source read in full).
- claude-code-video-toolkit owns cutting media; this skill only writes the edit decision list — it never touches a media file.
- video-transcript-downloader owns fetching a transcript; this skill consumes the transcript file it returns.

## Examples

**Example 1 — a ShopExample video script.** Input: "Write a script about ShopExample's 10-minute delivery in example-city, Bengali, 60 seconds." Phase 1 returns five hooks off the 21 formulas, scores the English-pattern hooks with `hookscore.py` and scores the Bengali hooks by hand against the five properties, keeps the top two with their panels, then writes the script beat by beat with `[ON SCREEN: ...]` on every beat and a runtime estimate at 150 words per minute. Phase 2 returns ten titles run through `title.py`, the top three with their scores and the specific issue on each, plus a thumbnail brief (expression, framing, three words, background contrast at feed size). The run ends with: ship it, or change it?

**Example 2 — why viewers leave.** Input: a Studio retention CSV plus the transcript, "why do people stop watching". Phase 3 runs `scripts/retention.py`, names the single biggest leak (hook leak, one cliff, or slide) and one change for it, prints what was being said at each cliff, and sends the user to phase 2 when the hook leak is healthy and the slide is flat — that is a packaging problem, not a pacing problem.

**Example 3 — a week that fits.** Input: "I have 6 hours this week, plan my uploads." Phase 6 asks what is already half-made, returns one anchor, one cheap video built from something that exists, and three Shorts cut from the anchor, as a table (day, format, working title, the one sentence it promises, what already exists for it), with the honest line at the bottom: how many hours this costs and what to drop first when the week goes wrong.

## What this skill is not

- It does not upload, schedule, or publish — that is youtube-automation phases 5–6, behind a human approval gate.
- It does not replace the writing and video skills it composes with — drafting, humanizing, citation discipline, and media cutting each belong to the skill that owns them.
- It does not promise views, subscribers, or monetization — it promises a verified craft process, and reports real numbers only from files the user supplies.
- It does not run on a schedule by itself — a recurring run needs a cron the user approves, and every output still ends at the ship-it-or-change-it question.

## Communicating with the user

Explain in plain language, in the user's language (Bengali for the user). Report one video at a time: what was written, what the scores actually mean, what to change, and the ship-it-or-change-it question. Never present a heuristic score as a measured result. Never claim a video is live — this skill never makes one live.
