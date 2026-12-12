# ecc-contribution-review — detailed reference 3

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Command and environment surface of test_packet_review_fixes.py

_Source area: `tests/test_packet_review_fixes.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Command and environment surface of test_packet_review_fixes.py**, the concrete surface is `DESIGN`, `WORKFLOW`.

**Key specifics to preserve**

- `DESIGN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `WORKFLOW` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Write the failing case first and watch it fail for the expected reason.
2. Add the minimal implementation or configuration change.
3. Re-run the narrow test, then the surrounding suite.
4. Check boundary inputs: empty, maximum, malformed, and concurrent where relevant.
5. Re-check `DESIGN` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: observation

_Source area: `tests/test_review_regressions.py`._

Start **Implementation unit: observation** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `ROOT`, `COMPILER`, `TemporaryDirectory`, `ReviewRegressionTests`, `TestCase`, `read_text`, `cli_packet`, `write_text` must keep their documented meaning.

**Key specifics to preserve**

- `ROOT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `COMPILER` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TemporaryDirectory` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ReviewRegressionTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cli_packet` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `redirect_stdout` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `redirect_stderr` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: cli_packet

_Source area: `tests/test_review_regressions.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: cli_packet**, the concrete surface is `COMPILER`, `TemporaryDirectory`, `ReviewRegressionTests`, `TestCase`, `cli_packet`, `write_text`, `redirect_stdout`, `redirect_stderr`.

**Key specifics to preserve**

- `COMPILER` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TemporaryDirectory` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ReviewRegressionTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cli_packet` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `redirect_stdout` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `redirect_stderr` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `assert_diagnostic` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Classify findings against the criteria, not by gut feel.
2. Keep unverified claims labelled as unverified.
3. End with a decision, owners and next steps.
4. State the scope and the criteria before collecting evidence.
5. Record each observation with its source and time.
6. Re-check `COMPILER` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: ReviewRegressionTests

_Source area: `tests/test_review_regressions.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: ReviewRegressionTests**, the concrete surface is `COMPILER`, `ReviewRegressionTests`, `TestCase`, `assert_diagnostic`, `cli_packet`, `test_unhashable_failure_modes_emit_diagnostics`.

**Key specifics to preserve**

- `COMPILER` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ReviewRegressionTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `assert_diagnostic` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cli_packet` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_unhashable_failure_modes_emit_diagnostics` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Command and environment surface of test_review_regressions.py

_Source area: `tests/test_review_regressions.py`._

**Command and environment surface of test_review_regressions.py** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `COMPILER`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `COMPILER` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: report

_Source area: `tests/test_security_evidence.py`._

Start **Implementation unit: report** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `SCRIPTS`, `SecurityEvidenceTests`, `TestCase`, `TemporaryDirectory`, `source_provenance`, `test_same_line_edit_cannot_be_hidden_by_refreshed_manifest`, `write_text`, `source_hashes` must keep their documented meaning.

**Key specifics to preserve**

- `SCRIPTS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SecurityEvidenceTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TemporaryDirectory` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_provenance` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_same_line_edit_cannot_be_hidden_by_refreshed_manifest` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_hashes` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `refreshed_manifest` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. End with a decision, owners and next steps.
2. State the scope and the criteria before collecting evidence.
3. Record each observation with its source and time.
4. Classify findings against the criteria, not by gut feel.
5. Keep unverified claims labelled as unverified.
6. Re-check `SCRIPTS` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: SecurityEvidenceTests

_Source area: `tests/test_security_evidence.py`._

**Implementation unit: SecurityEvidenceTests** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SCRIPTS`, `SecurityEvidenceTests`, `TestCase`, `TemporaryDirectory`, `ValueError`, `test_same_line_edit_cannot_be_hidden_by_refreshed_manifest`, `write_text`, `source_hashes`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SCRIPTS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SecurityEvidenceTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TemporaryDirectory` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ValueError` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_same_line_edit_cannot_be_hidden_by_refreshed_manifest` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_hashes` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `refreshed_manifest` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Add the minimal implementation or configuration change.
2. Re-run the narrow test, then the surrounding suite.
3. Check boundary inputs: empty, maximum, malformed, and concurrent where relevant.
4. Write the failing case first and watch it fail for the expected reason.
5. Re-check `SCRIPTS` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Command and environment surface of test_security_evidence.py

_Source area: `tests/test_security_evidence.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Command and environment surface of test_security_evidence.py**, the concrete surface is `SCRIPTS`.

**Key specifics to preserve**

- `SCRIPTS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: run_cli

_Source area: `tests/test_security_regression.py`._

**Implementation unit: run_cli** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `COMPILER`, `SKILL`, `--output`, `SecurityRegressionTests`, `TestCase`, `run_cli`, `redirect_stdout`, `redirect_stderr`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `COMPILER` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SKILL` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--output` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SecurityRegressionTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `run_cli` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `redirect_stdout` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `redirect_stderr` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_unsafe_repository_paths_are_rejected` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `safe_repo_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. State the scope and the criteria before collecting evidence.
2. Record each observation with its source and time.
3. Classify findings against the criteria, not by gut feel.
4. Keep unverified claims labelled as unverified.
5. End with a decision, owners and next steps.
6. Re-check `COMPILER` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: SecurityRegressionTests

_Source area: `tests/test_security_regression.py`._

**Implementation unit: SecurityRegressionTests** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `COMPILER`, `SKILL`, `ROOT`, `SecurityRegressionTests`, `TestCase`, `test_unsafe_repository_paths_are_rejected`, `safe_repo_path`, `test_recorded_security_evidence_matches_source`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `COMPILER` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SKILL` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ROOT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SecurityRegressionTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_unsafe_repository_paths_are_rejected` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `safe_repo_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_recorded_security_evidence_matches_source` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `relative_to` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Command and environment surface of test_security_regression.py

_Source area: `tests/test_security_regression.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Command and environment surface of test_security_regression.py**, the concrete surface is `--output`, `AUTHORITY_FIELDS`, `COMPILER`, `SKILL`.

**Key specifics to preserve**

- `--output` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `AUTHORITY_FIELDS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `COMPILER` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SKILL` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: ValidationFindingsTests

_Source area: `tests/test_validation_findings.py`._

Start **Implementation unit: ValidationFindingsTests** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `ValidationFindingsTests`, `TestCase`, `test_add_issue_returns_new_list_without_mutating_caller`, `add_issue`, `test_section_validators_leave_caller_owned_lists_unchanged` must keep their documented meaning.

**Key specifics to preserve**

- `ValidationFindingsTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_add_issue_returns_new_list_without_mutating_caller` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `add_issue` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_section_validators_leave_caller_owned_lists_unchanged` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Re-run the narrow test, then the surrounding suite.
2. Check boundary inputs: empty, maximum, malformed, and concurrent where relevant.
3. Write the failing case first and watch it fail for the expected reason.
4. Add the minimal implementation or configuration change.
5. Re-check `ValidationFindingsTests` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: is_sha256

_Source area: `scripts/contribution_review_validation.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: is_sha256**, the concrete surface is `POSIX`, `PurePosixPath`, `is_sha256`, `is_finite_number`, `safe_repo_path`, `is_absolute`, `as_posix`.

**Key specifics to preserve**

- `POSIX` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PurePosixPath` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_sha256` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_finite_number` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `safe_repo_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_absolute` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `as_posix` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Record each observation with its source and time.
2. Classify findings against the criteria, not by gut feel.
3. Keep unverified claims labelled as unverified.
4. End with a decision, owners and next steps.
5. State the scope and the criteria before collecting evidence.
6. Re-check `POSIX` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: is_finite_number

_Source area: `scripts/contribution_review_validation.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: is_finite_number**, the concrete surface is `POSIX`, `PurePosixPath`, `is_finite_number`, `safe_repo_path`, `is_absolute`, `as_posix`, `add_issue`.

**Key specifics to preserve**

- `POSIX` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PurePosixPath` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_finite_number` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `safe_repo_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `is_absolute` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `as_posix` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `add_issue` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Classify findings against the criteria, not by gut feel.
2. Keep unverified claims labelled as unverified.
3. End with a decision, owners and next steps.
4. State the scope and the criteria before collecting evidence.
5. Record each observation with its source and time.
6. Re-check `POSIX` against the requirement before moving on; most defects here are contract drift, not logic errors.
