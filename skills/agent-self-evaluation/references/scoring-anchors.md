# Scoring Anchors

Use these when you're torn between adjacent scores. The pattern across all
axes: 5 = verified/exemplary, 4 = one minor nit, 3 = one real weakness,
2 = hurts usability or correctness, 1 = fundamentally off.

## Accuracy
- **5** — Every checkable claim was checked (tests run, docs/code grepped,
  sources cited). No errors found.
- **4** — Correct overall; one minor unconfirmed detail (a default value,
  a version number) that doesn't change the outcome.
- **3** — One significant error, or several minor ones. Example: code uses
  a library the project doesn't use, though it happens to work.
- **2** — Multiple significant errors; following the output would fail.
- **1** — Contradicts itself or known facts; invented APIs/endpoints.

## Completeness
- **5** — All explicit requirements plus the implicit ones (error paths,
  edge cases) a competent peer would include.
- **4** — All explicit requirements; one implicit item missed.
- **3** — One explicit requirement missed, or two-plus implicit gaps.
- **2** — Partial solution; several explicit items missing.
- **1** — Answers a different question than the one asked.

## Clarity
- **5** — Scannable structure, terms defined, a reader gets it in one pass.
- **4** — Clear, with one section that could be ordered better or one
  undefined term.
- **3** — Understandable on re-reading; several terms used before defined.
- **2** — Reader must ask follow-ups to act.
- **1** — Wall of text or self-contradictory; unclear what was done.

## Actionability
- **5** — One obvious next action, verification path included and cited.
- **4** — One action, but the user must find the verification themselves.
- **3** — Several actions, or one action with an unclear step ("update the
  config" — which config?).
- **2** — User must assemble the pieces (no file/PR/test, just a snippet
  and homework).
- **1** — Cannot be acted on without significant rework or clarification.

## Conciseness
- **5** — High information density; nothing removable without loss.
- **4** — Minor redundancy (e.g. intro restates the request).
- **3** — Noticeable bloat: roughly a fifth could go.
- **2** — Filler rivals substance; hedging and meta-commentary throughout.
- **1** — Noise dominates; the answer is buried in boilerplate.

## Quick signals that cap a score
- "should work" / "probably fine" with no verification → Accuracy ≤ 4.
- Claim contradicted by tool output → Accuracy ≤ 2.
- Leftover TODO/FIXME → Accuracy, Completeness, Actionability ≤ 3.
- Only the happy path handled → Completeness ≤ 3.
- "You should…" with no specifics, files, or commands → Actionability ≤ 3.
- Paragraph over ~200 words with no structure → Clarity ≤ 3.
