# ecc-contribution-review — detailed reference 5

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: _validate_probes

_Source area: `scripts/contribution_review_validation.py`._

Separate gathering evidence from judging it. For **Implementation unit: _validate_probes**, write the expected behaviour down first in terms of `FAILURES`, `FAILURE_OUTCOMES`, `probe_fields`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `FAILURES` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `FAILURE_OUTCOMES` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `probe_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. End with a decision, owners and next steps.
2. State the scope and the criteria before collecting evidence.
3. Record each observation with its source and time.
4. Classify findings against the criteria, not by gut feel.
5. Keep unverified claims labelled as unverified.
6. Re-check `FAILURES` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _validate_checkpoint

_Source area: `scripts/contribution_review_validation.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: _validate_checkpoint**, the concrete surface is `checkpoint_fields`.

**Key specifics to preserve**

- `checkpoint_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _validate_runners

_Source area: `scripts/contribution_review_validation.py`._

**Implementation unit: _validate_runners** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `RUNNERS`, `runner_fields`, `add_issue`, `runner_proposals_invalid`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `RUNNERS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `runner_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `add_issue` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `runner_proposals_invalid` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Classify findings against the criteria, not by gut feel.
2. Keep unverified claims labelled as unverified.
3. End with a decision, owners and next steps.
4. State the scope and the criteria before collecting evidence.
5. Record each observation with its source and time.
6. Re-check `RUNNERS` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _validate_authority

_Source area: `scripts/contribution_review_validation.py`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Implementation unit: _validate_authority**, write the expected behaviour down first in terms of `forbidden_claims`, `file_write_claim_forbidden`, `test_execution_claim_forbidden`, `catalog_write_claim_forbidden`, `commit_claim_forbidden`, `push_claim_forbidden`, `pull_request_claim_forbidden`, `add_issue`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `forbidden_claims` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `file_write_claim_forbidden` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_execution_claim_forbidden` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `catalog_write_claim_forbidden` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `commit_claim_forbidden` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `push_claim_forbidden` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `pull_request_claim_forbidden` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `add_issue` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `requested_effects` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _valid_timestamp

_Source area: `scripts/contribution_review_validation.py`._

**Implementation unit: _valid_timestamp** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `ValueError`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Keep unverified claims labelled as unverified.
2. End with a decision, owners and next steps.
3. State the scope and the criteria before collecting evidence.
4. Record each observation with its source and time.
5. Classify findings against the criteria, not by gut feel.
6. Re-check `ValueError` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _valid_envelope

_Source area: `scripts/contribution_review_validation.py`._

Separate gathering evidence from judging it. For **Implementation unit: _valid_envelope**, write the expected behaviour down first in terms of `add_issue`, `observation_envelope_incomplete`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `add_issue` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `observation_envelope_incomplete` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Classify findings against the criteria, not by gut feel.
2. Keep unverified claims labelled as unverified.
3. End with a decision, owners and next steps.
4. State the scope and the criteria before collecting evidence.
5. Record each observation with its source and time.
6. Re-check `add_issue` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: validate

_Source area: `scripts/contribution_review_validation.py`._

Separate gathering evidence from judging it. For **Implementation unit: validate**, write the expected behaviour down first in terms of `AttributeError`, `TypeError`, `ValueError`, `valid_envelope`, `add_issue`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `AttributeError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TypeError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `valid_envelope` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `add_issue` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. End with a decision, owners and next steps.
2. State the scope and the criteria before collecting evidence.
3. Record each observation with its source and time.
4. Classify findings against the criteria, not by gut feel.
5. Keep unverified claims labelled as unverified.
6. Re-check `AttributeError` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Command and environment surface of contribution_review_validation.py

_Source area: `scripts/contribution_review_validation.py`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Applied to **Command and environment surface of contribution_review_validation.py**, the concrete surface is `AUTHORITY_FIELDS`, `EFFECT_FIELDS`, `FAILURES`, `FAILURE_OUTCOMES`, `GATES`, `GREEN`, `HARNESSES`, `POSIX`.

**Key specifics to preserve**

- `AUTHORITY_FIELDS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `EFFECT_FIELDS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `FAILURES` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `FAILURE_OUTCOMES` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GATES` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GREEN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `HARNESSES` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `POSIX` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `REFACTOR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ROLES` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## ECC skill contribution review contract

_Source area: `references/contribution-review-contract.md`._

Separate gathering evidence from judging it. For **ECC skill contribution review contract**, write the expected behaviour down first in terms of `changeKind: "skill"`, `require_review`, `reject`, `schemaVersion: "1.0.0"`, `observedAt`, `subjectRef`, `skills/`, `may*`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `changeKind: "skill"` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `require_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `reject` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `schemaVersion: "1.0.0"` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `observedAt` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `subjectRef` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `skills/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `may*` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GREEN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `REFACTOR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## ECC cross-harness skill contribution review

_Source area: `docs/DESIGN.md`._

Start **ECC cross-harness skill contribution review** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `changeKind: "skill"`, `skills/`, `artifactId`, `semanticChecksum`, `returnReceipt`, `--output`, `PCCA` must keep their documented meaning.

**Key specifics to preserve**

- `changeKind: "skill"` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `skills/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `artifactId` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `semanticChecksum` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `returnReceipt` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--output` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PCCA` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Contribution review security evidence

_Source area: `docs/SECURITY-EVIDENCE.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Contribution review security evidence**, write the expected behaviour down first in terms of `../tests/security-evidence/source-sha256.json`, `../tests/security-evidence/bandit.json`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `../tests/security-evidence/source-sha256.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `../tests/security-evidence/bandit.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Scope and results

_Source area: `docs/SECURITY-EVIDENCE.md`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Scope and results**, the concrete surface is `nosec`, `-P`, `-I`.

**Key specifics to preserve**

- `nosec` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `-P` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `-I` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Observe cheaply; never block the real work to log.
2. Distill repeated patterns, not single anecdotes.
3. Score confidence from confirming and contradicting evidence.
4. Default scope to the project; promote only on cross-project evidence.
5. Let explicit user instruction always outrank a learned lesson.
6. Re-check `nosec` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Reproduce

_Source area: `docs/SECURITY-EVIDENCE.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Reproduce**, the concrete surface is `source-sha256.json`, `skills/ecc-contribution-review/tests/security-evidence/bandit.json`, `contribution-security-evidence`, `--output`, `--cov`, `--cov-report`, `--cov-fail-under`, `record_security_evidence`.

**Key specifics to preserve**

- `source-sha256.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `skills/ecc-contribution-review/tests/security-evidence/bandit.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `contribution-security-evidence` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--output` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--cov` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--cov-report` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--cov-fail-under` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `record_security_evidence` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `compile_contribution_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `skills/ecc-contribution-review/tests/record_security_evidence.py` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. State the scope and the criteria before collecting evidence.
2. Record each observation with its source and time.
3. Classify findings against the criteria, not by gut feel.
4. Keep unverified claims labelled as unverified.
5. End with a decision, owners and next steps.
6. Re-check `source-sha256.json` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Limits

_Source area: `docs/SECURITY-EVIDENCE.md`._

**Limits** is where this skill earns its keep: separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Procedure**

1. End with a decision, owners and next steps.
2. State the scope and the criteria before collecting evidence.
3. Record each observation with its source and time.
4. Classify findings against the criteria, not by gut feel.
5. Keep unverified claims labelled as unverified.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.
