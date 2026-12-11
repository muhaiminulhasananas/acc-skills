---
name: kaizen
description: "Use when improving how work is done — a workflow, a recurring task, a skill, or a process that feels slow, wasteful, or error-prone — and the user wants it better step by step, not rebuilt in one big change. Covers measuring the current way first, making exactly one small change, checking before/after evidence, and keeping or reverting it. Do NOT use for a one-off task with no repeat, for a big-bang rewrite, or for fixing a bug (use systematic-debugging for bugs)."
---

# Kaizen (Muse)

Small improvements, continuously — one change at a time, measured before and after, kept only if the evidence says it is better.

## The iron rule

**One change at a time. Measure before. Measure after. Revert if worse. Never change two things at once** — if two things change together, no one can tell which one helped or hurt, and the improvement is unproven.

**Token discipline:** an improvement must reduce waste, never pad work. A change that adds steps, agents, words, or tokens without a measured gain is not an improvement — revert it.

## When to use

- A recurring workflow feels slow, wasteful, or error-prone: the daily ShopExample briefing, the HSC Chemistry packs, the 123-skill build loop, a skill that undertriggers.
- The user asks "make this better", "speed this up", "stop this mistake happening again", or "improve this process".
- A mistake repeats: the same error in the third briefing, the same missed check in the fifth skill build.

## When NOT to use

- A one-off task that will never repeat — there is nothing to compound.
- A big-bang rewrite the user explicitly asked for — that is a rebuild, not kaizen.
- A bug to fix — use systematic-debugging; kaizen improves the workflow, not the code.
- The user asked for the fastest possible answer right now — measure later, deliver now.

## The four pillars (from the GitHub original, made measurable)

| Pillar | Original idea | Muse version |
|---|---|---|
| Continuous improvement | Small, frequent changes compound | One change per cycle, logged in `improvements.md`, never batched |
| Poka-yoke (error-proofing) | Prevent errors by design | A checklist or gate that makes the error impossible, not a reminder to "be careful" |
| Standardized work | Follow proven patterns | The winning version becomes the written standard; the old way is deleted, not kept alongside |
| Just-in-time | Build only what is needed now | No speculative steps, no "we might need this later" — YAGNI applies to the improvement itself |

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files and numbers on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Baseline | `skills/baseline/SKILL.md` | Observe the current workflow as it is, measure it (time, tokens, errors, steps), record the baseline, pick the single highest-waste step |
| 2. Improve | `skills/improve/SKILL.md` | Design exactly ONE change to that step, apply it, nothing else |
| 3. Verify | `skills/verify/SKILL.md` | Run the workflow again, measure the same numbers, keep the change only if it is better, revert it if it is worse or unproven |
| 4. Standardize | `skills/standardize/SKILL.md` | Write the winning version down as the standard, update the skill or template, log the cycle in `improvements.md` |

## The improvement log

Every cycle appends one entry to the workflow's `improvements.md` (for a skill, `<skill>/improvements.md`; for a recurring task, `~/workspace/<task>/improvements.md`):

```
## YYYY-MM-DD — <one-line change>
- Baseline: <numbers, before>
- Change: <exactly what changed, one thing>
- After: <numbers, after>
- Verdict: KEPT / REVERTED — <one line of evidence>
```

No entry, no improvement — an unlogged change is invisible next week and will be re-debated.

## Worked examples

**Example 1 — ShopExample daily briefing.** Baseline: the briefing takes ~25 minutes and 3 web searches, and the competitor section repeats yesterday's news twice a week. One change: keep a `seen-news.md` list and skip any story already in it. After: ~18 minutes, 0 repeated stories over 5 briefings. Verdict: KEPT. The `seen-news.md` check becomes part of the briefing standard.

**Example 2 — HSC Chemistry packs.** Baseline: each pack is written from scratch, and the worked-example format drifts between days. One change: a fixed pack template (concept → worked example → practice → self-check) used for every day. After: packs are consistent, and Day 6 took less time than Day 5 with no format complaints. Verdict: KEPT. The template is now the standard; the old free-form layout is deleted.

**Example 3 — a change that fails.** Baseline: skill builds average 2 validation failures per skill. One change: run `quick_validate.py` before the audit instead of after. After: still 2 failures per skill — the failures are frontmatter typos the validator would have caught either way, so the order changed nothing. Verdict: REVERTED. The log records the failed idea so no one retries it.

## Rules that never bend

- One change per cycle. Two changes at once is not a cycle, it is a guess.
- No baseline, no improvement. A change without a "before" number cannot be called better.
- Revert is not failure. A reverted change is a successful cycle — it proved what does not work.
- Never pad work. An improvement that adds tokens, steps, or agents without a measured gain is reverted on the spot.
- Never claim what was not measured. "Faster" means a number got smaller; "better" means a named metric moved.
- Approval before any outward action. A kaizen cycle never sends an email, message, or post, and never changes a live deployment, without the user's explicit approval for that action.
- No passwords, tokens, or secrets in any log, file, or report, ever.
- Deliver in the user's language: Bengali for HSC exam work, plain language otherwise.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.read` / `muse.exec` — observe the current workflow, time it, count its steps and errors.
- `muse.memory_search` — check whether this improvement was already tried (a reverted idea in an old log must not be retried silently).
- `muse.skill_search` — find the skill or workflow being improved and check for overlap before standardizing.
- `muse.write` / `muse.edit` — apply the one change, update the standard, append the log entry.
