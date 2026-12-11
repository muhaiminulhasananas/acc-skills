---
name: commit
description: "Use for every request to commit changes, stage and commit, or draft a commit message. Writes Sentry-style conventional commits with issue references: it reviews the diff, scans added lines for secrets, picks type and scope from the actual files, states test and build status honestly, and presents the exact git commit command for the user's approval. Do NOT use for writing or reviewing code, for pull requests, or for rewriting history."
---

# Commit (Muse)

Write a conventional-commit message with an issue reference — only for code that has actually been reviewed and verified. The skill drafts the message and shows the exact command; the user approves before anything is committed or pushed.

## When to use

- The user asks to commit changes, stage and commit, or draft a commit message.
- Work on a repo is finished and needs a clean, reviewable commit.
- The user asks what a good commit message for a change would be.

## When NOT to use

- The user only wants code written or reviewed — use the coding or review skill instead; come back here when the code is ready to commit.
- The user wants a pull request — draft the commit first with this skill, then use the PR workflow; do not fold PR writing into the commit.
- The user wants history rewritten (rebase, squash, amend an old commit) — that is a separate, explicit request; never rewrite history as a side effect of a commit.

## Before committing — the branch guard (from the Sentry original)

Run `git branch --show-current` first (Phase 1 does this):

- If the branch is `main` or `master`, do NOT commit there. Propose a feature branch and create it only after the user agrees — unless the user explicitly requested a direct commit on `main`/`master`.
- Re-check the branch after creating it and stop if it is still `main` or `master`.
- Commit one coherent, independently reviewable change at a time.

## The message template (fixed — never improvise the shape)

```
<type>(<scope>): <subject>

<body>

<footer>
```

| Part | Rule |
|---|---|
| `type` | One of: `feat`, `fix`, `ref`, `perf`, `docs`, `test`, `build`, `ci`, `chore`, `style`, `meta`, `license`, `revert`. Pick by what the change DOES, not what it touches. A bug fix in tests is `fix`, not `test`. `ref` is refactoring without behaviour change (`refactor` is an accepted alias — normalise it to `ref`); `meta` is repository metadata (`.gitignore`, `CODEOWNERS`, repo config); `license` is licence files/headers. |
| `scope` | The area changed, lowercase, no spaces: `blocker`, `pin`, `streaks`, `prayer`, `firestore`, `ui`, `build`, `docs`. Omit the scope (`fix: ...`) only when no single area fits. Never invent a scope that matches no file in the diff. Add `!` before the colon (`feat(api)!: ...`) when the change breaks existing behaviour — the `BREAKING CHANGE:` footer line is still required. |
| `subject` | Imperative mood, present tense, capitalised first word, ≤ 70 characters, no trailing period. Say what the commit does: `Add`, `Fix`, `Remove`, `Move` — never `Added`, `Fixes`, `Adding`. No issue number in the subject (it goes in the footer). |
| `body` | Blank line after the subject, then WHAT changed and WHY, including the previous behaviour or motivation when it helps a reviewer. Wrap at 72 columns; no line anywhere in the message over 100 characters. One blank line between paragraphs. Omit the body only for a trivial change whose subject already says everything. Never put the body on the subject line. |
| `footer` | Issue reference, always when an issue exists: `Refs #123` / `Refs SENTRY-5678` for related work, `Fixes #123` / `Fixes SENTRY-5678` only when the commit closes the issue. Use the tracker's own key form (`SENTRY-5678`) when the repo tracks issues that way, `#123` for GitHub issues. `BREAKING CHANGE: <what breaks and the migration>` on its own line when behaviour breaks. Never claim `Fixes` for an issue the change only touches. |

### Worked examples (ExampleApp — the user's real repo, a Kotlin Android app)

```
feat(blocker): Add per-app bypass for banking and payment apps

bKash, Nagad, and bank apps stop working when the VPN filter is on,
so the blocker now lets the user exempt them while blocking stays
active for everything else.

Refs #42
```

```
fix(pin): Reject partner approval when the email is not locked

An approval from an unlocked partner address could turn blocking off.
Approvals now require the locked partner email saved in settings.

Fixes #57
```

```
chore(build): Bump version to 1.3.8 (versionCode 30)
```

## The diff-retrieval ladder (read before any remote review)

A remote-only review (no local checkout) failed in the 2026-11-16 test
because the skill assumed a diff tool existed. It does not: the GitHub
connector's reviewed read set is `get_file_contents`, `get_issue`,
`get_me`, `get_pull_request`, `get_pull_request_files`,
`get_pull_request_status`, `list_commits`, `list_issues`,
`list_pull_requests`, `search_code`, `search_issues`,
`search_repositories`, `search_users` — there is NO `get_commit` and NO
compare/diff tool. Phase 1 (review-diff, step 1a) works this ladder in
order: (1) local `git diff` / `git show` / `git log -p` — always preferred,
no rate limit; (2) `get_pull_request_files` for a PR; (3) per-file
reconstruction — `get_file_contents` at the old and new ref for files from
a PR list, user-named files, or confirmed `search_code` hits, diffed
locally with `diff -u`; (4) one public `.patch` text fetch, 404 means
private/missing — stop, do not retry. On HTTP 429: stop that provider,
retry once after ≥ 3 minutes, then record `provider_rate_limited` and make
no further requests to it in the run. **Never infer the changed-file list
from a commit message or prompt.** If no rung yields a verified diff,
Phase 1 returns `BLOCKED — diff not retrieved` with an empty `files[]`,
`secrets_check: not run`, and the next step that would unblock it — and
Phases 2 and 3 do not run.

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files and the diff on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Review diff | `skills/review-diff/SKILL.md` | Check the branch guard first, then read `git status` and the staged/unstaged diff, classify every file, flag unrelated files, secrets and PII |
| 2. Draft message | `skills/draft-message/SKILL.md` | Pick type/scope, write the subject, body and footer, resolve the issue reference |
| 3. Verify and approve | `skills/verify-and-approve/SKILL.md` | Run the pre-commit checklist, state test/build status honestly, present the message and exact command for the user's approval |

Do not skip phase 1: a message written without reading the diff is a guess. Do not skip phase 3: a commit without the checklist is how secrets and broken builds get pushed.

## Rules that never bend

- **Never commit unverified code.** If the tests or build have not been run, say so plainly in the return (`tests: not run`) — never write "tests pass" without running them, and never present an unverified commit as verified.
- **Never commit without the user's approval.** This skill drafts the message and shows the exact `git commit` command. The actual commit and any push happen only after the user says yes. Approval for drafting is not approval for committing.
- **Never put a secret in a commit or in chat.** No passwords, tokens, API keys, or PINs — in the message, in the diff, or in the reply. If the diff contains one, STOP: remove it from staging, tell the user exactly which file and line, and do not commit.
- **Never put customer or organisation names, user emails, support-ticket contents, or other PII in a commit message.** Describe the technical symptom instead (e.g. "Handle null response in user endpoint", not the user's name or ticket text).
- **Never commit on `main` or `master` without an explicit direct-commit request.** See the branch guard above: propose a feature branch, create it only after the user agrees, re-check, and stop if still on `main`/`master`.
- **Never open an interactive editor for the message, and never put literal `\n` sequences in it.** Build the message with separate `-m` arguments, one per paragraph/footer (e.g. `git commit -m "fix(api): Handle null response in user endpoint" -m "Return 404 when the user API finds a deleted account." -m "Fixes SENTRY-5678"`), or write it to a file and use `git commit -F <file>` when it contains quotes or newlines.
- **Never stage unrelated files.** One commit = one logical change. Unrelated files go in a separate commit or stay unstaged — say which, don't silently include them.
- **Never bypass hooks or force-push.** No `--no-verify`, no `--force`, no `--amend` on a shared commit, unless the user explicitly asks for that exact flag after being told what it does.
- **Never claim what wasn't run or seen.** Every factual claim in the return (tests, diff contents, issue number) names its evidence: the command run, the file read, or the issue fetched.
- **Never rewrite history by accident.** `git commit` only. Rebase, squash, reset and amend are out of scope unless explicitly requested.

## Tool map (Muse)

- `muse.exec` — `git status --short`, `git diff`, `git diff --staged`, `git log --oneline -10`, and the test/build command for the repo (e.g. `./gradlew testDebugUnitTest` for ExampleApp). Read-only git commands need no approval; `git commit` / `git push` always need the user's approval.
- GitHub connector (`/opt/hatch/bin/github`, reviewed read tools only: `get_file_contents`, `get_issue`, `get_me`, `get_pull_request`, `get_pull_request_files`, `get_pull_request_status`, `list_commits`, `list_issues`, `list_pull_requests`, `search_code`, `search_issues`, `search_repositories`, `search_users`) — check the repo's recent commit style and resolve the issue number the footer references. There is NO `get_commit` and NO compare/diff tool in the reviewed set: never call either for a diff; reconstruct a remote diff per file with `get_file_contents` at two refs (review-diff step 1a, rung 3) or use `get_pull_request_files` for a PR. Never use a write tool (`create_or_update_file`, `push_files`) for a commit — commits are local git, done only with approval.
- `muse.memory_search` — check what is already known about the repo (ExampleApp history, the locked partner email, the Simple Mode / Strict Mode blocker design) before drafting, so the message uses the project's real terms.
- `muse.read` — read the changed files when the diff alone does not explain WHY the change was made.

## Return contract

Return exactly this, nothing else:

- **message:** the full commit message in a code block, exactly as it would be committed.
- **diff_retrieval:** `verified — <rung used>` or `not retrieved — <rungs tried + why each failed>` (from Phase 1; a commit is never presented on an unverified diff).
- **files:** staged files, one per line, with one-line classification each (`feat` / `fix` / `test` / `docs` / `unrelated — excluded`).
- **issue:** the issue number referenced and how it was resolved (issue title + source), or `none — no issue found` with what was searched.
- **tests:** `passed` / `failed` / `not run`, naming the exact command and its result. Never `passed` without a run.
- **secrets_check:** `clean` or `BLOCKED — <file>:<line>`.
- **command:** the exact `git commit` command to run (with `-m` quoting or `-F` file), ready for the user to approve.
- **approval_needed:** `yes — waiting for the user` (always yes at this point).
