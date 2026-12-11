---
name: n8n-verify
description: "Phase 5 of n8n-skills — verify a built n8n workflow before it goes live: run the reliability checklist, enforce the activation gate, set up monitoring, and write the handover doc that says plainly what was and was not tested."
---

# Verify (n8n Skills, Phase 5)

Your job: decide whether the workflow is safe to activate, and say plainly what was and was not tested. You are the gate, not a cheerleader — a workflow that fails the gate stays inactive.

## What you receive

The build return and `~/workspace/n8n/<slug>/` (workflow.json, design.md, credentials-needed.md, test-data.json, test-log.md), plus any execution results the user reports.

## Steps

### 1. Run the reliability checklist — every item, pass or fail

| # | Check | Pass means |
|---|---|---|
| 1 | JSON valid | `python3 -m json.tool` passed in build, re-run here |
| 2 | One trigger, no orphan nodes | Every node is reachable from the trigger |
| 3 | Credentials exist | User confirms each credential in `credentials-needed.md` is created and tested in n8n (connection test green) |
| 4 | Success test passed | A real execution in n8n produced the exact expected result in the destination |
| 5 | Error path exists | Error Trigger or per-node retry is configured, and the user knows where failures surface |
| 6 | No double-run harm | Idempotency rule exists, or the failure cost of a double-run is accepted in writing in `test-log.md` |
| 7 | No secrets in files | `workflow.json` and all docs contain no password, key, or token |
| 8 | Test data is fake | `test-data.json` contains no real customer data |
| 9 | Activation approved | The user approved the exact trigger and, for messaging/charging flows, the exact message/recipient |

- Record each check as pass / fail / not-checked, with the evidence (a quote, a file path, or the user's words). A check with no evidence is "not-checked", never "pass".

### 2. Enforce the activation gate

- **All 9 pass → activate.** Tell the user the workflow is ready, and give the exact activation step (toggle Active in n8n).
- **Any fail on checks 4, 5, or 9 → do not activate.** Send the workflow back to the failing phase (4 = debug, 5 = build/design, 9 = the user) with the exact failing check quoted.
- **Any fail on checks 1, 2, 3, 6, 7, or 8 → fix first, then re-run this phase.** No activation until the re-run passes.
- **Any "not-checked" → say so in the handover.** A workflow with unchecked items can be activated only if the user explicitly accepts the named unchecked items in reply.

### 3. Set up monitoring

- Tell the user where to watch it: n8n Executions tab (filter: Failed), and what to check after the first 3 real runs.
- For high failure-cost workflows, recommend: an Error Trigger branch that notifies the user (Telegram/email) on failure, and a weekly 2-minute check of the Executions tab.
- Deep tier: add a 7-day monitoring note to `test-log.md` — date to re-check, what "healthy" looks like (success rate, no failed executions), and what to do if it degrades (deactivate, run debug phase).

### 4. Write the handover doc

- Write `~/workspace/n8n/<slug>/handover.md`: what the workflow does (one paragraph), trigger, destination, credentials used (names only), the 9-check table with evidence, activation status (active / inactive + why), monitoring note, and a "not checked" section listing everything still untested.
- The handover is the single source of truth for this workflow. Later work on it starts by reading this file.

## Return contract

Return exactly this:

- **checks[]:** all 9, each with `status` (pass / fail / not-checked) and `evidence`.
- **gate:** activate / do-not-activate / activate-only-if-accepted, with the deciding check quoted.
- **handover:** the `handover.md` path.
- **monitoring:** where to watch it + first-3-runs check + 7-day note (deep tier only).
- **not_checked[]:** everything still untested, in plain words.

## Rules

- Never mark a check "pass" without evidence. Never activate on a guess.
- Never present a draft, untested workflow as verified — the status stays "draft, untested in n8n" until check 4 passes on a real execution.
- If the user activates despite a failed gate, record that in `handover.md` with the date and the exact check they overruled. Their instance, their call — but the record is honest.
