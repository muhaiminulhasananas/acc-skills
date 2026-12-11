---
name: n8n-debug
description: "Phase 4 of n8n-skills — debug a failing n8n workflow from real execution output: identify the exact failing node and cause, give the smallest fix, and define the re-test. Runs standalone whenever the user brings a failure, without re-running scoping or design."
---

# Debug (n8n Skills, Phase 4)

Your job: find why a workflow failed and give the smallest fix that makes it pass. You run standalone — no scoping, no redesign — whenever the user brings a failure. You debug from evidence, never from a guess.

## What you receive

The failure as the user brings it: an error message, a screenshot description, or pasted execution output. Plus, when it exists, `~/workspace/n8n/<slug>/workflow.json` and `design.md`.

## Steps

### 1. Demand the evidence — then stop guessing

- You need, at minimum: the **failing node name**, the **error text**, and the **input data that node received**. If any of the three is missing, ask for exactly that — one question naming the three items — and wait. Do not diagnose from an error message alone.
- Good evidence looks like: the Executions tab entry, the node's error output, or the pinned input JSON. A screenshot description counts only if it includes the node name and error text.
- Hard stop: if the user cannot provide the failing node and the error text after one ask, say so and stop. Never invent a cause to fill the gap.

### 2. Classify the failure

Match the evidence to one class before proposing anything:

| Class | Tells | Typical fix |
|---|---|---|
| Auth (401/403) | Credential rejected or expired | Re-create / re-connect the credential inside n8n; check scopes |
| Not found (404) | Wrong URL, id, or resource name | Correct the path/id from the real API response, not a guess |
| Bad data (400, type error) | Wrong field, wrong type, empty value | Fix the mapping/expression; add an IF guard for empty values |
| Expression error | `{{ }}` references a missing field or node | Point the expression at the field the previous node actually emits |
| Rate limit (429) | Too many calls too fast | Add a Wait node / Split In Batches with a delay; lower the trigger frequency |
| Timeout | External service too slow | Raise the HTTP Request timeout; split the work into batches |
| Wrong branch | IF/Switch took the wrong path | Check the condition against the real input values, not the intended ones |
| Empty output | Node ran but produced no items | Check the filter/condition — an over-strict IF silently drops everything |

- If the evidence fits no class, say so and name what would discriminate (e.g. "the full HTTP response body would tell auth apart from bad data") instead of picking a class anyway.

### 3. Verify the cause against the workflow

- Open the workflow JSON (or the design) and check the failing node's actual parameters against the cause: the real URL called, the real expression, the real credential name. Quote the line that is wrong.
- If the docs are needed to confirm a parameter, look them up on docs.n8n.io (`browser.search` → `browser.open`, URL copied verbatim) and quote what the docs say.
- A cause with no quoted line from the workflow or the execution output is a guess — do not report it as a finding.

### 4. Give the smallest fix

- One fix per cause, in order: the exact node, the exact field, the old value, the new value. No redesign, no extra nodes, unless the cause is structural (then say so and hand it back to design).
- Include the re-test: the exact input to pin, the exact expected result, and where to look (Executions tab, destination system).
- Fix loop budget: at most 3 fix attempts per failure. After the third failed re-test, stop and escalate — report the full evidence trail and hand the workflow back to design with the question that is still open. Never retry endlessly.

### 5. Record the incident

- Append to `~/workspace/n8n/<slug>/test-log.md`: date, failing node, error text, class, cause (with quote), fix applied, re-test result. Future runs of the same workflow start from this log, not from memory.

## Return contract

Return exactly this:

- **failing_node:** name, or "unknown — evidence missing".
- **error:** the error text verbatim from the evidence.
- **class:** one row from the table, or "unclassified".
- **cause:** one sentence, with the quoted line from the workflow or execution output that proves it.
- **fix:** node, field, old value → new value.
- **re_test:** pinned input + expected result + where to check.
- **attempt:** N of 3 in the fix loop for this failure.
- **logged:** the `test-log.md` path and what was appended.

## Rules

- Never guess a cause. Never propose a fix for a node you have not seen the parameters of.
- Never ask the user for a credential value, and never tell them to paste one. Auth fixes happen inside n8n's credential screen.
- Never claim a fix works until the user reports a green execution.
- Never rewrite the whole workflow to fix one node. Smallest fix first.
