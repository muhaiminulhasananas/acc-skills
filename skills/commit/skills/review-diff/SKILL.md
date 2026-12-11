---
name: review-diff
description: "Use at the start of a commit run, before any message is drafted: read git status and the staged and unstaged diff, classify every changed file, and flag unrelated files and secrets."
---

# Review Diff (Commit, Phase 1)

Your job: read the actual change. You write no message and commit nothing. You return a classified inventory of the diff that the draft phase builds on.

## What you receive

The repo path (default: the working directory) and anything the user already said about what changed.

## Steps

### 0. Check the branch first — the branch guard

Run `git branch --show-current` before reading any diff:

- If the branch is `main` or `master`, stop and return `BLOCKED — on main/master` with a proposed feature-branch name (from the change, e.g. `feat/blocker-banking-bypass`). The branch is created only after the user agrees — unless the user explicitly requested a direct commit on `main`/`master`, in which case record `branch: main (direct commit requested)` and continue.
- Re-check the branch after it is created; if it is still `main` or `master`, stay blocked.
- Record the branch in the return (`branch:`) — the verify phase re-confirms it.

### 1. Get the state of the repo (read-only commands only)

Run, in order, with `muse.exec`:

```
git status --short
git diff --stat
git diff --staged --stat
git log --oneline -10
```

- If `git status` shows nothing changed, stop and return `no changes — nothing to commit`. Do not invent a message for an empty diff.
- If the repo has no commits yet, note `first commit` — the log check is skipped, not faked.
- If these commands fail with "not a git repository", there is no local checkout: go to step 1a (the diff-retrieval ladder) instead of guessing from a commit message. Do not proceed to step 2 without a verified diff.

### 1a. Retrieve the diff — the ladder (the fix for the 2026-11-16 partial verdict)

The 175-skill test proved the core job fails when no verified diff can be
retrieved: `get_commit` is NOT in the GitHub connector's reviewed read-only
set, a public `git clone` needs a credential prompt that cannot be given,
the public commit page fetch returned HTTP 404, and the tree-comparison
walk hit HTTP 429. The review still produced a file list inferred from the
commit message — that must never happen again. Work the ladder in order and
stop at the first rung that yields a verified diff. Log every attempt in
`diff_retrieval.attempts` (rung tried, result, error code).

1. **Local checkout (preferred — no rate limit, no auth).** `git diff`,
   `git diff --staged`, `git show <sha>`, `git diff <old> <new>`, or
   `git log -p -1 <sha>`. If a local checkout exists, this rung always
   wins: use it and do not call the GitHub connector for the diff.
2. **Pull-request files.** If the change is a pull request, use the GitHub
   connector reviewed read tool `get_pull_request_files` — it returns the
   real changed-file list for that PR. This is the only connector rung
   that enumerates changed files.
3. **Per-file reconstruction (remote, no local checkout, no PR).** The
   connector's reviewed read set is `get_file_contents`, `get_issue`,
   `get_me`, `get_pull_request`, `get_pull_request_files`,
   `get_pull_request_status`, `list_commits`, `list_issues`,
   `list_pull_requests`, `search_code`, `search_issues`,
   `search_repositories`, `search_users` — there is NO `get_commit` and
   NO compare/diff tool, so never call `get_commit` or any unreviewed
   tool name for the diff. Reconstruct the diff file by file instead:
   fetch each candidate file's contents at the old ref and at the new
   ref with `get_file_contents`, then run `diff -u` locally between the
   two copies. Candidate files come ONLY from (a) a PR file list,
   (b) files the user names, or (c) `search_code` hits the user
   confirms — never from the commit message, the fix prompt, or a
   guess about what "must have" changed. Confirm the SHAs first with
   `list_commits`. If no candidate file list exists, this rung cannot
   run: record it and move on.
4. **Public `.patch` fetch (public repos only, one attempt).**
   `browser.open` on the public commit page is a text fetch, not a
   browser visit, and a 404 establishes nothing about the live browser.
   One attempt only: if it returns 404, the repo is private or the
   commit is not public — stop, do not retry, do not fetch the same URL
   again. A live-browser view of the diff is a separate job for the
   parent agent, not a fallback inside this skill.
5. **Rate-limit rule (429 is a hard stop for that provider).** On HTTP
   429 from the GitHub connector, stop calling it, wait, and retry ONCE
   after a backoff of at least 3 minutes. If the retry also fails, record
   `provider_rate_limited` and make NO further requests to that provider
   in this run — not through another tool, endpoint, or subagent, and not
   at a lower rate. The same rule applies to `search_issues` in the draft
   phase: a rate-limited issue search is recorded as `not searched —
   rate-limited`, never as "no issue found".

**Verified-diff rule (never bend).** The changed-file list, the per-file
`lines_added` / `lines_removed`, and every classification must come from a
diff actually retrieved on one of the rungs above. If NO rung yields a
verified diff, stop and return `status: BLOCKED — diff not retrieved`,
`files[]: []` (empty — never an inferred list), `secrets_check: not run`,
`pii_check: not run`, `scopes: unknown`, and `diff_retrieval` naming every
rung tried and why it failed, plus the next step that would unblock it
(a local checkout/clone the user provides, a PR number, or the file list).
An inferred file list is a failed review, even if the draft message built
on it looks good.

### 2. Read the diff in full

Only after step 1a has returned a verified diff (`diff_retrieval.status:
verified`). If step 1a ended `BLOCKED — diff not retrieved`, do not read
anything here — return that blocked status instead.

```
git diff --staged
git diff
```

- Read every hunk. A file you did not read is a file you cannot classify.
- For files whose diff does not explain the change, read the file itself with `muse.read` (the changed region plus surrounding context).
- Budget: if the diff is over ~500 lines, read it in chunks by file (`git diff -- <path>`) and say so in the return; never skim a large diff and claim it was reviewed.

### 3. Classify every file

| Class | Meaning |
|---|---|
| `code` | Production source (e.g. `*.kt`, `*.java` in ExampleApp) |
| `test` | Tests only |
| `docs` | Markdown / comments-only docs |
| `build` | Gradle files, manifests, CI config, version bumps |
| `asset` | Resources, layouts, drawables, strings |
| `unrelated` | Belongs to a different logical change — must NOT go in this commit |
| `generated` | Build output, lockfiles changed by tooling — commit only if the project tracks them, and say so |

- One file, one class. If a file spans two classes (code + unrelated fix), mark it `mixed — split needed` and name the split.
- Check the change against the repo's recent history (`git log --oneline -10`, or the GitHub connector `list_commits`): does this change continue the last line of work, or is it something new? Record the answer — the draft phase uses it for the subject.

### 4. Secret scan (the blocking check)

Scan every added line (`+` lines in the diff) for:

- Passwords, tokens, API keys, PINs, client secrets — any literal credential value.
- Private keys (`-----BEGIN`, `*.pem`, `*.key`), `.env` files, `google-services.json` additions, keystore files (`.jks`, `.keystore`).
- Hardcoded emails/URLs that are credentials in disguise (webhook URLs with tokens, `?key=` parameters).
- PII and customer data in added lines: user email addresses, customer or organisation names, support-ticket contents. A match is not a secret-block, it is a `PII — generalise` flag: the message must describe the technical symptom instead, and the flagged lines must be removed or generalised before committing. Report file + line only, never the value.

Rules:

- A match is `BLOCKED` — stop the run here. Report the exact file and line number, and the removal step (`git restore --staged <file>` + delete the secret from the file). Never paste the secret value in your return.
- A near-miss (a placeholder like `YOUR_API_KEY_HERE`, a test fake such as `test-token-123`) is `clean — placeholder only`, named explicitly.
- "I didn't see a secret" is not a scan: name the patterns you checked.
- If the diff was not retrieved (step 1a blocked), the scan did NOT run:
  report `secrets_check: not run — no verified diff`, never `clean`. The
  only fallback is a partial scan: if individual files at HEAD were
  retrieved with `get_file_contents` (step 1a rung 3), scan exactly those
  files and report `secrets_check: partial — scanned <files>, diff not
  verified`, naming the files. A partial scan never supports a `clean`
  verdict for the commit.

### 5. Scope check

- List the scopes the diff actually touches (directory / feature area per file, e.g. `blocker`, `pin`, `streaks`, `firestore`, `ui`).
- If the diff touches 3+ unrelated scopes, flag `too broad — suggest splitting into N commits` and propose the split by file group. Do not force one commit to carry unrelated work.

## Return contract

Return exactly this, nothing else:

- **status:** `ready` / `no changes` / `BLOCKED — secret found` / `BLOCKED — on main/master` / `BLOCKED — diff not retrieved` / `needs split`.
- **diff_retrieval:** `verified — <rung used, e.g. local git diff>` / `not retrieved — <rungs tried + why each failed>` / `partial — <what was retrieved>`; plus `attempts:` one line per rung tried.
- **branch:** current branch, or `main/master (direct commit requested)` when the user explicitly asked for that, or `n/a — historical review, no working tree` when reviewing an already-pushed commit with no local checkout (the branch guard does not run on a historical review — record that instead of pretending it did).
- **files[]:** each with `path`, `class`, `lines_added`, `lines_removed`, `summary` (one line: what changed in this file).
- **unrelated[]:** files excluded from this commit and why (or `none`).
- **secrets_check:** `clean` (with patterns checked) or `BLOCKED — <file>:<line>` or `not run — no verified diff` or `partial — scanned <files>, diff not verified`.
- **pii_check:** `clean` or `FLAGGED — <file>:<line> (generalise before committing)`.
- **scopes:** the scopes touched, in order of lines changed.
- **recent_history:** the last 3–5 commit subjects, and whether this change continues them.
- **split_proposal:** if flagged, the proposed commit groups by file; otherwise `none`.

## Rules

- Read-only git only. Never `git add`, never `git commit`, never stage anything — staging is the user's (or the orchestrator's, with approval) decision, made after this review.
- Never classify a file you did not read.
- Never infer the changed-file list from a commit message, a fix prompt, or a guess. No verified diff means an empty `files[]` and a blocked status — an inferred list is a failed review.
- Never report a secret's value — file and line only.
