---
name: code-review-pinning
description: Phase 1 of code-review — resolve the fixed point, capture the diff (local git or a GitHub PR), and fail fast on a bad ref or an empty diff before any reviewer is spawned.
---

# Pinning (Code Review, Phase 1)

Pin the fixed point and capture the diff. Nothing downstream starts until this phase returns a real, non-empty diff — a bad ref or an empty diff fails here, not inside two parallel reviewers.

## Inputs

- The fixed point the user named (a commit SHA, branch, tag, `main`, `HEAD~5`, or a PR number/URL).
- Where the code lives: a local checkout, or a GitHub repo (owner/repo).

## Steps

1. **If no fixed point was given, ask for it.** Never guess one. A review "since somewhere" without the somewhere is not a review.
2. **Local repo — three-dot diff.** In the checkout, run:
   - `git rev-parse <fixed-point>` — must resolve; if it fails, stop and tell the user the ref is bad.
   - `git diff <fixed-point>...HEAD` — three-dot, so the comparison is against the merge-base, not the tip of the other branch.
   - `git log <fixed-point>..HEAD --oneline` — the commit list the reviewers need.
   - If the diff is empty, stop and say so. An empty diff has nothing to review.
3. **GitHub PR — connector diff.** If the user named a PR instead of a ref:
   - `get_pull_request` for the PR (base, head, title, body).
   - `get_pull_request_files` for the changed files — this is the diff.
   - `list_commits` on the PR for the commit list.
   - If the PR has no changed files, stop and say so.
4. **Hand the reviewers exactly this:** the diff command (or PR number) and the commit list, so both axis agents read the same diff.

## Rules

- The three-dot form (`...`) measures from the merge-base. Two-dot (`..`) compares branch tips and pulls in unrelated work — never use it.
- Uncommitted work is invisible to this diff: staged and working-tree changes are excluded. If the user expected those changes to be reviewed, tell them to commit first, then re-run.
- Do not start reviewing in this phase. This phase pins and captures only; judgement belongs to the axis agents.

## Return

Return to the coordinator, in a few lines:

- `fixed_point:` the resolved ref or PR (and the merge-base if local).
- `diff:` the command run, or the PR files fetched — plus file count and line count.
- `commits:` the oneline list.
- `mode:` `local` or `pr`.
