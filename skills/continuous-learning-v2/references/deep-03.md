# continuous-learning-v2 — detailed reference 3

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## User Corrections

_Source area: `agents/observer.md`._

**User Corrections** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Procedure**

1. Distill repeated patterns, not single anecdotes.
2. Score confidence from confirming and contradicting evidence.
3. Default scope to the project; promote only on cross-project evidence.
4. Let explicit user instruction always outrank a learned lesson.
5. Observe cheaply; never block the real work to log.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Error Resolutions

_Source area: `agents/observer.md`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Error Resolutions**, that means naming the exact inputs, outputs and failure modes before touching anything.

**Procedure**

1. Let explicit user instruction always outrank a learned lesson.
2. Observe cheaply; never block the real work to log.
3. Distill repeated patterns, not single anecdotes.
4. Score confidence from confirming and contradicting evidence.
5. Default scope to the project; promote only on cross-project evidence.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Repeated Workflows

_Source area: `agents/observer.md`._

**Repeated Workflows** is where this skill earns its keep: separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Procedure**

1. Record each observation with its source and time.
2. Classify findings against the criteria, not by gut feel.
3. Keep unverified claims labelled as unverified.
4. End with a decision, owners and next steps.
5. State the scope and the criteria before collecting evidence.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Tool Preferences

_Source area: `agents/observer.md`._

Start **Tool Preferences** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Procedure**

1. Distill repeated patterns, not single anecdotes.
2. Score confidence from confirming and contradicting evidence.
3. Default scope to the project; promote only on cross-project evidence.
4. Let explicit user instruction always outrank a learned lesson.
5. Observe cheaply; never block the real work to log.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Output

_Source area: `agents/observer.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Output**, the concrete surface is `${XDG_DATA_HOME:-~/.local/share}/ecc-homunculus/instincts/personal/`, `XDG_DATA_HOME`.

## Project-Scoped Instinct (default)

_Source area: `agents/observer.md`._

Start **Project-Scoped Instinct (default)** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `project_id`, `project_name` must keep their documented meaning.

## Global Instinct (universal patterns)

_Source area: `agents/observer.md`._

Start **Global Instinct (universal patterns)** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Procedure**

1. Observe cheaply; never block the real work to log.
2. Distill repeated patterns, not single anecdotes.
3. Score confidence from confirming and contradicting evidence.
4. Default scope to the project; promote only on cross-project evidence.
5. Let explicit user instruction always outrank a learned lesson.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Confidence Calculation

_Source area: `agents/observer.md`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Confidence Calculation**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Instinct Promotion (Project → Global)

_Source area: `agents/observer.md`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Instinct Promotion (Project → Global)**, the concrete surface is `instinct-cli.py promote`, `/evolve`.

## Important Guidelines

_Source area: `agents/observer.md`._

**Important Guidelines** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `project_id`, `project_name`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Example Analysis Session

_Source area: `agents/observer.md`._

Start **Example Analysis Session** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `tool_start`, `project_id`, `project_name`, `tool_complete`, `src/hooks/useAuth.ts` must keep their documented meaning.

**Key specifics to preserve**

- `tool_start` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `project_name` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tool_complete` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `src/hooks/useAuth.ts` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Integration with Skill Creator

_Source area: `agents/observer.md`._

Learned behaviour must stay inspectable, scoped and reversible. For **Integration with Skill Creator**, write the expected behaviour down first in terms of `source: "repo-analysis"`, `source_repo: "https://github.com/..."`, `scope: "project"`, `source_repo`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: _clv2_resolve_python_cmd

_Source area: `scripts/detect-project.sh`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **Implementation unit: _clv2_resolve_python_cmd**, the concrete surface is `CLV2_PYTHON_CMD`, `CLV2_OBSERVER_PROMPT_PATTERN`, `python3
    return`, `python
    return`.

## Implementation unit: _clv2_normalize_remote_url

_Source area: `scripts/detect-project.sh`._

Start **Implementation unit: _clv2_normalize_remote_url** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `--porcelain`, `is_network` must keep their documented meaning.
