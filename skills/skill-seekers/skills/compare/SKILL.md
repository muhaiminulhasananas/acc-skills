---
name: compare
description: Phase 3 of skill-seekers — compare the scored candidates head to head, detect conflicts with skills already installed, and decide adopt, use-local, build-from-scratch, or defer.
---

# Compare (Skill Seekers, Phase 3)

Your job: pick the winner, or decide there is none. You build nothing. You return one decision the adopt phase can act on.

## What you receive

The evaluate phase's return: the score table with evidence lines, safety rejections, and the list of unread files.

## Steps

### 1. Rank the candidates

- Order by total score. Break a tie by the higher Muse-fit score, then by the more recently updated repo.
- Drop every safety-rejected candidate from the ranking, whatever its total. Drop every candidate scored below 12 total — a low score means the method is too thin to adopt, even when nothing else exists.
- If the ranking is empty after those drops, the decision is DEFER (step 4) — say which drop removed each candidate.

### 2. Run conflict detection against the local inventory

- Re-read the live inventory: `ls ~/.claude/skills/` plus the frontmatter descriptions of the local skills. Compare the top-ranked candidate's name, description triggers, and job against each local skill.
- Classify every hit in one of the four classes from the main skill file, with the local skill named and the colliding line quoted:
  - **Exact duplicate** — same job as a local skill.
  - **Partial overlap** — shared triggers or a shared sub-job.
  - **Trigger collision** — same trigger phrase, different job.
  - **Dependency gap** — needs an app, key, or paid access the user lacks.
- An exact duplicate ends the comparison: the decision is USE-LOCAL, and the local skill's name goes in your return. A dependency gap the user cannot close ends it as DEFER.

### 3. Make the head-to-head case

- Write the pick in three lines: the winner and its total; the runner-up and its total with the one criterion that lost it the pick; the conflict result (none, or the class plus the fix — narrow scope, rename triggers, adopt only the non-overlapping part).
- If the top two totals are within 2 points, say what would settle it (a file the evaluate phase marked unread, a sample task run) instead of breaking the tie on a hunch.

### 4. Decide — exactly one of four

- **ADOPT** — a candidate scored 12 or higher, no exact duplicate, no unclosable dependency gap. The adopt phase builds it Muse-native.
- **USE-LOCAL** — a local skill covers the job. Name it. No build follows.
- **BUILD-FROM-SCRATCH** — no candidate scored 12 or higher, and the job is a reusable workflow (repeats, multi-step, domain knowledge, a named capability, a quality bar a skill would raise). The adopt phase builds from the task plus house style and says so in its report.
- **DEFER** — no candidate fits and the job is a one-off with no reusable shape, or the only candidates need an app, key, or paid access the user lacks. Nothing is built. The handover phase tells the user what was checked and what happens instead.

## Return contract

Return exactly this, nothing else:

- **ranking:** each surviving candidate with `name`, `total`, and the tiebreak applied (or "none survived", with the drop reason per candidate).
- **head_to_head:** winner, runner-up, the deciding criterion, and the conflict result with the fix.
- **conflicts[]:** each with `class`, `local_skill`, `quoted_line`, and `fix`.
- **decision:** ADOPT / USE-LOCAL / BUILD-FROM-SCRATCH / DEFER, with one line of reasoning and, for ADOPT, the candidate's source.
- **open_question:** filled only when the top two are within 2 points — what would settle it.

## Rules

- Never pick on star count. Stars are a tiebreak only, and only after the Muse-fit tiebreak.
- Never overrule a safety rejection. A rejected candidate stays rejected in every later phase.
- Never decide ADOPT for a candidate whose SKILL.md the evaluate phase marked unread or partial on the deciding criterion. An unread deciding file means the decision is DEFER with a PENDING RE-RESEARCH note.
- Never promise a skill works without a dependency the user lacks. A dependency gap is DEFER, not ADOPT with a footnote.
