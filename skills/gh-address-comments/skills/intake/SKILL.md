---
name: intake
description: "Use when starting a gh-address-comments run: resolve the open PR, fetch every review thread and comment through the GitHub connector (gh CLI only if authenticated), dedupe, classify each as must-fix, question or nit, and present the numbered triage list for the user to pick from."
---

# Intake (gh-address-comments, Phase 1)

Your job: resolve the PR and fetch EVERY comment on it, then hand the orchestrator a complete numbered triage list. You fix nothing. You reply to nothing. You return the list.

## What you receive

The PR identifier (number, URL, or "the open PR for the current branch"), the repo (default: ExampleApp — verify, never assume), and any user direction (e.g. "only the user's reviewer", "only the blocking code").

## Steps

### 1. Availability check — before any fetch

- Run `gh auth status` (one command, `muse.exec`). Record the result verbatim.
  - **Not logged in** (the state on 2026-11-16: "You are not logged into any GitHub hosts"): `gh` is OFF the table for this run. Use the connector CLI only. Do not run `gh auth login`, do not ask for a token.
  - **Logged in**: `gh` may be used as the fetch path; record that it was available. The original's prereq notes `gh` needs workflow/repo scopes to succeed — if a `gh` call fails with a scope error, record that verbatim and fall back to the connector.
- Run `/opt/hatch/bin/github status` to confirm the connector is connected. If it is not connected, stop and report the exact step the user must take (he connects it himself) — do not proceed on a guess.
- Record in your return: `fetch_tool: connector | gh`, plus the availability-check output.

### 2. Resolve the PR

- Connector path: `call-read-tool --name list_pull_requests --arguments-json '{"owner":"<owner>","repo":"<repo>","state":"open"}'` — or `search_pull_requests` if the user gave a number/title. Match the PR to the current branch (`git branch --show-current` in the working copy, if there is one) or to the number/URL given.
- `gh` path (only if authenticated): `gh pr view --json number,title,url,headRefName,state` and `gh pr list --state open` when the PR is not already identified.
- If no open PR exists for the branch: check whether the user supplied a review or audit document as the comment set. If one was supplied, do NOT return `no_open_pr` — record `comment_set_source: review-document` with the document path and the HEAD/commit the document was verified against, and proceed to step 3 with the document as the comment set (review-only mode; fixes are proposals, code is not changed). If no document was supplied either, return `no_open_pr` and STOP. Do not guess a PR number.
- If more than one open PR matches: return the candidates and STOP — the orchestrator asks the user which one.
- Record: repo, PR number, title, URL, branch, state — **plus the head repository owner and name** (`headRepositoryOwner` / `headRepository`, as the original's `fetch_comments.py` resolves them). If the head repo differs from the base repo, this is a **fork PR**: fetch against the head repo, and say so in the return — never silently fetch the wrong repo's comments.

### 3. Fetch every comment — all three kinds, one pass

Fetch conversation comments, review submissions, and inline review threads. A fetch that returns only one kind is incomplete — say which kind is missing.

- Connector path: `pull_request_read` for the PR, plus `get_pull_request_files` and `get_pull_request_status` for context (files changed, checks state). If a read tool does not return review threads, say so explicitly and fall back to the `gh` path if authenticated; if neither returns threads, report `threads_unavailable` with what WAS fetched.
- `gh` path (only if authenticated): prefer the original's `fetch_comments.py` approach — one `gh api graphql` query fetching all three collections (comments, reviews, reviewThreads) in a single call, as that script does. If the script itself is not available in the working copy, use the REST equivalents (`gh api repos/<owner>/<repo>/pulls/<n>/comments`, `.../pulls/<n>/reviews`, `gh pr view <n> --comments`) — record the exact commands run either way. Never copy the script from GitHub into the workspace; describe the query, do not install it.
- **Pagination — a single page is not a complete fetch.** The original fetches each collection at 100 items per page with its own cursor (`commentsCursor`, `reviewsCursor`, `threadsCursor`) and loops until no collection has a next page. Do the same: keep paging each collection until its `hasNextPage` is false. A run that stops at the first page on a PR with more than 100 comments, reviews, or threads is incomplete — record per-collection counts (comments / reviews / threads fetched) in the return so the orchestrator can see the fetch was exhaustive.
- **Save a snapshot.** Write the raw fetched output to `~/workspace/gh-address-comments/pr-<number>-comments-intake.json` (the original writes `pr_comments.json`; this is the same idea, namespaced per PR). For a review-document comment set, save it as `~/workspace/gh-address-comments/review-<slug>-comments-intake.json` with the same fields. The verify phase diffs its re-fetch against this file to detect threads that arrived mid-run. Record `snapshot_path` in the return.
- **Record the comment-set source and the intake grounding.** Every intake return states `comment_set_source`: `live-pr` (threads fetched from the PR) or `review-document` (findings taken from a named document, with its path and the HEAD/commit it was verified against). Every thread also carries an intake grounding value: `live-thread` for a thread fetched from the PR, or `document-citation` for a finding taken from the document (with the document's quoted evidence attached). The resolve phase upgrades a thread to `fresh-re-read` only by reading the cited code fresh in that phase; a thread that never gets that read keeps `review-citation` grounding in the final report.
- **Surface API errors verbatim.** If the fetch returns an error payload (the original's script raises on GraphQL `errors`), quote the error text in full and return `fetch_failed` — never summarise an error away or retry in a loop.
- Budget: 1 fetch pass (plus pagination pages, which are part of the pass, not retries). On failure, 1 retry after re-checking auth (step 1). After that, stop and report the error verbatim.

### 4. Dedupe and classify

- Dedupe by thread: one entry per review thread; a reply inside a thread is not a separate entry. Note the count: total threads, total individual comments.
- Drop nothing. A thread you cannot classify goes in as `unclassified — needs a human look`, never out of the list.
- **Record the review verdicts first.** The original fetches every review submission with its `state` — APPROVED, CHANGES_REQUESTED, or COMMENTED — plus body and submittedAt. Record each review's verdict and reviewer in the return. Threads from a CHANGES_REQUESTED review sort first in the triage list (they are the ones blocking merge); threads from an APPROVED review sort last. A review with a verdict but an empty body is a verdict line in the report, not a comment entry — never invent a comment from a bare verdict, and never drop the verdict either.
- **Record the thread's position fields.** For each inline thread, record what the original's query returns: `path`, line range (`startLine`–`line`, a multi-line thread spans both), `diffSide` (LEFT/RIGHT), `isResolved`, `isOutdated`, and `resolvedBy` login when resolved. The line range and side are what the resolve phase aims at — a fix applied to the wrong side of the diff is not a fix.
- Classify each thread:
  - **must-fix** — reviewer requests a change, points out a bug, or requested changes on the review. A blocking defect.
  - **question** — reviewer asks why / how / whether; no change requested yet. Answered with words, not code.
  - **nit** — style, naming, typo, minor suggestion; safe to fix, safe to defer, but never silently dropped.
  - **out-of-scope** (flag, do not fix) — belongs to another PR, asks for a new feature, is really a CI failure (that is gh-fix-ci's job).
  - **already-resolved** — thread already marked resolved (`isResolved`, with `resolvedBy`), or the code it points at has changed since the comment. Verify by re-reading the thread before labelling it this way.
  - **outdated** — the thread is marked `isOutdated`: the code moved since the comment was written, so the flagged lines no longer match the current diff. Outdated is NOT already-resolved — the underlying concern may still be live, at a different line. Mark it `outdated`, note the original line (`originalLine` / `originalStartLine`) beside the current line, and let the resolve phase verify the concern against the current code before deciding anything.
- For each thread record: number, reviewer, file + line range (if inline, `path:startLine–line` + diff side), classification, one-line summary of what the fix would need, and whether it is a reply to an earlier comment (quote the parent in one line). For `outdated` threads also record the original line range. For `already-resolved` threads record `resolvedBy`.

### 5. Present the triage list (do not ask the user yourself)

Return the list to the orchestrator in this exact shape. The orchestrator shows it to the user and asks which numbered comments to address.

- If more than 30 open threads: split into batches of 10, in file order. Never silently cap the list.

## Return contract

Return exactly this, nothing else:

- **pr:** repo, number, title, URL, branch, head repository owner/name (fork flag if head differs from base). For a review-document comment set: `pr: none` plus `comment_set_source: review-document`, the document path, and the HEAD/commit it was verified against.
- **fetch_tool:** `connector` or `gh`, with the availability-check result quoted.
- **comment_set_source:** `live-pr` or `review-document` (with document path + HEAD/commit).
- **review_verdicts:** one line per review submission — reviewer, state (APPROVED / CHANGES_REQUESTED / COMMENTED), submittedAt, body or `no body — verdict only`. CHANGES_REQUESTED reviews listed first.
- **counts:** total threads, total comments, per-collection fetch counts (conversation comments / reviews / review threads, after pagination), per-classification counts.
- **snapshot_path:** the saved intake JSON file.
- **triage_list:** numbered, one entry per thread: `N. [classification] <reviewer> — <file>:<line range or "general"> (<diff side>) — <one-line summary of the ask> — <one line on what a fix would need>`. CHANGES_REQUESTED threads first, then the rest in file order.
- **gaps:** anything the fetch could not return (e.g. threads unavailable via the connector), quoted verbatim.
- **stop:** `no_open_pr` / `multiple_prs` / `fetch_failed` / `not_connected`, if any fired — otherwise `none`.

## Rules that never bend

- Never claim a `gh` run that did not happen. If `gh` was not authenticated, the fetch tool is the connector — say so.
- Never drop a thread from the list. Unclassifiable stays in, labelled as such.
- Never fix, reply, or resolve anything in this phase. Intake only.
- A 429 / rate-limit response ends the fetch: report what was fetched before it, and stop. No retry loop.
