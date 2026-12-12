# Compaction Mechanics (strategic-compact reference)

## Signals, ranked
1. **Context size** (primary): tokens actually in the window, including
   cache reads/creation. Thresholds scale with window: e.g. suggest around
   160k on a 200k window, ~250k on a 1M window, re-remind after each further
   ~60k growth. A native auto-compact budget, when set, may lower the
   reminder to ~80% of that budget. Explicit user thresholds override;
   a threshold of 0 disables the signal.
2. **Phase boundary** (the strategic signal): research/planning/milestone
   completion, task switch, failed-approach abandonment.
3. **Tool-call count** (weak proxy): e.g. first suggestion at 50 calls, then
   every 25. A few huge file reads fill a window in 5 calls; 100 tiny calls
   may leave it near-empty. Never compact on count alone.

Window-size detection pitfalls: model markers and observed token counts can
mislead; an explicit window-size override beats inference. A native
auto-compact trigger is a budget, not proof of model capacity — keep the
two concepts separate when configuring thresholds.

## Hook-based suggestion (where the host supports hooks)
A pre-tool-use hook (on edit/write class tools) can read the session
transcript's latest usage record, compute true context size, and suggest
compaction at the thresholds above, with per-session state files swept
after a TTL (e.g. 14 days). Configuration surface worth exposing:
first-suggestion threshold, repeat interval, window override, disable switch.
Install exactly once: plugin-provided hooks plus manually copied hook
config double-execute. Suggestion is advisory — the human/agent decides at
the phase boundary; the hook only says "soon".

## Decision table
| Transition | Compact? | Why |
| --- | --- | --- |
| Research → planning | Yes | bulk distilled into findings |
| Planning → implementation | Yes, plan in a file first | clean window for code |
| Implementation → testing | Maybe | keep if tests need recent code context |
| Debugging → next feature | Yes | traces pollute unrelated work |
| Mid-implementation | No | names/paths/partial state are the work |
| After failed approach | Yes, record why it failed | clear anchoring |
| Unrelated task switch | Yes | previous context is pure cost |

## Handoff note template (full)
```markdown
# Handoff — <task> — <date>
Goal / phase / plan file:
Decisions (+ reasons, rejected alternatives):
State: branch, changed files, tests passing/failing, uncommitted work
Next actions: 1... 2... (first one startable cold)
Watch out: gotchas, flaky tests, looks-done-but-isn't list
Key paths: 3–6 files
Open questions for the user:
```
Write it before compacting, in the workspace (not only chat). Compact with
a focus instruction. After: re-read handoff + plan, verify branch/test
state from source, then proceed.

## What survives compaction
Persists: standing instruction files, files on disk, git state, memory
systems the host reloads, your handoff. Lost/degraded: intermediate
reasoning, previously read file contents, tool history, exact error text,
one-off verbal preferences, and task lists on hosts/versions where todo
tools are absent or not persisted — never make the task list the only
record of the plan.

## Context economy patterns
- Trigger-table lazy loading: map keywords to skill paths, load on demand;
  baseline context drops by half or more versus front-loading.
- Composition awareness: instruction files (always loaded, keep lean),
  loaded skills (1–5k tokens each), conversation, tool results (the bulk).
- Duplicate-instruction detection: same rules in global + project files,
  skills restating instruction files.
- Summarize-and-drop: extract conclusions from large outputs into notes
  promptly so raw bulk becomes disposable at the next boundary.

## Failure modes
Compacting mid-debug loses live hypotheses; compacting without a handoff
loses decisions; repeated small compactions compound summary drift;
trusting the summary over files/git when they disagree. Each is prevented
by the boundary + handoff + verify sequence, not by bigger windows.
