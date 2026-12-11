---
name: skill-router-acquisition
description: Phase 5 of skill-router — find the best existing version of a missing skill on GitHub, read and safety-scan it, then build a better Muse-native version, validated and discoverable.
---

# Acquisition (Skill Router, Phase 5)

Turn a gap into a local skill: research the best existing versions, safety-scan them, build a better Muse-native version, validate it. Never install anything from GitHub.

## Inputs

- The skill brief from gap-detection (name, what it must do, what "done well" looks like).
- The standing rules in `~/.claude/skills/skill-creator/SKILL.md` — read them first; they govern this whole phase.

## Steps

1. **Find the best versions.** Search GitHub (API search, sorted by stars) with 2–3 queries for the skill's domain. Note the top 2–3 candidates with their real star counts. Prefer the most-starred, actively maintained, focused repo — a small focused skill beats a giant bundle.
2. **Read, don't install.** Clone the best candidate to `/tmp` for READING ONLY. Read its `SKILL.md` in full, plus any sub-skills, scripts or references that carry its method. Note what it does best and what it is missing for Muse.
3. **Safety scan — before anything is built.** Grep the clone for credentials, tokens, API keys, passwords, network calls, deletion commands, exfiltration (`curl`/`wget` to unknown hosts, data uploads). Read every file you plan to learn from.
   - **If anything looks suspicious: STOP.** Do not build. Report to the user what looked off and where. The task waits — a poisoned skill is worse than no skill.
4. **Build my OWN better Muse-native version** at `~/.claude/skills/<skill-name>/`, following skill-creator's rules:
   - Main `SKILL.md` (short orchestrator) + one focused sub-skill per phase under `skills/<phase>/SKILL.md`, each under ~120 lines.
   - **Quality over count** — only as many sub-agents as genuinely improve output. Never pad with filler agents.
   - Grounded in Muse's real tools (`subagent.spawn`, `todo.write`, artifact tools, `muse.read`, `muse.exec`, `muse.skill_search`, `muse.memory_search`). Never copy Claude Code mechanics (`claude -p`, lifecycle hooks, slash commands) — those tools do not exist in Muse.
   - Keep what the original does best; fix what it gets wrong for this user; add what it is missing.
5. **No good original? Build from scratch.** If no GitHub version is worth learning from, build the skill from the task itself and the skill-creator drafting rules. Say so honestly in the report — "no usable original found, built from scratch".
6. **Validate before use.** Run `python3 ~/.claude/skills/skill-creator/scripts/quick_validate.py ~/.claude/skills/<skill-name>` — it must say "Skill is valid!". Then verify discoverability with `muse.skill_search` (2 queries in the skill's own words). An unvalidated skill is never used.
7. **Clean up.** Delete the `/tmp` clone. Nothing from GitHub stays on disk except the ideas, rewritten.

## Return contract

Return to the coordinator, in a few lines:

- `skill:` name + path of the new skill.
- `source:` the GitHub repo + stars it was learned from, or "built from scratch".
- `validation:` the validator's exact result + the skill_search ranking.
- `sub-agents:` the list, with one line each on what each does.
- `honest note:` anything not read in full, any safety finding, any part that is thinner than the original.

## Rules

- GitHub is research-only. Never install, never copy a file into `~/.claude/skills/`.
- A subagent's "success" report is never evidence — verify the files on disk yourself before returning.
- If the build fails validation, fix it and re-validate. Never hand over an unvalidated skill.
- In a multi-skill plan, this phase runs in parallel with the parts that already have skills — it never holds up the whole task.
