---
name: branch-and-safety-checks
description: "Use first in a git-pushing run, before any test or push: read-only git state (branch, remote, ahead/behind, uncommitted changes), protected-branch guard, and a secret scan of the exact commits that would be pushed."
---

# Branch & Safety Checks (Git Pushing, Phase 1)

Your job: establish exactly what would be pushed, and block the run before anything irreversible happens. You run read-only commands only. You push nothing, commit nothing, and change no files.

## What you receive

The repo path (default: the working directory) and what the user asked to push (branch name if they gave one, remote if they gave one).

## Steps

### 0. Detect the mode (before anything else)

Run `git rev-parse --git-dir` in the repo path:

- Succeeds → **Mode A** — run steps 1–5 below.
- Fails / no checkout exists → **Mode B (connector-only)** — skip steps 1–5 and run the Mode B steps instead. Record `MODE: B (connector-only)` as the first line of the return.

### Mode B — no local clone (connector-only)

Read the GitHub connector doc (`/opt/hatch/connectors/github/CONNECTOR.md`) before the first call. The connector's reviewed read-only tools are: `get_file_contents`, `get_pull_request`, `get_pull_request_files`, `get_pull_request_status`, `list_commits`, `list_pull_requests`, `search_code`, `search_repositories` (plus `get_issue`, `get_me`, `list_issues`, `search_issues`, `search_users`). **There is no connector tool for branch protection, branch listing, per-commit file lists, or workflow/CI configuration — those checks are `NOT CHECKED`, never a pass.**

1. **Remote HEAD and default branch.** `list_commits` on `owner/repo` (default branch): the first commit returned is the remote HEAD — record its hash, subject, and date. The default branch is the branch `list_commits` reads unless the user named another; confirm it from the repo page data the connector returns, never assume `main`.
2. **Ahead/behind: NOT CHECKED.** With no local checkout there is no local HEAD to compare against. Say so plainly: `AHEAD/BEHIND: not checkable without a local clone`. If the user names a local commit they believe is ahead, record it as their claim, not a verified fact.
3. **Uncommitted changes: NOT CHECKED.** There is no working copy here. Say so.
4. **Protected-branch guard: NOT CHECKED.** The connector cannot read branch protection rules. Apply the conservative rule instead: if the branch in question is the repo's default branch (`main`/`master`), treat it as protected — return `blocked: protected branch (assumed — protection unverifiable via connector)` unless the user explicitly asked for that branch by name.
5. **Secret scan (connector, partial by design).** Run `search_code` with `{"query": "<pattern> repo:<owner>/<repo>"}` for the secret patterns (`password`, `secret`, `token`, `api_key`, `private_key`, `BEGIN PRIVATE KEY`, `.env`, `*.pem`) scoped to the repo, and `get_file_contents` on any suspicious filename the search returns. (Verified 2026-11-16: the tool takes `query`, not `q`.) Record the result exactly:
   - 0 hits with a complete index → `SECRETS: no hits via connector search (index complete)`.
   - 0 hits with `incomplete_results: true` → `SECRETS: PARTIAL — 0 hits, search index incomplete; not conclusive`.
   - Any hit → `blocked: secrets` with file name and commit (from `list_commits`), never the secret value.
   - The per-commit file list of the push range cannot be inspected (`get_commit` is not in the connector's read set) — record `push-range file list: NOT CHECKED`.
6. **Open PRs.** `list_pull_requests` (state `open`): record any open PR for the branch — a PR's CI status is the only remote check signal available (see phase 2, Mode B).

Mode B return schema (exact — the orchestrator parses this):

```
MODE: B (connector-only)
BRANCH: <default branch as read, or the branch the user named>
REMOTE: <owner/repo>
REMOTE HEAD: <hash> <subject> (<date>)
UPSTREAM: not applicable — no local checkout
AHEAD: not checkable without a local clone
BEHIND: not checkable without a local clone
UNCOMMITTED: NOT CHECKED — no working copy
PROTECTED: <assumed yes (default branch) — blocked | assumed yes — user explicitly requested | NOT CHECKED (non-default branch, protection unverifiable)>
SECRETS: <no hits via connector search (index complete) | PARTIAL — 0 hits, index incomplete | blocked: <file> in <commit>>
PUSH-RANGE FILE LIST: NOT CHECKED — no per-commit file tool in the connector
OPEN PRS: <none | list>
DECISION: <proceed to phase 2 (Mode B) | blocked: <reason>>
```

### 1. Read the state (read-only, in order) — Mode A only

Run with `muse.exec`, in the repo:

```bash
git status --short --branch
git log --oneline -10
git remote -v
git rev-parse --abbrev-ref HEAD
```

Then, if an upstream exists:

```bash
git fetch origin --quiet
git status --short --branch
git log --oneline @{upstream}..HEAD
git log --oneline HEAD..@{upstream}
```

- If there is no upstream, record `upstream: none (new branch)` and note the push will need `-u`.
- If `git fetch` fails (network/auth), stop and return `fetch failed` with the exact error — do not guess the remote state.

### 2. Classify the state

| Fact | How to get it |
|---|---|
| Current branch | `git rev-parse --abbrev-ref HEAD` |
| Remote | `git remote -v` (default `origin`; if several, use the one the user named, else `origin`) |
| Ahead / behind | `@{upstream}..HEAD` count (to push) and `HEAD..@{upstream}` count (remote commits you lack) |
| Uncommitted changes | `git status --short` — any line means uncommitted work exists |
| Untracked files | `git status --short` lines starting `??` |
| Detached HEAD | `git rev-parse --abbrev-ref HEAD` returns `HEAD` — stop, a detached HEAD cannot be pushed as a branch |

### 3. Protected-branch guard

- If the current branch is `main`, `master`, or any branch the repo marks protected, and the user did NOT explicitly ask to push to that branch by name: return `blocked: protected branch` and stop. Do not proceed to phase 2.
- If the user explicitly asked for main/master by name, record `protected-branch override: user explicitly requested <branch>` and continue — the orchestrator still shows the exact push command for approval.

### 4. Secret scan of the push range

Scan exactly the commits that would be pushed (`@{upstream}..HEAD`, or all commits on a new branch: `git log --oneline` back to the branch point — use `git merge-base HEAD <default-branch>` when it exists). For each commit, check:

```bash
git diff --name-only <range>
git log -p <range> | grep -iE 'password|secret|token|api[_-]?key|private[_-]?key|bearer|BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY'
```

Also flag these filenames in the range, staged or not:

```
.env, .env.*, *.pem, *.key, *.p12, *.keystore, credentials.json, secrets.*, id_rsa*, .aws/, google-services.json (only when it carries a real key — flag it and let the user decide)
```

- Any hit: return `blocked: secrets` with the file name and commit hash. Do NOT print the secret value. Do NOT proceed.
- A file that only looks sensitive but is a documented example (`.env.example`, `*.example`) is not a block — note it as `checked, example only`.

### 5. Uncommitted changes

- If uncommitted changes exist, return `needs commit first` with the `git status --short` list. Do not stage anything here. The orchestrator hands the changes to the `commit` skill and returns here afterwards.

## Return schema (exact — the orchestrator parses this)

Mode A:

```
MODE: A (local clone)
BRANCH: <name>
REMOTE: <name + URL>
UPSTREAM: <branch or none (new branch)>
AHEAD: <n> commits: <one-line list of subjects>
BEHIND: <n> commits: <one-line list of subjects>
UNCOMMITTED: <none | list>
PROTECTED: <no | yes — blocked | yes — user explicitly requested>
SECRETS: <clean | blocked: <file> in <commit>>
DECISION: <proceed | blocked: <reason> | needs commit first>
```

## Rules that never bend

- Read-only. No `git add`, `git commit`, `git push`, `git reset`, `git checkout`. In Mode B, no cloning a private repo — cloning needs credentials, which are never pasted or used here.
- Never print a secret value, token, or key — file names and commit hashes only.
- Never guess the remote state: if `fetch` failed, say so and stop. In Mode B, never present a connector search as a full secret scan — report its completeness honestly.
- A blocked decision is final for this phase — do not soften it into a warning.
