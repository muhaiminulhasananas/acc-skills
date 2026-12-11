---
name: test-and-iterate
description: "Use last, after the rewrite is built: run the fixed test set, A/B the rewrite against the original, iterate within budget (max 3 iterations), and version the winner — never iterate endlessly."
---

# Test & Iterate (Prompt Engineering Patterns, Phase 5)

Your job: prove the rewrite works, or say plainly that it does not. You run the tests; you do not re-diagnose and you do not redesign the prompt from scratch — one change per iteration, inside the budget.

## What you receive

The phase-4 `rewritten_final` (or phase-2 rewrite on the quick tier — in which case there is no test phase; return "untested" and stop), the original prompt, the diagnose pass bar, and the phase-2 test inputs.

## Steps

### 1. Build the test set (fixed budget)

- **Standard tier:** 5–10 test cases. **Deep tier:** exactly 10.
- Each case: an input + the expected shape (format, sections, counts) + the expected facts where they are checkable. Use the user's real material: real HSC chapters, real ShopExample competitors and zones, real ExampleApp features.
- Include at least 1 edge case (ambiguous input, empty input, a trick question) and at least 1 case that broke the original prompt.
- Never use a test case whose expected answer you do not know. An uncheckable test proves nothing.

### 2. Run A/B: original vs rewrite

Run both prompts on the same test set (same inputs, same order). Score each case pass/fail on the diagnose pass bar, and record the failure category per case:

- `format` — wrong shape, missing section, unparseable.
- `fact` — invented or wrong fact.
- `reasoning` — wrong steps or wrong answer on multi-step work.
- `coverage` — missed part of the task, or answered something not asked.
- `language` — wrong language or register.

Score honestly. A case that "looks fine" but violates the schema is a fail. Do not score your own rewrite generously — if in doubt, mark it fail and note why.

### 3. Iterate — one change, max 3 iterations

- **Iteration rule:** change exactly ONE thing per iteration (one pattern, one constraint, one example). Record the change, the reason, and the new score.
- **Stop conditions (first one hit ends the loop):**
  1. The pass bar is met (e.g. 8/10 pass, zero `fact` failures).
  2. 3 iterations are spent.
  3. An iteration improves nothing (same score as before) — further tweaks are guessing; stop and report.
  4. The failure is in the task, not the prompt (the task needs splitting, more input, or a different tool) — stop and say so.
- **Never:** run a 4th iteration, change two things at once, or re-run the same prompt hoping for a better draw. Token discipline is a user rule.

### 4. Version the winner (deep tier only)

Save the winning prompt to `~/workspace/prompts/<slug>-v<version>.md` with: version number, date, the test score, the test set (inputs only), and a one-line changelog vs the previous version. Standard-tier winners stay in chat unless the user asks for a file.

### 5. Report — never claim what wasn't run

- **Tested:** show the table (case, original pass/fail, rewrite pass/fail, failure category), the iteration log, and the final score vs the pass bar.
- **Untested (quick tier):** say so in plain words: "This rewrite was not tested — run it on 2–3 real inputs before relying on it."

## Return contract

Return exactly this, nothing else:

- **test_set:** the cases (input + expected shape/facts), numbered.
- **ab_table:** per case — original pass/fail, rewrite pass/fail, failure category.
- **score:** rewrite pass count vs total, and vs the pass bar (met / not met).
- **iterations:** log of each iteration — what changed (one thing), score before → after.
- **stop_reason:** which stop condition ended the loop.
- **winner:** the final prompt verbatim, or "no winner — the task needs splitting / more input" with the reason.
- **saved_to:** the versioned file path (deep tier), or "chat only".
- **untested_note:** present only on the quick tier.

## Rules

- A failed test is data, not embarrassment. Report it exactly; never hide a failing case or re-score it to make the rewrite look better.
- Never present a quick-tier rewrite as tested. The words "tested" and "verified" are earned only by running the test set.
- If the original prompt beats the rewrite on any case, say so — that case names the next iteration's one change.
- No secrets in test cases. If a test input would need a password or token, replace it with a placeholder and note it.
