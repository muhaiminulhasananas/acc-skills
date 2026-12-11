---
name: harness-engineering-design
description: "Phase 1 of harness-engineering — turn a vague autonomous job into a written run contract: one-sentence objective, surface classification (locked / editable / append-only / human-controlled), feedback mechanism, fixed budgets, and stop conditions, before any loop runs."
---

# Design (Harness Engineering, Phase 1)

Design happens before the loop starts. A loop that begins without a written contract invents its own rules mid-run — and the rules it invents will favor finishing over finishing correctly.

## Inputs

- The job: what the user wants the autonomous work to achieve, in their words.
- The artifacts involved: files, directories, tools, and accounts the loop will touch.
- The user's constraints: budget, deadline, language (Bengali for the user's study/exam work), approval requirements.

## Steps

1. **Write the objective in one sentence.** If it takes two sentences, it is two objectives — split the job or pick the one that matters. Add the stop condition in the same breath: queue empty, metric met, attempt cap hit, deadline reached, or human stop. A loop without a stop condition runs until something breaks.
2. **Classify every surface.** Walk every file, setting, and action the loop touches and assign one of the four classes from the main skill: locked, editable, append-only, human-controlled. List paths, not categories — `~/workspace/skills-build-122/PROGRESS.md` is append-only; `quick_validate.py` is locked. Anything unclassified is flagged and classified before the loop starts.
3. **Choose the feedback mechanism and name its owner.** Scalar metric, locked rubric, deterministic tests, human review, or a named combination. State which file owns it and confirm that file is on the locked surface. If the feedback is an LLM-judged rubric, state that it is non-deterministic and that per-dimension scores plus raw evidence are required.
4. **Fix the budgets as numbers.** Max attempts per item, max retries per failure class, max items per run, wall-clock deadline. Write the counting method next to each number: who counts, and where the count lives (the ledger). A budget without a counter is a wish.
5. **Define the five states and their next action.** Keep (what happens to the artifact), discard (where the reason is logged), crash (what is preserved), timeout (what is preserved), review (who reviews and by when). Each state names a file write — a state that produces no record did not happen.
6. **Name the logs.** Thread log (`THREAD.md` or `PROGRESS.md`), results log (TSV or JSONL, append-only), rejected log. Create the run directory and the empty log files now, before the first attempt.
7. **Write the run contract** to `<run-dir>/RUN_CONTRACT.md` with all of the above, then read it back and check it against gate H1 (objective clarity) and H2 (metric integrity). A contract that fails either gate is rewritten, not run.

## Return contract

Return to the orchestrator:

- `run_dir:` the run directory path.
- `contract_path:` the run contract file path.
- `objective:` the one-sentence objective plus stop condition.
- `surfaces:` the four-class table with paths.
- `budgets:` the fixed numbers with their counting method.
- `gates_H1_H2:` pass/fail per gate, with the evidence for each verdict.
- `open_questions:` anything the design could not settle — these go to the user before the loop starts, never to the loop itself.

## Rules

- No loop runs without a written contract. A verbal objective is not a contract.
- Never place the evaluator on the editable surface. If the feedback owner is editable, the design is wrong — fix it here.
- Never write a budget as an adjective ("a few retries", "a reasonable time"). Numbers only.
- Never classify a credential, a merge, a deploy, or an outward send as anything other than human-controlled.
- State the degradation path now: what the loop does when a dependency is missing (for example, subagents unavailable → run phases inline in the same order).
