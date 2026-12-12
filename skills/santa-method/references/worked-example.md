# Worked Example, Decision Table, and Escalation Packet

Rubric/metrics detail: `references/rubrics-and-metrics.md`.

## When to activate — and when not

Activate when output will be published, deployed, or consumed by end users;
when compliance, regulatory, or brand constraints must hold; when code ships
without human review; when accuracy matters (technical docs, education,
customer copy); when batch generation could hide systemic patterns; when
hallucination risk is elevated (statistics, API references, legal language).

Do not use for internal drafts, exploratory research, or anything with
deterministic verification — build/test/lint pipelines settle those cheaper
and more reliably. Decision table:

| Situation | Tool |
|---|---|
| Does it compile / pass tests? | Deterministic pipeline |
| Are claims true and complete? | This method |
| Both | Pipeline first, then dual review |
| Throwaway draft | Neither; just write it |
| Irreversible/high-harm ship | Dual review + human sign-off |

## Architecture in one view

Generator produces the artifact → two independent reviewers judge it against
the identical rubric with no shared context → verdict gate: both PASS ships,
anything else fails → fix cycle collects all flags, fixes only those, and
re-runs **fresh** reviewers → convergence or escalation at the iteration cap
(default 3). The insight: a generator reviewing itself shares the biases and
knowledge gaps that produced the errors; independence is the mechanism, not
extra eyes of the same kind.

## Reviewer packet invariants

1. Context isolation — neither reviewer sees the other's assessment, the
   generator's reasoning, or prior rounds.
2. Identical rubric — same criteria, same pass conditions.
3. Same inputs — original spec **and** frozen output for both.
4. Structured output — typed verdict with per-criterion evidence.
5. Adversarial framing — "find problems, not approve"; rigorous by default.

Spawn reviewers in parallel where subagents exist (true isolation, separate
processes). Sequential inline review with explicit context resets is the
fallback and is strictly weaker: context bleed is likely, so demand stricter
evidence and say independence was simulated in the report.

## Worked example: customer-facing pricing page copy

Spec: announce a price change; old/new prices and effective date from the
source doc; no outcome guarantees; required disclaimer verbatim; CTA links
to the billing portal.

Round 1 — Reviewer B: FAIL, factual accuracy (effective date off by a month
vs source), compliance (disclaimer paraphrased). Reviewer C: FAIL,
hallucination-free (invented "30-day money-back guarantee"), completeness
(no mention of annual-plan handling). Gate: NAUGHTY. Merged, deduplicated
critical issues: four. Fix agent instructed to fix only those four, no
restyle. Round 2 — fresh B and C: both PASS with evidence. Ship; log
first-pass failure, 2 iterations, taxonomy {accuracy, compliance,
hallucination, completeness}. Note the value: each reviewer caught defects
the other missed; a single reviewer would have shipped two of them.

## Fix-cycle rules

- Fix **all** critical issues from both reviewers in one pass; suggestions
  are optional and must not introduce unreviewed change.
- The fix instruction forbids refactoring or adding unrequested content —
  scope creep between rounds invalidates prior passes.
- Re-review the whole artifact, not just the diff: fixes regress neighbours.
- Fresh reviewers every round; no anchoring on earlier verdicts.
- Track issue identity across rounds: a recurring issue after two fixes is a
  spec or rubric problem, escalate early rather than burning the cap.

## Escalation packet (cap reached)

Hand the human: the frozen artifact and its version history; both reviewers'
structured verdicts per round; merged issue list with fix attempts; the
specific unresolved disagreement; a recommendation (ship with known risk /
rewrite / drop) with reasoning. Never present escalation as failure of the
process — it is the process working. Never loop until reviewers tire into
passing, and never ship on a single PASS because the other reviewer timed
out: an absent verdict is a failed gate, reported as such.

## Edge cases

- **Reviewer disagreement on facts:** evidence decides; the reviewer citing a
  checkable source wins over assertion. If neither cites, both re-check.
- **Rubric gap discovered mid-review:** finish the round under the frozen
  rubric, then amend the rubric and re-run; don't move goalposts silently.
- **Output too large for one packet:** split by section with the spec and
  rubric in every packet, plus one whole-artifact consistency review.
- **Deterministic sub-claims inside prose** (numbers, code): recompute/run
  them; reviewers quoting the output back is not verification.
- **Same-model reviewers:** acceptable, but independence is weaker; vary
  prompt framing/order and disclose the limitation for critical ships.
- **Time pressure:** shrink scope or rubric to blocking criteria; do not
  drop to one reviewer and still call it this method.

## Verification gate

- [ ] Artifact frozen and versioned; spec + rubric identical for both.
- [ ] Two independent, evidence-backed, structured verdicts recorded.
- [ ] Both PASS, or every critical issue fixed and re-reviewed fresh.
- [ ] Iteration cap respected; escalation packet complete if hit.
- [ ] Metrics logged (first-pass, iterations, taxonomy, agreement).
