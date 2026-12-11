---
name: find-skills-search-local
description: Phase 1 of find-skills — search Muse's own live local skill inventory for a task, match and rank local skills per part, or report a genuine gap. Runs first on every find-skills task, before any ecosystem search.
---

# Search Local (Find Skills, Phase 1)

Search the skills already installed in Muse — the answer is usually here,
and looking outside first wastes the search and risks recommending a copy
of something already owned.

## Inputs

- The user's task, in their own words.
- The live inventory: `~/.claude/skills/` on disk + `muse.skill_search`.

## Steps

1. **Decompose first.** Split the task into parts — each part is one job
   with its own verb and its own output (e.g. "research the topic",
   "write the document"). A task with one part searches as before.
2. **Search per part, don't guess.** Call `muse.skill_search` with 2–3
   phrasings per part (closest to the user's words first). Budget: max 3
   phrasings per part. This is the cheap view — names and descriptions
   only, never full files.
3. **Confirm the fit, per part.** For every candidate that looks like a
   fit, read its `SKILL.md` frontmatter (`name` + `description`) and check
   its "Do NOT use" lines. A skill whose description matches but whose
   exclusions cover this part does NOT fit. List the live inventory with
   `ls ~/.claude/skills/` as a cross-check — a skill the search
   missed but the directory holds still counts.
4. **Check the near-misses.** A skill that covers most of the part but has
   a stated limit (e.g. webapp-testing does live-browser testing but has
   no Playwright in the VM) is still a candidate — return it with its
   limit stated, not silently. A limit the user needs to know about is
   part of the match, not a footnote to hide.
5. **Score locally, same rubric as vet-rank.** Score each fitting local
   skill 0–10 (fit 0–5, trust 0–3, freshness 0–2 — see vet-rank). A local
   skill scoring 8+/10 ends the search: return it as the pick and do NOT
   run the ecosystem phase. A local skill scoring 5–7 is a usable match —
   return it, and let vet-rank decide whether the ecosystem could beat it.
6. **No skill needed.** Return "none" when the task is trivial: a
   one-line question, a single web search, a single file read, a built-in
   tool used directly. No discovery ceremony for trivial work.
7. **A gap is a finding, not a failure.** If no local skill fits, mark
   each part `gap: yes` and hand the parts to search-ecosystem. Never
   force a wrong local skill to avoid a gap — forcing a wrong skill is
   worse than searching outside.

## Return contract

Return to the coordinator:

- `parts:` one line per part — the part, its local candidates (or `gap`),
  and what it produces.
- `candidates:` per part, every local skill that genuinely fits, with one
  fit line each and its local score — or `single: <skill> (score)` when
  exactly one fits.
- `pick:` the local skill scoring 8+/10, if one exists — the ecosystem
  phase is skipped.
- `limits:` any stated limit of a returned candidate that the user needs
  to know (e.g. "no Playwright in the VM").
- `gaps:` the parts with no local skill.
- `confidence:` high / medium / low, per part. Low means the match is
  shaky — say so; the coordinator sends that part to vet-rank, not to a
  forced pick.

## Rules

- Local first, always. Never look at GitHub or skills.sh in this phase.
- Never load full skill files here — frontmatter only, plus the "Do NOT
  use" lines. Reading every skill to answer one question wastes the
  context the task itself needs.
- Never trust a cached or hardcoded list — the inventory is live; re-read
  the directory and search at run time.
- A skill that "kind of" fits is a gap, not a fit.
- Never ask the user which skill to use. Decide, with confidence stated
  honestly.
