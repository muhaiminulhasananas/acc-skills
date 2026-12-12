# ecc-contribution-review — detailed reference 6

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Skill contribution workflow

_Source area: `docs/WORKFLOW.md`._

Separate gathering evidence from judging it. For **Skill contribution workflow**, write the expected behaviour down first in terms of `changeKind: "skill"`, `skills/`, `GREEN`, `REFACTOR`, `HEAD`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `changeKind: "skill"` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `skills/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GREEN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `REFACTOR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `HEAD` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Keep unverified claims labelled as unverified.
2. End with a decision, owners and next steps.
3. State the scope and the criteria before collecting evidence.
4. Record each observation with its source and time.
5. Classify findings against the criteria, not by gut feel.
6. Re-check `changeKind: "skill"` against the requirement before moving on; most defects here are contract drift, not logic errors.
