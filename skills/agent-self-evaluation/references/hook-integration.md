# Hook integration: session-stop self-evaluation

Self-evaluation works best as a habit with a trigger, not a mood. Two
integration shapes: manual (recommended default) and automated scoring
as a sanity signal.

## Manual usage (recommended)

After any non-trivial task — multi-file change, long debugging session,
design doc, analysis — run the five-axis scorecard in the reply or task
report using the template in `templates/evaluation-report.md`. Keep it
short: scores, evidence for anything below 5, one fix per weak axis.
Skip for trivial one-liners, pure lookups, and mid-task progress updates;
evaluating everything devalues the signal.

## Automated heuristic scorer

`scripts/evaluate.py` in this skill is a heuristic checker: it scans an
output text for surface signals (hedging, missing verification mentions,
jargon density, structure, length vs task) and suggests axis scores with
reasons. It cannot judge correctness — treat it as a prompt to look
closer, never as the evaluation itself.

```bash
# Pipe agent output directly
cat response.md | python3 scripts/evaluate.py --task "Add retry logic"

# From files
python3 scripts/evaluate.py --task-file task.txt --output-file response.md

# Machine-readable
python3 scripts/evaluate.py --output-file response.md --json
```

Exit code is 0 when the average score meets `--min-average` (default
3.0), 1 below it — usable as a soft gate in scripts.

## Session-stop hook shape

Hosts that support stop/session-end hooks can run the scorer over the
final response and append the scorecard to a log, or block completion
below a threshold. Design rules if you wire this up:

- Log, don't block, by default: heuristic false alarms blocking real work
  teach everyone to disable the hook.
- Threshold on the *minimum* axis as well as the average; a 1 on accuracy
  hidden inside a 4.2 average is the case that matters.
- Store scorecards with task references so trends are visible (recurring
  completeness gaps = process problem, not effort problem).
- Never feed the score back as a target to optimise directly (Goodhart):
  the axes describe good work; gaming the heuristics produces
  well-formatted mediocrity.

## Workflow recap

1. Collect raw material: the request, the delivered output, verification
   evidence (tests, checks, sources).
2. Score each axis independently against the criteria reference.
3. Produce the report (template) with evidence + one fix per weak axis.
4. Apply the cheap fixes now; list the rest as next actions.

## Worked calibration: same output, honest vs inflated

Output: a migration script delivered with tests passing locally, no
rollback path, and a summary that omits the required downtime window.

- Inflated: Accuracy 5 ("tests pass"), Completeness 5, Clarity 5,
  Actionability 4, Conciseness 5 → 4.8. The missing rollback and
  downtime warning — the two things that will hurt — are invisible.
- Honest: Accuracy 4 (local tests cited; production data shape untested),
  Completeness 3 (no rollback, downtime unstated), Clarity 4,
  Actionability 3 (operator cannot schedule without the window),
  Conciseness 5 → 3.8, with fixes: add rollback script, state downtime,
  test against a production-sized snapshot.

The honest card changes what happens next; the inflated one merely
records confidence. When in doubt between two scores, ask: "what
evidence would the lower score be pointing at?" If you can name it, the
lower score is correct until the gap is closed.

## Trend tracking

Keep scorecards (date, task type, five scores, weakest axis, fix
applied) in one log. Review monthly: a recurring weakest axis is a
process signal — completeness misses → add a pre-delivery checklist;
accuracy misses → strengthen verification; conciseness misses → add a
cleanup pass. Individual scores matter less than the pattern.
