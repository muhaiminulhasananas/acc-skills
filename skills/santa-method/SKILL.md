---
name: santa-method
description: Adversarial dual-review verification — two independent reviewers judge the same output against the same rubric, both must pass before it ships, with a bounded fix-and-re-review loop and human escalation. Use before publishing, production deploys, compliance- or brand-sensitive content, or claim-heavy output prone to hallucination.
---

# Santa Method: Check It Twice

## Why two independent reviewers
A single reviewer — especially the generator reviewing itself — shares the blind spots that produced the errors. Two reviewers who cannot see each other's verdicts, working from an explicit rubric, catch different failures; requiring both to pass turns review from opinion into a gate.

## Phase 1 — Generate, then freeze the artifact
Produce the output as normal, then freeze the exact version under review (file, diff, or text). Reviewers judge that artifact, not a moving target; fixes create a new version.

## Phase 2 — Independent dual review
Give each reviewer the same packet: task specification, the frozen output, and the rubric. Neither sees the other's review or the generator's reasoning. Reviewers return per-criterion pass/fail with evidence (quote the offending line, cite the source checked), plus an overall verdict. "Looks good" without evidence is a failed review, not a pass.

## Rubric design
Write criteria that are checkable, weighted by consequence:
- **Correctness** — factual claims verified against sources; numbers recomputed; code actually runs/tests pass.
- **Completeness** — every requirement in the spec addressed; edge cases handled.
- **Safety/compliance** — no disallowed content, no leaked personal/confidential data, required disclosures present.
- **Quality** — clarity, structure, tone/brand fit.
Add domain criteria as needed (legal accuracy, accessibility, performance budget). Mark which criteria are blocking: any blocking failure fails the review regardless of other scores.

## Phase 3 — Verdict gate
Both pass → ship. Either fails → Phase 4. Split verdicts are failures, not ties to break by enthusiasm; the failing reviewer's evidence must be answered.

## Phase 4 — Fix and re-review (bounded)
Fix the cited issues, note what changed per finding, and re-run dual review on the new version (fresh reviewers where possible). Cap iterations in advance (e.g. three rounds). If the cap is hit, escalate to a human with both reviews, the fix history, and the specific disagreement — do not loop until reviewers tire into passing.

## Implementation patterns
- **Parallel subagents** (preferred): spawn both reviewers concurrently with identical packets.
- **Sequential inline** (fallback): review, record verdict, then re-review from the rubric as if new — weaker independence, so compensate with stricter evidence requirements.
- **Batch sampling**: for high-volume output, dual-review a random sample plus every high-risk item; a sample failure rate above threshold pauses the batch.

## Failure modes
- Rubric so vague reviewers grade vibes; make criteria falsifiable.
- Reviewers anchoring on each other or on the generator's confidence; keep packets clean.
- Fixing the letter of a finding while missing its class; re-review checks for siblings of each defect.
- Cost blowup on trivial output; reserve the full method for high-stakes shipping.

## Verification gate
- Two independent, evidence-backed verdicts on the frozen artifact are recorded.
- Every blocking finding is fixed and re-verified, or escalated to a human with the full trail.
- Iteration cap respected; no shipment on a single pass.

## References
- `references/rubrics-and-metrics.md` — criteria, domain extensions, batch sampling, metrics, cost.
- `references/worked-example.md` — activation table, worked round-by-round example, escalation packet.
