---
name: draft
description: "Use in the middle of a writing-plans run, after the scope brief: write the plan document in the fixed format — goal, constraints, tasks with size limits, verification after every step, rollback and risks per task. Returns the plan file path and the task list."
---

# Draft (Writing Plans, Phase 2)

Your job: write the plan document from the scope brief, in the fixed format, and save it as a file. You implement nothing. You return the plan file path and the task list.

## What you receive

The scope brief from phase 1 (requirements with verbatim values, file map, scope decision, test command, stop conditions, rollback principle, approval flags) plus the spec path.

## Steps

### 1. Write the header

Use the exact header from the main skill: feature name, one-sentence goal, 2–3 sentence architecture, tech stack (real stack: Vercel + Supabase for web, Kotlin for ExampleApp), spec path, scope decision with its reason, and the stop conditions from the brief. If the work belongs to a goal (e.g. ShopExample), note the goal so the plan file can live under that goal's `files/` folder.

### 2. Write Global Constraints

One line each, exact values copied verbatim from the spec: version floors, dependency limits, naming and copy rules, platform requirements. Every task's requirements implicitly include this section — do not repeat a constraint inside a task unless the task changes how it applies.

### 3. Write Risks & Rollback

- Per risk: what could go wrong, how likely, what the plan does about it.
- Per task: the exact undo — `git revert <commit>`, restore a file, disable a flag. A task with no rollback is flagged high-risk in the plan, never silently left without one.
- If a step touches data (a database, a file the user cares about, a deployed setting), its task's rollback must restore the data, not just the code.

### 4. Write Review Focus

The five input classes or failure modes the spec implies but no task's tests exercise that are most likely to bite a person using this software — one line each, naming the input or condition and the behaviour a reasonable person would expect, most likely first. The spec is a vision document: it says what the software must do, not everything it will meet, and its silence on an input is not permission for that input to break the program. Then, for each line, add the test that pins it to the task that owns the code, in that task's own step style. An empty section means you checked and found none — write "Checked: none found" and say what you checked, never leave it blank.

### 5. Write the tasks

Follow the task structure from the main skill. Per task:

- **Files:** exact paths — Create / Modify (with line ranges for existing files) / Test.
- **Interfaces:** Consumes (exact signatures from earlier tasks) and Produces (exact function names, parameter and return types). A task's implementer sees only their own task; this block is how they learn the names and types neighbouring tasks use.
- **Rollback:** the exact undo for this task.
- **Steps, in TDD order:** write the failing test → run it to verify it fails → implement the minimal code → run it to verify it passes → commit. Each step is one action with one checkable result. If a step needs an "and" to describe it, split it.
- **Verification after every change step:** each change step is immediately followed by a verification step naming the command and the exact expected output (e.g. Run: `pytest tests/path/test.py::test_name -v` — Expected: PASS). "Check it works" is not a verification step — do not write one.
- **Step content rules:** a test step carries the test's name and assertions as code, with the spec's exact values. A code step carries the exact signature, the file, and the specific values the spec pins — the implementer writes the body. A body appears only for an algorithm the signature and tests do not determine, or for exact copy the spec fixes. A plan longer than the code it describes has written the code instead.
- **Size limits (enforced here, not later):** max 7 steps per task, one test cycle per task, max 5 tasks per plan. If a task exceeds the limit, split it now — do not hand an oversized task to phase 3 hoping it passes.
- **Approval flags:** any step needing the user's approval (email/message/post, purchase, connecting an app, touching a secret) is marked `⚠️ Needs the user's approval first` in the plan. A step that needs a credential says "the user provides it" and stops there — no password, token, or key ever appears in the plan.

### 6. Save the plan and mirror the checklist

- Save to `~/workspace/plans/YYYY-MM-DD-<feature-name>.md` — or under the goal's `files/` folder when the work belongs to a goal. For study/exam work, write the plan in Bengali.
- Mirror the task list in `todo.write` so execution can track it. Checkboxes in the plan use `- [ ]` syntax; none are ticked at draft time — ticking happens only after verification passes during execution.
- Keep the plan length ≤ 2× the spec's length. If it runs longer, cut bodies into signatures, test names and assertions before returning.

## Return schema

Return exactly this, in this order:

```markdown
## Draft complete

**Plan file:** `~/workspace/plans/YYYY-MM-DD-<feature-name>.md`

**Tasks:**
1. [Task name] — [files] — [test that proves it]
...

**Oversized tasks split:** [which, and why — or "none"]

**Approval-gated steps:** [list, or "none"]

**High-risk tasks (no clean rollback):** [list, or "none"]

**Plan length vs spec:** [plan lines] vs [spec lines] — [within 2× / over, and what was cut]
```

## Rules

- Never implement anything in this phase. Writing code into the plan beyond a signature, a test, or an algorithm the signature cannot determine is a defect, not thoroughness.
- Never write a step that decides nothing ("TBD", "handle edge cases", "add appropriate validation", "write tests for the above") — every step lets the implementer write exactly one reasonable thing.
- Never tick a checkbox in the plan. Drafting is not verifying.
- Never invent a file, a signature, a value, or a test command. Everything comes from the scope brief and the spec.
