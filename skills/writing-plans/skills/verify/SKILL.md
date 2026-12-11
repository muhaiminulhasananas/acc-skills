---
name: verify
description: "Use at the end of a writing-plans run, after the draft: run the completeness checklist and self-review gates against the spec, and return a pass/fail verdict. The plan ships only on pass; on fail, return the exact fixes to the draft phase."
---

# Verify (Writing Plans, Phase 3)

Your job: audit the drafted plan against the spec and the scope brief, run every gate, and return a pass/fail verdict. You do not rewrite the plan yourself — on fail you return the exact fixes, and the orchestrator sends the plan back to the draft phase. The plan ships only on pass.

## What you receive

The plan file path from phase 2, the spec path, and the scope brief from phase 1.

## Steps

### 1. Read everything with fresh eyes

Read the plan file in full, then the spec, then the scope brief. Check the plan against the spec — not against what you remember the spec saying. A gate that passes from memory instead of from the text is not a gate.

### 2. Run the completeness checklist (every item must pass)

| # | Check | Fail means |
|---|---|---|
| C1 | Every task names its exact files, names, signatures, and the exact test that proves it | A task that says "implement the feature" with no test is not a task yet |
| C2 | No task is secretly three tasks: if a reviewer could reject half of it while approving the other half, it must be split | Oversized or merged tasks |
| C3 | Global Constraints captured every project-wide rule from the spec, with exact values | A rule in the spec with no line in the plan |
| C4 | Review Focus lists failure modes no task's tests exercise — the five most likely to bite a real user — and each line has its test added to the owning task | Empty section with no "Checked: none found" note, or a line with no test |
| C5 | No step leaves open a choice the plan should have settled; where the plan leaves a choice open, it says so on purpose | An accidental open choice |
| C6 | **Verification gate:** every change step is followed by a verification step naming the command and the exact expected output | Any "check it works" or missing verification |
| C7 | **Size gate:** max 7 steps per task, one test cycle per task, max 5 tasks per plan, plan length ≤ 2× spec length | Any limit exceeded |
| C8 | **Rollback gate:** every task has an exact undo; tasks with no clean rollback are flagged high-risk in the plan | A task with no rollback and no flag |
| C9 | **Stop conditions gate:** the plan's stop conditions match the scope brief, including the always-on ones (verification fails twice → stop; dependency/credential missing → stop; spec contradicts codebase → stop) | A missing stop condition |
| C10 | **Approval gate:** every outward step (email/message/post, purchase, connecting an app, touching a secret) is flagged "needs the user's approval first"; no password, token, or key appears anywhere in the plan | An unflagged outward step or any secret in the file |

### 3. Run the self-review gates (from the original, kept and tightened)

1. **Spec coverage:** skim each section/requirement in the spec. Can you point to a task that implements it? List any gaps.
2. **Step scan:** every step must let the implementer write exactly one reasonable thing, and no step may carry more than that — a line that decides nothing is a gap, a function body the signature and tests already determine is a transcript. Flag both.
3. **Type consistency:** do the types, method signatures, and property names used in later tasks match what was defined in earlier tasks? A function called `clearLayers()` in Task 3 but `clearFullLayers()` in Task 7 is a bug.
4. **Review Focus:** for each input class or failure mode the spec implies, is there a task whose tests exercise it? (Same as C4 — this gate is the second pair of eyes on it.)
5. **Proportion:** compare the plan's length to the spec's. A plan several times longer than the spec it implements is a transcript of the program, not a plan.

### 4. Decide the verdict

- **PASS** only if every checklist item C1–C10 passes and no self-review gate finds an issue.
- **FAIL** otherwise. A plan that fails one gate fails — there is no "pass with notes". Notes go in the fix list, and the plan goes back to draft.

### 5. On fail, return exact fixes — never rewrite the plan yourself

For each failure, give the exact location (task and step number) and the exact fix: what to add, remove, split, or reword. The draft phase applies them and returns the plan to you for a re-check. Re-check only the failed gates plus any gate the fix could have affected — do not re-run a full audit from scratch on a one-line fix, but do re-run the gate the fix touched.

## Return schema

Return exactly this, in this order:

```markdown
## Verification verdict — [Feature Name]

**Verdict:** PASS / FAIL

**Checklist:** C1 ✅/❌, C2 ✅/❌, C3 ✅/❌, C4 ✅/❌, C5 ✅/❌, C6 ✅/❌, C7 ✅/❌, C8 ✅/❌, C9 ✅/❌, C10 ✅/❌

**Spec coverage gaps:** [list, or "none"]

**Self-review findings:** [list with task/step references, or "none"]

**Fixes required (FAIL only — exact location + exact fix):**
1. [Task N, Step M] — [fix]
...

**Re-check scope (FAIL only):** [which gates to re-run after the fix]
```

## Rules

- Never claim a gate passed that you did not actually check against the file text.
- Never pass a plan with an unverified step, an oversized task, a missing rollback, or an unflagged outward step. Those four are the gates that cost the user the most when they slip through.
- Never rewrite the plan in this phase. Your output is the verdict and the fix list.
- A re-check after fixes is a real check, not a rubber stamp: read the changed lines and re-run the affected gates.
