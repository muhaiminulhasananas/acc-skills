---
name: find-skills-vet-rank
description: Phase 3 of find-skills — vet every candidate on a fixed scoring rubric, run the copycat check and the skill-scanner safety gate, and return a ranked shortlist of at most 3. Runs on local and ecosystem candidates alike.
---

# Vet & Rank (Find Skills, Phase 3)

Score every candidate the same way, check for copycats, and run the
safety gate — then rank. No candidate reaches the user unvetted. A
description is a claim; the files and the numbers are the evidence.

## Inputs

- Candidates from search-local and/or search-ecosystem, with their
  sources, install counts, star counts, and check dates.
- The task part each candidate is meant to cover.

## Steps

1. **Read the skill before scoring it.** For each candidate, read its
   SKILL.md (local: read the file; external: read it from GitHub via
   the connector — never from a search snippet alone). If the SKILL.md
   cannot be read, the candidate scores 0 on fit and is dropped, with
   the reason recorded. A skill that cannot be read cannot be
   recommended.
2. **Score on the fixed rubric (0–10).** Same rubric for local and
   external candidates:
   - **Fit (0–5):** 5 = covers the part exactly, including its edge
     cases; 3 = covers the core job, misses an edge case (state which);
     1 = covers a neighbouring job, not this one; 0 = does not cover it.
   - **Trust (0–3):** 3 = official or widely adopted source
     (`vercel-labs`, `anthropics`, `microsoft`, or a local skill built
     and validated here); 2 = known author, healthy repo (100+ stars,
     recent activity); 1 = unknown author but plausible signals;
     0 = anonymous, no history, or signals that contradict each other.
   - **Freshness (0–2):** 2 = updated in the last 3 months; 1 = updated
     in the last year; 0 = older than a year, or no date could be found.
   - **Safety flags (deductions, applied after the sum):** −3 for any
     confirmed medium-or-worse finding from skill-scanner; REJECT
     verdict from skill-scanner removes the candidate outright, whatever
     its score.
   - **Thresholds:** 8+ = recommend; 5–7 = usable, present with its
     weakness stated; below 5 = do not present — it goes in the killed
     list with one line of reason.
3. **Run the copycat check.** Flag a candidate as a suspected copy when
   its signals contradict each other — the classic pattern is many
   installs but a tiny-star repo (e.g. 52K installs from an 8-star
   repo), or a name that mimics a well-known skill from a different
   author. A flagged candidate is never recommended on popularity: it
   needs a clean skill-scanner verdict AND a read of its SKILL.md
   showing real content before it can score above 5. Record the flag
   even when the candidate is dropped — the user is told in one line
   when a popular-looking candidate was rejected this way.
4. **Run the safety gate.** Any external candidate scoring 5+ goes
   through skill-scanner before it can be presented. Local skills built
   and validated here skip the scan (they were scanned when built).
   Verdicts: ADOPT → candidate stands; ADOPT-WITH-CAUTION → candidate
   stands with the caution stated in its one-line reason; REJECT →
   candidate is removed, whatever its score.
5. **Rank and cut.** Sort by score (fit breaks ties, then trust).
   Shortlist: max 3. If two candidates score within 1 point, keep the
   one whose source is more trustworthy; say so in one line. Everything
   below the cut goes in the killed list with one line of reason each —
   never silently dropped.
6. **Mind the stale-number trap.** Install counts and star counts in a
   skill's own examples or in old pages are fixed text and go stale.
   Only the numbers this run checked (with today's date) count toward
   trust. If a number could not be re-checked, score trust on the
   source's reputation alone and say the count is unverified.

## Return contract

Return to the coordinator:

- `shortlist:` max 3 — per skill: name, score (fit/trust/freshness
  shown as e.g. `8 = 5+2+1`), one-line reason, installs/stars with
  check date, source, skills.sh link or local path.
- `killed:` every candidate below the cut or rejected — name, one line
  of reason (score, copycat flag, or scanner verdict).
- `copycat_flags:` any suspected copy, even if it scored well enough
  to be presented — the user hears about it.
- `scanner:` per scanned candidate, the verdict (ADOPT /
  ADOPT-WITH-CAUTION / REJECT) and the scan date.

## Rules

- Never recommend on search results alone. A candidate whose SKILL.md
  was not read is not a candidate.
- Popularity is not safety. Install counts and stars never outrank the
  safety scan.
- A score is not a measurement — it is a checkable judgement. Every
  score carries its three parts, so the user (or the next run) can see
  exactly why it ranked where it did.
- Never invent a number. An install count or star count without a check
  date is reported as unverified, never quoted as current.
- Never soften a REJECT because the skill looks useful. Usefulness
  never outranks a confirmed compromise path.
