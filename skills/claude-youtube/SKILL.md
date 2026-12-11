---
name: claude-youtube
description: "Use when the user wants a YouTube growth consultant — audit a channel, interpret analytics, research competitors, generate ranked video ideas, plan channel strategy and a content calendar, review or build an SEO metadata package, brief thumbnails and hooks, plan Shorts and cross-platform repurposing, or plan monetization. Triggers on 'audit my channel', 'why are my views dropping', 'youtube seo', 'video ideas', 'content calendar', 'channel strategy', 'thumbnail brief', 'monetize my channel', 'competitor analysis', 'youtube analytics', 'repurpose my video', 'shorts strategy', 'title and description for my video'. Do NOT use for producing a video, writing a full script, or uploading anything (use youtube-automation for the end-to-end pipeline, youtube-agent-skill for the writing craft), for downloading or re-uploading someone else's video, or for posting to Instagram, Facebook, or TikTok."
---

# Claude YouTube (Muse)

The YouTube growth consultant: it advises, audits, and plans — grounded in the channel's real data and in sourced benchmarks. It does not produce video, does not write full scripts, and does not upload anything.

This is a Muse-native rebuild of AgriciDaniel/claude-youtube (GitHub, 776 stars, beta), read in full 2026-11-16: 57 files, 14 sub-skills, 9 reference guides, 9 channel templates, 6 Python execution scripts. The original is a Claude Code skill with slash commands (`/youtube audit`), a DataForSEO MCP integration, a NanoBanana MCP thumbnail generator, and YouTube API scripts that read an API key from the environment. This version keeps the consultant job and rebuilds it for Muse: the 14 commands consolidate into 6 phases, the Claude Code tools are replaced with Muse's real tools (`muse.skill_search`, `browser.search`, `muse.exec`, `muse.read`), the paid MCPs are replaced with public-source research, and the API scripts are replaced with a data gate — no YouTube connector exists here, so every phase that needs channel data works from data the user supplies or from public sources, and stops at a clear `not connected / no data` gate instead of inventing numbers.

## What this version fixes in the original

- **No invented channel numbers.** The original's scripts fetch live channel data with an API key; without one it falls back to asking the user. This version makes the gate explicit in every phase: if the data is not supplied and not public, the output says `[data unavailable]` and lists exactly what to supply. A benchmark with no source in `references/benchmarks.md` is labelled `[estimate]`, never presented as a measured fact.
- **No paid-tool dependency.** DataForSEO (paid per call) and NanoBanana (paid image generation) are optional in the original and silently absent in most installs. This version uses `browser.search` and public channel pages for competitor and keyword research, and writes thumbnail briefs a designer or the media pipeline can execute — it never pretends a paid tool ran.
- **No credential handling.** The original reads `YOUTUBE_API_KEY` from the environment and OAuth tokens from `~/.claude/`. This version stores no key and asks for no token: the user connects his own Google account himself if he ever wants live analytics, and the skill works without it.
- **No clickbait, no misleading metadata.** The original's title formulas include shock patterns with no honesty check. This version runs every title, hook, and thumbnail brief through the originality and honesty rules in `references/policy.md`: the title promises only what the video delivers, and YouTube's misleading-metadata suppression (Gemini compares content against title and thumbnail) is treated as a hard constraint, not a footnote.
- **14 commands become 6 phases.** The original's 14 sub-skills overlap heavily (seo vs metadata, script vs hook, strategy vs calendar, analyze vs audit). This version merges each overlapping pair into one phase with one owner, so a request has exactly one place to go.

## The loop

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Audit | `skills/audit/SKILL.md` | Channel health audit (SEO, performance, content, monetization) plus analytics interpretation from supplied data |
| 2. Research | `skills/research/SKILL.md` | Competitor gap analysis plus 10 ranked, data-grounded video ideas |
| 3. Strategy | `skills/strategy/SKILL.md` | Positioning, content pillars, 90-day plan, monthly content calendar |
| 4. Package | `skills/package/SKILL.md` | SEO metadata package (titles, description, tags, chapters, hashtags), thumbnail brief, hook review |
| 5. Shorts | `skills/shorts/SKILL.md` | Shorts optimization package plus cross-platform repurposing plan |
| 6. Monetize | `skills/monetize/SKILL.md` | Monetization plan across 7 revenue streams, rate card, 90-day activation plan |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in the order the task needs, not in a fixed sequence — an audit-only task runs phase 1 alone, a "plan and package my next video" task runs phases 2 → 4 in sequence, passing each output forward. A phase's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Context-gathering protocol

Before any phase runs, collect these three inputs. Ask when a value is missing; do not guess it:

1. **Channel niche/topic** — specific, not "tech" but "budget Android phone reviews in Dhaka".
2. **Channel size tier** — New (<1K subscribers), Growing (1K–10K), Established (10K–100K), Authority (100K+).
3. **Primary goal** — Growth, Monetization, Brand authority, or Audience engagement.

For audit, research, and monetize phases, also collect the channel URL or @handle and, for audit, the analytics data itself (Studio screenshots, CSV export, or described metrics).

## Channel type detection

Classify the channel into one of the 9 types in `references/channel-types.md` (education, entertainment, tutorial, vlog, review, commentary, niche authority, personal brand, shorts-first) from the niche and content description. Load the matching row for niche-specific benchmarks and cadence. A channel that fits two types takes the type that matches its best-performing format, and the report names the second type as the secondary.

## Data gate — read first, never skip

Muse has no YouTube connector here. Every phase obeys this gate:

1. **Supplied data first.** Analytics, Studio exports, and screenshots the user provides are the primary source. Quote the numbers exactly as supplied.
2. **Public data second.** Public channel pages, public video pages, and `browser.search` results are usable for competitor research and keyword context. Record the source URL and the date read for every public number.
3. **No data, no number.** When neither source covers a metric, write `[data unavailable]` and name the exact input that unblocks it (for example: "paste the last-28-days Studio screenshot or CSV"). Never estimate a channel metric and present it as measured.
4. **Benchmarks cite their source.** Every benchmark comes from `references/benchmarks.md` with its source named. A figure with no source in that file is labelled `[estimate]` with the reasoning shown.

## Rules that never bend

- **Advise only — never publish, upload, schedule, or change anything on a channel.** Every recommendation that would change something on the channel is presented for the user's decision, never applied by the skill. The only path to publishing is youtube-automation phases 5–6, behind its own approval gate.
- **No invented facts.** Every factual claim in an audit, idea brief, or script note links to a source read in full. No fabricated statistics, no fake credibility lines, no placeholder links in descriptions.
- **No clickbait.** No title or hook promises what the video does not deliver. A hook that misrepresents the video is rejected even when it would raise CTR. Two all-caps words is the ceiling before a title reads as spam.
- **No re-uploads.** Never download, re-cut, or re-upload someone else's video. Competitor research reads public titles, descriptions, and statistics only. Transcripts come from video-transcript-downloader, which owns the fetch.
- **Originality checks are mandatory.** Every idea and title is checked against the competitor titles found in phase 2. An idea that copies a competitor's title or angle is rewritten with a stated differentiation angle, or dropped with the reason recorded.
- **Projections are labelled.** Growth and revenue projections are marked `[projection]`, built from the channel's own current trajectory plus benchmark improvement rates, and kept conservative. A projection is never stated as a promise of views, subscribers, or money.
- **Bengali-first for the user.** Deliverables for the user are in Bengali script (titles keep their English keywords where the search term is English). Hook and title scoring that depends on English patterns is done by hand for Bengali lines, property by property, never by running an English-pattern scorer on Bengali text.

## Composition

- **youtube-automation** owns the end-to-end pipeline (research → script → produce → package → review → publish → learn). It calls this skill for the advisory layer: phase 1 (audit) before planning a video, phase 2 (research) for its research input, phase 4 (package) for its package input, phase 6 (monetize) for its learn input. This skill never calls the pipeline's produce or publish phases.
- **youtube-agent-skill** owns the writing craft: full scripts, hook scoring, title/thumbnail pairing, edit decision lists, retention diagnosis, comment replies. This skill advises on scripts, hooks, and packages (review, grade, brief) and hands the writing itself to youtube-agent-skill.
- **competitor-ads-extractor** owns competitor advertising (public ad libraries). This skill owns competitor YouTube content; when a competitor's ad angle matters, it reads the extractor's output instead of duplicating the work.
- **video-transcript-downloader** owns fetching transcripts. This skill consumes the transcript file it returns for competitor and retention analysis.
- **content-research-writer** owns citation discipline (every claim traced to a source read in full). This skill applies the same discipline to every audit and idea brief.
- **deep-research** owns multi-source research with verification. Phase 2 uses it when a competitor or keyword question needs more than a single search pass.

## Examples

**Example 1 — audit a new channel concept.** Input: "Audit the ShopExample YouTube channel idea." Phase 1 runs with no channel data: it records `[data unavailable]` for every channel metric, audits the concept against the launch plan (example-city cluster, quick vs express tiers, Tk 71 income/order, Tk 49 contribution — all sourced from the Claude import), and returns a pre-launch scorecard plus the exact data to supply after the first 5 videos. No number is invented for a channel that does not exist yet.

**Example 2 — ideas from competitor gaps.** Input: "What should ShopExample post next?" Phase 2 researches public competitor channels (foodpanda Bangladesh, Foodi, Pathao Food) from public pages and search results, builds the keyword gap map, and returns 10 ranked ideas with a composite score, hook angle, thumbnail concept, and revenue tier — each idea traced to the gap or trend it came from. Phase 3 then turns the top ideas into a December calendar with publish dates.

**Example 3 — package review.** Input: "Is this title good: 'ধানমন্ডিতে ১০ মিনিটে ডেলিভারি — আসল খরচ কত?'" Phase 4 checks the title against the SEO rules (keyword in first 40 characters, ≤100 characters, no misleading claim), grades the draft description and tags, writes a thumbnail brief that adds information the title does not carry, and returns the corrected copy-paste package with the exact change and its reason. The user pastes it himself; the skill applies nothing.

## What this skill is not

- It does not produce video, audio, or thumbnails — that is youtube-automation (produce) and the media pipeline; this skill writes the brief.
- It does not write full scripts — that is youtube-agent-skill phase 1; this skill reviews a script outline against the retention rules and names the weak beats.
- It does not upload, schedule, or publish — that is youtube-automation phases 5–6, behind a human approval gate.
- It does not connect a YouTube account or read private analytics itself — the user supplies the data or connects his own Google account; the skill only names the exact steps.
- It does not promise views, subscribers, or monetization — it promises a sourced audit, a ranked plan, and a checked package, and reports real numbers only from data supplied or public sources read in full.
- It does not run on a schedule by itself — a recurring audit or calendar needs a cron the user approves, and every run still ends at the user's decision.

## Communicating with the user

Explain in plain language, in the user's language (Bengali for the user). Report one audit, one plan, or one package at a time: what was checked, what the data actually says, what is recommended, and what decision is waiting. Never claim a channel number without naming its source. Never present an estimate as a measured number.
