---
name: create-pr-prepare
description: "Use when starting a create-pr run, before any checklist or draft: resolve the owner, repo, head branch, base branch, and linked issue, and compute the changed-file list by comparing the head and base trees so every later claim traces to a real change."
---

# Prepare (Create PR, Phase 1)

Your job: resolve exactly what the PR will contain. You write no draft and run no tests. You return a change inventory the verify phase checks and the draft phase writes from.

## What you receive

The user's request, as asked, plus any context the orchestrator has (repo name, branch name, issue number, what changed and why).

## Steps

### 1. Resolve the repository

- When the user names a repo, run `/opt/hatch/bin/github call-read-tool --name search_repositories` with that name and pick the exact match. When the user says "ExampleApp" with no repo name, the candidate is the ExampleApp repo — still resolve it with `search_repositories` and record the owner and repo name from the tool result.
- When more than one match appears, stop and list the matches for the user to pick. Never guess between two repos.
- When the repo is not found, stop and report "repository not found" with the name searched. Never invent an owner or repo name.

### 2. Resolve head and base branches

- Head is the branch the user named, or the current branch of their checkout when they name none — confirm it from the user's words or from `git branch --show-current` run with `muse.exec` in the project root.
- Base is the branch the user named, or the repo's default branch. Confirm the default branch from the repo record, never assume `main`.
- Record both branch names verbatim.

### 3. If on the default branch, create a feature branch first

- When the head branch is the repo's default branch (`main`, `master`, or the default from the repo record), do not open a PR from it. Stop and offer to create a feature branch first — the user confirms the name, or the run stops here.
- Classify the branch type from the change: `feat` new functionality, `fix` broken behaviour now works, `ref` behaviour stays the same, structure changes, `perf` same behaviour, faster, `style` visual or formatting only, `docs` documentation only, `test` tests only, `ci` CI/CD config, `build` build system, `chore` maintenance of tooling/config, `meta` repo metadata, `license` license changes. When unsure: `feat` for new things, `ref` for restructuring, `chore` for maintenance.
- Name it `<type>/<short-description>`: kebab-case, ASCII-only, ideally 3–6 words, derived from the change (from uncommitted diff when there is one, from the user's words otherwise). When the name already exists locally or remotely, append `-2`, `-3`, and so on until it is unused.
- Base the new branch on the default branch. Detect the default from the repo record; when detection fails, fall back to `main`, then `master`, then the current branch.
- Record the new branch name and return `head` as that branch. The PR then proceeds from the new branch.

### 4. Confirm the head branch is ahead of base

- Run `/opt/hatch/bin/github call-read-tool --name list_commits` with `sha` set to the head branch and `perPage` 100. This returns commit messages and SHAs only — it never returns per-commit changed files, so do not look for them here.
- Get the base HEAD SHA the same way: `list_commits` with `sha` set to the base branch; the first entry is the base HEAD. Record both SHAs — the tree comparison in step 5 needs them.
- The ahead commits are the entries in the head list that appear before the base HEAD SHA. When the base HEAD SHA does not appear in the first page, fetch the next page; when it never appears, stop and report that the branch history could not be related to base — do not guess at the ahead count.
- When zero commits are ahead, stop the run here and return `ahead: 0` with the message "no commits ahead of base — nothing to open a PR for". No later phase runs.

### 5. Compute the changed-file list by comparing the head and base trees

No read-only connector tool returns per-commit changed files. `list_commits` returns messages and SHAs only, and `get_commit` — the tool that returns a commit's files — is not in the read-only set: via `call-read-tool` it errors, and via `call-tool` it asks for fresh approval on every call, so it is never the diff path. Compute the changed files by comparing directory trees instead:

- Take the head SHA and the base HEAD SHA from step 4.
- Walk both trees with `/opt/hatch/bin/github call-read-tool --name get_file_contents`, passing `ref` set to each SHA in turn and `fields` set to `["name", "type", "path", "sha"]` so directory listings stay small. Start at the root path `/` at both refs and compare entry SHAs: recurse only into a directory whose SHA differs between the two refs — an unchanged directory needs no deeper walk. A file whose SHA differs, or that exists in only one tree, is a changed file. Record each with `status: added`, `modified`, or `deleted`.
- For each changed file, read its contents at the head ref and at the base ref with `get_file_contents` (added files: head only; deleted files: base only) and diff the two versions locally. This is two read calls per changed file — the price of having no read-only diff tool — so keep the read list to files the PR actually changes.
- Never call `get_commit` in this phase. If a future connector version exposes a read-only diff or compare tool, check `list-tools` first and use it only when it appears in the read-only set.
- Scale guard: when the changed-file count exceeds 50, stop and report the count plus the top-level directories touched, and ask the user whether to proceed with the full read (slow, two calls per file) or narrow the PR first. Do not silently move the excess into `unread_files` — the verify phase blocks on unread files, and the user must know why before that happens.
- Group the changes by behaviour (one bullet per file group), with the file path for each group. Skip nothing: a file you did not read is listed under `unread_files`, never described as reviewed.

### 6. Resolve the linked issue

- When the user gives an issue number, run `/opt/hatch/bin/github call-read-tool --name search_issues` with the repo and the issue number in the query and copy the exact number and title from the result. There is no `get_issue` tool in the connector — do not call it. When the search does not return the exact issue, use `/opt/hatch/bin/github call-tool --name issue_read` with `method: get`; that tool is write-gated, so it asks for fresh approval even though it only reads.
- When the user gives no issue number, run `/opt/hatch/bin/github call-read-tool --name search_issues` with the change keywords and list the closest matches — do not pick one for the user.
- When no issue exists, record `issue: none` and say so plainly. Never invent an issue number.
- When the user gives an issue reference, also check the branch name and the commit messages for it — a reference found in any of those is verified; one found nowhere is not used.

### 7. Check for an existing PR

- Run `/opt/hatch/bin/github call-read-tool --name list_pull_requests` for the repo and check whether an open PR already exists for this head branch.
- When one exists, stop and return its number and URL. The run becomes "update the existing PR" only when the user says so — and only through a refresh that re-evaluates the title and body against the whole diff (keep-or-rewrite the title) when follow-up commits materially changed scope, approach, breaking behaviour, risk, migration, or review expectations. No local skill owns that refresh yet, so report it as the next action. This skill opens new PRs, it does not silently duplicate one.

## Return contract

Return exactly this, nothing else:

- **owner:** repo owner, from the tool result.
- **repo:** repo name, from the tool result.
- **head:** head branch name, verbatim — the new feature branch when step 3 created one.
- **branch_created:** `yes` with the branch name, or `no`.
- **base:** base branch name, verbatim.
- **head_sha:** HEAD commit SHA of the head branch, from step 4.
- **base_sha:** HEAD commit SHA of the base branch, from step 4.
- **ahead:** number of commits ahead of base.
- **commits[]:** each with `message` and `sha`. (Per-commit file lists are not available from read-only tools — see step 5.)
- **changed_files[]:** each with `path` and `status` (`added`, `modified`, or `deleted`), from the step 5 tree comparison.
- **diff_method:** `tree-walk` — head-tree vs base-tree comparison via `get_file_contents` directory listings.
- **change_groups[]:** each with `summary` and `files[]` (paths).
- **unread_files[]:** paths not read, or "none".
- **issue:** `number` + `title` copied from the issue, or `none`.
- **existing_pr:** `number` + `url`, or `none`.
- **blocked:** reason the run stopped, or `none`.

## Rules

- Resolve before describing: no file, commit, or issue is described until a tool result names it.
- A stop in this phase ends the run. Do not hand a partial inventory to the draft phase as if it were complete.
- Never claim the repo, branch, or issue exists without the tool result that proves it.
