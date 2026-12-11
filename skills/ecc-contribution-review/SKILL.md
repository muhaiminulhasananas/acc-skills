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
