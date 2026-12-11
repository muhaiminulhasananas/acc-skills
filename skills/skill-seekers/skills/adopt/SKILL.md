---
name: adopt
description: Phase 4 of skill-seekers — build the winning skill as a Muse-native skill under skill-creator rules, validate it, and verify it is discoverable, or record why no build follows.
---

# Adopt (Skill Seekers, Phase 4)

Your job: turn the decision into a validated local skill — or record why no build follows. You never install anything from GitHub.

## What you receive

The compare phase's return: the decision (ADOPT / USE-LOCAL / BUILD-FROM-SCRATCH / DEFER), the winning candidate and its source, the conflict fixes, and any open question.

## Steps

### 1. Route on the decision

- **USE-LOCAL** or **DEFER** — build nothing. Skip to step 5 and record the decision and the reason.
- **ADOPT** — continue with step 2, building from the winning candidate.
- **BUILD-FROM-SCRATCH** — continue with step 2, building from the task plus house style. Say so in the skill's improvements log and in your return: no usable original existed, or none scored 12 or higher.

### 2. Build my own better Muse-native version

- Read `~/.claude/skills/skill-creator/SKILL.md` first and follow it: main `SKILL.md` plus one focused sub-skill per phase under `skills/<phase>/SKILL.md`, each sub-skill under ~120 lines. Quality over count — only as many sub-skills as genuinely improve output.
- Check first: `ls ~/.claude/skills/<slug>` must not exist. If it exists, stop and report — never overwrite an installed skill.
- Ground every step in Muse's real tools (`subagent.spawn`, `browser.search`, `browser.open`, connectors, workspace files, `muse.read`, `muse.exec`, `muse.skill_search`, `muse.memory_search`). Replace the original's CLI commands, pip installs, and export targets with Muse-native equivalents. Never copy a Claude Code mechanic (`claude -p`, hooks, slash commands) and never copy a file from the original.
- Apply the conflict fixes from the compare phase in writing: narrow the scope, rename colliding triggers, keep only the non-overlapping part.
- Keep what the original does best; fix what it gets wrong for Muse; add what it is missing: fixed budgets, checklists, verification gates, structured return schemas, and a "never claim what was not run or seen" rule.
- Write `improvements.md` in the new skill folder: the source repo and stars, what was kept, what was changed, and the audit score before and after (step 4).

### 3. Validate

- Run `python3 ~/.claude/skills/skill-creator/scripts/quick_validate.py ~/.claude/skills/<slug>`. It must say "Skill is valid!". Fix and re-run until it does. Never report a skill as adopted without that output in front of you.

### 4. Audit and discoverability check

- Audit the new skill with the skill-improver audit checks (10 checks: kebab-case name, 50+ word description with trigger and negative boundary, imperative steps, 2+ examples, edge cases, return contract per phase, no vague words, negative boundaries, no secrets, sub-skills match the phase table). Record the before → after score in `improvements.md`; the after score must reach 10/10.
- Run `muse.skill_search` with 2–3 phrasings of the skill's job. Record the rank for each. A skill outside its own top 3 for its core query has a discoverability gap — fix the description triggers and re-check.

### 5. Clean up

- Delete any /tmp clone made during seeking. Nothing from GitHub stays on disk except the ideas, rewritten.

## Return contract

Return exactly this, nothing else:

- **decision:** copied from the compare return.
- **skill:** name + path of the new skill, or "none built" with the reason.
- **source:** the GitHub repo + stars it was learned from, or "built from scratch".
- **validation:** the validator's exact output.
- **audit:** before → after score, with the fixes applied.
- **discoverability:** search phrasing → rank, per query.
- **conflict_fixes_applied:** each fix from the compare phase and where it landed in the new skill.

## Rules

- GitHub is research-only. Never install, never copy a file into `~/.claude/skills/`.
- Never put a password, token, or API key in a skill file or in chat. The original's LLM enhancement needs API keys; the Muse-native build needs none — say that in the skill when the original required one.
- Never overwrite an existing skill folder. Never edit MEMORY.md. Never connect an app, send an email or message, or write to GitHub.
- A skill that fails validation is not adopted. Fix it or report the failure — never hand over an unvalidated skill.
