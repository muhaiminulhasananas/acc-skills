# continuous-learning-v2 — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Python versions

_Source area: `SKILL.md`._

Start **Python versions** from the contract, not from habit. Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Concretely, `instinct-cli.py`, `prune --quiet`, `CLV2_SKIP_PYTHON_EOL_NOTICE=1`, `CLV2_SKIP_PYTHON_EOL_NOTICE`, `--quiet` must keep their documented meaning.

**Key specifics to preserve**

- `instinct-cli.py` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `prune --quiet` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_SKIP_PYTHON_EOL_NOTICE=1` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_SKIP_PYTHON_EOL_NOTICE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--quiet` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Observer platform support

_Source area: `SKILL.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Applied to **Observer platform support**, the concrete surface is `observer.enabled: true`, `observe.sh`, `observer-start.log`, `ECC_OBSERVER_NOSURVIVE_WARN_AFTER`, `WSL2`, `MSYS2`.

**Key specifics to preserve**

- `observer.enabled: true` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `observe.sh` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `observer-start.log` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ECC_OBSERVER_NOSURVIVE_WARN_AFTER` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `WSL2` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MSYS2` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## File Structure

_Source area: `SKILL.md`._

**File Structure** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `XDG_DATA_HOME`, `git remote`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `XDG_DATA_HOME` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git remote` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Instinct Promotion (Project -> Global)

_Source area: `SKILL.md`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Instinct Promotion (Project -> Global)**, the concrete surface is `/evolve`, `--dry-run`, `python3 instinct-cli`.

**Key specifics to preserve**

- `/evolve` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--dry-run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `python3 instinct-cli` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Confidence Scoring

_Source area: `SKILL.md`._

Start **Confidence Scoring** from the contract, not from habit. Relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules.

**Procedure**

1. Cap volume and honour opt-outs immediately.
2. Define the ideal profile and disqualifiers before searching.
3. Score signals with published weights; keep the raw evidence.
4. Find the warmest legitimate path before going cold.
5. Draft from a specific, verifiable observation about the person.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Why Hooks vs Skills for Observation?

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Why Hooks vs Skills for Observation?**, that means naming the exact inputs, outputs and failure modes before touching anything.

**Procedure**

1. Classify findings against the criteria, not by gut feel.
2. Keep unverified claims labelled as unverified.
3. End with a decision, owners and next steps.
4. State the scope and the criteria before collecting evidence.
5. Record each observation with its source and time.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Backward Compatibility

_Source area: `SKILL.md`._

Start **Backward Compatibility** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `~/.claude/homunculus/instincts/`, `scripts/migrate-homunculus.sh`, `~/.claude/skills/learned/` must keep their documented meaning.

**Key specifics to preserve**

- `~/.claude/homunculus/instincts/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `scripts/migrate-homunculus.sh` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `~/.claude/skills/learned/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Privacy

_Source area: `SKILL.md`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Privacy**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Related

_Source area: `SKILL.md`._

Start **Related** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `GitHub` must keep their documented meaning.

## Scope Decision Guide

_Source area: `agents/observer.md`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Scope Decision Guide**, the concrete surface is `skills/continuous-learning-v2/SKILL.md`, `scope: project`, `SKILL`.

**Key specifics to preserve**

- `skills/continuous-learning-v2/SKILL.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `scope: project` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SKILL` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Observer Agent

_Source area: `agents/observer.md`._

Start **Observer Agent** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Procedure**

1. Let explicit user instruction always outrank a learned lesson.
2. Observe cheaply; never block the real work to log.
3. Distill repeated patterns, not single anecdotes.
4. Score confidence from confirming and contradicting evidence.
5. Default scope to the project; promote only on cross-project evidence.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## When to Run

_Source area: `agents/observer.md`._

**When to Run** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `SIGUSR1`, `5 minutes`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Input

_Source area: `agents/observer.md`._

Start **Input** from the contract, not from habit. Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Concretely, `${XDG_DATA_HOME:-~/.local/share}/ecc-homunculus/observations.jsonl`, `XDG_DATA_HOME`, `tool_start`, `project_id`, `project_name`, `tool_complete`, `ecc-homunculus/observations.jsonl`, `npm test` must keep their documented meaning.

**Key specifics to preserve**

- `${XDG_DATA_HOME:-~/.local/share}/ecc-homunculus/observations.jsonl` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `XDG_DATA_HOME` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tool_start` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_name` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tool_complete` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ecc-homunculus/observations.jsonl` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `npm test` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Pattern Detection

_Source area: `agents/observer.md`._

**Pattern Detection** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.
