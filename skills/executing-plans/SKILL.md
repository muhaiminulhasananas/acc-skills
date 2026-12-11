---
name: executing-plans
description: "Execute a written plan inline, step by step, in this session when subagents are not available — the implementer yourself, with a verification gate after every step and a ledger that survives compaction. Use when you have a plan (from writing-plans or any written plan) and the user chose inline execution, or no subagent tool is available. Do NOT use when subagents are available and the user wants a review gate on every task — use subagent-driven-development instead."
---

# Executing Plans (Muse)

Execute the plan yourself, task by task, in this session: no implementer
subagent per task, no reviewer per task. One fresh-context review of the
whole change at the end.

**Why inline:** subagent-driven development pays for a fresh implementer
and a fresh reviewer on every task, each re-reading the work from zero.
Inline execution pays for one context (yours) plus one reviewer at the
end. What it gives up is a fresh context per task and a second pair of
eyes per task. This skill keeps what those two things bought, by other
means: the brief is the spec, the ledger is your memory, verification
after every step is the per-task gate, and the final reviewer is the
second pair of eyes.

**Core principle:** the plan already did the thinking. Execute it
exactly, prove each step with evidence you actually saw, and leave a
record that survives your own forgetting.

**The one rule that overrides everything else:** never mark a step done
without its verification evidence. A step with no evidence is not done —
it is unstarted, however good the work looks.

## When to use

- You have a plan from writing-plans (or any written plan with ordered
  tasks and checkable steps) and the user chose inline execution.
- No subagent tool is available. Never fabricate a dispatch; run the
  plan here.
- The plan's tasks are mostly sequential or independent — the same
  precondition as subagent-driven-development.

## When NOT to use

- Subagents are available and the user wants a review gate on every
  task — use subagent-driven-development.
- The plan is long enough that its later tasks would run on a compacted
  context and the user wants per-task review — say so and offer the
  subagent route. Inline still works (the ledger makes it recoverable),
  but the last tasks get the least of you.

## How the phases run

This skill has five phases, one focused sub-skill each. **How they
execute depends on what the session has:**

- **Subagents available:** dispatch one agent per phase with
  `subagent.spawn`, brief = the phase's sub-skill file path + full task
  context (subagents do not inherit context). Sequential phases wait for
  the previous handoff. A subagent's "success" report is never evidence
  on its own — verify the files on disk before the next phase starts.
- **No subagents (the normal case for this skill):** run every phase
  inline, in this session, in order, reading the phase sub-skill file
  yourself before starting that phase. The phase files are the checklist
  either way — dispatch changes who runs them, never what they require.
  Inline, the phase change is a role switch, not a handoff: you finish
  Setup's return, then read `skills/execute/SKILL.md` and become the
  executor, then read `skills/verify/SKILL.md` and become the gate. Do
  not blur the roles — Execute never marks a step done, only Verify does.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Setup | `skills/setup/SKILL.md` | Workspace + ledger, plan→step map, pre-flight interface scan, stop conditions agreed |
| 2. Execute | `skills/execute/SKILL.md` | The task loop: one task at a time, steps in order, rulings not stalls |
| 3. Verify | `skills/verify/SKILL.md` | Verification gate after EVERY step; completion contract per task; stop conditions enforced |
| 4. Review | `skills/review/SKILL.md` | One whole-change review at the end, re-grade, ONE fix pass |
| 5. Finish | `skills/finish/SKILL.md` | Rulings + deferred minors reported, workspace cleaned up, branch finished |

## The plan→step map (built in Setup, used by every phase)

Every step in the plan gets one row before any work starts:

| Step | Task | Step text (short) | Expected | Verification | Status |
|---|---|---|---|---|---|
| T1.S1 | 1 | Write failing test for X | test fails with … | run `…`, read output | pending |

- **Step** is the stable ID: `T<task>.S<step>`. Refer to steps by ID in
  the ledger, in rulings, and in your final message — never by "the
  third step" or "that bit".
- **Expected** is copied verbatim from the plan. A step with no
  `Expected:` line gets one written at Setup (what observable outcome
  proves this step worked?) and ledgered as a Setup ruling — a step
  without an expected outcome cannot be verified, so it cannot start.
- **Verification** names the exact check: the command to run, the file
  to read, or the comparison to make — and what evidence it leaves
  (command output, file content, test log path).
- **Status** is one of `pending | in_progress | verified | failed |
  ruled | skipped (with ruling)`. Only `verified` counts as done.

## Verification evidence by step type

Not every plan is code. The gate is the same — evidence you saw — but
the evidence differs:

| Step type | Evidence that counts |
|---|---|
| Code + tests (TDD) | Failing test watched fail, then pass; full suite run at task end |
| File / document created or edited | File read back after the write; the exact lines/sections quoted in the ledger |
| Command run | Command output read (tail at minimum; full output saved to the workspace log) |
| Web / live check | Page or result read in this session, with URL and date checked |
| Form / submission | Field-by-field check against the source, recorded in the ledger |
| Decision / approval | The approval itself (user message, approval card) quoted in the ledger |

"Should pass", "looks right", "the diff looks fine" are not evidence.
If you did not see it, it did not happen.

## Stop conditions — the only four stops

Stop and ask the user (do not decide alone, do not push through) when:

1. **A step fails verification twice.** Two failed attempts, two
   different diagnoses, both ledgered. A third attempt without a new
   diagnosis is padding, not progress.
2. **Ambiguity that changes scope.** A step whose correct outcome
   depends on a choice the plan and the spec do not answer, and the
   choice changes what gets built, spent, or promised.
3. **Scope creep.** Work the plan does not ask for that you are tempted
   to add. Ledger it as a candidate for a follow-up plan; do not do it.
4. **The original's four hard stops:** an irreversible or destructive
   operation; a security-sensitive action; a side effect outside this
   worktree that norms say you ask about first (a merge, a push to a
   shared branch, a publish); a plan so broken that every path forward
   is a guess.

Everything else is a ruling, not a stop (see Execute). Continuous
execution applies between tasks: do not pause to check in after every
task — the user chose inline execution to spend less, not to answer
"should I continue?" after each one. Only the stops above stop you.

## Budgets (token discipline)

- **Per step:** at most 2 verification attempts. After the second
  failure, stop that step (stop condition 1) — do not retry endlessly.
- **Per task:** one completion-contract run (the task-done gate). If it
  fails, fix and re-run once; a second failure means the task's steps
  were not actually verified — go back to the failing step.
- **Per plan:** exactly ONE fix pass after the final review (see
  Review). There is no second fix pass.
- **Context:** redirect long command output to a file in the workspace
  and read its tail; read a task's brief, not the whole plan, once the
  map is built. Bookkeeping rides along with work — a ledger append in
  the same call as the commit or the verification, never in a call of
  its own.

## The ledger (progress tracking on disk)

Conversation memory does not survive compaction. An inline executor
that loses its place re-does tasks whose work already exists — the same
failure as a controller re-dispatching them, paid for in your own
context. Track progress in a ledger file, not only in todos. Todos are
a live view; the ledger is the record.

- Each plan owns a workspace: `~/workspace/executions/<plan-slug>/`
  (created by Setup; `scripts/task-start` prints the path). It holds
  the ledger, the step map, briefs, and test logs for THIS plan only.
  Another plan's directory is never yours to read or write.
- Ledger file: `<workspace>/progress.md`, first line
  `# Execution ledger — plan: <plan file path>`.
- Ledger line formats (exact — other phases and scripts parse them):
  - `Task <N>: complete (steps <list>, verification: <command> → <result>)`
  - `Task <N>: Ruling: <what you decided> — <why> — <cost if wrong>`
  - `Step <ID>: verified (<evidence>)` — one line per verified step
  - `Step <ID>: failed attempt <1|2> (<what happened, what you tried>)`
  - `Final: fixed <finding> — <test name> RED→GREEN, suite <N>/<N>`
  - `Final: minor (deferred): <one-liner>`
  - `Final: Ruling: <finding> — <why the work stands> — <cost if wrong>`
- Resume rule: if the ledger's first line names your plan file, steps
  with a `Step <ID>: verified` line are DONE — do not redo them;
  resume at the first step without one. After compaction, trust the
  ledger and the work on disk over your own recollection. A ledger
  whose first line names a different plan file is another plan's
  progress: leave it and start your own, fresh.
- `git clean -fdx` destroys git-ignored scratch; the workspace lives
  under `~/workspace/`, not the repo, so it survives that. If the
  ledger is ever lost, recover from git log / the files on disk — never
  from memory.

## Related skills

- writing-plans — where the plan usually comes from:
  `~/.claude/skills/writing-plans/SKILL.md`
- Code steps run under test-driven-development, failures under
  systematic-debugging, completion claims under
  verification-before-completion — all sub-skills of superpowers:
  `~/.claude/skills/superpowers/skills/test-driven-development/SKILL.md`,
  `~/.claude/skills/superpowers/skills/systematic-debugging/SKILL.md`,
  `~/.claude/skills/superpowers/skills/verification-before-completion/SKILL.md`
- subagent-driven-development — the alternative when subagents ARE
  available and the user wants a review gate per task:
  `~/.claude/skills/superpowers/skills/subagent-driven-development/SKILL.md`
- Finishing a code branch: `~/.claude/skills/superpowers/skills/finishing-work/SKILL.md`
  (the original calls this step superpowers:finishing-a-development-branch).

Note: superpowers also ships a condensed 49-line `executing-plans`
sub-skill (`~/.claude/skills/superpowers/skills/executing-plans/SKILL.md`).
That is the short version. This standalone skill is the full version:
the plan→step map, the per-step verification gate with attempt
budgets and stop conditions, the disk ledger, self-contained scripts,
and non-code plans.

## Scripts

Two small scripts in `scripts/` do the bookkeeping in one call each
(the original's scripts depended on subagent-driven-development's
scripts, which do not exist in Muse — these are self-contained):

- `scripts/task-start PLAN_FILE TASK_NUMBER` — creates the plan
  workspace if needed, extracts the task's brief into the workspace,
  prints `brief:` and `base:` (the current HEAD commit, the base the
  task's range is cut from).
- `scripts/task-done PLAN_FILE TASK_NUMBER BASE -- TEST_COMMAND…` —
  runs the test command, saves full output to the workspace log, prints
  the tail, and — only if it passes — appends the completion line to
  the ledger. A failing run records nothing; the task is not complete.

Run them by absolute path with `muse.exec`. For non-code plans the
"test command" is the task's verification command (e.g. a check script,
or `true` only when the task's verification is a file/content check
already recorded step by step — never `true` as a substitute for a
check that exists).

## Rules that never bend

- Never mark a step done without its verification evidence.
- The plan's steps run in the plan's order. A step's `Expected:` line
  is compared against real output, every time.
- Deviating from the plan without a ledgered ruling is a decision made
  in secret. Rule it, ledger it, keep going.
- Never claim what you did not run or see. "Should pass" is not a
  result.
- No passwords, tokens, or secrets in chat, in the ledger, or in any
  skill file — ever.
- No outward action (email, message, post, send, publish, push to a
  shared branch) without the user's explicit approval for that action.
  Approval for the plan is not approval for its side effects.
- For study/exam work, deliver in Bengali (the user's HSC exams are in
  Bengali). For ShopExample, ExampleApp, and SME grant work, use the
  project's own terms and files; the plan and spec are the authority.

## Common rationalizations

| Excuse | Reality |
|---|---|
| "I remember what Task N says" | You remember a summary. The brief has the exact values. Read it. |
| "The plan's code is right, skip watching the test fail" | A test you never saw fail proves nothing. It is one step. Run it. |
| "I'll run the full suite at the end instead of per step" | Per-step runs are how you learn which step broke it. The end-of-task run is the contract, not a substitute. |
| "The plan is wrong here, I'll just do the right thing" | Do the right thing and ledger the ruling. Unledgered deviation is a decision made in secret. |
| "I'll write the ledger lines after a few tasks" | Compaction does not wait for a convenient moment. One line per step, in the same call as the verification. |
| "Let me check in before the next task" | They chose inline to spend less. Only the four stops stop you. |
| "I read my own diff carefully; the final reviewer is redundant" | Same author, same blind spots. The reviewer is the only fresh context this run buys. |
| "Tests should pass, the change was trivial" | "Should" is not evidence. The contract requires the command and its output. |
| "The reviewer said Minor, so it's Minor" | The label graded the spec's silence. Grade what the person gets. Re-grade, then gate. |
| "The fix is obvious, no need for a failing test first" | The failing test is the only proof the finding was real and is now gone. Without it you have a diff and a hope. |
| "I'll fix the minors too while I'm in there" | Every minor you fix is a test, a fix, and a suite run your partner did not ask for. Ledger them; your partner decides. |
| "This step is non-code, so it needs no verification" | Every step needs evidence — a file read back, a field checked, a page seen. No step type is exempt. |
