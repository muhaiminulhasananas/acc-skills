---
name: gan-style-harness
description: Build to a quality bar with a generator/evaluator agent loop — a planner scopes the work, a generator builds, an independent evaluator grades against a weighted rubric, and iteration continues until the bar is cleared or a budget stops it. Use for autonomous feature or UI builds where quality is judgeable but hard to specify fully up front. Not for small, well-specified changes.
---

# Generator/Evaluator Harness

Some work can't be specified completely in advance but can be recognised
when it's good: a landing page, a dashboard, a polished feature. Splitting
generation from evaluation — different agents, different incentives — turns
"keep improving it" into a loop with a measurable exit.

## The three roles

- **Planner** (optional for small scopes): turns the brief into a concrete
  spec — features, constraints, acceptance criteria, and the rubric the
  evaluator will use. Ambiguity is cheapest to kill here.
- **Generator**: builds the best complete version it can each iteration,
  then reads evaluator feedback and revises. It never grades itself.
- **Evaluator**: inspects the actual artefact (runs it, screenshots it,
  exercises flows) and scores against the rubric with specific, actionable
  defects. It never edits the work — independence is the point.

## Rubric before iteration

Define weighted criteria fitted to the job, for example for UI work:
design quality (hierarchy, coherence), originality (not a template clone),
craft (spacing, typography, states, responsiveness), functionality (flows
work, edge cases handled). Each criterion needs a description of what
scores look like, or scores drift between iterations. Set the pass
threshold and the budget (max iterations, max spend/time) before starting;
whichever limit hits first ends the loop.

## The loop

1. Planner emits spec + rubric (or the brief serves for small work).
2. Generator builds iteration 1 — complete, not a sketch; the evaluator can
   only grade what exists.
3. Evaluator scores, citing evidence (screenshots, failing flows, measured
   values) and listing defects in priority order.
4. Generator revises against that list, preserving what scored well.
5. Repeat until threshold met or budget exhausted. Track scores per
   iteration; a plateau below threshold means the spec, rubric, or approach
   needs changing — not more of the same iterations.

Feedback quality decides loop quality. "Make it pop" is useless; "primary
CTA competes with three equal-weight buttons; hero type wraps to four lines
at 390px" is a work order. Require the evaluator to name location, problem,
and expected improvement for every deduction.

## Scaling effort to model strength

Weaker generators need tighter specs, smaller units, and more iterations
with narrower feedback. Stronger ones can take a brief and a rubric and
converge in two or three rounds. Calibrate: if iteration 1 is far off,
shrink the unit of work rather than raising the iteration cap.

## Guardrails

- Hard budget enforced outside the agents (iteration count, spend, time).
- Evaluator checks functionality by running the thing, not reading code and
  imagining. Broken-but-pretty must fail.
- Keep every iteration's artefact and scores; the best-scoring version is
  the deliverable if the loop ends on budget, not necessarily the last.
- Human checkpoint before anything irreversible (deploy, send, publish).

## When not to use it

Well-specified small changes (just build and test), work with no judgeable
quality dimension, or anything where an independent evaluator can't inspect
the result. The harness costs multiples of a single pass; spend it where
quality is the bottleneck.

## Example

Dashboard build: planner specs views and data; rubric weights craft and
functionality highest. Iteration 1 scores 6.1 (dense table overflows
mobile, empty state missing). Iteration 2 fixes those, 7.4. Iteration 3
polishes hierarchy, 8.2 ≥ 8.0 threshold — stop, deliver with score history.

## Verification gate

Final artefact meets threshold on the pre-agreed rubric, evaluator evidence
is attached per criterion, budget compliance is shown, and known remaining
defects are listed rather than hidden by the score.
