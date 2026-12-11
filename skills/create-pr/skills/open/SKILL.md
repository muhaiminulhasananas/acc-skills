---
name: create-pr-open
description: "Use last in a create-pr run, only after the user approves the exact draft title and body: create the pull request through the GitHub connector, read it back, and report its number and URL from the tool result — or report the blocker when creation fails."
---

# Open (Create PR, Phase 4)

Your job: turn the approved draft into a real pull request and prove it exists. You write no new title or body. The create call happens only after explicit approval.

## What you receive

The draft return: exact title, exact body, owner, repo, head, base, and evidence sources.

## Steps

### 1. Show the draft and wait for approval

- When the draft return carries a non-empty `blocked` field, stop: the draft is a review artifact only, not openable, until verify passes or the user waives each blocker in explicit words. Never create a PR from a blocked draft.
- Present the exact title and the full body to the user, with the repo, head branch, and base branch named alongside.
- Wait for the user's explicit approval of that exact draft ("go ahead", "approved", or equivalent words aimed at this draft).
- When the user asks for a change, stop and send the change back to the draft phase. Never edit the title or body in this phase and create from the edited version.
- When the user does not approve, stop. No create call is made.

### 2. Check for a duplicate first

- Run `/opt/hatch/bin/github call-read-tool --name list_pull_requests` for the repo and check whether an open PR already exists for this head branch.
- When one exists, stop and report its number and URL. Never open a second PR for the same branch.

### 3. Create the PR

- Read the live argument schema first with `/opt/hatch/bin/github list-tools` and pass the argument names exactly as the schema spells them.
- Run `/opt/hatch/bin/github call-tool --name create_pull_request` with the owner, repo, head, base, title, and body from the draft return, plus `draft: true` — new PRs open as drafts unless the user explicitly asked for a ready PR. This is a write call and asks for fresh approval each time.
- Record the tool result in full. When the call errors or times out, the PR state is unknown — do not retry blindly; go to step 4 first.

### 4. Read the PR back

- Run `/opt/hatch/bin/github call-tool --name pull_request_read` with `method: get` and the number from the create result, and confirm the number, URL, title, and body match the draft. There is no `get_pull_request` tool in the connector — do not call it. `pull_request_read` is write-gated, so this read-back asks for fresh approval even though it only reads; that is expected, and the approval is for reading back the PR just created.
- The same tool also offers `get_files`, `get_diff`, `get_status`, and `get_check_runs` methods — use `get_check_runs` after opening when the user asks for CI evidence on the new PR.
- When the create call was uncertain (error or timeout), run `list_pull_requests` first and check whether the PR was created despite the error. When it was, report that PR and make no second create call. When it was not, report the failure and ask the user whether to retry.
- When the read-back title or body differs from the draft, report the difference verbatim and do not present the PR as matching the draft.

### 5. Report the result

- Report the PR number and URL copied from the tool result, plus the title.
- When creation failed, report the failure, the step it failed at, and the next action (fix the cause, or retry after the user confirms).

## Return contract

Return exactly this, nothing else:

- **created:** `yes` or `no`.
- **draft:** `yes` or `no` — whether the PR was created as a draft.
- **pr_number:** the number from the tool result, or `none`.
- **pr_url:** the URL from the tool result, or `none`.
- **title:** the title as read back, or the draft title when creation failed.
- **body_matches_draft:** `yes`, `no` (with the difference quoted), or `not created`.
- **failure:** the step and the tool error, or `none`.

## Rules

- No approval, no create call. Showing the draft is not approval.
- Never claim the PR was created unless the connector's create result returns its number and URL and the read-back confirms them.
- Never open a duplicate PR: check before creating, and check again after any uncertain create call before retrying.
- Never change the title or body in this phase. A change sends the run back to draft.
- Never put a token, password, key, or secret value in the create call or the report.
