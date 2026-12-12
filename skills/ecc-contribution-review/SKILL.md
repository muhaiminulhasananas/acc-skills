---
name: ecc-contribution-review
description: Prepare a contribution to a shared skill library for maintainer review — verify the change is bounded and canonical, check install/catalog coverage, cross-harness consistency, validation and security evidence, and assemble a review packet that never overclaims. Use when preparing a skill contribution for review.
---

# Skill Library Contribution Review

A contribution packet exists so a maintainer can decide quickly and trust what they're reading. Its cardinal rule: **compile observations, never fabricate verification.** Every claim points at evidence a reviewer can re-check; anything unchecked is labelled unchecked.

## Workflow

1. **Anchor the change.** Record repo, branch, base/head commits, and the canonical source path (e.g. `skills/<name>/SKILL.md`). Generated, imported, or learned content does not belong in shipped sources — flag it if present.
2. **Bound the scope.** One skill (or one coherent change) per packet. List every file touched and why; unrelated edits, drive-by reformatting, and unnecessary command shims get split out or justified.
3. **Check the surfaces.** Wherever the library publishes the skill — catalog/index, install manifests/profiles, per-harness copies (Claude/Codex/Cursor/etc.) — confirm the new/changed skill appears consistently, counts reconcile, and copies haven't drifted. Intentional exclusions are listed with reasons.
4. **Run validators and tests separately, then record them.** Exact commands, results, and where output lives. The packet records evidence; it does not execute or invent it. Failing or unrun checks are stated as such.
5. **Security review.** Read every script/hook in the contribution before recommending it: what it executes, what it reads, network calls, credential handling, prompt-injection surface in skill text (instructions that would make an agent exfiltrate data or bypass safeguards). No personal data, secrets, or unsafe instructions ship.
6. **Assemble the packet** from `templates/review-packet.md`: intent, scope, surfaces, evidence, security notes, risks, and a conventional-commit proposal. `scripts/check_packet.py` verifies the packet has no unfilled placeholders and required sections — structural completeness only, never approval.
7. **Reviewer decision stays human.** Packet status is at most "ready for review". Contradictions between claims and evidence reject the packet back to the contributor; missing evidence requests review, not assumption.

## Quality bar

- Skill text is original or properly licensed, trigger description accurate, workflow verifiable, pitfalls honest.
- No claim in the packet lacks an evidence reference or an explicit "not checked".
- Counts (catalog, manifests, harness copies) reconciled numerically, not eyeballed.
- Recompile/re-verify after any change to head, manifests, or evidence — stale packets mislead.

## Pitfalls

Packet asserting CI passed when it merely describes CI · generated files committed as source · harness copies drifting from canonical · security review skipped because "it's just markdown" (skill text is instructions to an agent — review it as code) · scope creep smuggled under a small title.

## Detailed reference index

The reference files below expand every topic of this skill with procedures,
worked examples, decision tables, edge cases and verification checklists.
Read the entry for the exact topic you are touching before improvising.

- [references/deep-01.md](references/deep-01.md)
- [references/deep-02.md](references/deep-02.md)
- [references/deep-03.md](references/deep-03.md)
- [references/deep-04.md](references/deep-04.md)
- [references/deep-05.md](references/deep-05.md)
- [references/deep-06.md](references/deep-06.md)

- [references/core-depth.md](references/core-depth.md) — hand-written core depth: decision tables, worked examples, verification

### Topic coverage

- ECC Skill Contribution Review Packet
- Workflow
- Local Contract
- Implementation unit: source_hashes
- Implementation unit: validate_report
- Implementation unit: record
- Implementation unit: main
- Command and environment surface of record_security_evidence.py
- Implementation unit: worked
- Implementation unit: unsafe
- Implementation unit: compile_data
- Implementation unit: ContributionReviewTests
- Command and environment surface of test_compile_contribution_review.py
- Implementation unit: PacketReviewFixTests
- Command and environment surface of test_packet_review_fixes.py
- Implementation unit: observation
- Implementation unit: cli_packet
- Implementation unit: ReviewRegressionTests
- Command and environment surface of test_review_regressions.py
- Implementation unit: report
- Implementation unit: SecurityEvidenceTests
- Command and environment surface of test_security_evidence.py
- Implementation unit: run_cli
- Implementation unit: SecurityRegressionTests
- Command and environment surface of test_security_regression.py
- Implementation unit: ValidationFindingsTests
- Implementation unit: canonical
- Implementation unit: checksum
- Implementation unit: reject_nonstandard_json_number
- Implementation unit: mapping
- Implementation unit: sequence
- Implementation unit: _packet_identity
- Implementation unit: _packet_review
- Implementation unit: _packet_payload
- Implementation unit: _packet_evidence
- Implementation unit: _packet_planes
- Implementation unit: _packet_memory
- Implementation unit: _output_receipt
- Implementation unit: compile_contract
- Command and environment surface of compile_contribution_review.py
- Implementation unit: is_sha256
- Implementation unit: is_finite_number
- Implementation unit: safe_repo_path
- Implementation unit: add_issue
- Implementation unit: _validate_repo
- Implementation unit: _validate_intent
- Implementation unit: _validate_surface
- Implementation unit: _validate_artifacts
- Implementation unit: _parity_targets_valid
- Implementation unit: _validate_parity
- Implementation unit: _validate_catalog
- Implementation unit: _validate_gates
- Implementation unit: _validate_tdd
- Implementation unit: _validate_security
- Implementation unit: _validate_budget
- Implementation unit: _validate_commit
- Implementation unit: _validate_probes
- Implementation unit: _validate_checkpoint
- Implementation unit: _validate_runners
- Implementation unit: _validate_authority
