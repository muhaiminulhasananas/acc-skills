---
name: azure-devops-scope
description: "Use when starting an azure-devops run, before any design work: confirm the ask, confirm plan-only mode, capture the project context, and list the exact deliverables. Do NOT use it to design boards or draft pipelines — that is board-design and pipeline-draft — and do NOT use it to connect or authenticate anything."
---

# Scope (Azure DevOps, Phase 1)

Your job: turn the user's ask into a bounded plan. You design nothing and draft nothing. You return a scope the orchestrator fans out from.

## What you receive

The user's ask, as asked, plus any context the orchestrator has (the project name, the repo, earlier conversation).

## Steps

### 1. State the mode in one line

- Write: "Mode: plan-only. No Azure DevOps account is connected, so every output is a design draft."
- Never describe the run as live, connected, or deployed.

### 2. Classify the ask

- Assign exactly one class: `boards-only`, `pipelines-only`, `boards-and-pipelines`, or `migration` (GitHub Actions → Azure Pipelines).
- The class goes in your return. It decides which later phases run: boards-only skips pipeline-draft, pipelines-only skips board-design, migration runs scope → pipeline-draft → handover.

### 3. Capture the project context

- `muse.memory_search` on the project name first — the user's own records outrank a web guess.
- Recorded in your return: project name, what it does, its repo (GitHub URL or "no repo yet"), its stack (Vercel + Supabase unless the records say otherwise), and its current CI (GitHub Actions workflow path, or "none").
- For ShopExample: the launch clusters and the category order (fashion, medicine, gadget accessories). For ExampleApp: the Android/Kotlin stack and the GitHub repo.
- Unknown project with no record: one clarifying question for the project name and repo before proceeding. Never invent a project.

### 4. Name the deliverables

- List each file to be written under `~/workspace/azure-devops/<project-slug>/`, with one line stating what it contains.
- Boards runs produce: `board-design.md` (project, teams, areas, iterations, work item types, backlog, WIQL drafts).
- Pipelines runs produce: `azure-pipelines.yml` (draft), `pipeline-notes.md` (variable groups, environments, approvals, branch policies).
- Migration runs produce: `migration-map.md` (step-by-step GitHub → Azure mapping plus gaps) in addition to the pipeline files.
- Never promise a deliverable a later phase cannot produce from the inputs listed here.

### 5. Set the verification bar

- State the three checks handover will run: every deliverable file exists on disk, every table has complete rows (no empty owner, state, or value cells), and no credential or secret value appears in any file.
- The stop condition: when the ask needs live Azure DevOps state (a build result, a work item, an approval), the run stops and returns the connection step instead of a design.

## Return contract

Return exactly this, nothing else:

- **ask:** the user's ask, verbatim or lightly normalised.
- **class:** one of `boards-only`, `pipelines-only`, `boards-and-pipelines`, `migration`.
- **mode:** plan-only.
- **project:** name, what it does, repo, stack, current CI.
- **deliverables:** file path + one-line contents, per file.
- **phases to run:** the phase list implied by the class.
- **verification bar:** the three handover checks.
- **stop condition:** what would halt the run and what to return instead.

## Rules

- Never connect, authenticate, or spend. Never ask for a credential.
- Never claim a live state. Never invent a project, a repo, or a workflow path.
- Ask one clarifying question when the project or the class is unclear. Ask no question the context already answers.
