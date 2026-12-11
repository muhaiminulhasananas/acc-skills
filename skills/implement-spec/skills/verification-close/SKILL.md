---
name: implement-spec-verification-close
description: "Use when execution ends on an implement-spec run, including a run that stopped early: re-verify the whole spec against the step map, review the finished work, write the full close-out report, and persist the tracker as the durable record. Do NOT use to implement steps or to change the map."
---

# Verification-Close (Implement Spec, Phase 4)

Your job: prove the finished work matches the spec, or say plainly where it does not. You implement nothing and change no step. You return the close-out report.

## What you receive

The tracker with every step's status and evidence, the spec, and the execution returns.

## Steps

### 1. Audit the tracker

- Read every tracker row. Flag each defect: a row marked `done` with an empty Evidence cell, a gate skipped, a step added during execution with no mapping row, a status that contradicts its evidence.
- A defect is recorded in `defects[]` with the step number and the quoted row. A defect is never fixed by editing the evidence after the fact — the step is re-verified or marked not done.

### 2. Re-verify the whole spec

- Re-run every step's verification command once more against the finished work, in map order, fresh with `muse.exec`. Read the full output and the exit code each time.
- A step whose re-verification fails is marked not done, with the failing output quoted — even when its first gate passed. A later change can break an earlier step, and only a fresh run catches it.
- Check coverage both ways once more: every spec section has a verified step, and no delivered change sits outside the map. Delivered work outside the map is listed as scope drift, not as a bonus.

### 3. Review

- Read the finished diff or files as a reviewer: does each change do what its step's acceptance says, and nothing else? Note every mismatch, however small.
- Where the project has a review skill (code-review for code), run that review on the finished work and record its findings. Fix nothing here — fixes go back through execution as new gated steps, or are listed as open items.

### 4. Write the close-out report

- Write the report in the user's language (Bengali for study and exam work; otherwise the language the user used). Keep it short and checkable:
  - Verdict: complete, or stopped under <code> with the reason.
  - Steps verified: X / Y, with the evidence quoted per step or linked to the tracker.
  - Stops and blockers: each code, step, quoted evidence, and the exact next question for the user.
  - Defects found in this phase, and how each was handled.
  - Open items: steps not done, fixes the review raised, approvals still needed (S5).
  - Run stats: steps done, gates passed, gates failed, fix attempts used, stops.
  - Not verified: everything this run did not check, named plainly.
- When the user asked for a file, write the report as a document with the artifact tools; otherwise deliver it in chat and keep the tracker as the record.

### 5. Persist and close

- Update the tracker status: `complete`, or `stopped-<code>`. Fill in run stats. The tracker stays at `~/workspace/impl/<slug>/tracker.md` as the durable record of the run.
- Hand decisive findings to memory-curator only when they change durable knowledge about the project (for example a spec decision the user made). Routine run detail stays in the tracker, not in memory.

## Return contract

Return exactly this, nothing else:

- **steps_verified:** X / Y.
- **reverification[]:** per step — command re-run, result (pass / fail), quoted output.
- **defects[]:** tracker rows marked done without evidence, gates skipped, scope drift — with step numbers and quotes (or "none").
- **close_out_report_path:** the report file, or "in chat".
- **not_verified[]:** everything this run did not check, named plainly.
- **verdict:** complete / stopped-<code>.

## Rules

- A subagent's "success" report is never evidence. Only a fresh verification run quoted in the tracker counts.
- Never mark the run complete when any step is unverified, blocked, or defective. A stopped run with an honest report is a correct outcome.
- Never claim a performance multiple or a quality score for the run. Report counts and evidence.
- Never do an outward action (push, PR, deploy, email, message) as part of closing — S5 still applies; approvals are listed as open items.
- Say what was not verified. Every close-out report ends with run stats and a "not verified" section.
