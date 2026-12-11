---
name: skill-creator-grading
description: "Grading phase of skill-creator: grade test outputs against assertions, aggregate benchmarks, analyse patterns, and show results to the user. Use after test runs finish, before improving the skill. Do NOT use for running tests (previous phase) or editing the skill (improvement step)."
---

# Grading (skill-creator phase 4)

Judge honestly — a passing grade on a weak assertion is worse than useless.

## Grade each run

Spawn a grader subagent with `agents/grader.md` as its brief. It reads the transcript + outputs and writes `grading.json` next to the outputs dir. The expectations array MUST use the fields `text`, `passed`, `evidence` — the exact field names matter. For checks that can be scripted, write and run a script instead of eyeballing.

The grader also extracts implicit claims and verifies them, reads `user_notes.md` if present, and critiques the evals themselves (non-discriminating assertions, missing coverage).

## Aggregate

```bash
python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <name>
```

Produces `benchmark.json` + `benchmark.md`: pass_rate, time, tokens per configuration, mean ± stddev and the delta. With-skill version before its baseline counterpart. (Schema: `references/schemas.md`.)

## Analyst pass

Read `agents/analyzer.md` and surface what aggregates hide: assertions that always pass regardless of skill, high-variance (possibly flaky) evals, time/token tradeoffs.

## Show the user

Muse has no browser viewer by default — present outputs + benchmark in chat (or an artifact for long reports), with the two tabs' spirit: outputs to inspect, benchmark numbers to compare. If a browser task is available, `eval-viewer/generate_review.py` may be used; otherwise skip it. When the user finishes reviewing, read `feedback.json` — empty feedback means it looked fine; focus improvements on specific complaints. Optional: blind comparison via `agents/comparator.md` (an independent agent judges two outputs without knowing which is which).
