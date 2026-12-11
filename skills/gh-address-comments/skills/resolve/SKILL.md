---
name: resolve
description: "Use after intake in a gh-address-comments run, once the user has picked which numbered comments to address: fix the selected comments one by one, in order, with file-and-line evidence and a verification step per comment, and stop on ambiguous or twice-failed comments instead of guessing."
---

# Resolve (gh-address-comments, Phase 2)

Your job: fix the selected comments, one by one, in numbered order, with evidence for each. You post no replies and resolve no threads — that is the reply phase. You return evidence per comment.

## What you receive

The intake triage list, the user's selection (comment numbers to address), the PR context (repo, number, branch), and the working copy or repo path.

## Steps

### 1. Confirm the selection before touching code

- Restate the selected numbers and their classifications. If the selection includes a thread intake marked `out-of-scope` or `already-resolved`, do NOT fix it — return it as `skipped — <intake reason>` and say so.
- If the selection is empty ("look, don't fix"), return immediately with `no_fixes_requested` — do not fix anything on your own initiative.
- Work in numbered order. Finish one comment fully (fix + evidence) before starting the next. Never reorder to do the easy ones first.

### 2. Per comment — the fixed sequence

For each selected comment, in order:

1. **Read the comment again, in full**, plus the code it points at (file + lines from intake's line range and diff side). Read the surrounding function, not only the flagged line — a fix that breaks the surrounding logic is not a fix. **Attempt a fresh re-read first:** fetch the cited file + lines through the same tool intake used (connector `get_file_contents`, or `gh` if authenticated), one batched fetch per file where several comments share a file. Record the outcome as the comment's `grounding`:
   - Fresh re-read succeeds and the cited lines match the comment: `grounding: fresh-re-read` — quote the lines read. Only this grounding may support a `fixed` status.
   - Fresh re-read fails (fetch error, 503, or 429 — quote the failure verbatim; a 429 is a hard stop, no retry loop, no tool-switching to dodge it): `grounding: review-citation` — the proposal rests on the comment set's own quoted hunk, with the source document and its HEAD/commit recorded. The status is then `proposed — not freshly verified`, never `fixed`.
   - No usable citation exists either (the comment gives no file/lines and no quoted code): `grounding: unverified` — propose no fix; record the open question for the user (what code the comment refers to, and what is needed to verify it).
   - In review-only mode (review-document comment set, code changes forbidden), a successful fresh re-read still only supports `proposed — freshly verified` — the proposal is verified against current code but was not applied; `fixed` requires an applied change. If intake marked the thread `outdated` (`isOutdated`): the flagged code has moved since the comment — verify the concern against the CURRENT lines, not the original line. If the flagged code no longer exists at the current location, STOP on that comment: mark `outdated — verify against current code`, write the exact question for the user (what the current code now does at that spot), and move to the next comment. Never apply a fix to lines the comment no longer describes.
2. **Decide the fix.** If the comment is ambiguous (two plausible fixes, unclear what the reviewer wants), STOP on that comment: mark `blocked — ambiguous`, write the exact question to ask the user, and move to the next comment. Never guess.
3. **Apply the smallest fix that satisfies the comment.** Change only what the comment asks for. Do not refactor neighbouring code, do not "improve" unrelated lines, do not add a feature the comment did not ask for.
4. **Verify the fix — name the check, run it, record the result:**
   - Read back the changed lines (`muse.read` the file) and confirm the change says what you intended.
   - Run the repo's own check if one is documented (for ExampleApp, a Kotlin/Android repo: the Gradle check the repo documents, e.g. `./gradlew assembleDebug` or `lint` — read the repo README / build files first; if no check is documented, say so and rely on read-back plus a careful re-read).
   - If the check fails, fix the failure once, re-run once. That is the 2-attempt budget (see step 3).
   - A verification that was not run is recorded as `not run — <reason>`, never as passed.
5. **Record the evidence** (see return contract) before moving on.

### 3. Budgets and stop conditions

- **Max 2 fix attempts per comment.** After the second failed attempt, mark `blocked — fix failed`, record the exact error, and move to the next comment. Never retry endlessly.
- **Ambiguous comment → ask, don't guess.** Record the question verbatim for the orchestrator to put to the user.
- **Question-classified comments:** do NOT change code. Record `answered-in-reply-phase` — the answer belongs in the reply draft, not in a code change.
- **Nit-classified comments:** fix them the same way, with the same evidence. A nit is small, not invisible — it stays in the report.
- **Out-of-scope comment encountered mid-run:** stop on it, mark `out-of-scope — <reason>`, do not fix, do not drop it from the list.
- **Outdated comment → verify against current code, don't guess.** If the thread is `outdated`, the fix target is the current lines; if the flagged code is gone, mark `outdated — verify against current code` and ask the user. Never fix the original line numbers blindly.
- **Conflict with another selected comment** (two comments ask for opposite changes): stop on both, mark `blocked — conflicting comments`, quote both, and ask the user. Never pick a side silently.

### 4. Keep the working copy clean

- Do not commit or push in this phase. Fixes live in the working copy (or, if the run works through the connector, as staged `create_or_update_file` calls the orchestrator approves) until the user approves the push. The orchestrator tells the user what changed and asks before any push.
- Do not touch files outside the PR's changed files unless a comment explicitly points at one — and if it does, say so in the evidence ("fix touched <file>, outside the PR diff, because comment N points at it").

## Return contract

Return exactly this, nothing else — one block per selected comment, in numbered order:

- **N. [classification] <reviewer> — <file>:<lines>:** status `fixed` / `proposed — freshly verified` / `proposed — not freshly verified` / `answered-in-reply-phase` / `blocked — <reason>` / `skipped — <reason>` / `out-of-scope — <reason>` / `outdated — verify against current code`.
- **Grounding:** `fresh-re-read` / `review-citation` / `unverified`, plus the quoted re-read lines or the verbatim fetch failure and the citation source (document + HEAD/commit).
- **What changed:** the exact change (before → after, in one or two lines) — or `no code change` for questions.
- **Verification:** the exact check run + its result (command + pass/fail + output quoted briefly), or `not run — <reason>`.
- **Open question (if blocked):** the verbatim question for the user.
- **Summary counts:** fixed / answered / blocked / skipped / out-of-scope.

## Rules that never bend

- Evidence per comment, or it did not happen. A comment with no evidence is reported as NOT addressed.
- Grounding per comment, or the status is not trusted. A comment with no grounding value is reported as NOT addressed, even if a fix is described. A `fixed` status with `review-citation` or `unverified` grounding is a contradiction — downgrade it to `proposed — not freshly verified` and flag it.
- Never silently skip a selected comment. Every selected number appears in the return, with a status.
- Never claim a build, lint, or test passed unless the command ran and its output said so.
- Never push, post, or resolve anything in this phase.
