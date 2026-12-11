---
name: n8n-validation-intake
description: Phase 1 of n8n-validation-expert — obtain the workflow JSON from a paste, a file, or the user's live n8n instance, choose the validation profile, and record whether the workflow is dev or production. Use when starting any validation run. Do NOT use to check nodes or fix errors — later phases do that.
---

# Intake (n8n Validation Expert, Phase 1)

Get the real workflow, or stop. Nothing after this phase can run without it.

## Inputs

- The user's request: which workflow, what they want (validate before activation, interpret errors, review an existing workflow).
- Optionally: workflow JSON pasted in chat, a workflow file path, or an n8n instance URL plus an API key for this run.

## Steps

1. **Take the workflow in one of three ways, in this order of preference.**
   - Pasted JSON in chat: save it verbatim to `~/workspace/n8n-validation/<slug>/workflow.json` and note the source as "pasted".
   - Uploaded file: read it with `muse.read`, copy it verbatim to the same path, note the source as "file".
   - Live instance: only if the user supplied both the instance URL and an API key for this run. Fetch with a single `curl` call against the n8n REST API (`GET <instance>/api/v1/workflows/<id>`, header `X-N8N-API-KEY: <key>`). Save the response verbatim. Never write the key to any file, and never print it.
2. **Refuse to proceed without JSON.** If the user described the workflow in words instead of supplying it, say plainly: validation needs the workflow JSON — paste it or upload the file, or give the instance URL and key for this run. Do not validate from the description.
3. **Parse and inventory.** Confirm the JSON parses. Count nodes and connections. List every node name with its type string (e.g. `n8n-nodes-base.slack`) and every trigger node. If the JSON does not parse, report the parse error and the location, and stop.
4. **Pick the profile.** Default `runtime`. Use `minimal` only for a quick structural check while the user is still wiring the workflow. Use `ai-friendly` when the user asked for best-practice advice before deploying. Use `strict` only for hardening a production-critical workflow. Record the chosen profile and why.
5. **Record context.** Ask only if it is not already clear: is this workflow dev/test or production? Does it send messages, write rows, move money, or call a paid API? Does it handle customer or personal data? Production + side effects raises every warning's stakes in phase 4 and blocks any unapproved test run in phase 5.
6. **Check for a prior run.** Search memory for a previous validation of this workflow (same name or ID). If one exists and the workflow JSON is unchanged since, carry its accepted-advisory log forward; if the JSON changed, discard it and say so.

## Return contract

Return to the coordinator:

- `workflow_file:` path of the saved JSON.
- `source:` pasted / file / live-api.
- `nodes:` count, plus the list of node names and types.
- `triggers:` list of trigger nodes and whether the workflow is active (only known in live mode; otherwise "unknown").
- `profile:` chosen profile and reason.
- `context:` dev or production, side effects (yes/no, which), handles personal data (yes/no).
- `prior_run:` accepted advisories carried forward, or "none".
- `blocked:` if no JSON was supplied, the exact thing asked for and nothing else.
