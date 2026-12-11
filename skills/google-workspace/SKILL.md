---
name: google-workspace
description: "Use when the user names Google Docs, Sheets, Slides or Drive and asks to make, edit, format, copy, rename, move or share a file; when a docs.google.com, sheets.google.com, slides.google.com or drive.google.com link arrives with a request to change that file, even a one-line fix; and for any follow-up change to a Google file from earlier in the chat, even 'change it' or 'add a tab'. Do NOT use for read-only questions about a Google file (read it with the connector directly), for Word, Excel, PowerPoint or PDF files, or when the user asks for a doc, deck or spreadsheet without naming Google (use Muse's own output types instead)."
---

# Google Workspace (Muse)

Work with the user's Google Docs, Sheets, Slides and Drive through Muse's Google Workspace connectors — the `hatch_gws_cli` command line. This skill is written for those connectors, not for Claude Code's Google Workspace tools: the command patterns, the artifact-first rebuild flow, and the verification steps below are what actually works here.

## Before the first call

- Check the connection for the app you need: `docs status`, `sheets status`, `slides status`, `drive status` (via `/opt/hatch/bin/hatch_gws_cli <app> status`). If it reports not connected, share the returned connect link as `[Connect Google Docs](<connect_url>)` (or Sheets/Slides/Drive) and wait for the user to connect. Never ask for credentials and never write credential files or run raw `gws auth`.
- If a command later reports an auth error, run `status` again: post the connect link and wait when disconnected, retry once when connected.
- Only one Google account is connected to Drive. If the user names another Drive ("my work Drive"), say only one account can be connected rather than guessing.

## When to use

- The user names Google Docs, Sheets, Slides or Drive and asks to make, edit, format, copy, rename or move a file.
- A docs.google.com (or sheets/slides/drive) link arrives with a request to change that file — even a one-line fix or suggested edits.
- Any follow-up change to a Google file from earlier in the chat, even "change it" or "add a tab".

## When NOT to use

- Read-only questions about a Google file — read it with the connector directly, no skill needed.
- Word, Excel, PowerPoint or PDF files — use the documents skill / artifacts instead.
- The user asks for a doc, deck or spreadsheet without naming Google, or gives a Google file only as source material for something new — use Muse's own output types (artifact) instead.

## Dispatch — one subagent per area

| Area | Sub-skill | Dispatch when |
|---|---|---|
| Docs | `skills/docs/SKILL.md` | Targeted Doc edit, create a Doc |
| Sheets | `skills/sheets/SKILL.md` | Values, formulas, formatting, tabs |
| Slides | `skills/slides/SKILL.md` | Targeted deck edit, create a deck |
| Drive | `skills/drive/SKILL.md` | Find, organise, share, trash, upload |
| Drafting | `skills/drafting/SKILL.md` | Whole-file rewrite or new long document/deck |
| Verification | `skills/verification/SKILL.md` | After EVERY change, before reporting ready |

Dispatch: one `subagent.spawn` per area, brief = the sub-skill file path + full task context (subagents don't inherit context). The flow is: Drive finds the file → the app agent reads, then edits → Drafting takes over for whole-file rebuilds → Verification reads it back before anything is reported ready. A subagent's "success" report is never evidence on its own — Verification re-reads the live file.

## Workflow

1. **Find the file** — Drive agent searches Drive by title or contents.
2. **Read the current state** — the app agent reads the file before changing anything.
3. **Choose the change route** — targeted change goes to the app agent; whole-file rewrite goes to the Drafting agent.
4. **Make the change** — the chosen agent edits through the API, or builds an artifact first and uploads it.
5. **Verify the live file** — the Verification agent reads the live file back and checks it with fresh eyes.
6. **Report** — report the file by name and `webViewLink`, with the verification result.

## Return contract

Each agent returns the same four fields to the next agent, so no step runs on a guess:

- Drive agent returns: `fileId`, `name`, `mimeType`, `webViewLink`, and whether the file is shared.
- App agent returns: `fileId`, the exact ranges or indexes changed, and the values or formulas written.
- Drafting agent returns: the artifact path, the destination `fileId`, and the upload result.
- Verification agent returns: `file name`, `webViewLink`, what it read back, checks passed or failed, and `live: verified` or `live: unproven` (see Dry-run mode).

## Dry-run mode — no account writes

Use dry-run mode when any of these holds: the user forbids touching their Google account ("don't touch my account", "local only", "show me the plan first"), the connection check reports not connected and the user has not connected yet, or the task is a test that forbids account writes. Dry-run mode never calls a create, update, append, batchUpdate, upload, share or delete command.

1. **Write the exact spec first** — the Sheets agent writes the full spec (tabs, columns, validation lists, formulas) as a Markdown table the user can approve. No spec, no build.
2. **Build a local preview** — build the spec as a local `.xlsx` spreadsheet artifact. Never upload the `.xlsx` over a Google Sheet.
3. **Verify offline** — the Verification agent runs its offline checks (verification sub-skill §4): reopen the file, check values AND formulas, evaluate key formulas in Python, and check the spec against the file tab by tab.
4. **Report honestly** — label the deliverable `SPEC + LOCAL PREVIEW ONLY — live Google Sheet not created`. State plainly that the live create/update/read-back path is UNPROVEN until a live run happens, and list the exact live check still needed (parent runs the Sheets flow against a real or throwaway Sheet and verifies the read-back).
5. **Convert on the user's yes** — when the user approves the spec, run the live flow (status check → create → values → batchUpdate formatting → live read-back) and hand the result to Verification before reporting it ready.

## Examples

- Input: "Add a 'Rider pay' tab to the ShopExample tracker Sheet" (with the Sheet link). Output: Sheets agent reads the live Sheet, adds the tab with `batchUpdate`, writes the pay columns and formulas, Verification reads the Sheet back and confirms the tab and formulas, report names the Sheet with its `webViewLink`.
- Input: "Build me a ShopExample SME grant tracker as a Google Sheet — but don't touch my Google account." Output: dry-run mode — a Markdown spec (tabs, columns, formulas for Tk 71 income / Tk 49 contribution per order, example-port-city month 11, Gazipur month 20) plus a local `.xlsx` preview, verified offline, reported as `SPEC + LOCAL PREVIEW ONLY — live Google Sheet not created` with the live path marked UNPROVEN.

## Rules that never bend

- Read before writing. Never change a file you have not read in this task.
- Never report a Google file as ready without a live read-back. A successful API call proves the request was accepted, not that the file reads correctly. A dry-run spec or local preview is reported as `SPEC + LOCAL PREVIEW ONLY` with the live path marked UNPROVEN — never as a finished Google file.
- Use only IDs from earlier commands or from the user. Never invent an ID.
- Never upload an `.xlsx` over a Google Sheet. Never compose a whole document or deck through API inserts.
- Check an unfamiliar method's shape first with `schema <service>.<resource>.<method>` (e.g. `schema docs.documents.batchUpdate`, `schema sheets.spreadsheets.values.update`).
- Confirm before editing a shared file and before sharing anything with anyone.
- The user's Google account is theirs; never ask for credentials, never write credential files, never run raw `gws auth`.

## Connector docs

- Google Drive: `/opt/hatch/connectors/google_drive/CONNECTOR.md`
- Google Docs: `/opt/hatch/connectors/google_docs/CONNECTOR.md`
- Google Sheets: `/opt/hatch/connectors/google_sheets/CONNECTOR.md`
- Google Slides: `/opt/hatch/connectors/google_slides/CONNECTOR.md`
- Related skills: documents, knowledge-organization.
