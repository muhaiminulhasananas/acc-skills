---
name: money-printer-turbo
description: "Use when the user wants one finished short video from a topic or keyword in a single run — script, matching footage, narration, subtitles, background music, and an HD render — or asks for MoneyPrinterTurbo, a topic-to-video short, or a faceless short. Triggers on 'make a short about', 'turn this topic into a video', 'one-command video'. Do NOT use for running a whole YouTube channel end to end (use youtube-automation), for a long-form or project-file video edit (use claude-code-video-toolkit), for code-driven Remotion video (use remotion-best-practices), for downloading someone else's video (use video-downloader, rights-checked only), or for publishing or uploading anything (publishing is always a separate approved step through youtube-automation or social-auto-upload)."
---

# Money Printer Turbo (Muse)

One topic in, one finished short video out: script, matching footage, narration, subtitles, background music, HD render. One run, one file, no channel workflow around it.

This is a Muse-native rebuild of harry0703/MoneyPrinterTurbo (143.8k stars, Python), read in full 2026-11-16: `app/` pipeline (43,744 lines), `cli.py`, `docs/skill/SKILL.md` + `mpt_agent.py`, `config.example.toml`, `README.md`. The original is a self-hosted app with a WebUI, an API server, and a CLI: an LLM writes the script and search terms, stock footage or paid AI video fills the timeline, Edge TTS narrates, subtitles come from TTS timestamps or local Whisper, music is picked or generated, and MoviePy + FFmpeg render the final MP4 — then an Upload-Post integration can auto-publish it to TikTok, Instagram, and YouTube Shorts. This version keeps the topic-to-finished-short pipeline and rebuilds it as an orchestrator over the video skills the user already owns. It adds only what is missing: the single-run factory itself — keyword-driven footage matching against narration length, subtitle burn-in, and music mixing in one pass.

## What this version fixes in the original

- **No auto-publish.** The original finishes a video and, when configured, uploads it to TikTok, Instagram, and YouTube Shorts through Upload-Post with no human step in between. This version produces a file only. Publishing is never part of a run: it happens through the youtube-automation or social-auto-upload approval gates, with the user's explicit go-ahead for that exact video. No flag switches the gate off.
- **No paid generation without a confirmed charge.** The original's paid video providers (Seedance, MiniMax H3, WaveSpeed, OFox, MuAPI, useapi, LoomLoom, Infistar, Jalapeno) create billable tasks per clip; its agent skill asks for a confirmation flag per provider. This version keeps that rule and extends it: no paid footage, voice, or music call runs without the user's explicit confirmation for that exact call and its stated cost.
- **No keys in the skill, no keys in chat.** The original stores every provider API key in plaintext `config.toml` and its agent helper asks the user for keys. This version never asks for a key in chat and never stores one: the user adds his own free stock key himself through the secure setup flow, and until he does, the skill runs on the free and local paths only (see Honest limits).
- **No bundled music with a rights warning.** The original ships songs in `resource/songs/` and its README says they came from YouTube videos and should be deleted if they infringe. This version never uses them. Music is the user's own file or a CC0/CC-BY track with its licence recorded in the run.
- **No invented facts.** The original's script prompt has no source check: an LLM can invent statistics and they reach the narration. This version keeps a claims ledger (phase 1) and a fact check (phase 5): a claim without a source is cut from the script.
- **No MoviePy dependency.** The original renders through MoviePy. This VM has FFmpeg 8.1 and no MoviePy runtime, so this version renders with FFmpeg alone: filter concat, `zoompan` Ken Burns for stills, the `subtitles` filter for burn-in, BT.709 colour tags, libx264 + AAC 192k.

## The loop

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Brief | `skills/brief/SKILL.md` | Topic → script, search terms, format, claims ledger |
| 2. Footage | `skills/footage/SKILL.md` | Rights gate, then footage matched to the script, coverage checked |
| 3. Audio | `skills/audio/SKILL.md` | Narration, background music, captions SRT |
| 4. Assemble | `skills/assemble/SKILL.md` | Slice, fit, transitions, subtitle burn-in, HD render, verify |
| 5. Review | `skills/review/SKILL.md` | Quality checks, fact check, rights confirmation, present for approval |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; phase 3 and phase 2 may overlap once the script exists, because narration duration sets the footage coverage target. A phase's "success" report is never evidence on its own — read the files it wrote, the check output, and the render report before the next phase starts. A run record lives at `~/workspace/money-printer-turbo-build/runs/<slug>-<YYYY-MM-DD>/` with one folder per video: `script.md`, `terms.md`, `claims.md`, `footage.md`, `narration.mp3`, `bgm.mp3`, `captions.srt`, `video.mp4`, `render.json`, `review.md`.

## Defaults

| Setting | Default | Why |
|---|---|---|
| Format | 9:16, 1080×1920, 30 fps | Shorts/Reels/TikTok vertical |
| Videos per run | 1 (max 3 when asked) | One factory run, one finished file |
| Clip length | max 5 s per clip | Matches the original's `video_clip_duration` |
| Footage coverage | narration duration + 0.1 s safety margin | FFmpeg frame rounding must never cut the last word |
| Minimum material size | 480 px on the short side (10 px tolerance) | The original's minimum; smaller clips are rejected, not upscaled into mush |
| Narration volume | 1.0 | Voice is the lead track |
| Music volume | 0.2 under narration, 3 s fade-out | The original's `bgm_volume` default; music never drowns the voice |
| Subtitles | sentence mode, bottom, white text, black stroke | Readable on any footage |
| Subtitle font | Noto Sans Bengali for Bengali, DejaVu Sans for Latin | Bengali letterforms must be drawn by a font that holds them (see the tofu lesson in the youtube-automation test notes) |
| Codec | libx264, AAC 192k, BT.709 colour tags | Plays everywhere, colours stay true on YouTube |

## Composition — what this skill uses, what it adds

- **youtube-automation** owns the channel pipeline (research, script, produce, package, review, publish, learn). This skill is the single-run factory that can serve as its produce engine for one short; it never takes over the channel workflow, the metadata package, or the publish step.
- **claude-code-video-toolkit** owns brief-to-MP4 production with Runway AI footage, audio-anchored timelines, and fixed budgets. This skill routes AI footage and voiceover budgets to it and does not re-teach them.
- **remotion-best-practices** owns code-driven Remotion composition. This skill never applies frame rules to an FFmpeg render.
- **hyperframes-cli** owns HTML-composition video. This skill never rebuilds it.
- **video-db-skills** owns server-side VideoDB search, transcription, and clipping. This skill never re-implements it.
- **video-downloader** owns the rights gate for fetching video: own content or openly licensed material only. This skill applies the same gate to every footage source before any download runs.
- **spoken-audio** owns narration files and voice notes; **generate_podcast** owns multi-voice narration.
- **writing-skills** owns the review checklist (claims traced, no banned patterns); **verification-before-completion** owns the verify-before-delivery discipline.

## Rules that never bend

- **A run produces a file, never a post.** No upload, no publish, no schedule, no share. Publishing is a separate task through youtube-automation or social-auto-upload, and it runs only after phase 5 records the user's approval of the exact video.
- **No footage before the rights gate passes.** Every clip is the user's own file, openly licensed with licence and source recorded per clip, or generated through a licensed route. A rights STOP is never routed around, on any machine, through any tool.
- **No invented facts.** Every factual claim in the script links to a source read in full. A claim without a source is cut, not narrated.
- **No clickbait.** No "YOU WON'T BELIEVE", no "The Truth About X (Shocking Results)", no power-word stuffing. The title promises only what the video delivers.
- **No paid call without a confirmed charge.** Paid footage, voice, or music needs the user's explicit confirmation for that exact call and its stated cost, before the call runs. A confirmation for one clip never covers the next.
- **No secrets in chat or in skill files, ever.** No API key, token, or password is asked for in chat, pasted in chat, or written into a run file. The user adds his own keys himself through the secure setup flow.
- **Audio anchors the timeline.** Footage coverage comes from the measured narration duration, never from an estimate. A clip that was not checked does not ship.
- **Text on screen is deterministic.** Names, prices, numbers, and captions go on with PIL or the FFmpeg `subtitles` filter using a font that holds the script's glyphs. AI-generated frames never carry text — Bengali letterforms included.
- **Never claim a render ran here.** Only a verified output file counts: non-empty, `ffprobe` duration and dimensions match the brief, and the checked frames were actually read. A command read is never a PASS.
- **Budgets are hard.** Max 3 footage searches per term, max 2 retries per failed stage, max 3 videos per run. When a budget is hit, stop and report — do not keep trying.

## Honest limits — read before promising a video

- **Stock footage needs keys the user has not set up.** Pexels, Pixabay, and Coverr are free, but each needs the user's own free API key. Until he adds one himself, phase 2 stops at a named `not connected` gate with the exact signup step, and the run continues on local files, openly licensed Commons/Openverse material, or Runway footage through claude-code-video-toolkit (credits + approval). A gate is never faked past.
- **Paid AI video generation is off by default.** Seedance, MiniMax H3, WaveSpeed, OFox, MuAPI, useapi, LoomLoom, Infistar, and Jalapeno all bill per clip and need the user's own key plus an explicit per-clip charge confirmation.
- **No MoviePy here.** The original's MoviePy-only effects (pop-spring subtitle animation, sub-pixel smooth zoom) have FFmpeg equivalents in this skill; the exact MoviePy look is not reproduced.
- **YouTube extraction is blocked in this VM for some fetches** (proven by video-downloader). Footage never comes from a YouTube rip, and a blocked fetch is reported as blocked, never worked around.
- **Fully automated faceless content risks demonetization and channel action.** Human review (phase 5) plus originality checks are mandatory: the script must add something of the user's own — his numbers, his angle, his voice — not a re-read of someone else's material.

## Examples

**Example 1 — one ShopExample short, end to end.** Input: "Make a short about ordering medicine on ShopExample." Brief returns a Bengali script (medicine is ShopExample's second category after fashion; shops in a 4–5 km radius; quick vs express tiers) with a claims ledger (every number sourced from the ShopExample plan). Footage returns openly licensed pharmacy and delivery clips from Wikimedia Commons with licences recorded, coverage 31.2 s against 30.8 s of narration. Audio returns Bengali narration plus a CC0 music bed ducked to 20% with a 3 s fade-out, and `captions.srt`. Assemble returns `video.mp4` (1080×1920, 30 fps, libx264 + AAC), verified with `ffprobe` and frame reads at 2 s, 15 s, and 28 s. Review returns 10/10 checks PASS and presents the video for approval. Nothing is published.

**Example 2 — HSC Chemistry explainer short.** Input: "Explain periodic trends in a 45-second video for my Chemistry exam." Brief writes the script in Bengali, every number checked against the source chapter. Footage uses the user's own diagrams (Ken Burns zoom on stills) because no stock clip teaches periodic trends better than his own chart. Audio narrates in Bengali first so scene durations come from the real audio. Assemble burns in deterministic Bengali subtitles with Noto Sans Bengali. Review checks that every spoken number matches the on-screen number before the file is handed over.

## What this skill is not

- It does not run a YouTube channel — research, metadata, publishing, scheduling, and analytics belong to youtube-automation.
- It does not replace claude-code-video-toolkit, remotion-best-practices, hyperframes-cli, or video-db-skills — it orchestrates them and adds only the topic-to-finished-short factory.
- It does not download, copy, or re-upload other creators' videos — that is out of scope by policy, not by tooling.
- It does not connect a stock, TTS, or AI-video account itself — the user connects his own accounts; the skill only names the exact steps and checks the connection.
- It does not run on a schedule by itself — a recurring run needs a cron the user approves, and every video in it still passes the phase-5 review.
- It does not promise views, subscribers, or monetization — it promises a verified file, and reports real measurements only.

## Communicating with the user

Explain in plain language, in the user's language (Bengali for the user). Report one video at a time: what was made, what is waiting for approval, and what stopped at a gate with the exact unblock step. Never claim a video is live without an upload receipt from the publishing skill. Never present an estimate as a measured number.
