---
name: agent-introspection-debugging
description: A disciplined self-debugging loop for a failing agent run — capture the failure state, classify the pattern, recover with the smallest reversible action, and report what was learned. Use when an agent loops on the same tools, burns tokens without progress, drifts from the goal, or hits repeated tool/environment errors.
---

# Agent Introspection Debugging

The most expensive agent failure mode is not the first error — it's the
fifth identical retry. This skill replaces blind retrying with a short
loop: capture, classify, probe, recover, report. It is for debugging *this
run, now*; for systemic problems across runs, use `agent-architecture-audit`.

## When to Stop and Use This

- The same command/tool has failed or repeated twice with no new information.
- Context is ballooning (huge logs, repeated plans) and reasoning quality
  is visibly dropping.
- The work has drifted: you're optimizing a subtask nobody asked for.
- Environment assumptions feel shaky — wrong directory, branch, port,
  service state, files that should exist but don't.

## Step 1: Capture Before Touching Anything

Write down, briefly and factually:

```
Goal:            <one sentence — the real objective>
Last progress:   <last step that verifiably advanced the goal>
Failure:         <exact error / behavior, quoted>
Recent actions:  <last few tool calls, noting repeats>
Assumptions:     <cwd, branch, service/port, files expected to exist>
```

Capture first because recovery attempts destroy evidence. If you can't fill
in "last progress", that itself is the diagnosis: there may have been none.

## Step 2: Classify the Pattern

Match the failure to a known shape before inventing a theory:

| Pattern | Likely cause | Discriminating check |
|---|---|---|
| Same call repeating | Loop with no exit condition; observer never sees progress | List last N calls; are inputs actually changing? |
| Reasoning degrading over time | Context overflow: duplicated plans, giant logs | Inspect context for bulk with low signal |
| Connection refused / timeout | Service down, wrong port/URL | Probe the endpoint directly; check process list |
| 429 / quota errors | Retry storm, missing backoff | Count calls and their spacing |
| File missing / stale diff | Wrong cwd or branch, race, write went elsewhere | `pwd`, `git status`, check the path exists |
| "Fixed" but tests still fail | Wrong hypothesis about the bug | Run the single failing test; read its actual assertion |
| Success claimed, nothing changed | Tool not really executed, or wrong target | Verify the artifact/state directly |

Then ask: is this a **logic** failure (wrong plan), **state** failure
(world isn't as assumed), **environment** failure (dependency down), or
**policy** failure (blocked by a rule/permission)? Each has a different
recovery; treating a policy block as a logic bug wastes the session.
Also decide: deterministic (fails every time — debug it) or transient
(failed once — one careful retry is legitimate).

## Step 3: One Probe, Then Recover Small

Before changing anything, run **one discriminating check** — the cheapest
observation that splits your hypotheses. Examples: print the working
directory, curl the health endpoint, run the one failing test verbosely,
list the directory you believe you wrote to.

Then recover with the smallest reversible action that the probe supports:

- Restate the objective in one sentence; drop subtasks that don't serve it.
- Re-verify world state directly instead of trusting memory of it.
- Shrink scope to one file, one command, one test until it passes.
- Trim context: keep goal, blockers, and evidence; discard bulk logs and
  superseded plans (summarize them in two lines if they matter).
- Change strategy only when evidence says the current one is wrong — not
  because you're frustrated with it.

Hard rules during recovery:

- **Never retry the identical action a third time** without new evidence
  that something changed.
- **Don't claim powers you don't have.** No "resetting agent state" or
  "updating harness config" unless you actually do it through real tools.
- **Escalate when the blocker is external or high-risk** — missing
  credentials, a down service you don't own, an irreversible action. A
  clear escalation beats an hour of flailing.

## Step 4: Report So the Next Run Is Smarter

End with a compact report, even (especially) if still blocked:

```
Failure:     <pattern + exact error>
Root cause:  <best-supported explanation, or "unknown — ruled out X, Y">
Recovery:    <action taken>
Result:      recovered | partial | blocked (on what)
Evidence:    <command/output proving current state>
Prevention:  <one change that would stop this recurring>
```

"I fixed it" with no evidence is not a report. If code changed during
recovery, run the normal verification (tests/build) before declaring
success — recovery is not exempt from proof.

## Worked Example

Symptom: agent has run `npm test` four times; suite fails the same way;
each attempt edits a different file.

Capture shows last progress was "added pagination endpoint"; the failing
test asserts `next_cursor` exists. Classification: tests still failing
after "fix" → wrong hypothesis. Probe: run that single test verbosely and
read the response body it received. It shows the endpoint returning the old
shape — the running server is a stale process from before the edit (state
failure, not logic). Recovery: restart the server, re-run the single test
(passes), then the full suite. Prevention: check for a listening process
before starting a dev server; note the PID.

Note what didn't happen: a fifth speculative edit.

## Verification Gate

Recovery counts as complete only when the original failing action (or its
narrowed equivalent) now succeeds with observable evidence, or the blocker
is named precisely enough for a human to remove it. Token/time burn is
stated honestly if it was large.

## Pitfalls

- Retrying with slightly reworded prompts and calling it a new strategy.
- Debugging from memory of the filesystem instead of looking at it.
- Fixing three things at once, so nobody learns which mattered.
- Summarizing away the error message you needed.
- Treating every failure as a reason to restart from scratch — capture and
  classify first; often one probe saves the run.
