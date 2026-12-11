---
name: skill-improver-audit
description: Phase 1 of skill-improver — read every file of a target skill, run the static checks, check overlap against the live inventory, and return evidence-quoted findings with an audit score 0-10.
---

# Audit (Skill Improver, Phase 1)

Read the skill as it is, not as it claims to be. Every finding carries a quote — no quote, no finding.

## Inputs

- The target skill path (e.g. `~/.claude/skills/skill-router/`).
- The live inventory: `~/.claude/skills/` on disk + `muse.skill_search`.

## Steps

1. **Read everything.** Main `SKILL.md` plus every `skills/*/SKILL.md` sub-skill, in full. Note the line count of each file and any file the main skill references but does not exist.
2. **Run the static checks** (adapted from the okjpg skill-audit 10 QA checks and the hqhq1025 audit rubric — score 1 point each, total 0–10):
   1. Name is kebab-case and matches its folder.
   2. Frontmatter `description` is 50+ words, starts with a trigger ("Use when"), names trigger phrases, and states a negative boundary (what NOT to use it for).
   3. Every workflow step is one imperative action, unambiguous.
   4. 2+ concrete examples (real input → real output).
   5. Edge cases covered (3+ conditions, or an explicit "what it is not" section).
   6. Output / return contract explicitly defined per phase.
   7. Zero vague language — banned words: "appropriately", "properly", "effectively", "various", "etc.", "simply", "just", "as needed", "high-quality" without a definition.
   8. Negative boundaries stated (when NOT to use it).
   9. Zero hardcoded credentials, tokens, or secrets; no deletion or exfiltration instructions.
   10. Sub-skills match the main skill's phase table (no orphan sub-skill, no listed phase with no file).
3. **Check discoverability.** Run `muse.skill_search` with 2–3 phrasings a user would actually say. Record the rank for each. A skill that does not surface in its own top 3 for its core query has a discoverability gap.
4. **Check overlap.** Read the frontmatter descriptions of the other local skills. Flag any two skills whose descriptions promise the same job, any workflow duplicated across skills, and any instruction that contradicts another skill.
5. **Check staleness.** Flag lines that describe a state that no longer holds (wrong phase count, a sub-skill that was renamed, a tool that no longer exists, a "5 phases" line in a 6-phase skill).
6. **Check the guardrails.** Are the never-bend rules actually enforceable — specific enough to catch a violation — or are they slogans?

## Return contract

Return to the coordinator:

- `score:` X/10, with which checks failed.
- `findings:` one line each — check or dimension, the quoted weak line, the file and line.
- `overlap:` skills that promise the same job, with quotes.
- `discoverability:` search phrasing → rank, per query.
- `stale:` lines that no longer describe reality, with quotes.
- `files_read:` the list of files actually read.

## Rules

- Quote the exact line. Paraphrase is not evidence.
- Do not fix anything in this phase — findings only.
- A check that cannot be judged from the files is marked "unverifiable", never passed on a guess.
- The audit score measures the files, not the skill's reputation.
