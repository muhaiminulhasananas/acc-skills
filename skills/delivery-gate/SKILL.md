---
name: delivery-gate
description: Add a deterministic stop-hook quality gate that blocks an agent session from declaring work finished until mechanical checks pass — learning/notes captured, no rationalised shortcuts, disk space safe. Use when completion claims should be enforced by machine-verifiable facts rather than self-report.
---

# Delivery Gate

Self-reported "done" is unreliable. This pattern adds a **stop hook**: when the agent tries to end a session, a small deterministic script checks machine-verifiable facts and can block completion once, with a specific reason. No model inference in the gate — timestamps, counts, and text patterns only.

It complements reasoning-based self-review: the gate answers "was the learning log touched today, is disk safe?", review answers "is the content actually good?". Neither substitutes for the other.

## What to check (adapt to your workflow)

| Check | Mechanism | Severity |
|---|---|---|
| Rationalisation language ("skip tests for now", "pre-existing bug, ignore") | Regex over recent transcript/output | Warn only — heuristics false-positive |
| Learning/decision logs stale | File mtimes vs today | Block on complex tasks if several stale |
| Disk space critically low | `shutil.disk_usage` | Block below a hard floor |
| Required artifacts missing | Existence/freshness of named files | Block with the missing path |

Design rules:

- **Block at most once per stop.** If the hook re-fires after the agent already continued because of it (harnesses expose a flag like `stop_hook_active`), exit 0. An unfixable condition must never trap a session in a loop.
- **Scale with task size.** Count edit/write operations; trivial sessions shouldn't owe a learning-log entry. A threshold like ≥3 edits = "complex" works as a starting point.
- **Missing infrastructure warns, doesn't block.** No memory directory yet → say so and pass; the gate enforces habits where the system exists.
- **Messages name the fix.** "Blocked: growth log not updated today (path)" beats "quality gate failed".

## Implementation

`scripts/delivery_gate.py` in this skill is a dependency-free starting point: it reads a JSON payload on stdin (transcript path / edit count if the harness provides them), checks configured log paths and disk space, prints warnings to stderr, and exits 2 to block or 0 to allow. Configure the `LOG_PATHS`, thresholds, and rationalisation patterns at the top; wire it as your harness's stop hook, e.g.:

```json
{ "hooks": { "Stop": [ { "hooks": [ {
  "type": "command",
  "command": "python3 /path/to/delivery_gate.py",
  "timeout": 5
} ] } ] } }
```

Keep the timeout short and the script fast — it runs at every stop.

## Workflow to adopt

1. Decide which habits actually matter (learning capture, decision log, output index) and create those files first; a gate over nonexistent files teaches people to disable it.
2. Start warn-only for a week; read the warnings, tune patterns/thresholds.
3. Enable blocking for the one or two checks with near-zero false positives.
4. Test all paths: simple session passes, complex-with-logs passes, complex-without blocks once, second stop passes, low disk blocks.

## Quality bar & limits

The gate enforces the *habit* of touching logs, not the quality of what was written — pair it with human or model review for content. Regex rationalisation checks are smoke detectors, not proof. If the team starts writing empty log entries to pass, the check has outlived its usefulness; fix the culture or remove the gate.

## Pitfalls

Blocking repeatedly (loop trap) · gating trivial sessions · vague block messages · slow checks on every stop · so many checks that disabling the hook becomes the rational move.

## Reference

See [references/gate-design.md](references/gate-design.md) — exact check semantics, install, learning-library layout, configuration, worked scenarios, limits. Read it before running this skill on anything non-trivial; the checklist there is part of the procedure, not optional background.
