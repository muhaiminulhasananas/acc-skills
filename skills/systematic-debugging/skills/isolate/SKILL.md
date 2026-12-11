---
name: isolate
description: "Phase 2 of systematic-debugging — narrow a reproduced bug to the one failing component: what changed recently, the smallest triggering input, and which component fails versus which one only reports it. Use after reproduce, before any hypothesis. Do NOT use to test a fix, to change code, or to guess a cause from memory."
---

# Isolate (Systematic Debugging, Phase 2)

Your job: narrow the bug to the smallest scope that still triggers it, and name the failing component. You change no code and test no hypothesis — you shrink the search space until a hypothesis can be aimed at one thing.

## What you receive

The evidence file path, the minimal reproduction, the run folder `~/workspace/debug/<slug>/`, and the repo or project paths.

## Steps

### 1. Find what changed recently

- Run `git log --oneline -20` in the repo and `git diff` against the last known-good commit. List every file that changed since the bug was last absent.
- For a deployed site, list recent deploys, config changes, and dependency updates (Vercel deployment history, `package.json` / `build.gradle` diffs).
- Write the change list into the evidence file under a new heading, `What changed`. If nothing changed, write "nothing changed in the repo — check environment, data, or an external service" and say so in your return.

### 2. Shrink the triggering input

- Take the minimal reproduction and vary one input at a time: empty versus filled, smallest versus largest, first item versus last item, one record versus many.
- Record each variation and its result in the evidence file. The smallest input that still triggers the bug is the isolation boundary — write it down as one sentence ("Triggers with any non-empty cart; does not trigger with an empty cart").
- If the bug needs a specific state (logged in, partner saved, a particular setting on), name that state as part of the boundary.

### 3. Separate the failing component from the reporting component

- The component that shows the error is often not the component that causes it. Trace the call chain from the symptom backwards, in five steps (full method in `../../references/root-cause-tracing.md`):
  1. Observe the symptom — the exact error, the exact wrong value.
  2. Find the immediate cause — the code that directly produces the wrong value.
  3. Ask what called this — one level up, with the value it passed.
  4. Keep tracing up — at each level, check the value passed in; stop when a level received a good value and produced a bad one, or when the trail reaches the source.
  5. Name the original trigger — where the bad value first appears. Fix at the source, never at the symptom.
- For each layer, write one line: what it received, what it returned, and whether that matches what it should have returned. The first layer whose output is wrong is the failing component; the layers after it only report.
- When the trace cannot be followed by reading alone, add stack-trace instrumentation before the failing operation (log the inputs, the current working directory or state, and the full stack trace), run once, and read the trace. Log before the operation, not after it fails.
- Read the code with `muse.read` at each layer. Never reason from what you remember the code doing — trace the path that actually runs.

### 4. Compare against a working example

- Find similar working code in the same codebase — a feature that works the way the broken one should. What works that is similar to what is broken?
- If the bug is in a pattern being implemented, read the reference implementation completely — every line, not a skim. Understand the pattern fully before judging the broken code against it.
- List every difference between the working example and the broken code, however small. Do not dismiss a difference as unable to matter — small differences are the usual cause.
- Note what the working example depends on: the settings, config, environment, and assumptions it needs. A missing dependency is a difference too.
- Write the comparison into the evidence file under `Working example`: the working code's location, the difference list, and the one difference that best explains the boundary from step 2.

### 5. Name the isolation result

Write into the evidence file under `Isolation`:

- **Failing component:** the one file, function, or service whose output is wrong first.
- **Boundary:** the smallest input and state that triggers it.
- **Working example:** the similar working code and the difference list from step 4.
- **Suspect change:** the recent change that touches that component, or "no suspect change found".
- **Ruled out:** every component you checked and cleared, with one line of evidence each. Cleared components stay cleared — Phase 3 does not re-test them.

### 6. Hand over

- If the failing component is named and the boundary is written, the verdict is `isolated` and Phase 3 starts from it.
- If no component can be named — the wrong output appears everywhere at once, or the trace ends in a library or a service you do not own — the verdict is `not isolated`. Report the trace you did complete, the layers cleared, and where the trace stopped. Phase 3 does not start on a guess.

## Return contract

Return exactly this, nothing else:

- **Verdict:** `isolated` or `not isolated`.
- **Failing component:** file, function, or service — with the line of evidence that proves its output is wrong first.
- **Boundary:** the smallest triggering input and state, in one sentence.
- **Working example:** the similar working code and the difference that best explains the boundary.
- **What changed:** the suspect change, or "no suspect change found".
- **Ruled out:** each cleared component with its one line of evidence.
- **Evidence path:** the updated `~/workspace/debug/<slug>/evidence.md`.

## Rules

- Never change code in this phase. A change here is an untested fix.
- Never write a cause. "The flag is stale" is a hypothesis, not an isolation result — isolation says which component returns the wrong value, not why.
- One input varied at a time. Two variations at once prove nothing.
- A component is cleared only with evidence — a log line, a test result, a traced value — never with "it looks fine".
