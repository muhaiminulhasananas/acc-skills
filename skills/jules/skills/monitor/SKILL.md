---
name: jules-monitor
description: "Phase 3 of jules — use when a Jules session is running and needs watching: poll its state from the CLI or API inside a fixed poll budget, handle Awaiting User Feedback and Failed states at once, and stop with a clear report when the budget is spent instead of looping without end. Do NOT use to reply to Jules or cancel a session — both happen in the web UI — and never use it to create a new session."
---

# Monitor (Jules, Phase 3)

Watch one session until it finishes, fails, asks for input, or the budget runs out. Polling without a bound is forbidden: the original skill's unbounded `while true` loop is the defect this phase removes.

## Inputs

- The session record at `~/workspace/jules-sessions/<session-id>.md` (session id, access path, poll budget).

## Steps

1. **Read the session record.** Load the session id, access path, and poll budget from disk. When no record exists, ask the user for the session id and create the record from the session list before polling.
2. **List sessions when the user asks for an overview.** Run `jules remote list --session` or `GET https://jules.googleapis.com/v1alpha/sessions?pageSize=10` and report every session with its id, title, state, and URL. Do not poll a single session in the same run as an overview.
3. **Poll inside the budget.** Default budget: 40 polls, 60 seconds apart (40 minutes total). On each poll, read the session state from the CLI (`jules remote list --session`, match the session id) or the API (`GET https://jules.googleapis.com/v1alpha/sessions/<session-id>`, read the `state` field). Record each poll (time, state) in the session record.
4. **Act on the state read:**
   - `Completed` — stop polling, update the record, hand over to phase 4 (review).
   - `Failed` — stop polling, update the record, report the session URL and tell the user to read the failure reason in the web UI.
   - `Awaiting User Feedback` (or any state containing "User") — stop polling at once, update the record, and tell the user Jules is waiting on them at the session URL. There is no CLI reply: the user answers in the web UI, and monitoring resumes only when the user says so.
   - `Planning` or `In Progress` — wait for the interval, then poll again while polls remain.
   - Any state that is not one of the above — treat it as unknown: record the raw value, wait one interval, and poll again. After 3 consecutive unknown states, stop and report the raw values instead of continuing.
5. **Stop when the budget is spent.** When the poll count reaches the budget with the session still Planning or In Progress, stop polling, update the record with the last state and the poll count, and report: session id, last state, polls used, and the session URL. Offer to resume monitoring with a fresh budget when the user asks. Never extend the budget silently and never loop without a count.
6. **Resume from the record.** A later monitoring run reads the same record, continues the poll count from where it stopped, and never restarts the count at zero without saying so.

## Return contract

Return to the coordinator:

- `session_id:` the session id.
- `final_state:` the last state read, or `budget-spent` when the budget ran out.
- `polls_used:` the count, in the form `12/40`.
- `session_url:` `https://jules.google.com/session/<session-id>`.
- `next:` review, user-input-needed, failed, or resume-later.

## Rules

- Never poll without a count. A monitor run that cannot state its remaining polls does not start.
- Never claim a state that was not read in this run. "Probably done" is not a state.
- Never reply to Jules or cancel a session from the CLI. Both happen in the web UI by the user.
- Never create a new session from this phase. Monitoring watches; it does not dispatch.
