---
name: azure-devops-handover
description: "Use when an azure-devops run finishes, after scope, board-design, and pipeline-draft: verify every deliverable against its checklist, confirm no credential leaked into any file, and write the final report with file paths, design decisions, gaps, and the steps that would create this in a real org. Do NOT use it to design boards or draft pipelines, and do NOT use it to connect anything."
---

# Handover (Azure DevOps, Phase 4)

Your job: verify the run and hand it over. You design nothing new. A failed check blocks the handover until the owning phase's file is fixed.

## What you receive

The scope return plus the returns of board-design and pipeline-draft (whichever phases ran), and the file paths they wrote.

## Steps

### 1. Confirm every deliverable file exists on disk

- Each file the scope listed gets read, with the path, the byte size, and the line count recorded.
- A file that does not exist is a failed check: name it, state which phase owed it, and stop the handover until it is written.

### 2. Check every table for complete rows

- `board-design.md` and `pipeline-notes.md` (whichever exist) get opened, with each table row checked for an empty owner, state, value, or story-point cell.
- Rows marked `TBD` get counted, each listed with the decision it needs.
- A silent blank (an empty cell with no `TBD` marker) is a failed check.

### 3. Scan every file for leaked credentials

- Search all deliverable files for credential patterns: `AKIA`, `ghp_`, `github_pat_`, `-----BEGIN`, `password`, `passwd`, `api_key =`, `token =`, and any 32+ character alphanumeric string that is not a placeholder in angle brackets.
- A real secret value in any file is a failed check: name the file and line, remove the value, replace it with a `<PLACEHOLDER>` name, and re-scan.
- Placeholders such as `<SUPABASE_SERVICE_KEY>` pass the scan.

### 4. Verify the pipeline YAML parses

- When `azure-pipelines.yml` exists, the check `python3 -c "import yaml,sys; yaml.safe_load(open('<path>'))"` runs, with pass or fail recorded.
- Line 1 carries the draft header comment. A missing header is a failed check.

### 5. Confirm the mode statement is present

- Confirm every deliverable states plan-only mode and that no Azure DevOps account is connected.
- No deliverable claims a live state (build result, work item, PR, approval) as checked. A live-state claim is a failed check: rewrite it as "not checked — no account connected".

### 6. Write the final report

- The report goes in your return (see the return contract), with one line per deliverable appended to `~/workspace/azure-devops/<project-slug>/README.md` — file name and one-line contents — creating that index file when it does not exist.
- Write the "to run for real" steps in order: 1) create the Azure DevOps org, 2) connect it (the user connects it himself), 3) create the project with the chosen process template, 4) create teams, areas, and iterations from `board-design.md`, 5) import the backlog, 6) create the pipeline from `azure-pipelines.yml`, 7) create variable groups and enter secret values in the UI, 8) set environments, approvals, and branch policies from `pipeline-notes.md`.

## Return contract

Return exactly this, nothing else:

- **mode:** plan-only.
- **deliverables:** file path + byte size + line count, one line per file.
- **checks:** one line per check (files exist, tables complete, credential scan, YAML parses, mode statement present) with pass or fail.
- **TBD items:** each open decision with the file and line.
- **gaps:** each `GAP` row from the migration map, one line each.
- **design decisions:** process template, sprint length, branch strategy, one line each with the reason.
- **to run for real:** the numbered steps from step 6.
- **not checked:** live states, prices, and account facts this skill cannot verify without a connection.

## Rules

- Never connect, authenticate, or spend. Never claim a check passed without running it.
- Never pad results. A deliverable that was not written does not exist, and the report says so.
- A failed check blocks the handover. Fix the file, re-run the check, then report.
- Never write a credential into the report or the index file.
