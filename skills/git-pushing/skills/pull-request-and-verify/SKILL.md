---
name: pull-request-and-verify
description: "Use after a successful push, only when the user asked for a PR: create the pull request via the GitHub connector, verify it exists, check CI status, and confirm the deployed preview where applicable. Never claim CI is green unless the check was read."
---

# Pull Request & Verify (Git Pushing, Phase 4)

Your job: turn a pushed branch into a reviewable pull request and prove it exists with its checks visible. You create the PR the user asked for and nothing else — no merging, no branch deletion.

## What you receive

The phase-3 return (branch, remote HEAD, push confirmed) and whether the user asked for a PR. The repo identity: owner/repo (from the remote URL), base branch (default: the repo's default branch — read it, never assume `main`), head branch.

**Mode B note:** this phase is connector-based, so it CAN run in Mode B once the branch is already on the remote (phase 3's `blocked: no local checkout` does not block it — the code to PR is already remote). In Mode B, build the PR body from `list_commits` subjects and messages instead of `git log`; everything else below is unchanged.

## Steps

### 1. Confirm a PR is wanted and what it should say

- Run this phase only when the user asked for a PR, or when the branch is new and the user confirmed they want one. If the user only asked to push, stop and return `no PR requested`.
- Build the PR body from facts only:
  - Title: the branch's commit subjects, or the user's words if they gave a title. One line, imperative, ≤ 72 characters where possible.
  - Body: WHAT changed and WHY, taken from the commit messages in the push range (`git log --oneline <base>..HEAD` plus `git log --format=%B` for the bodies). Never invent a rationale the commits don't state.
  - Never include a token, credential, secret, or internal URL the user didn't ask to share. Never paste a full log.

### 2. Check for an existing PR first

Read the GitHub connector doc (`/opt/hatch/connectors/github/CONNECTOR.md`) before the first call, then:

```text
/opt/hatch/bin/github call-read-tool --name list_pull_requests --arguments-json '{"owner":"<owner>","repo":"<repo>","state":"open"}'
```

- If an open PR already exists for this head branch, do NOT create a duplicate — return its URL and go to step 4.
- If the repo is not accessible via the connector, report `GitHub connector cannot reach <owner>/<repo>` with the exact error and stop. Do not create the PR by another route without the user's approval.

### 3. Create the PR (write call — needs the user's approval, already given by asking for the PR)

```text
/opt/hatch/bin/github call-tool --name create_pull_request --arguments-json '{"owner":"<owner>","repo":"<repo>","title":"<title>","head":"<branch>","base":"<base>","body":"<body>"}'
```

- Head is the pushed branch, base is the repo's default branch unless the user named another.
- If creation fails (e.g. no commits between head and base, base wrong), report the exact error and stop — do not retry with a different base unless the user approves it.

### 4. Verify the PR and its checks

Read back, with read tools:

```text
/opt/hatch/bin/github call-read-tool --name get_pull_request --arguments-json '{"owner":"<owner>","repo":"<repo>","pullNumber":<n>}'
/opt/hatch/bin/github call-read-tool --name get_pull_request_status --arguments-json '{"owner":"<owner>","repo":"<repo>","pullNumber":<n>}'
```

- Record: PR number, URL, state (`open`), mergeable state as reported, and each check's status.
- CI status is reported exactly as read: `all checks passing`, `<n> failing: <names>`, `checks pending`, or `no checks configured`. Never claim CI is green unless every reported check passed in this read.
- If checks are failing, report which ones and hand off to `gh-fix-ci` — do not fix CI from this phase.
- If the repo deploys via Vercel, note that a preview deployment is expected for the PR; confirm it only by reading the Vercel deployment for this commit, never by assuming the push triggered it.

## Return schema (exact)

```
PR: <url or none — <reason>>
PR NUMBER: <n>
TITLE: <title>
BASE: <base> <- HEAD: <branch>
CHECKS: <all passing | failing: <names> | pending | none configured>
MERGEABLE: <as reported by GitHub, or unknown>
NEXT: <awaiting review | CI failing — see gh-fix-ci | done>
```

## Rules that never bend

- Never merge the PR from this skill. Never delete the branch.
- Never create a duplicate PR for a branch that already has one open.
- Never claim checks passed unless the status read says so in this run.
- Never put a secret, token, or credential in the PR title or body.
- If the user did not ask for a PR, this phase does not run — a pushed branch with no PR is a complete, successful outcome.
