---
name: azure-devops
description: "Use when the user asks about Azure DevOps — boards, sprints, work items, repos, pull requests, pipelines, wikis, test plans, branch policies, or moving a project from GitHub Actions to Azure Pipelines — for one of the user's projects such as ShopExample or ExampleApp. This skill works in planning and design mode only: it designs board structures, drafts pipeline YAML, and writes migration notes. Do NOT use it to connect to Azure DevOps, sign in, run a live pipeline, create a real work item, or spend anything, because no Azure DevOps account is connected. Do NOT use it for GitHub-only work (use the GitHub connector and github-actions-templates instead) or for deploying to Vercel (use deploy-to-vercel)."
license: Apache-2.0
metadata:
  author: Muse-native rebuild
  version: "1.0"
  source: sanjay3290/ai-skills — skills/azure-devops (read in full and safety-scanned 2026-11-16; rebuilt, never copied)
---

# Azure DevOps (Muse)

Design Azure DevOps boards, sprints, and pipelines for the user's projects — on paper, in the workspace, ready to run later. Nothing here touches a live Azure DevOps org.

## Grounding — read first, it decides what this skill can do

- **No Azure DevOps account is connected.** The user has no Azure DevOps org, no PAT, no OAuth login. This skill never connects, never authenticates, never runs a live API call, and never spends anything.
- **The user's real stack is GitHub + Vercel + Supabase.** GitHub holds the code (ExampleApp is the live repo), Vercel hosts the web apps, Supabase is the backend. Azure DevOps is a planning target, not the current stack.
- **Planning and design mode only.** The outputs are design documents, board tables, sprint plans, `azure-pipelines.yml` drafts, variable-group plans with placeholder names only, and GitHub Actions → Azure Pipelines migration notes. Every deliverable states plainly that it is a draft awaiting a real org.
- **No credentials anywhere.** Never ask for, accept, paste, or store a PAT, password, or token. Secrets appear only as placeholders such as `<SUPABASE_SERVICE_KEY>` — never a real value. The GitHub original passed a PAT on the command line (`--pat YOUR_PAT`); this skill forbids that pattern outright.
- **No live-state claims.** Never report a build status, a work item state, a PR, or an approval as if it were checked live. If the user asks for live state, say the account is not connected and name the exact step that would connect it (the user connects it himself; the skill never does).
- **Destructive operations are design-only.** Deleting a work item, an environment, a policy, or a variable group, completing a PR, or approving a deployment are written as steps with an explicit approval gate — never executed, never scripted to run unattended.

## When to use

- The user asks for an Azure Boards setup: project, teams, area paths, iteration paths, work item types, backlogs, sprint plan.
- The user asks for an Azure Pipelines design: CI YAML, build stages, environments, approvals, branch policies, variable groups.
- The user asks how a GitHub Actions workflow maps to Azure Pipelines, or whether to move a project to Azure DevOps.
- The user asks what Azure DevOps covers (work items, repos, PRs, pipelines, wikis, test plans, security alerts) for a project.

## When NOT to use

- Live Azure DevOps work (create a work item, run a pipeline, approve a deployment) — no account is connected, so the answer is the connection step, not the action.
- GitHub-only CI work — use the GitHub connector and `github-actions-templates`.
- Deploying or hosting — use `deploy-to-vercel`; Azure Pipelines YAML drafted here deploys nowhere until a real org and service connection exist.
- Secrets management — this skill designs variable-group structure only; real secrets live in the user's own vault, never in a file or in chat.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context). Phases run in order; a phase's success report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope | `skills/scope/SKILL.md` | Confirm the ask, confirm plan-only mode, capture the project context, list the deliverables |
| 2. Board design | `skills/board-design/SKILL.md` | Design the Boards structure: project, teams, areas, iterations, work item types, backlog, sprint plan |
| 3. Pipeline draft | `skills/pipeline-draft/SKILL.md` | Draft `azure-pipelines.yml`, variable groups, environments, approvals, branch policies, GitHub Actions migration map |
| 4. Handover | `skills/handover/SKILL.md` | Verify every deliverable against its checklist, write the final report, record what a real org still needs |

Skip phase 2 when the ask is pipelines-only; skip phase 3 when the ask is boards-only. Never skip phase 1 or phase 4.

## Knowledge base — the 13 Azure DevOps domains (from the GitHub original)

The original covered 13 domains over the REST API v7.1. This skill uses them as design knowledge, not as runnable commands.

| Domain | What it covers | Design output here |
|---|---|---|
| Core | Projects, teams, identities | Project and team table |
| Work Items | CRUD, WIQL queries, comments, backlogs, saved queries | Work item type table, WIQL drafts, backlog table |
| Iterations | Sprints, capacity | Sprint plan with dates and capacity |
| Git / PRs | Repos, branches, PRs, reviewers, threads, diff | Branch and PR policy design |
| Pipelines | Builds, runs, artifacts, stages | `azure-pipelines.yml` draft |
| Search | Code, wiki, work item search | Search use cases, not live search |
| Wiki | Pages | Wiki outline |
| Test Plans | Plans, suites, cases, results | Test plan outline |
| Security | Advanced Security alerts | Alert triage note |
| Variable Groups | Pipeline variables | Variable-group plan, placeholders only |
| Environments | Environments, checks, approvals | Environment and approval design |
| Policies | Branch policies, evaluations | Policy table (min reviewers, build validation) |
| Attachments | Work item attachments | Attachment handling note |

## Reference tables — keep these exact (from the original)

### Common work item fields

| Field | Reference name |
|---|---|
| Title | `System.Title` |
| State | `System.State` |
| Assigned To | `System.AssignedTo` |
| Description | `System.Description` |
| Area Path | `System.AreaPath` |
| Iteration Path | `System.IterationPath` |
| Priority | `Microsoft.VSTS.Common.Priority` |
| Story Points | `Microsoft.VSTS.Scheduling.StoryPoints` |
| Tags | `System.Tags` |
| Repro Steps | `Microsoft.VSTS.TCM.ReproSteps` |
| Acceptance Criteria | `Microsoft.VSTS.Common.AcceptanceCriteria` |

### Link types

| Link type | Reference name |
|---|---|
| Related | `System.LinkTypes.Related` |
| Parent → Child | `System.LinkTypes.Hierarchy-Forward` |
| Child → Parent | `System.LinkTypes.Hierarchy-Reverse` |
| Predecessor | `System.LinkTypes.Dependency-Forward` |
| Successor | `System.LinkTypes.Dependency-Reverse` |

### GitHub Actions → Azure Pipelines map (core equivalences)

| GitHub Actions | Azure Pipelines |
|---|---|
| Workflow file `.github/workflows/*.yml` | `azure-pipelines.yml` at repo root |
| `on: push / pull_request` | `trigger:` / `pr:` |
| `jobs.<id>.runs-on` | `pool: vmImage:` |
| `jobs.<id>.steps` with `uses:` | `steps:` with `task:` |
| `actions/checkout` | `checkout: self` (implicit) |
| `actions/setup-node` | `NodeTool@0` task |
| `env:` / repository secrets | Variable groups + `variables:` (secrets as placeholders only) |
| `needs:` | `dependsOn:` |
| Environments + required reviewers | Environments + approvals / checks |
| Branch protection rules | Branch policies (min reviewers, build validation) |

## Rules that never bend

- Never connect, authenticate, or spend. Never run a live Azure DevOps call.
- Never ask for, accept, or store a credential. Secrets appear only as `<PLACEHOLDER>` names.
- Never claim a live state (build result, work item, PR, approval) that was not checked in a connected account — and no account is connected, so the claim is always "not checked".
- Never present a draft YAML, board design, or migration note as deployed, applied, or running.
- Never pad work or fake results. A deliverable that was not written does not exist.
- Approval before any outward action. This skill takes no outward action at all; if the user asks for one, stop and name the approval the user must give first.
- Write every deliverable to `~/workspace/azure-devops/<project-slug>/` so the user can find it, review it, and carry it into a real org later.

## Worked examples

**Example 1 — boards-only.** User: "Design the Azure Boards setup for ShopExample." Scope confirms plan-only mode and the ShopExample context (fashion → medicine → gadget accessories, example-city launch cluster). Board-design produces the project/team table, area paths per launch cluster, iteration paths for 2-week sprints, work item types (Epic → Feature → User Story → Task → Bug), a backlog table with story points, and two WIQL drafts. Handover verifies each table has an owner, a state, and a story-point value, then reports the file paths and the three steps that would create this in a real org.

**Example 2 — pipelines + migration.** User: "Show me how our GitHub Actions CI would look as an Azure Pipeline for ExampleApp." Scope confirms the repo is GitHub-hosted and the pipeline is a draft. Pipeline-draft reads the existing workflow (via the GitHub connector), maps each job and step through the equivalence table, drafts `azure-pipelines.yml` with NodeTool, build, and test stages, lists variable groups with placeholder names only, and adds the branch-policy table (2 reviewers, build validation on main). Handover verifies the YAML parses, every GitHub step has a mapped Azure step or an explicit gap, and no secret value appears anywhere.

## Return contract

Every run returns:

- `mode:` plan-only (always, until an account is connected and the user says otherwise).
- `deliverables:` file paths under `~/workspace/azure-devops/<project-slug>/`, one line per file with what it contains.
- `design decisions:` the choices made (process template, sprint length, branch strategy) with one-line reasons.
- `gaps:` GitHub steps or Azure features with no mapping, stated plainly.
- `to run for real:` the numbered steps that would create this in a real Azure DevOps org, starting with creating the org and connecting it.
- `not checked:` live states, prices, and account facts this skill cannot verify without a connection.
