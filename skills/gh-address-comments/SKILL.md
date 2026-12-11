---
name: gh-address-comments
description: "Use when the user asks to address review comments on an open pull request — 'address the PR comments', 'fix the review feedback', or 'work through the comments on my open PR' — to classify each comment as must-fix, question or nit, fix the selected ones one by one with evidence per comment, draft replies for approval, and verify nothing was skipped. Do NOT use for creating PRs, debugging failing CI checks, or general code review with no comments to address."
---

# GH Address Comments (Muse)

Read the review comments on the open PR and work through them one by one — with evidence for every comment, and nothing silently skipped.

## When to use

- The user says "address the PR comments", "fix the review feedback", "work through the comments on my open PR", "address all actionable comments", or names a PR number and asks what the reviewers want changed.
- A review round landed on the ExampleApp repo (the user's default repo when he says "my PR" without naming one — verify it first, never assume) and he wants the feedback cleared before the next push.

## When NOT to use

- Creating a PR (that is a different job — open one only when he asks).
- Failing CI checks with no review comments (use gh-fix-ci).
- A general code review with no comments to address yet.
- A PR that is already merged or closed — say so and stop; there is nothing to address.

## Tool ground truth — read this before anything else

Muse has TWO ways to reach GitHub. They are not interchangeable, and the skill must never claim a run that did not happen.

1. **GitHub connector CLI (primary).** `/opt/hatch/bin/github` — connected and authenticated as the user (verified 2026-11-16). Read-only calls need no approval:
   - `/opt/hatch/bin/github call-read-tool --name pull_request_read --arguments-json '{...}'`
   - `get_pull_request`, `get_pull_request_files`, `get_pull_request_status`, `list_pull_requests`, `search_pull_requests`, `get_file_contents`, `list_commits`
   - Read the live tool list first with `/opt/hatch/bin/github list-tools` if a call fails — tool names change; never guess one.
   - Write calls go through `call-tool` and **each one asks for fresh approval**: `add_reply_to_pull_request_comment`, `pull_request_review_write`, `add_issue_comment`, `create_or_update_file`, `push_files`, `create_branch`. Never infer a write is approved.
2. **`gh` CLI (fallback only, usually unavailable).** `gh` 2.102.0 is installed in this VM, but on 2026-11-16 `gh auth status` reported "You are not logged into any GitHub hosts". **Availability check, every run, before any `gh` command:**
   - Run `gh auth status`. If it says not logged in, DO NOT use `gh` at all — use the connector CLI above. Do not run `gh auth login` yourself, do not ask the user for a token, and never paste a token in chat. If the user wants the `gh` path, he runs `gh auth login` himself; until then the connector path is the only path.
   - If `gh` IS authenticated, `gh pr view`, `gh pr diff`, `gh api` may be used — and the run must record which tool actually fetched the comments (connector or `gh`), with the exact command, so the report never claims a `gh` run that did not happen.

**Rate limits are a hard stop.** A 429 (or a connector `provider_rate_limit_stop` / `connector_rate_limited`) ends GitHub work for this run: report what was already fetched, what was not, and stop. Do not sleep, retry in a loop, or switch tools to dodge the limit.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files and claims on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Intake | `skills/intake/SKILL.md` | Resolve the PR (fork-aware: record the head repo), fetch EVERY comment thread (conversation, reviews with their verdicts, inline threads), page each collection to exhaustion, save the intake snapshot, dedupe, classify must-fix / question / nit (plus outdated and out-of-scope), present the numbered triage list and ask which to address |
| 2. Resolve | `skills/resolve/SKILL.md` | Fix the selected comments one by one, in order, with evidence per comment (file, lines, what changed, how verified) |
| 3. Reply | `skills/reply/SKILL.md` | Draft one reply per thread from the evidence, get explicit approval, then post replies and resolve threads only where the evidence supports it |
| 4. Verify | `skills/verify/SKILL.md` | Re-fetch the PR, confirm every selected comment is addressed or explicitly flagged, confirm nothing was silently skipped, deliver the final report |

## The run contract

1. **Resolve the PR first.** Current branch's open PR, or the PR number / URL the user gave. If no open PR exists for the branch, say so and stop — do not guess a PR. If more than one is open, ask which one. Record the head repository owner/name as well as the base repo — a fork PR is fetched against its head repo, never the base repo by mistake.
2. **Intake before any fix.** No code is touched until the full numbered triage list exists and the user has picked which comments to address. Picking comment numbers is approval to *fix those in the working copy* — it is NOT approval to push or to post replies.
3. **One comment at a time, in order.** Numbered order from intake. Finish one (fix + evidence) before starting the next. Never batch-skip a hard comment to do the easy ones first.
4. **Evidence per comment, or it did not happen.** Every addressed comment returns: comment number, file + lines changed, what changed and why, and how it was verified (read-back, build/lint/test run — name the exact command and its result). A comment with no evidence is reported as NOT addressed.
5. **Grounding per comment — the evidence bar has a label.** Every per-comment entry carries one `grounding` value, and the value decides which status the comment may carry:
   - `fresh-re-read` — the code the comment points at was read fresh in this run (file + lines quoted from that read). Only this grounding may support a `fixed` status.
   - `review-citation` — the fresh re-read failed (fetch error or rate limit, quoted verbatim) and the proposal rests on a citation from the comment set itself (the review/audit document's quoted hunk, with its HEAD/commit recorded). A `review-citation` entry may carry `proposed — not freshly verified` only — never `fixed`.
   - `unverified` — neither a fresh re-read nor a usable citation exists for the point. No fix is proposed; the entry records the open question for the user.
   - A per-comment entry with no grounding value is a gap: verify flags it and the run cannot PASS. Grounding is never left implicit, and a citation is never silently treated as a fresh read.
6. **Stop conditions — never guess, never silently skip:**
   - **Ambiguous comment** (unclear what the reviewer wants, or two plausible fixes): STOP on that comment, ask the user, move to the next one only after recording it as `blocked — awaiting user`.
   - **Out-of-scope comment** (belongs to another PR, asks for a new feature, is really a CI failure): flag it as `out-of-scope` with the reason and where it belongs — do NOT fix it quietly and do NOT drop it from the list.
   - **Already resolved / outdated thread** (code changed since, thread marked resolved): mark `already-resolved`, verify by re-reading the thread, do not re-fix. If the thread is marked `outdated` but NOT resolved, it is a different status — `outdated`: the concern may still be live at a different line, so verify it against the current code and ask the user if the flagged code is gone. Outdated is never treated as resolved.
   - **Question, not a fix** (reviewer asks why, not asking for a change): answer it in the reply draft; do not change code to "answer" a question.
   - **Fix fails twice:** after 2 failed attempts on one comment, stop on it, record `blocked — fix failed`, report the error, and continue with the next comment. Never retry endlessly.
   - **Fresh re-read fails (fetch error / 429):** the run enters degraded grounding for that comment — record the failure verbatim, set `grounding: review-citation` (or `unverified` if the citation is unusable), and downgrade the status to `proposed — not freshly verified`. Never upgrade a citation-grounded proposal to `fixed`, and never hide the failure in a footnote.
7. **Approval before any outward action.** Posting a reply, resolving a thread, pushing a branch, opening anything — each needs the user's explicit yes in this run. Show him the exact reply text and the exact push first. Never connect an app, sign in as him, or send anything on his behalf without that yes.
7. **No secrets, ever.** No passwords or tokens in chat or in skill files. A GitHub token is never pasted, requested, or stored by this skill.

## Comment set without a live PR — review-only mode

When the user explicitly supplies a review or audit document as the comment set (no open PR exists), the run adapts instead of stopping: intake records `comment_set_source: review-document` with the document path and the HEAD/commit the document was verified against, every finding in the document is triaged the same way as a PR thread, and resolve proposes fixes without changing code. In this mode every entry's grounding is `review-citation` unless a fresh re-read succeeds — the mode never upgrades a proposal to `fixed` on citation alone. The "no open PR → stop" rule still applies when no comment set was supplied at all: with neither a PR nor a document, there is nothing to address.

## Budgets (fixed, per run)

- Intake: 1 fetch pass (pagination pages inside the pass until every collection's `hasNextPage` is false) + 1 re-fetch in Verify. If the fetch fails, 1 retry after re-checking auth, then stop and report.
- Resolve: max 2 fix attempts per comment, then `blocked`.
- Reply: 1 draft per thread; 1 revision round after the user's feedback.
- Whole run: if the PR has more than 30 open threads, intake presents them in batches of 10 and the user picks per batch — never silently cap the list.

## Return contract (final report)

- **PR:** repo, number, title, URL, branch.
- **Tool used:** connector CLI or `gh` (with the availability-check result).
- **Per comment:** number, reviewer, classification, status (`fixed` / `proposed — not freshly verified` / `answered` / `blocked` / `out-of-scope` / `already-resolved` / `outdated`), grounding (`fresh-re-read` / `review-citation` / `unverified`), file + lines changed, verification evidence, reply posted (yes/no + link or text).
- **Review verdicts:** each review submission's state (APPROVED / CHANGES_REQUESTED / COMMENTED) with reviewer and date — a bare verdict with no body is reported as a verdict, never as a comment.
- **New since intake:** threads that arrived mid-run, found by diffing the verify re-fetch against the intake snapshot file.
- **Not addressed:** every comment that was not fixed, with the exact reason — the list must account for 100% of the intake list. A comment that appears in intake and nowhere in the report is a failure of the run.
- **What was not checked:** anything the run could not verify (e.g. a build step the repo does not document, a thread the fetch could not return).
- **Grounding summary:** count of entries per grounding value (fresh-re-read / review-citation / unverified), and the verbatim fetch failure for every citation-grounded entry.

## Worked examples

**Example 1 — ExampleApp review round, 5 threads.** User: "Address the review comments on my open PR." Intake (connector CLI — `gh auth status` showed not logged in, so `gh` was not used) finds PR #12 with 5 threads: 2 must-fix (a null-safety issue in the blocker code, a wrong string resource), 1 question ("why is Strict Mode opt-in?"), 2 nits (a typo, a magic number). The user picks 1–4. Resolve fixes the null-safety issue and the string resource with read-back evidence, records the question as `answered-in-reply-phase`, fixes the typo, and marks the magic-number nit `blocked — ambiguous` (two plausible constant names) with the question for the user. Reply drafts 4 replies, the user approves all, 4 are posted, the 2 verified fixed threads are resolved with his yes. Verify re-fetches, re-reads both fixes, and reports PASS with the magic-number nit listed as not addressed, question included.

**Example 2 — question-only thread, nothing to fix.** User: "Work through the comments on PR #14." Intake finds 1 thread, classified `question`: the reviewer asks why the prayer-tracking streak resets at midnight instead of after Fajr. The user picks it. Resolve changes no code and returns `answered-in-reply-phase` with the answer drafted from the actual code (streak reset logic in the named file and lines). Reply posts the answer after approval. The thread is left open (no code fix to resolve it against) and the report says so. No file was touched, and the report proves it.

**Example 3 — degraded grounding, review-only mode.** User: "Address the security-audit findings on the ExampleApp repo." No open PR exists, so intake records `comment_set_source: review-document` (the audit's `findings.json`, verified against the v1.3.8 HEAD) and triages its 8 findings. Resolve attempts a fresh re-read of each cited file through the connector; the re-read fails with HTTP 429, quoted verbatim. Each entry is therefore recorded as `grounding: review-citation`, status `proposed — not freshly verified` — never `fixed` — with the audit's quoted evidence as the citation. Reply drafts say "proposed from the audit, not yet verified against the current code". Verify reports PASS on accounting (8/8 accounted, grounding present on every row) and lists the grounding summary (0 fresh-re-read, 8 review-citation, 0 unverified) up front, so nobody mistakes the proposals for verified fixes.

## User context

- **ExampleApp** is the default repo: an Android app in Kotlin (streaks, badges, content blocking, prayer tracking). When a fix touches blocking, keep the user's settled rules in mind — Simple Mode (Accessibility-only) is the default, Strict Mode (local VPN/DNS) is optional, banking/payment apps (bKash, Nagad, bank apps) must keep working — but verify against the actual code and the comment, never from memory alone.
- the user's project is finished as far as ExampleApp goes (2026-11-15) unless he returns to it — so a PR-comments run here happens only when he explicitly asks.
- Report in plain language; Bengali when he asks in Bengali. Never pad the work, never fake a result.
