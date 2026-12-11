---
name: skill-creator
description: "Build and evaluate Muse-native skills — the skill that builds all other skills. Use whenever the user wants a new skill created, an existing skill rebuilt or expanded, a skill validated, or a skill's triggering description optimized. For improving an existing skill, use skill-improver instead. Do NOT use for using a skill (load that skill instead), or for any work that is not about a skill itself."
---

# Skill Creator (Muse)

The skill that builds all other skills — and makes them better, one phase at a time.

## Standing rules (always, no exceptions)

1. **GitHub is research-only.** Clone to /tmp, read and scan the code, then delete the clone. Never install or copy anything from GitHub into `~/.claude/skills/`.
2. **Build my OWN better Muse-native version**, grounded in Muse's real tools (`subagent.spawn`, `todo.write`, artifact tools, `muse.read`, `muse.exec`, `muse.skill_search`, `muse.memory_search`). Never copy a Claude Code skill — its tools (`claude -p`, lifecycle hooks, slash commands) do not exist in Muse.
3. **Validate every skill** with `python3 ~/.claude/skills/skill-creator/scripts/quick_validate.py <skill-path>` — it must say "Skill is valid!". Verify discoverability with `muse.skill_search`. Never deliver an unvalidated skill.
4. **Multi-agent structure.** Every skill is a main skill PLUS one focused sub-skill per phase — one agent per phase, dispatched with `subagent.spawn` and the sub-skill file as its brief.
5. **QUALITY OVER COUNT.** Add only as many sub-agents as genuinely improve output. Never pad with filler agents — too many agents tangle the work and hurt output. A tight skill with the right agents beats a bloated one.
6. **Safety scan first.** Read every skill's files before installing. Scan for credentials, tokens, network calls, deletion, exfiltration. If anything looks suspicious, do NOT install it and tell the user.

## The loop

Draft → test → grade → improve → repeat until the user is happy. A full eval loop is optional when the user just wants a skill built — then validate + verify discoverability and deliver.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Research | `skills/research/SKILL.md` | Find the best existing versions, read and safety-scan them |
| 2. Drafting | `skills/drafting/SKILL.md` | Write the Muse-native SKILL.md + sub-skills |
| 3. Testing | `skills/testing/SKILL.md` | Test prompts, with-skill vs baseline runs |
| 4. Grading | `skills/grading/SKILL.md` | Grade outputs, aggregate, analyse, show the user |
| 5. Packaging | `skills/packaging/SKILL.md` | Validate, check discoverability, save, report |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Where things live

- Skills: `~/.claude/skills/<skill-name>/` — main SKILL.md + `skills/<phase>/SKILL.md` sub-skills.
- Kept from the Anthropic original, still used: `scripts/` (`quick_validate.py`, `aggregate_benchmark.py`, `package_skill.py` — do NOT modify or delete anything under `scripts/`, especially `quick_validate.py`), `agents/` (`grader.md`, `comparator.md`, `analyzer.md` — read when spawning those agents), `references/schemas.md` (JSON schemas for evals, grading, benchmark).
- Eval workspaces: `<skill-name>-workspace/` next to the skill directory, `iteration-1/`, `iteration-2/`, …

## Communicating with the user

Explain in plain language, in the user's language. Don't use jargon ("evaluation", "benchmark", "assertion") without a short explanation unless the user clearly knows it. Report one skill at a time: what it does, how the Muse version is better, validation result. Never claim a skill is validated without running the validator.
