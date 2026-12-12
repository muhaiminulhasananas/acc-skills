---
name: recursive-decision-ledger
description: Run repeated reasoning rollouts or stochastic searches while keeping an append-only ledger of trials, coherence marks, and promotion gates, so accumulated confidence never by itself authorizes trading, deploys, or destructive actions. Use for repeated rollouts, ensemble comparison, local-optima exploration, or recursive reasoning that needs a visible evidence trail.
---

# Recursive Decision Ledger

## Purpose
Repeated sampling feels like growing certainty; often it is the same bias echoed back. This skill makes each rollout a recorded trial with explicit marks, and separates "the ledger looks convincing" from "a human approved action."

## Ledger contract
Keep one append-only file (Markdown table or JSONL). Never edit or delete past rows; corrections are new rows referencing the old trial id. Each trial records:
- trial id, timestamp, exact prompt/parameters/seed or temperature, model or method version
- the candidate answer/decision and its key assumptions
- evidence consulted (links, data, calculations) — or "none"
- coherence mark (below) with a one-line justification
- cost (time/tokens/money) so total spend is visible

## Rollout loop
1. State the decision, the options, and what evidence would change the answer — before sampling.
2. Vary something real between trials: framing, starting assumption, data slice, or method. Identical reruns measure phrasing luck, not robustness.
3. Record each trial immediately; do not batch-write from memory at the end.
4. Periodically summarize: distribution of answers, where trials disagree, which assumptions drive the disagreement.
5. Stop at a pre-set budget (trials, time, or cost) or when new trials stop changing the distribution — whichever comes first. State which stopped you.

## Coherence marks
Mark each trial one of:
- **Consistent** — agrees with prior trials and with checked evidence.
- **Divergent** — different conclusion; note the assumption that flipped it.
- **Incoherent** — internally contradictory, ignores stated constraints, or cites evidence that does not support it.
- **Unverifiable** — plausible but no checkable evidence was consulted.
A pile of Consistent marks from the same method is weak evidence; one Divergent trial with better evidence outweighs it.

## Promotion gates (non-negotiable)
- Ledger consensus never auto-approves: live trading, production deploys, spending, deletion, or any irreversible/destructive action requires explicit human confirmation naming the action, regardless of trial count or marks.
- Promotion requires at least one check outside the rollout loop: real data, a test run, a second independent method, or domain-expert review.
- If trials converge only because they share an unverified assumption, the summary must say so in its first lines.

## Summary shape
Decision and options; trials run and budget used; answer distribution; decisive assumptions and disagreements; external checks performed; recommendation with confidence stated as a range and its basis; what would change the recommendation; explicit "awaiting human approval for: …" if action is proposed.

## Pitfalls
- Counting reruns as independent votes.
- Quietly dropping embarrassing trials — the ledger is append-only precisely to prevent this.
- Letting the loop run until it agrees with the desired answer (optional stopping).

## Verification gate
- Ledger rows count equals trials actually run; every summary claim traces to trial ids.
- At least one external check is recorded, or its absence is flagged as blocking promotion.
- No irreversible action was taken on ledger authority alone.
