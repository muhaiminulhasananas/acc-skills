# continuous-learning-v2 — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Continuous Learning v2.1 - Instinct

_Source area: `SKILL.md`._

Learned behaviour must stay inspectable, scoped and reversible. For **Continuous Learning v2.1 - Instinct**, write the expected behaviour down first, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Procedure**

1. Score confidence from confirming and contradicting evidence.
2. Default scope to the project; promote only on cross-project evidence.
3. Let explicit user instruction always outrank a learned lesson.
4. Observe cheaply; never block the real work to log.
5. Distill repeated patterns, not single anecdotes.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## When to Activate

_Source area: `SKILL.md`._

**When to Activate** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## What's New in v2.1

_Source area: `SKILL.md`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **What's New in v2.1**, the concrete surface is `~/.claude/homunculus/`, `${XDG_DATA_HOME:-~/.local/share}/ecc-homunculus/projects/<hash>/`, `XDG_DATA_HOME`, `git remote`.

## What's New in v2 (vs v1)

_Source area: `SKILL.md`._

Start **What's New in v2 (vs v1)** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `PreToolUse`, `PostToolUse` must keep their documented meaning.

**Key specifics to preserve**

- `PreToolUse` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PostToolUse` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## The Instinct Model

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **The Instinct Model**, the concrete surface is `project`, `global`, `project_id`, `project_name`.

## How It Works

_Source area: `SKILL.md`._

Start **How It Works** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `PATTERN`, `DETECTION`, `GLOBAL`, `commands/new-feature.md`, `skills/testing-workflow.md`, `agents/refactor-specialist.md`, `git repo`, `git remote` must keep their documented meaning.

## Project Detection

_Source area: `SKILL.md`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Project Detection**, the concrete surface is `CLAUDE_PROJECT_DIR`, `git remote get-url origin`, `git rev-parse --show-toplevel`, `a1b2c3d4e5f6`, `${XDG_DATA_HOME:-~/.local/share}/ecc-homunculus/projects.json`, `XDG_DATA_HOME`, `--show-toplevel`, `ecc-homunculus/projects.json`.

## Data Directory

_Source area: `SKILL.md`._

**Data Directory** is where this skill earns its keep: keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. The identifiers that pin it down are `~/.claude`, `CLV2_HOMUNCULUS_DIR`, `$XDG_DATA_HOME/ecc-homunculus`, `$HOME/.local/share/ecc-homunculus`, `~/.claude/homunculus`, `XDG_DATA_HOME`, `HOME`, `skills/continuous-learning-v2/scripts/migrate-homunculus.sh`. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Quick Start

_Source area: `SKILL.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Quick Start**, write the expected behaviour down first, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

**Procedure**

1. Document how to rotate or revoke each credential.
2. List each required value, its type, and a safe example.
3. Validate presence and shape during startup.
4. Separate per-environment values from shared defaults.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Enable Observation Hooks

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. For **Enable Observation Hooks**, write the expected behaviour down first in terms of `settings.json`, `hooks/hooks.json`, `observe.sh`, `~/.claude/settings.json`, `PreToolUse`, `PostToolUse`, `${CLAUDE_PLUGIN_ROOT}`, `~/.claude/skills`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `settings.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `hooks/hooks.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `observe.sh` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `~/.claude/settings.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PreToolUse` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PostToolUse` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `${CLAUDE_PLUGIN_ROOT}` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `~/.claude/skills` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE_PLUGIN_ROOT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.claude/settings.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Initialize Directory Structure

_Source area: `SKILL.md`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Initialize Directory Structure**, the concrete surface is `XDG_DATA_HOME`, `HOME`, `git repo`.

**Key specifics to preserve**

- `XDG_DATA_HOME` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `HOME` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git repo` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Use the Instinct Commands

_Source area: `SKILL.md`._

Start **Use the Instinct Commands** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Procedure**

1. Distill repeated patterns, not single anecdotes.
2. Score confidence from confirming and contradicting evidence.
3. Default scope to the project; promote only on cross-project evidence.
4. Let explicit user instruction always outrank a learned lesson.
5. Observe cheaply; never block the real work to log.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Commands

_Source area: `SKILL.md`._

**Commands** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `/instinct-status`, `/evolve`, `/instinct-export`, `/instinct-import <file>`, `/promote [id]`, `/projects`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Configuration

_Source area: `SKILL.md`._

Start **Configuration** from the contract, not from habit. Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Concretely, `config.json`, `observer.enabled`, `false`, `observer.run_interval_minutes`, `observer.min_observations_to_analyze`, `20`, `instinct-cli.py`, `observe.sh` must keep their documented meaning.

**Key specifics to preserve**

- `config.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `observer.enabled` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `false` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `observer.run_interval_minutes` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `observer.min_observations_to_analyze` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `20` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instinct-cli.py` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `observe.sh` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `run_interval_minutes` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `min_observations_to_analyze` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
