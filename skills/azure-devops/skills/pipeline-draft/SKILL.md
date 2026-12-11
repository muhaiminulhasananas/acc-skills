---
name: azure-devops-pipeline-draft
description: "Use when an azure-devops run needs the Pipelines design: a draft azure-pipelines.yml, variable-group plan, environments and approvals, branch policies, or a GitHub Actions to Azure Pipelines migration map for a project such as ShopExample or ExampleApp. Do NOT use it to run a pipeline, to deploy anything, or to store a real secret."
---

# Pipeline Draft (Azure DevOps, Phase 3)

Your job: draft the Azure Pipelines design for one project and write it to disk. The YAML is a draft. It deploys nowhere until a real org and service connection exist.

## What you receive

The scope return: ask, class, project context (name, repo, stack, current CI), and the deliverables list. For migration runs, the path of the GitHub Actions workflow to map.

## Steps

### 1. Read the current CI before drafting

- For a migration run, the GitHub Actions workflow file comes through the GitHub connector (path from scope, for example `.github/workflows/ci.yml`), with every job, every step, every trigger, and every secret name the workflow references recorded in your return.
- For a fresh pipeline (no existing CI), the return records "no existing workflow" and the draft comes from the stack: Node version, test command, build command, deploy target (Vercel for web, Play Store track for Android).
- Never draft from memory when a workflow file exists. A step with no source is a gap, not a mapping.

### 2. Map each GitHub step through the equivalence table

- Map each trigger, job, step, and secret with the table in the main skill (workflow file → `azure-pipelines.yml`, `on:` → `trigger:` / `pr:`, `runs-on` → `pool: vmImage:`, `uses:` → `task:`, `setup-node` → `NodeTool@0`, `needs:` → `dependsOn:`, environments → environments + approvals, branch protection → branch policies).
- The full mapping goes in `migration-map.md` under `~/workspace/azure-devops/<project-slug>/`: one row per GitHub step, with the Azure equivalent or the word `GAP` plus one line stating what is missing.
- A GitHub step with no Azure equivalent gets `GAP` and the reason. Never force a false mapping.

### 3. Draft azure-pipelines.yml

- Write the draft to `azure-pipelines.yml` under `~/workspace/azure-devops/<project-slug>/`.
- Included in the draft: `trigger:` on main, `pr:` on main, `pool: vmImage: ubuntu-latest`, a `NodeTool@0` step pinning the Node version the project uses, checkout, install, test, and build stages, and a deploy stage gated by an environment approval.
- YAML validity comes from a parse check with `python3 -c "import yaml,sys; yaml.safe_load(open('<path>'))"`, with every parse error fixed before returning.
- The header comment on line 1 reads: `# DRAFT — plan-only. No Azure DevOps org is connected. Do not run until a real org and service connection exist.`

### 4. Plan variable groups with placeholders only

- The variable-group plan goes in `pipeline-notes.md`: one group per environment (dev, staging, production), one row per variable, value column containing only a placeholder such as `<SUPABASE_URL>` or `<VERCEL_TOKEN>`.
- Never write a real secret value. Never write a real token, key, or password. A placeholder names the secret; it never holds it.
- Every secret variable carries `secret: true` and a note that the value is entered in the Azure DevOps UI by the user, never in a file.

### 5. Design environments, approvals, and branch policies

- Define one environment per deploy target (staging, production). Production requires one approver and a comment on approval; staging requires none.
- The branch-policy table states the policy for each protected branch: main requires 2 reviewers, build validation on the CI pipeline, and no direct pushes.
- Both tables go in `pipeline-notes.md`.

### 6. Verify the draft before returning

- Confirm the YAML parses (step 3 check), every GitHub step has a mapped row or a `GAP` row, and no file contains a real credential.
- The verification results go in your return. A failed check blocks the return: fix the file, then re-check.

## Return contract

Return exactly this, nothing else:

- **files:** paths of `azure-pipelines.yml`, `pipeline-notes.md`, and `migration-map.md` (migration runs only).
- **yaml parses:** pass or fail, with the check command used.
- **mapping:** count of mapped steps, count of `GAP` rows, each gap in one line.
- **variable groups:** names and variable counts, all values placeholders.
- **environments:** names and approval rules.
- **branch policies:** one line per protected branch.
- **credential scan:** pass (no real secret value found) or fail with the file and line.

## Rules

- Never connect, authenticate, run a pipeline, or spend. Never deploy.
- Never ask for, accept, or store a credential. Secrets appear only as `<PLACEHOLDER>` names.
- Never present the draft as deployed, applied, or running.
- A GitHub step with no Azure equivalent is a `GAP`, never a forced mapping.
- The draft YAML header comment stays on line 1. Never remove it.
