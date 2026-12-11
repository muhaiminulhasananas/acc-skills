---
name: jules-dispatch
description: "Phase 2 of jules — use when an approved brief is ready to send: create the Jules session from the approved brief through the CLI or the REST API, verify the session exists in the session list, and record the session id, brief, and poll budget to disk so later phases resume from the record instead of from memory. Do NOT use to change the brief, repository, branch, or automation mode — a change sends the brief back to phase 1."
---

# Dispatch (Jules, Phase 2)

Create exactly the session the user approved — nothing more — and prove it exists before handing over to monitoring.

## Inputs

- The approved brief text and brief file from phase 1.
- `repo`, `branch`, `access_path`, `automation_mode`, `plan_approval`.

## Steps

1. **Re-check the approval.** Confirm the brief text matches what the user approved in phase 1. When the text changed after approval, stop and send it back for approval instead of dispatching.
2. **Create the session through the CLI** (when `access_path` is cli):
   - `jules new --repo owner/repo "title"` with the brief on stdin when the brief exceeds one line: `cat <brief-file> | jules new --repo owner/repo`.
   - Add `--parallel 3` only when the user asked for parallel sessions on the same task.
   - Read the session id from the command output. When the output shows no session id, stop and report the exact output instead of guessing an id.
3. **Create the session through the API** (when `access_path` is api):
   - `POST https://jules.googleapis.com/v1alpha/sessions` with header `x-goog-api-key` taken from the secure credential flow, never from chat, never from a file, never typed into a command the user can see in history.
   - Body: `title`, `prompt` (the brief text), `sourceContext.repository` (`owner/repo`), `sourceContext.branchName` (the branch), `automationMode` (`AUTO_CREATE_PR` only when approved), `requirePlanApproval` (the approved value).
   - Read the session id from the JSON response. A response without a session id is a failed dispatch: report the status and body, create nothing else.
4. **Verify the session exists.** List sessions (`jules remote list --session` or `GET https://jules.googleapis.com/v1alpha/sessions?pageSize=10`) and confirm the new session id appears with state Planning or In Progress. When it does not appear, report the dispatch as unconfirmed and stop — do not create a second session.
5. **Record the session to disk.** Write `~/workspace/jules-sessions/<session-id>.md` with: session id, title, repository, branch, access path, automation mode, plan approval, the full brief text, the creation time, the session URL `https://jules.google.com/session/<session-id>`, and the poll budget (default: 40 polls, 60 seconds apart, 40 minutes total). This record is the single source of truth for phases 3–5.
6. **Report the dispatch.** Give the user the session id, the session URL, the repository and branch, and the poll budget. Say plainly that Jules works alone now and that monitoring reports back on completion, failure, or when Jules asks for input.

## Return contract

Return to the coordinator:

- `session_id:` the id returned by Jules.
- `session_url:` `https://jules.google.com/session/<session-id>`.
- `state:` the state read in step 4.
- `record_file:` the path of the session record.
- `poll_budget:` polls and interval, in the form `40 polls x 60s`.

## Rules

- Create at most one session per approved brief. A retry after an unclear result re-checks the session list first; it never creates a duplicate.
- Never log, print, or save the API key. A command that contains the key is run through the secure flow only.
- Never change the brief, repository, branch, or automation mode at dispatch time. A change sends the brief back to phase 1.
