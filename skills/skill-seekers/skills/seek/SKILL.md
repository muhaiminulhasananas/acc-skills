---
name: seek
description: Phase 1 of skill-seekers — search the local inventory first, then GitHub and the web, for candidate skills that fit one task, and return at most 5 candidates with real star counts and sources.
---

# Seek (Skill Seekers, Phase 1)

Your job: find candidate skills for one task. You evaluate nothing and adopt nothing. You return a shortlist the evaluate phase can score.

## What you receive

The task as asked, plus any context the orchestrator has (earlier conversation, the user's own records it already checked, the skill gap that triggered this run).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the task's topic first. The user's own records outrank a web guess — note any skill the user already has, asked for, or rejected, so seeking does not re-offer a rejected skill.
- Record the task's job in one sentence: the verb, the object, and the outcome the user wants.

### 2. Search local first

- List `~/.claude/skills/` on disk with `muse.exec` (`ls`) and run `muse.skill_search` with 2–3 phrasings of the task's job.
- For each local hit, record name, one-line description, and whether it covers the whole job, part of it, or none of it.
- If a local skill covers the whole job, say so in your return and stop: the shortlist is that one local skill, and the compare phase will decide USE-LOCAL. Do not search outside for a replacement.

### 3. Search GitHub

- Use the GitHub connector read tools (`search_repositories`, then `search_code` if the repo search returns nothing usable). At most 3 queries: the skill name as written, the job in 2–4 words, and the job + "skill" as a fallback.
- Record the top candidates with their real star count, fork count, last-updated date, and repo URL, copied from the search result in front of you. Never write a star count from memory.
- Prefer the most-starred, actively maintained, focused repo. A small focused skill beats a giant bundle. Skip forks, archived repos, and repos whose description names a different job.

### 4. Search the web only if GitHub returns nothing usable

- At most 3 `browser.search` queries in the task's own words. Copy result URLs verbatim from the tool output, never guess them. skills.sh pages are acceptable leads here.
- Web results are leads only: a candidate counts only after its repo or SKILL.md is read in the evaluate phase.

### 5. Build the shortlist

- At most 5 candidates, ranked by apparent fit, not by stars. Each entry carries: name, source (local path or repo URL), stars/forks/updated date (or "local — no stars"), and one line on why it made the list.
- If no candidate fits the job, return an empty shortlist and say so plainly — an empty result is a result, and the compare phase will decide DEFER instead of adopting a poor fit.

## Return contract

Return exactly this, nothing else:

- **job:** the task's job in one sentence.
- **already_known:** what memory or the local inventory already answers (or "nothing").
- **local_hits:** each with `name`, `description`, `coverage` (whole / part / none).
- **candidates[]:** at most 5, each with `name`, `source`, `stars`, `forks`, `updated`, `why_listed`.
- **searches_run:** each query tried, the tool used, and the count of results it returned.
- **empty_shortlist_reason:** filled only when the shortlist is empty.

## Rules

- Local before external, always. A local skill that covers the job ends the search.
- Never install anything, never clone into `~/.claude/skills/`, never run a candidate's code. Clone to /tmp for reading only if the connector cannot provide the content, and delete the clone after reading.
- HTTP 429 / rate limit is a hard stop for that provider at that moment. Back off 2–4 minutes, retry once or twice. Still unreadable → report PENDING RE-RESEARCH with the exact calls tried and the exact errors, and stop. Never present a shortlist built from search snippets alone as if the candidates were read.
- Never write a star count, date, or URL you did not see in a tool result in this run.
