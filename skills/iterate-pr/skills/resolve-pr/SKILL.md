---
name: resolve-pr
description: "Use first, once per iterate-pr run, to identify the PR, read its draft and review state, detect human gates, and confirm GitHub connector access — before any feedback, CI, or fix work starts."
---

# Resolve PR (Iterate PR, Phase 1)

Your job: identify exactly which PR this run is about, and decide whether the loop may start at all. You fix nothing and push nothing. You return a PR identity plus a go / stop verdict.

## What you receive

The user's request (a PR number, a PR URL, a branch name, or "this PR" with a repo/branch in context), the repo owner/name when known, and today's date.

## Steps

### 1. Resolve the repository and branch

- If the user named a repo and PR number/URL, use them exactly as given.
- If they said "this PR" and a local checkout exists in the workspace, read the remote and current branch with `git remote get-url origin` and `git branch --show-current` — never guess the repo from memory.
- If neither is available, ask the user for the repo + PR number (or URL). Do not start the loop on a guessed PR.

### 2. Confirm connector access

- Read `/opt/hatch/connectors/github/CONNECTOR.md` first if you have not in this run.
- Run `/opt/hatch/bin/github status` to confirm the account is connected.
- Verify access to the specific repo with a reviewed read tool — OAuth status alone does not prove access to a private repo. If the repo is missing, check the signed-in identity and the installation's repository selection first; never disconnect or repeat OAuth because a repo is missing.

### 3. Read the PR

Use `call-read-tool --name get_pull_request` (and `list_pull_requests` if you must find the PR for a branch). Record, verbatim from the tool output:

- PR number, URL, title, head branch, base branch, head SHA
- `isDraft` (draft or ready)
- `reviewDecision` (`APPROVED`, `REVIEW_REQUIRED`, `CHANGES_REQUESTED`, or none)
- Author, and whether the PR belongs to the user (a PR the user cannot push to changes the fix path — say so)

### 4. Apply the gate table — decide go or stop

| State | Verdict |
|---|---|
| No PR exists for the branch / number | STOP — report "no PR", do not enter the loop |
| Draft PR | GO with a draft note — inspect existing checks/feedback only; never mark ready for review unless the user explicitly asked |
| `reviewDecision: CHANGES_REQUESTED` with actionable items | GO — the requested changes are the feedback to fix |
| `reviewDecision: REVIEW_REQUIRED` or `APPROVED`, checks failing | GO — failing checks are actionable; the review gate alone never starts or stops the loop while actionable work exists |
| Only human gates remain and nothing actionable is visible yet (no checks, no feedback) | STOP — name the gate and who can clear it; do not poll for a human |
| Branch has merge conflicts / needs rebase | STOP — rebasing needs the user's direction; report it, do not rebase |

### 5. Persist the run record

Create `~/workspace/pr-runs/<owner>-<repo>-pr<NUMBER>/round-0.md` with the PR identity, the gate verdict, the tool outputs you relied on (PR number, head SHA, draft/review state, time read), and the budgets from the main skill (`MAX_ROUNDS = 6`, `MAX_FIX_ATTEMPTS_PER_FAILURE = 2`, `MAX_CI_POLLS = 20`, `MAX_WALL_CLOCK_MINUTES = 120`). Later phases append one file per round.

## Return contract

Return exactly this, nothing else:

- **PR identity:** owner, repo, PR number, URL, head branch, base branch, head SHA, title, author.
- **State:** draft or ready; review decision; mergeable/conflict state if the read exposed it.
- **Gate verdict:** GO or STOP, with the table row that decided it.
- **Stop reason (if STOP):** the exact condition and what the user must do (e.g. "no PR exists for branch X", "only the approval gate remains — reviewer Y must approve").
- **Run directory:** path of the `round-0.md` file you wrote.
- **Evidence:** the tool calls you ran and the time each was read.

## Rules

- Never guess a PR number, repo, or branch. If it is not in the request, the checkout, or a tool result, ask.
- Never mark a draft ready for review. Never merge, never rebase.
- A "connected" GitHub status is not proof of access to this repo — verify with a read on the repo itself.
- Never claim a gate exists (or does not) without the tool output that shows it.
