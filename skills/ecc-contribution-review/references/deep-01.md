# ecc-contribution-review — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## ECC Skill Contribution Review Packet

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **ECC Skill Contribution Review Packet**, the concrete surface is `changeKind: "skill"`, `skills/`.

**Key specifics to preserve**

- `changeKind: "skill"` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `skills/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Workflow

_Source area: `SKILL.md`._

**Workflow** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `skills/`, `--output`, `require_review`, `HEAD`, `compile_contribution_review`, `skills/ecc-contribution-review/templates/contribution-review-observation.json`, `.memory-kit/contribution-review-observation.json`, `skills/ecc-contribution-review/scripts/compile_contribution_review.py`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `skills/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--output` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `require_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `HEAD` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `compile_contribution_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `skills/ecc-contribution-review/templates/contribution-review-observation.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.memory-kit/contribution-review-observation.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `skills/ecc-contribution-review/scripts/compile_contribution_review.py` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.memory-kit/ecc-contribution-review.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `python3 skills` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Keep unverified claims labelled as unverified.
2. End with a decision, owners and next steps.
3. State the scope and the criteria before collecting evidence.
4. Record each observation with its source and time.
5. Classify findings against the criteria, not by gut feel.
6. Re-check `skills/` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Local Contract

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Local Contract**, the concrete surface is `WORKFLOW`, `DESIGN`, `docs/WORKFLOW.md`, `docs/DESIGN.md`, `references/contribution-review-contract.md`.

**Key specifics to preserve**

- `WORKFLOW` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `DESIGN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `docs/WORKFLOW.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `docs/DESIGN.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `references/contribution-review-contract.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: source_hashes

_Source area: `tests/record_security_evidence.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: source_hashes**, the concrete surface is `SCRIPTS`, `BANDIT_VERSION`, `ValueError`, `RuntimeError`, `TemporaryDirectory`, `source_hashes`, `relative_to`, `as_posix`.

**Key specifics to preserve**

- `SCRIPTS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `BANDIT_VERSION` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `RuntimeError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TemporaryDirectory` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_hashes` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `relative_to` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `as_posix` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_bytes` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `validate_report` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Classify findings against the criteria, not by gut feel.
2. Keep unverified claims labelled as unverified.
3. End with a decision, owners and next steps.
4. State the scope and the criteria before collecting evidence.
5. Record each observation with its source and time.
6. Re-check `SCRIPTS` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: validate_report

_Source area: `tests/record_security_evidence.py`._

**Implementation unit: validate_report** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `BANDIT_VERSION`, `SCRIPTS`, `ValueError`, `RuntimeError`, `TemporaryDirectory`, `validate_report`, `source_provenance`, `source_hashes`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `BANDIT_VERSION` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SCRIPTS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `RuntimeError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TemporaryDirectory` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `validate_report` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_provenance` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_hashes` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `as_posix` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: record

_Source area: `tests/record_security_evidence.py`._

Start **Implementation unit: record** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `BANDIT_VERSION`, `SCRIPTS`, `RuntimeError`, `TemporaryDirectory`, `source_hashes`, `as_posix`, `read_text`, `source_provenance` must keep their documented meaning.

**Key specifics to preserve**

- `BANDIT_VERSION` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SCRIPTS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `RuntimeError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TemporaryDirectory` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_hashes` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `as_posix` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_provenance` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Classify findings against the criteria, not by gut feel.
2. Keep unverified claims labelled as unverified.
3. End with a decision, owners and next steps.
4. State the scope and the criteria before collecting evidence.
5. Record each observation with its source and time.
6. Re-check `BANDIT_VERSION` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Command and environment surface of record_security_evidence.py

_Source area: `tests/record_security_evidence.py`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **Command and environment surface of record_security_evidence.py**, the concrete surface is `--output`, `BANDIT_VERSION`, `SCRIPTS`.

**Key specifics to preserve**

- `--output` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `BANDIT_VERSION` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SCRIPTS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Encode output for its exact context (HTML, JS, URL, SQL, shell).
2. Log security-relevant decisions without logging secrets.
3. Identify the trust boundary and who can reach it.
4. Validate type, length, range and allow-list membership at entry.
5. Authorise the actor against the specific record, not just a role.
6. Re-check `--output` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: main

_Source area: `scripts/compile_contribution_review.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: main**, the concrete surface is `--output`, `ArgumentParser`, `UnicodeError`, `ValueError`, `RecursionError`, `add_argument`, `parse_args`, `read_text`.

**Key specifics to preserve**

- `--output` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ArgumentParser` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `UnicodeError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `RecursionError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `add_argument` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_args` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parse_constant` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `reject_nonstandard_json_number` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. End with a decision, owners and next steps.
2. State the scope and the criteria before collecting evidence.
3. Record each observation with its source and time.
4. Classify findings against the criteria, not by gut feel.
5. Keep unverified claims labelled as unverified.
6. Re-check `--output` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: canonical

_Source area: `scripts/compile_contribution_review.py`._

**Implementation unit: canonical** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `ValueError`, `sort_keys`, `ensure_ascii`, `reject_nonstandard_json_number`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `sort_keys` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ensure_ascii` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `reject_nonstandard_json_number` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: checksum

_Source area: `scripts/compile_contribution_review.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: checksum**, the concrete surface is `ValueError`, `sort_keys`, `ensure_ascii`, `reject_nonstandard_json_number`, `change_intent`, `repo_identity`.

**Key specifics to preserve**

- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `sort_keys` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ensure_ascii` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `reject_nonstandard_json_number` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `change_intent` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `repo_identity` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Keep unverified claims labelled as unverified.
2. End with a decision, owners and next steps.
3. State the scope and the criteria before collecting evidence.
4. Record each observation with its source and time.
5. Classify findings against the criteria, not by gut feel.
6. Re-check `ValueError` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: reject_nonstandard_json_number

_Source area: `scripts/compile_contribution_review.py`._

**Implementation unit: reject_nonstandard_json_number** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `ValueError`, `reject_nonstandard_json_number`, `change_intent`, `repo_identity`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `reject_nonstandard_json_number` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `change_intent` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `repo_identity` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: mapping

_Source area: `scripts/compile_contribution_review.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: mapping**, the concrete surface is `change_intent`, `repo_identity`.

**Key specifics to preserve**

- `change_intent` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `repo_identity` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Record each observation with its source and time.
2. Classify findings against the criteria, not by gut feel.
3. Keep unverified claims labelled as unverified.
4. End with a decision, owners and next steps.
5. State the scope and the criteria before collecting evidence.
6. Re-check `change_intent` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: sequence

_Source area: `scripts/compile_contribution_review.py`._

Start **Implementation unit: sequence** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Concretely, `change_intent`, `repo_identity` must keep their documented meaning.

**Key specifics to preserve**

- `change_intent` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `repo_identity` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Compose sequences with explicit offsets and overlaps.
2. Preview at the first, middle and last frame.
3. Express start, duration and easing in frames or seconds explicitly.
4. Interpolate with clamped ranges so values cannot overshoot unexpectedly.
5. Re-check `change_intent` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _packet_identity

_Source area: `scripts/compile_contribution_review.py`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. For **Implementation unit: _packet_identity**, write the expected behaviour down first in terms of `change_intent`, `repo_identity`, `repo_identit`, then implement to that note. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

**Key specifics to preserve**

- `change_intent` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `repo_identity` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `repo_identit` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Version schema changes as migrations that run forward cleanly.
2. Define tables with explicit types, nullability and constraints.
3. Wrap multi-statement writes in one transaction.
4. Page large result sets; never load unbounded rows.
5. Re-check `change_intent` against the requirement before moving on; most defects here are contract drift, not logic errors.
