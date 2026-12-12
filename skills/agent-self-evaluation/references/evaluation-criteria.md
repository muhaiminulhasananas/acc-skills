# Evaluation criteria: the five axes in detail

Score each axis 1–5 independently, with cited evidence for every score
below 5. The point is finding gaps before the user does, not producing a
flattering number. A score without evidence is an opinion; evidence
without a score is a diary.

## Scoring scale

| Score | Meaning |
|---|---|
| 5 | Exemplary: verified, complete, nothing material to improve |
| 4 | Good: minor gaps that don't affect the outcome |
| 3 | Adequate: usable, but real gaps the user will feel |
| 2 | Weak: significant gaps; rework likely |
| 1 | Failed: wrong, incomplete, or unusable as delivered |

Reserve 5 for work you actually verified (tests run, output checked,
sources read). "I wrote it carefully" is a 4 at best. If every axis is 5,
you did not evaluate — you applauded. Conversely, do not perform humility:
a verified, complete deliverable scoring 4–5 across axes is honest.

## Accuracy — is it correct?

- Claims match sources/tool output; numbers recomputed, not transcribed
  from memory.
- Code compiles/runs; tests pass; the fix addresses the root cause, not
  the symptom.
- No fabricated APIs, flags, citations, file paths, or identifiers.
- Uncertainty stated where evidence is thin; provisional labelled as such.
Evidence: test command + result, source line, recomputation. Red flags:
"should work", untested edge cases presented as handled, silent
assumptions (the missing-given trap: never fill an unstated input and
present the result as derived).

## Completeness — is everything asked for present?

- Every part of the request addressed, including the boring parts
  (docs, cleanup, error paths, the second file).
- Edge cases relevant to the task handled or explicitly deferred with
  reason.
- Follow-through: verification performed, results reported, next steps
  named where the work ends mid-stream.
Over-penalising scope creep is its own error: extra work beyond the ask
does not raise completeness, and missing *unrequested* extras does not
lower it. Score against the request as given.

## Clarity — can the reader act on it?

- Structure matches content (headings, lists, tables where comparison
  helps); lead with the answer/outcome.
- Jargon defined or avoided for the audience; no unexplained acronyms.
- Length proportional to complexity; summary present for long output.
- Ambiguity removed where a decision is needed; options distinguished.

## Actionability — what happens next is obvious

- Concrete next steps with owners/commands/paths, not "consider
  improving".
- Decisions needed from the user are isolated and answerable.
- Artefacts are where the user expects them (paths/links given).
- Blockers stated with what would unblock them.

## Conciseness — no wasted motion

- No repetition, no restating the question at length, no hedging filler.
- Code/output free of dead code, redundant tests, over-defensive checks
  (the de-sloppify list).
- Conciseness never trades against completeness/accuracy: a short wrong
  answer scores high here and low where it matters — axes are independent
  precisely so this shows.

## Edge cases in scoring

- **Unclear instructions**: score against the interpretation you stated;
  note the ambiguity under completeness/clarity if you didn't surface it.
  Guessing silently and scoring 5 is dishonest.
- **Inherently simple task**: short output is correct; don't inflate with
  ceremony to look thorough, and don't dock conciseness for brevity.
- **Caught your own error mid-task**: credit accuracy for the correction
  if final output is right and the correction is visible; the process
  note belongs in the report, not as a hidden deduction.
- **Tool output contradicts your claim**: the claim is wrong until
  re-verified; accuracy reflects the delivered text, not your intent.
- **Partial completion** (blocked): completeness scores what was
  delivered; actionability scores how clearly the blocker + next step
  are stated. A well-reported block can still score 4 on actionability.

## The evidence rule

Every score below 5 cites specific evidence: the missing case, the
untested path, the vague paragraph, the extra 200 lines. Every 5 cites
verification. Then: one highest-impact fix per weak axis (≤3), applied
immediately if cheap, else listed as the next action. Evaluation that
doesn't change anything is theatre.

## Anti-patterns

### "Everything is a 5"
Perfect scorecards on unverified work. Counter: 5 requires cited
verification; if you cannot point at the test/source/check, the ceiling
is 4. Also suspect uniform scores — real work has a weakest axis.

### Over-penalising scope creep / missing extras
Docking completeness for unrequested features not built, or rewarding
unrequested extras while requested parts are thin. Score against the
request; note extras separately.

### Using evaluation to re-litigate
Reopening settled decisions ("actually the design should have been…")
inside the scorecard. Decisions get their own discussion; evaluation
scores execution against the agreed intent.

### Mixing personal preference with objective gaps
"I prefer shorter docs" is not a clarity deduction unless the audience/
task makes length a defect. Name the standard you are scoring against.

### Performative humility
Scoring 2s on verified good work to seem honest. It destroys calibration
just as surely as inflation and teaches readers to ignore the scorecard.

### Evaluation as substitute for fixing
A beautiful report about a known bug that remains unfixed. Cheap fixes
are applied in the same turn; the report then scores the delivered state.

## Calibration notes

- Compare against your own past scorecards for similar tasks; drift in
  either direction without a process change means calibration is slipping.
- When a user later finds a gap, check which axis should have caught it
  and adjust evidence standards there — that feedback loop is the point.
- Related skills: verification loops (prove it works), de-sloppify/cleanup
  passes (conciseness fixes), code review (external evaluation). Self-
  evaluation is the internal, immediate version of all three.
