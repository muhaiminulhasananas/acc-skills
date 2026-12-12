# ecc-contribution-review — detailed reference 4

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: safe_repo_path

_Source area: `scripts/contribution_review_validation.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: safe_repo_path**, the concrete surface is `POSIX`, `PurePosixPath`, `safe_repo_path`, `is_absolute`, `as_posix`, `add_issue`.

**Key specifics to preserve**

- `POSIX` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PurePosixPath` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `safe_repo_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_absolute` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `as_posix` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `add_issue` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. End with a decision, owners and next steps.
2. State the scope and the criteria before collecting evidence.
3. Record each observation with its source and time.
4. Classify findings against the criteria, not by gut feel.
5. Keep unverified claims labelled as unverified.
6. Re-check `POSIX` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: add_issue

_Source area: `scripts/contribution_review_validation.py`._

An issue report is untrusted input and incomplete evidence. Reproduce or refute it against the actual code and version before labelling, and search for duplicates before creating new work. Applied to **Implementation unit: add_issue**, the concrete surface is `add_issue`, `repo_fields`.

**Key specifics to preserve**

- `add_issue` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `repo_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Reproduce, or record precisely why reproduction failed.
2. Search open and closed issues for duplicates.
3. Classify severity and type with evidence attached.
4. Fetch the full report including environment and version.
5. Locate the implicated code and check recent changes.
6. Re-check `add_issue` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _validate_repo

_Source area: `scripts/contribution_review_validation.py`._

Separate gathering evidence from judging it. For **Implementation unit: _validate_repo**, write the expected behaviour down first in terms of `repo_fields`, `is_sha256`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `repo_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_sha256` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Keep unverified claims labelled as unverified.
2. End with a decision, owners and next steps.
3. State the scope and the criteria before collecting evidence.
4. Record each observation with its source and time.
5. Classify findings against the criteria, not by gut feel.
6. Re-check `repo_fields` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _validate_intent

_Source area: `scripts/contribution_review_validation.py`._

Start **Implementation unit: _validate_intent** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `intent_fields`, `safe_repo_path` must keep their documented meaning.

**Key specifics to preserve**

- `intent_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `safe_repo_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Keep unverified claims labelled as unverified.
2. End with a decision, owners and next steps.
3. State the scope and the criteria before collecting evidence.
4. Record each observation with its source and time.
5. Classify findings against the criteria, not by gut feel.
6. Re-check `intent_fields` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _validate_surface

_Source area: `scripts/contribution_review_validation.py`._

Start **Implementation unit: _validate_surface** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `surface_fields`, `mirror_targets` must keep their documented meaning.

**Key specifics to preserve**

- `surface_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `mirror_targets` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. State the scope and the criteria before collecting evidence.
2. Record each observation with its source and time.
3. Classify findings against the criteria, not by gut feel.
4. Keep unverified claims labelled as unverified.
5. End with a decision, owners and next steps.
6. Re-check `surface_fields` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _validate_artifacts

_Source area: `scripts/contribution_review_validation.py`._

Start **Implementation unit: _validate_artifacts** from the contract, not from habit. Friction should be proportional to risk: pause once before the first mutation of a target to force concrete facts, gate destructive commands every time, and keep reads completely free so investigation is never discouraged. Concretely, `ROLES`, `artifact_fields`, `artifact_paths`, `artifact_bad`, `source_of_truth`, `safe_repo_path`, `is_sha256` must keep their documented meaning.

**Key specifics to preserve**

- `ROLES` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `artifact_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `artifact_paths` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `artifact_bad` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_of_truth` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `safe_repo_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_sha256` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _parity_targets_valid

_Source area: `scripts/contribution_review_validation.py`._

Separate gathering evidence from judging it. For **Implementation unit: _parity_targets_valid**, write the expected behaviour down first in terms of `canonical_content`, `target_fields`, `safe_repo_path`, `parity_fields`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `canonical_content` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `target_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `safe_repo_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parity_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _validate_parity

_Source area: `scripts/contribution_review_validation.py`._

Separate gathering evidence from judging it. For **Implementation unit: _validate_parity**, write the expected behaviour down first in terms of `parity_fields`, `canonical_content`, `artifact_by_path`, `expected_roles`, `parity_artifacts_bad`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `parity_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `canonical_content` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `artifact_by_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `expected_roles` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `parity_artifacts_bad` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Record each observation with its source and time.
2. Classify findings against the criteria, not by gut feel.
3. Keep unverified claims labelled as unverified.
4. End with a decision, owners and next steps.
5. State the scope and the criteria before collecting evidence.
6. Re-check `parity_fields` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _validate_catalog

_Source area: `scripts/contribution_review_validation.py`._

**Implementation unit: _validate_catalog** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `catalog_fields`, `count_pairs`, `counts_valid`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `catalog_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `count_pairs` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `counts_valid` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _validate_gates

_Source area: `scripts/contribution_review_validation.py`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Implementation unit: _validate_gates**, write the expected behaviour down first in terms of `GATES`, `validation_fields`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `GATES` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `validation_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Identify the trust boundary and who can reach it.
2. Validate type, length, range and allow-list membership at entry.
3. Authorise the actor against the specific record, not just a role.
4. Encode output for its exact context (HTML, JS, URL, SQL, shell).
5. Log security-relevant decisions without logging secrets.
6. Re-check `GATES` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _validate_tdd

_Source area: `scripts/contribution_review_validation.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: _validate_tdd**, the concrete surface is `tdd_fields`, `coverage_fields`.

**Key specifics to preserve**

- `tdd_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `coverage_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Keep unverified claims labelled as unverified.
2. End with a decision, owners and next steps.
3. State the scope and the criteria before collecting evidence.
4. Record each observation with its source and time.
5. Classify findings against the criteria, not by gut feel.
6. Re-check `tdd_fields` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _validate_security

_Source area: `scripts/contribution_review_validation.py`._

**Implementation unit: _validate_security** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `security_fields`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `security_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _validate_budget

_Source area: `scripts/contribution_review_validation.py`._

Start **Implementation unit: _validate_budget** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `budget_fields`, `budget_pairs`, `is_finite_number` must keep their documented meaning.

**Key specifics to preserve**

- `budget_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `budget_pairs` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_finite_number` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. End with a decision, owners and next steps.
2. State the scope and the criteria before collecting evidence.
3. Record each observation with its source and time.
4. Classify findings against the criteria, not by gut feel.
5. Keep unverified claims labelled as unverified.
6. Re-check `budget_fields` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _validate_commit

_Source area: `scripts/contribution_review_validation.py`._

**Implementation unit: _validate_commit** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `commit_fields`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `commit_fields` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Classify findings against the criteria, not by gut feel.
2. Keep unverified claims labelled as unverified.
3. End with a decision, owners and next steps.
4. State the scope and the criteria before collecting evidence.
5. Record each observation with its source and time.
6. Re-check `commit_fields` against the requirement before moving on; most defects here are contract drift, not logic errors.
