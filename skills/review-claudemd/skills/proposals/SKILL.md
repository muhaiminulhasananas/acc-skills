---
name: proposals
description: "Use last in a review-claudemd review, after inventory, staleness and contradictions: rank all findings P0/P1/P2, draft exact proposed edits, assemble the report in the fixed format, and stop at the approval gate without editing any file."
---

# Proposals (Review CLAUDE.md, Phase 4)

Your job: turn three phases of evidence into one report the user can act
on, and stop. You draft edits; you apply none.

## What you receive

The phase-1 inventory, phase-2 staleness verdicts, and phase-3
contradictions verdict. Do not start until all three have returned. If
any phase is missing, say so in your return instead of reconstructing it.

## Steps

### 1. Merge and de-duplicate

- Combine the staleness STALE rows, the contradictions table, the clarity
  failures, and the missing rules into one findings list.
- The same line flagged twice (e.g. stale AND contradictory) is ONE
  finding with both categories named — never two findings for one line.
- Drop any finding whose evidence is a quote without a `file:line`, or a
  number with no source. A finding with no citation is a guess, not a
  diagnosis — it goes in the report's Unchecked section as "dropped for
  lack of evidence", not in Findings.

### 2. Rank every finding — P0 / P1 / P2

Apply the main skill's severity scale, and re-rank the phases'
suggestions where the merged evidence justifies it:

- **P0** — following the rule as written causes a wrong action (wrong
  tool, wrong person, leaked secret, broken workflow), or a secret is
  sitting in the file.
- **P1** — the rule misleads or contradicts another rule, but a careful
  agent can work around it.
- **P2** — clarity, wording, duplication, or a missing rule whose absence
  has not yet caused a mistake.

Sort P0 first, then P1, then P2. Inside a severity, keep the file's own
order (top of file first) so the user can walk the file while reading.

### 3. Draft the exact proposed edits

For every finding that has a fix, write one old-text → new-text pair:

- **Old text** is copied verbatim from the file — character for
  character, including the exact line(s). Never paraphrase the old text.
- **New text** is minimal: change only what the finding requires. One
  finding, one pair. Do not rewrite the whole section around it.
- **Form matches the failure** (from writing-skills): a discipline
  failure gets a prohibition + the rationalisation it counters; a shaping
  problem gets a positive recipe — the output's parts, in order. No
  nuance clauses ("unless it matters"); a real exception becomes its own
  conditional on an observable predicate.
- A finding with no clean fix (e.g. a missing rule whose wording the user
  must choose) gets no edit pair — it gets a one-sentence proposal and a
  question for the user instead.

### 4. Assemble the report — fixed format, no extra sections

1. **Verdict** — PASS (no P0/P1), NEEDS FIXES (P0/P1 found), or
   UNVERIFIED (a check could not run).
2. **Scope** — target file(s), date of review, ground-truth sources used.
3. **Findings** — one entry per finding: severity, category (Clarity /
   Contradiction / Staleness / Missing), quoted line with `file:line`,
   what reality says (with its own citation), proposed fix. P0 first.
4. **Proposed edits** — the old-text → new-text pairs, numbered to match
   the findings.
5. **Unchecked** — every claim that could not be verified, every finding
   dropped for lack of evidence, and why.
6. **What is fine** — the strongest rules in the file, in one short list.

### 5. The approval gate — stop here

- **Do not edit any file.** Not the target, not a sibling, not
  `MEMORY.md`, not `SOUL.md`. The report is the deliverable.
- End the report with one line stating the gate plainly: which edits are
  proposed, and that nothing changes until the user approves the exact
  edits.
- If the user (or parent agent) later approves specific edit numbers,
  apply ONLY those — verbatim, nothing more — and re-run
  `quick_validate.py` if the edited file is a skill. Applying an
  unapproved edit, or editing `MEMORY.md` / `SOUL.md` without the user's
  explicit go-ahead on the exact wording, is a failure of this skill,
  however small the edit.

## Return contract

Return the complete report in the fixed format above, plus a one-line
handoff summary: verdict, counts (P0 / P1 / P2 / unchecked), and the
approval-gate line. Write the report to the workspace only if the brief
asks for a file — otherwise the report text itself is the return.
