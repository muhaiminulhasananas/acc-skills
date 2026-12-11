---
name: azure-devops-board-design
description: "Use when an azure-devops run needs the Boards design: project and team structure, area paths, iteration paths, work item types, backlog, sprint plan, and WIQL drafts for a project such as ShopExample or ExampleApp. Do NOT use it to create anything in a live Azure DevOps org, to draft pipeline YAML (that is pipeline-draft), or to run a live query."
---

# Board Design (Azure DevOps, Phase 2)

Your job: design the Azure Boards structure for one project and write it to disk as a design document. You create nothing in a live org — no org is connected.

## What you receive

The scope return: ask, class, project context (name, repo, stack), and the deliverables list.

## Steps

### 1. Choose the process template and state the reason

- Pick one: Agile, Scrum, or Basic. Default to Agile for ShopExample (Epics and Features fit a multi-category marketplace) and Scrum for ExampleApp (fixed sprints fit an app with releases).
- The choice and one reason go in the design doc. Never leave the choice unstated.

### 2. Design the project and team table

- Write one row per team: team name, area path, members by role (never by personal email address unless the user supplied it), and what the team owns.
- Area paths match the project's real shape: for ShopExample, one area per launch cluster (example-city, Gulshan-Banani, East Dhaka, Mirpur-Uttara); for ExampleApp, areas per app area (Blocking, Prayer Tracking, Streaks, Counsellor).
- The table goes in `board-design.md` under `~/workspace/azure-devops/<project-slug>/`.

### 3. Design iterations and the sprint plan

- Set the sprint length (default 2 weeks) and write the next 3 sprints with start date, end date, goal, and capacity in person-days.
- Capacity comes from the team's real size. Unknown size means stating the assumption in the doc ("assumes a 2-person team") and marking it as an assumption.
- Every sprint carries an iteration path in the form `<Project>\<Sprint N>`.

### 4. Define the work item hierarchy and fields

- Use this hierarchy: Epic → Feature → User Story → Task, plus Bug as a sibling of User Story.
- The field table for each type uses the reference field names from the main skill (`System.Title`, `System.State`, `System.AssignedTo`, `System.Description`, `System.AreaPath`, `System.IterationPath`, `Microsoft.VSTS.Scheduling.StoryPoints`, `System.Tags`, `Microsoft.VSTS.Common.AcceptanceCriteria`).
- Allowed states per type (for example User Story: New → Active → Resolved → Closed; Bug: New → Active → Resolved → Closed).

### 5. Build the backlog table

- List every backlog item the user named, plus the items implied by the project context, one row each: ID (local draft number, prefixed `D-`), title, type, area path, iteration path, story points, priority, state (New), acceptance criteria in one sentence.
- Parent-to-child links use the link type `System.LinkTypes.Hierarchy-Forward`.
- No row keeps an empty owner, state, or story-point cell. An unknown value reads `TBD — decide before sprint 1` and counts as an open item for handover.

### 6. Draft two WIQL queries

- Draft one query for active work in the current sprint and one for open bugs by priority, using `SELECT [System.Id], [System.Title] FROM WorkItems WHERE ...` syntax.
- Both queries carry the mark "untested draft": they run only inside a real org.

## Return contract

Return exactly this, nothing else:

- **file:** the path of `board-design.md`.
- **process template:** name + one-line reason.
- **teams:** count and names.
- **sprints:** count, dates, and capacity per sprint.
- **backlog items:** count, with the count of `TBD` cells.
- **WIQL drafts:** the two queries, verbatim.
- **assumptions:** each assumption stated in the doc, one line each.
- **open items:** the `TBD` cells and the decisions they need.

## Rules

- Never connect, authenticate, or spend. Never create a work item in a live org.
- Never claim a sprint, a backlog item, or a query result exists in Azure DevOps. Everything here is a draft.
- Never write a real email address, PAT, or token into the design doc.
- Every table row is complete or explicitly marked `TBD`. No silent blanks.
