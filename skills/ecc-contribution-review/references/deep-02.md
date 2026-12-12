# ecc-contribution-review — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: _packet_review

_Source area: `scripts/compile_contribution_review.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: _packet_review**, the concrete surface is `AUTHORITY_FIELDS`, `change_intent`, `require_review`.

**Key specifics to preserve**

- `AUTHORITY_FIELDS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `change_intent` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `require_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Classify findings against the criteria, not by gut feel.
2. Keep unverified claims labelled as unverified.
3. End with a decision, owners and next steps.
4. State the scope and the criteria before collecting evidence.
5. Record each observation with its source and time.
6. Re-check `AUTHORITY_FIELDS` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _packet_payload

_Source area: `scripts/compile_contribution_review.py`._

**Implementation unit: _packet_payload** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `output_receipt`, `change_intent`, `repo_identity`, `review_packet_compiled`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `output_receipt` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `change_intent` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `repo_identity` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `review_packet_compiled` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. State the scope and the criteria before collecting evidence.
2. Record each observation with its source and time.
3. Classify findings against the criteria, not by gut feel.
4. Keep unverified claims labelled as unverified.
5. End with a decision, owners and next steps.
6. Re-check `output_receipt` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _packet_evidence

_Source area: `scripts/compile_contribution_review.py`._

**Implementation unit: _packet_evidence** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `repo_identity`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `repo_identity` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _packet_planes

_Source area: `scripts/compile_contribution_review.py`._

Separate gathering evidence from judging it. For **Implementation unit: _packet_planes**, write the expected behaviour down first in terms of `is_sha256`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `is_sha256` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. End with a decision, owners and next steps.
2. State the scope and the criteria before collecting evidence.
3. Record each observation with its source and time.
4. Classify findings against the criteria, not by gut feel.
5. Keep unverified claims labelled as unverified.
6. Re-check `is_sha256` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _packet_memory

_Source area: `scripts/compile_contribution_review.py`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Implementation unit: _packet_memory**, the concrete surface is `HEAD`, `repo_identity`, `capsule_file_written`.

**Key specifics to preserve**

- `HEAD` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `repo_identity` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `capsule_file_written` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Classify findings against the criteria, not by gut feel.
2. Keep unverified claims labelled as unverified.
3. End with a decision, owners and next steps.
4. State the scope and the criteria before collecting evidence.
5. Record each observation with its source and time.
6. Re-check `HEAD` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: _output_receipt

_Source area: `scripts/compile_contribution_review.py`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Implementation unit: _output_receipt**, write the expected behaviour down first in terms of `capsule_file_written`, `compile_contract`, `source_path`, `require_review`, `output_receipt`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

**Key specifics to preserve**

- `capsule_file_written` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `compile_contract` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `require_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `output_receipt` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: compile_contract

_Source area: `scripts/compile_contribution_review.py`._

**Implementation unit: compile_contract** is where this skill earns its keep: a release is a reproducible artifact plus evidence it was tested in an environment like the user's. The identifiers that pin it down are `compile_contract`, `source_path`, `capsule_file_written`, `require_review`, `output_receipt`, `semantic_checksum`. Pin versions, record sizes and checksums, and test install, upgrade and removal — not just first run.

**Key specifics to preserve**

- `compile_contract` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `source_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `capsule_file_written` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `require_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `output_receipt` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `semantic_checksum` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Command and environment surface of compile_contribution_review.py

_Source area: `scripts/compile_contribution_review.py`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Command and environment surface of compile_contribution_review.py**, write the expected behaviour down first in terms of `--output`, `AUTHORITY_FIELDS`, `RUNNERS`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

**Key specifics to preserve**

- `--output` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `AUTHORITY_FIELDS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `RUNNERS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: worked

_Source area: `tests/test_compile_contribution_review.py`._

Start **Implementation unit: worked** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `ROOT`, `TemporaryDirectory`, `ContributionReviewTests`, `TestCase`, `read_text`, `compile_data`, `compile_contract`, `test_synthetic_example_requires_independent_review` must keep their documented meaning.

**Key specifics to preserve**

- `ROOT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TemporaryDirectory` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ContributionReviewTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `compile_data` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `compile_contract` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_synthetic_example_requires_independent_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `require_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `review_packet_compiled` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Keep unverified claims labelled as unverified.
2. End with a decision, owners and next steps.
3. State the scope and the criteria before collecting evidence.
4. Record each observation with its source and time.
5. Classify findings against the criteria, not by gut feel.
6. Re-check `ROOT` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: unsafe

_Source area: `tests/test_compile_contribution_review.py`._

Start **Implementation unit: unsafe** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `ROOT`, `TemporaryDirectory`, `ContributionReviewTests`, `TestCase`, `read_text`, `compile_data`, `compile_contract`, `test_synthetic_example_requires_independent_review` must keep their documented meaning.

**Key specifics to preserve**

- `ROOT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TemporaryDirectory` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ContributionReviewTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `read_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `compile_data` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `compile_contract` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_synthetic_example_requires_independent_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `require_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `review_packet_compiled` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Classify findings against the criteria, not by gut feel.
2. Keep unverified claims labelled as unverified.
3. End with a decision, owners and next steps.
4. State the scope and the criteria before collecting evidence.
5. Record each observation with its source and time.
6. Re-check `ROOT` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: compile_data

_Source area: `tests/test_compile_contribution_review.py`._

A release is a reproducible artifact plus evidence it was tested in an environment like the user's. For **Implementation unit: compile_data**, write the expected behaviour down first in terms of `TemporaryDirectory`, `ContributionReviewTests`, `TestCase`, `compile_data`, `compile_contract`, `test_synthetic_example_requires_independent_review`, `require_review`, `review_packet_compiled`, then implement to that note. Pin versions, record sizes and checksums, and test install, upgrade and removal — not just first run.

**Key specifics to preserve**

- `TemporaryDirectory` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ContributionReviewTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `compile_data` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `compile_contract` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_synthetic_example_requires_independent_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `require_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `review_packet_compiled` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_checksum_and_receipt_match` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_packet_reports_no_unperformed_effects` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Build from a clean checkout with pinned dependencies.
2. Record artifact size, version and checksum.
3. Test on a clean machine/VM without developer tooling present.
4. Verify upgrade over the previous version preserves user data.
5. Confirm uninstall removes what was added and nothing else.
6. Re-check `TemporaryDirectory` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: ContributionReviewTests

_Source area: `tests/test_compile_contribution_review.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: ContributionReviewTests**, write the expected behaviour down first in terms of `ContributionReviewTests`, `TestCase`, `test_synthetic_example_requires_independent_review`, `compile_data`, `require_review`, `review_packet_compiled`, `test_checksum_and_receipt_match`, `test_packet_reports_no_unperformed_effects`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `ContributionReviewTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_synthetic_example_requires_independent_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `compile_data` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `require_review` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `review_packet_compiled` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_checksum_and_receipt_match` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_packet_reports_no_unperformed_effects` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Check boundary inputs: empty, maximum, malformed, and concurrent where relevant.
2. Write the failing case first and watch it fail for the expected reason.
3. Add the minimal implementation or configuration change.
4. Re-run the narrow test, then the surrounding suite.
5. Re-check `ContributionReviewTests` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Command and environment surface of test_compile_contribution_review.py

_Source area: `tests/test_compile_contribution_review.py`._

Start **Command and environment surface of test_compile_contribution_review.py** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `--output`, `RUNNERS` must keep their documented meaning.

**Key specifics to preserve**

- `--output` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `RUNNERS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Re-run the narrow test, then the surrounding suite.
2. Check boundary inputs: empty, maximum, malformed, and concurrent where relevant.
3. Write the failing case first and watch it fail for the expected reason.
4. Add the minimal implementation or configuration change.
5. Re-check `--output` against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: PacketReviewFixTests

_Source area: `tests/test_packet_review_fixes.py`._

Start **Implementation unit: PacketReviewFixTests** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `ROOT`, `WORKFLOW`, `DESIGN`, `PacketReviewFixTests`, `TestCase`, `test_compile_does_not_mutate_output_receipt`, `return_value`, `compile_contract` must keep their documented meaning.

**Key specifics to preserve**

- `ROOT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `WORKFLOW` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `DESIGN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PacketReviewFixTests` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TestCase` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_compile_does_not_mutate_output_receipt` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `return_value` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `compile_contract` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_harness_documentation_targets_exist_and_match_canonical` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `docs/WORKFLOW.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

**Procedure**

1. Re-run the narrow test, then the surrounding suite.
2. Check boundary inputs: empty, maximum, malformed, and concurrent where relevant.
3. Write the failing case first and watch it fail for the expected reason.
4. Add the minimal implementation or configuration change.
5. Re-check `ROOT` against the requirement before moving on; most defects here are contract drift, not logic errors.
