---
name: skill-improver
description: "Improve an existing Muse skill — audit its SKILL.md and sub-skills, rank weaknesses by impact on output, apply safe fixes, re-validate and test it. Use when a skill undertriggers, feels vague, duplicates another skill, has stale descriptions, or the user asks to make a skill (or the router) better. Do NOT use to create a new skill from scratch (use skill-creator), to run the skill's own task (load that skill instead), or to change a skill's purpose."
---

# Skill Improver (Muse)

The meta-skill that makes other skills better — including the router. It never creates a skill from nothing (that is skill-creator's job) and never silently changes what a skill is for. It finds what is weak, proves it with a quote, fixes what is safe, and reports the rest as a proposal.

## The loop

1. **Audit** — read every file of the target skill, run the static checks, check overlap against the live inventory, collect evidence.
2. **Diagnose** — rank every finding by impact on output quality (P0/P1/P2), label each skill keep / fix / split / compress / rebuild.
3. **Improve** — apply only the clearly safe fixes. Anything that changes behaviour, scope, or a user decision goes on the proposal list instead.
4. **Verify** — re-validate, re-check discoverability, test on a small sample task, report before/after.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Audit | `skills/audit/SKILL.md` | Read all skill files, run static checks, overlap check, evidence quotes, audit score 0–10 |
| 2. Diagnose | `skills/diagnose/SKILL.md` | Rank findings P0/P1/P2, recommendation labels, safe-fix vs proposal split |
| 3. Improve | `skills/improve/SKILL.md` | Apply safe fixes as exact edits, keep name and intent, never pad or change purpose |
| 4. Verify | `skills/verify/SKILL.md` | Re-validate, re-check discoverability, sample-task test, before/after report, log |

## Rules that never bend

- **Never change a skill's purpose.** Keep its name and intent. If the purpose itself is wrong, that is a rebuild — say so and hand it to skill-creator's rules.
- **Evidence before opinion.** Every finding quotes the weak line. A finding with no quote is a guess, not a diagnosis.
- **Safe fixes only, by default.** A fix is safe when it cannot change what the skill does — wording, frontmatter keywords, a missing return contract, a stale line. Anything behavioural goes to proposals.
- **One improvement log per skill.** Every run appends to `<skill>/improvements.md` (date, score before/after, what changed, what is still open) so the next run can see the trend.
- **Validate after every edit.** `quick_validate.py` must say "Skill is valid!" and `muse.skill_search` must still find the skill. An edit that breaks validation is reverted on the spot.
- **Do not duplicate skill-creator.** Creating a new skill, a full rebuild, or a from-scratch eval suite belongs to skill-creator. This skill improves what already exists.
- **Quality over count.** Four phases only. A fifth agent that adds nothing is not added.

## What this skill is not

- It does not create skills — skill-creator does that.
- It does not run the target skill's task — load the target skill for that.
- It does not judge a skill by stars or popularity — fit and method are the score, not fame.
- It does not silently rewrite a skill — every applied fix is listed in the before/after report.

## Communicating with the user

Explain in plain language, in the user's language. Report one skill at a time: audit score before/after, what was fixed, what is proposed (and why it was not applied), what is still untested. Never claim an improvement works without the validator and, where possible, a sample-task test behind it.
