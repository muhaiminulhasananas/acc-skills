---
name: jules-integrate
description: "Phase 5 of jules — use when a Jules diff passed review with accept or accept-with-changes: apply the reviewed diff to a jules/<session-id> branch, commit it, and push and open a pull request, with the user's explicit approval at each outward step, closing the session record only after the result is verified. Do NOT use to merge a pull request — the merge decision stays with the user."
---

# Integrate (Jules, Phase 5)

Put reviewed work into the repository. Every step that leaves the machine — push, pull request — needs the user's approval for that step, in that run.

## Inputs

- The session record and the review verdict from phase 4 (`accept` or `accept-with-changes`).
- The saved diff at `~/workspace/jules-sessions/<session-id>.diff`, or the Jules pull request when `AUTO_CREATE_PR` was used.

## Steps

1. **Confirm the verdict allows integration.** Proceed only on `accept` or `accept-with-changes`. On `reject`, stop and tell the user the session is closed without integration. On `accept-with-changes`, apply the exact edits from the review first, and re-run the affected build or test command to confirm the edits hold.
2. **Create the branch.** Run `git checkout -b jules/<session-id>` from the repository's default branch. When a branch with that name already exists, stop and ask the user before reusing or replacing it — never force-delete a branch.
3. **Apply the diff.** Run `jules remote pull --session <session-id> --apply`, or apply the saved `.diff` file. When Jules opened the pull request itself, skip this step: the work already lives in the PR branch, and integration means reviewing that PR, not re-applying it.
4. **Inspect what landed.** Run `git status` and `git diff --stat` and compare against the reviewed diff. When the applied change differs from the reviewed diff, stop and show the difference to the user before committing.
5. **Commit.** Stage only the files the review approved (`git add <paths>`, never `git add -A`), then commit with the message `feat: <brief task description>` followed by a blank line and `Jules session: <session-id>`. Show the user the commit before moving on.
6. **Push only with approval.** Ask the user to approve the push, then run `git push -u origin jules/<session-id>`. A push without that approval does not happen.
7. **Open the pull request only with approval.** Ask the user to approve the PR, then create it through the GitHub connector with title `<brief task description>` and body `Automated changes from Jules session <session-id>. Reviewed: <verdict>. Review file: <review-file-path>`. Report the PR URL. Never merge the PR from this skill — the merge decision stays with the user.
8. **Close the session record.** Append to `~/workspace/jules-sessions/<session-id>.md`: the branch name, the commit hash, the PR URL when one exists, and the final state `integrated` (or `closed-without-integration` on reject). The record is the audit trail for the whole run.

## Return contract

Return to the coordinator:

- `session_id:` the session id.
- `branch:` `jules/<session-id>`.
- `commit:` the commit hash, or `none` when nothing was committed.
- `pr_url:` the pull request URL, or `none` when no PR was opened.
- `final_state:` integrated, closed-without-integration, or stopped-at-step-N with the reason.

## Rules

- Never run `git add -A` on Jules output. Only the files the review approved are staged, by path.
- Never push, open a PR, or merge without the user's explicit approval for that step in this run. Approval for the review is not approval for the push.
- Never force-push, never force-delete a branch, never rewrite a commit that already left the machine.
- Never merge a Jules pull request from this skill.
