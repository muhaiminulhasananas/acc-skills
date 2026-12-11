---
name: skill-creator-packaging
description: "Packaging phase of skill-creator: final validation with quick_validate.py, discoverability check, description check, and delivery. Use after grading, when the skill is ready to ship. Do NOT use for drafting, testing or grading."
---

# Packaging (skill-creator phase 5)

Ship it — but only after it proves itself.

## Final validation (never skip)

```bash
python3 ~/.claude/skills/skill-creator/scripts/quick_validate.py <skill-path>
```

It must say "Skill is valid!". If it fails, fix it — never deliver a broken skill. Then re-run the validator on another existing skill (e.g. `~/.claude/skills/caveman`) to prove the validator itself still works. Never modify or delete anything under `scripts/`, especially `quick_validate.py`.

## Discoverability

Run `muse.skill_search` with queries about the skill's purpose — the skill must appear near the top. If it doesn't, the description needs work.

## Description check

Write ~20 trigger eval queries (half should-trigger, half should-not-trigger — near-misses, not obviously irrelevant ones) and check the description triggers on the right ones. Iterate the description until it does. In Muse there is no `claude -p` run_loop — evaluate by `muse.skill_search` + judgement, and show the user before/after.

## Files and hygiene

- Main SKILL.md + `skills/<phase>/SKILL.md` sub-skills; no GitHub code inside; bundled `scripts/` untouched.
- Record the skill in `~/MEMORY.md` when it belongs to a user project (built date, repo stars, what it does).
- Optional: `python -m scripts.package_skill <skill-path>` produces a `.skill` file.

## Report

One skill at a time, in the user's language: real stars, what it does, how the Muse version is better, validation result. Never claim validation without running the validator.
