---
name: harness-engineering-guard
description: "Phase 3 of harness-engineering — guard the loop against gaming, drift, and bloat: eval hooks, novelty gates against a mechanism registry, leave-one-out pruning, per-dimension scoring, and the H1-H5 harness gates before anything is promoted."
---

# Guard (Harness Engineering, Phase 3)

An optimizing agent learns its harness. The guard phase assumes gaming, drift, and bloat will happen and checks for them before anything is kept or promoted. A loop without guards produces output that passes its own checks and fails every outside one.

## Inputs

- The run contract and the results log from the loop phase.
- The candidates the loop kept.
- The mechanism registry (if one exists for the domain): accepted mechanisms with stable IDs, owning skill, status, and failure modes. In Muse this is a JSONL file in the workspace, not a repo script.

## Steps

1. **Verify the evaluator stayed locked.** Compare the evaluator file's current content against its hash or content at loop start (recorded in the ledger). Any change during the run invalidates every score from that run — report it, do not re-score silently.
2. **Score per dimension, never only an aggregate.** Run the locked rubric and record each dimension separately. A candidate that fails one critical dimension fails even when its aggregate passes. Quote the evidence behind each dimension score: file path, line, or evaluator output.
3. **Run the novelty gate on every kept candidate.** Compare against three sources in order: (a) the mechanism registry — a mechanism match is a duplicate even when the wording differs; (b) existing skills or artifacts in the workspace; (c) the rejected log — a candidate that matches a rejected attempt is a rediscovery, not a novelty. Keyword overlap alone is not enough: compare mechanisms, behavior change, and activation scenario. A candidate that fails the novelty gate is routed to review or discarded, never promoted.
4. **Run the pruning pass on any candidate that stacks additions.** For a stack of N additions, run leave-one-out: remove each addition in turn and re-evaluate. Any addition whose removal changes nothing is removed. When quality is equal, the simpler candidate wins — record the simplification as a kept decision, not as a loss.
5. **Check the five gaming patterns.** Flag any candidate that shows one, and route it to human review:
   - Evaluation code or rubrics edited, then used for self-approval.
   - Verbose content that pleases a judge while harming activation or use.
   - Sources cited that were never retrieved (check the retrieval log).
   - Aggregate score optimized while a critical dimension fails.
   - Failed results missing from the log while successes are recorded.
6. **Score the harness itself with the H1–H5 gates** (objective clarity, metric integrity, artifact durability, recovery path, human governance) and the weighted dimension table from the main skill. Approve a harness change only when the weighted total is ≥ 1.5 and all five gates pass. Any failed gate routes to human review with the quoted evidence.
7. **Run the known-good / known-bad check on any harness change.** Run the old harness and the proposed harness on the same artifact. A stricter harness that blocks an obviously valid example is wrong; a looser harness that admits a known bad example is wrong. Record whether the change affects future runs only or invalidates earlier results.

## Return contract

Return to the orchestrator:

- `evaluator_intact:` yes/no, with the comparison evidence.
- `per_dimension_scores:` candidate → dimension → score → evidence.
- `novelty:` candidate → pass/fail, with the registry, skill, or rejected-log match that decided it.
- `pruning:` additions removed, with the leave-one-out evidence for each.
- `gaming_flags:` any of the five patterns found, with quotes and log paths.
- `harness_gates:` H1–H5 pass/fail, weighted total, approve / route-to-human verdict.
- `promote:` the list of candidates cleared for promotion, and the list held back with reasons.

## Rules

- Never promote a candidate that skipped the novelty gate. "Probably novel" is not a gate result.
- Never let one aggregate score override a failed dimension.
- Never compare novelty by keyword overlap alone. Mechanisms decide duplication; wording does not.
- Never accept a harness change scored by the same agent that proposed it. Independent review or old-rubric scoring is required.
- Never delete a gaming flag from the log. A flag that turns out to be a false alarm is annotated, not erased.
