---
name: verification
description: "Use when a to-spec draft is written and before it is delivered: run the completeness gate — trace every requirement to its ledger source, check every acceptance criterion is testable, confirm zero blocking open questions before FINAL, and delete or tag any invented requirement."
---

# Verification (To-Spec, Phase 3)

Your job: prove the draft spec is safe to deliver, or stop it with a precise list of what fails. You are the gate, not a second drafter — you change nothing in the spec text except the status line and the entries your own checks require. Every finding names the requirement number and quotes the offending line.

## What you receive

The drafting return (spec text, status, requirement and criteria counts, gaps, blocking count) and the elicitation return (ledger, open-question list).

## Steps

### 1. Trace every requirement to its source

- For each `REQ-NNN`, find its ledger entry. Check three things: the tag matches the ledger tag, the requirement text matches the ledger fact (same behaviour, no added detail), and the ledger source is a real quote, paraphrase, or derivation — not an empty source field.
- A requirement with no ledger entry is an invented requirement: mark it `FAIL — invented`, quote it, and require drafting to delete it or tag it `[ASSUMED]` with a BLOCKING open question.
- A requirement whose text adds detail the ledger does not contain (a number, a time window, a limit the user never stated) is an invented detail: mark it `FAIL — invented detail`, quote the added detail, and require drafting to remove the detail or tag the requirement `[ASSUMED]`.
- Record the trace result per requirement: `REQ-001: PASS` or `REQ-001: FAIL — <reason>`.

### 2. Check every acceptance criterion

- For each requirement, confirm at least one acceptance criterion exists. A requirement with zero criteria is `FAIL — no criterion`.
- For each criterion, confirm it is testable by observation: a tester can pass or fail it without asking the author a question. A criterion containing "works well", "fast enough", "user-friendly", "smooth", or "intuitive" without a number or an observable check is `FAIL — untestable`, quoted.
- Confirm each criterion tests its own requirement and not a different one. A mismatched criterion is `FAIL — wrong requirement`, quoted.

### 3. Check the completeness gate

The spec passes the gate only when all six conditions hold:

1. Zero BLOCKING open questions.
2. Every requirement has a source tag and a ledger entry.
3. Every requirement has at least one testable acceptance criterion.
4. The non-goals section is non-empty.
5. Every decision states its reason in one line.
6. No `TBD`, `TODO`, or placeholder text appears in the Requirements, Acceptance Criteria, or Decisions sections.

- Record each condition as `PASS` or `FAIL` with the evidence (requirement number, quoted line, or count).
- If any condition fails, the status is DRAFT. If the draft claims FINAL and any condition fails, that is itself a finding: `FAIL — status claims FINAL with <N> blocking questions open`.

### 4. Check contradictions

- Compare the spec against the already-known decisions from elicitation. A requirement that contradicts a recorded decision (a ShopExample rollout order, a launch cluster, a ExampleApp partner rule, the Vercel + Supabase stack) is `FAIL — contradicts <decision>`, quoted, with the recorded decision cited.
- Compare requirements against each other. Two requirements that demand opposite behaviours are `FAIL — contradiction`, both quoted.

### 5. Re-verification on a resume run

- A resume run (the user's questionnaire answers have arrived for a DRAFT spec) re-runs this whole verification from step 1, it never trusts the previous verdict. Check each answer first: it must cite its `OQ-NNN` ID and come from the user (or the question's named owner) — an answer with no matching question ID, or from anyone else, is `FAIL — unmapped answer` and is not applied.
- For each applied answer, confirm the ledger retag happened: a confirmed `[ASSUMED]` fact is now `[STATED]` with the answer as its source, and the matching requirement tag in the spec matches the ledger tag. A requirement that still says `[ASSUMED]` while its ledger entry says `[STATED]` (or the reverse) is `FAIL — tag mismatch`, quoted.
- Confirm each resolved BLOCKING question was removed from Open Questions and recorded in Decisions with the answer, the date, and the reason. A removed question with no decision record is `FAIL — answer not recorded`, quoted.
- Then run the six-condition gate (step 3) again. Promote to FINAL only if all six pass; otherwise the status stays DRAFT and the remaining BLOCKING questions are listed first in the return.

### 6. Decide the verdict

- **PASS — FINAL:** all six gate conditions hold, zero FAIL findings. Status is FINAL.
- **PASS — DRAFT:** gate conditions fail only on open questions or assumptions, all failures are listed, and the spec is deliverable as DRAFT with the blocking list attached. Status is DRAFT.
- **FAIL — return to drafting:** invented requirements, invented details, untestable criteria, contradictions, or a status claim that does not match the gate result. List every FAIL finding with requirement number and quote, and send the spec back to drafting with the exact fixes. Do not deliver a spec in this state.

## Return contract

Return exactly this, nothing else:

- **verdict:** PASS — FINAL / PASS — DRAFT / FAIL — return to drafting.
- **gate:** the six conditions, each `PASS` or `FAIL` with evidence.
- **trace:** per-requirement `PASS` / `FAIL — <reason>` lines.
- **criteria_check:** per-requirement criterion count and any `FAIL — untestable` or `FAIL — wrong requirement` findings, quoted.
- **contradictions:** each contradiction found, both sides quoted; or "none".
- **findings:** every FAIL finding with requirement number and the quoted offending line.
- **fixes_required:** for a FAIL verdict, the exact fixes drafting must apply, one per finding; for a PASS verdict, "none".
- **resume:** (resume runs only) answers applied by OQ- ID, retags made, questions still open; or "not a resume run".
- **status:** the corrected status (DRAFT or FINAL) for the spec header.

## Rules

- Evidence before opinion. A finding with no quote and no requirement number is a guess, not a finding.
- Never rewrite a requirement to make it pass. Verification judges; drafting fixes.
- Never downgrade a BLOCKING question, never delete an open question, never approve a FINAL status with a blocking question open.
- Never claim a fact about the codebase, a price, a deadline, or an account state was checked unless you read the source in this run.
- A verdict of PASS — FINAL with any FAIL finding in the report is a contradiction — recheck the gate before returning.
