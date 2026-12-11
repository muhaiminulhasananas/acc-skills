---
name: verification-before-completion
description: "Run verification commands and confirm their output before claiming any work is complete, fixed, or passing. Use when about to claim work is complete, fixed, or passing, before committing or creating a pull request. Do NOT skip it because a previous run passed, because the code 'should' work, or because an agent reported success."
---

# Verification Before Completion (Muse)

## Overview

**Core principle:** Evidence before claims, always.

**Violating the letter of this rule is violating the spirit of this rule.**

## The iron law

```
NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE
```

If you haven't run the verification command in this session, you cannot claim it passes.

## The gate

Before claiming any status or expressing satisfaction:

1. **IDENTIFY:** What command proves this claim?
2. **RUN:** Execute the FULL command, fresh and complete, with `muse.exec`.
3. **READ:** The full output — check the exit code and count failures.
4. **VERIFY:** Does the output confirm the claim?
   - If NO: state the actual status, with evidence.
   - If YES: state the claim WITH the evidence.
5. **ONLY THEN:** make the claim.

Skip any step = lying, not verifying.

## What counts as evidence

| Claim | Requires | Not sufficient |
|---|---|---|
| Tests pass | Test command output: 0 failures | Previous run, "should pass" |
| Linter clean | Linter output: 0 errors | Partial check, extrapolation |
| Build succeeds | Build command: exit 0 | Linter passing, logs look good |
| Bug fixed | Original symptom reproduced, now passes | Code changed, assumed fixed |
| Regression test works | Red–green cycle verified | Test passes once |
| Agent completed | Diff shows the changes | Agent reports "success" |
| Requirements met | Line-by-line checklist against the spec | Tests passing |
| Document/deck ready | Opened it and read it | Build succeeded |
| Skill valid | `quick_validate.py` output: "Skill is valid!" | File exists |

## Red flags — stop

- Using "should", "probably", "seems to".
- Expressing satisfaction before verification ("Great!", "Perfect!", "Done!").
- About to commit, push, or report completion without verification.
- Trusting an agent's success report.
- Relying on partial verification.
- Thinking "just this once".
- Tired and wanting the work over.
- **ANY wording implying success without having run verification.**

## Return

Report back: the claim, the exact command run, its output (exit code and failures), and whether the claim holds. If it does not hold, report the actual status — never soften it.
