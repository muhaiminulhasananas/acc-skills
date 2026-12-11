---
name: skill-router-routing
description: Phase 1 of skill-router — match a task to the best local skills using the live inventory, splitting multi-skill tasks into parts and orchestrating them in parallel or in order, or decide no skill is needed. Runs first on every routed task.
---

# Routing (Skill Router, Phase 1)

Match the task to local skills — or decide no skill is needed. A task may need several skills together; split it into parts, give each part its skill, and say how the parts run. Never trust a cached list: the inventory is live.

## Inputs

- The user's task, in their own words.
- The live inventory: `~/.claude/skills/` on disk + `muse.skill_search`.

## Steps

1. **Decompose first.** Split the task into parts — each part is one job with its own verb and its own output (e.g. "research the topic", "write the document", "send it to Example Reviewer"). A task with one part routes as before. A task with several parts gets one skill per part.
2. **Search per part, don't guess.** Call `muse.skill_search` with 2–3 phrasings per part (closest to the user's words first). This is the cheap view — names and descriptions only, never full files.
3. **Confirm the fit, per part.** For every candidate that looks like a fit from the search results, read the `SKILL.md` frontmatter (`name` + `description`) and check the "Do NOT use" lines. A skill whose description matches but whose exclusions cover this part does NOT fit.
4. **Overlap on one part — hand the candidates to best-pick.** If two or more skills cover the same part, do NOT decide here: return all the candidates that genuinely fit, with one fit line each, and let best-pick score them and choose the single best (or the best combination, however many skills that takes). Only exception: if exactly one candidate fits, mark it `single: <skill>` and best-pick confirms it in one line. Never run two skills on the same work — that decision is best-pick's, not this phase's.
5. **Orchestrate — parallel or sequential.** Parts are **parallel** when they are independent (different outputs, no shared input): run them together. Parts are **sequential** when one part's output feeds the next (a chain: research → write → send): run them in that order. Return the plan as parallel groups in sequence — e.g. `parallel: [research, collect files] → then: write → then: send`. Keep the plan as short as the task allows — never longer than needed.
6. **A missing skill never blocks the plan.** If one part has no local skill, mark that part `gap: yes` and keep the rest of the plan running — the other parts proceed in parallel while acquisition builds the missing skill. The plan only waits for the missing part at the step that needs its output, never before.
7. **No skill needed.** Return "none" when the task is trivial: a one-line question, a single web search, a single file read, a built-in tool used directly. No routing ceremony for trivial work.

## Return contract

Return to the coordinator, in a few lines:

- `parts:` one line per part — the part, its candidate skills (or `gap`), and what it produces.
- `candidates:` per part, all the skills that genuinely fit, with one fit line each — or `single: <skill>` when exactly one fits. These go to best-pick; this phase does not choose between them.
- `plan:` the parallel groups and the sequential order, e.g. `parallel: [A, B] → then: C`.
- `why:` one line per skill — what in the part matches it.
- `confidence:` high / medium / low, per part. Low means the match is shaky — say so, and the coordinator sends that part to gap-detection instead of forcing a bad fit.
- `gaps:` the parts with no local skill — each one may need a new skill.

## Rules

- Local first, always. Never look at GitHub in this phase — that is acquisition's job.
- Never load full skill files here — frontmatter only. Reading every skill to route one task wastes the context the task itself needs.
- Never ask the user which skill to use. Decide, with confidence stated honestly.
- A skill that "kind of" fits is a gap, not a fit. Forcing a wrong skill is worse than building the right one.
- Never block the whole task on one missing skill — route the parts that have skills, and let acquisition build the missing one in parallel.
