---
name: intake
description: "Use when starting a differential review, before any analysis: fetch the diff from a PR, commit range, or pasted text, count files and lines, classify every file by risk, and pick the effort tier and budget."
---

# Intake (Differential Review, Phase 1)

Your job: turn "review this change" into a bounded, classified work plan. You do no security analysis and no history lookup. You return the diff inventory, the risk classification, and the tier — the next phases work from that and nothing else.

## What you receive

The change to review, in one of three forms, plus the project name and today's date:
1. A GitHub PR: owner, repo, PR number.
2. A commit range: repo + base..head, or a single commit hash.
3. A pasted diff (unified diff text) — possibly with no repo access at all.

## Steps

### 1. Fetch the diff — by form, in this order

**First, the hard truth about the GitHub connector (verified 2026-11-16 against the live tool catalog): its reviewed read set has NO commit-diff, PR-diff, or compare tool.** `get_pull_request`, `get_pull_request_files`, and `get_pull_request_status` are NOT in the read set, and no compare tool exists. The diff must come from one of the three paths below, tried in this order. **Never reconstruct a changed-file list with a recursive `get_file_contents` tree walk** — that is the exact failure of the 2026-11-16 test (130+ calls → HTTP 429 → no diff, no review, verdict weak).

- **Path A — approval-gated single-call diff (preferred when the user is present).** Single commit or commit range: `get_commit` via `call-tool` with `detail: "full_patch"` — the unified diff for that commit, one call per commit in the range. If the range has > 10 commits, call once per commit with `detail: "stats"` first (file list with +/− counts, no patch), then `full_patch` only for the HIGH-risk files. PR: `pull_request_read` via `call-tool` with `method: "get_diff"` (or `"get_files"` for the file list, `"get_commits"` for the commits). Both tools sit under the write permission, so **each call pops a fresh approval card for the user even though the call only reads** — tell him that before the first call, and if he declines (or no approval can be obtained, e.g. an unattended run), fall back to Path B immediately. Never use any other `call-tool` operation in a review. Save the returned patch verbatim to `~/workspace/reviews/<project>_diff_<YYYY-MM-DD>.diff`.
- **Path B — no-approval targeted fetch + local diff (works unattended).** For a commit range / single commit with no PR:
  1. `list_commits` (sha=head, perPage=100) → the commits in the range with hashes, dates, messages. This is call #1.
  2. Build the candidate-file list WITHOUT any tree walk, in this order: (a) files named in the commit messages, PR title, or the user's message; (b) the project's HIGH-risk shortlist — ExampleApp: `app/src/main/java/com/example/MainActivity.kt`, `BlockerManager.kt`, `AntiUninstallManager.kt`, `AntiUninstallAdminReceiver.kt`, `LockManager.kt`, `PinLockActivity.kt`, `LocalDnsVpnService.kt`, `ProtectionService.kt`, `EmailJsSender.kt`, `app/src/main/AndroidManifest.xml`, `firestore.rules`, `approve.html` (add the equivalent shortlist for any other project from its layout, and record it in the return); (c) files the user names. Cap: 12 candidates.
  3. Confirm each candidate with ONE `list_commits` call using the `path` filter at the head SHA: if the newest commit touching that path is inside the range, the file changed in this range; otherwise it did not. (A single-commit range makes this exact: the file changed iff the newest touching commit IS the head commit.) **Cheaper when the candidates share one directory (preferred):** one `get_file_contents` directory listing per ref on that directory (fields `name`, `sha` only) — a file whose blob SHA differs between the two refs changed; a file absent at one ref was added or deleted. This is a single-level listing of a KNOWN directory, not a recursive walk, and it confirms every file in that directory in 2 calls total. The 2026-11-16 test used the same trick at the repo root to prove `firestore.rules` and `approve.html` unchanged.
  4. For each confirmed-changed file: `get_file_contents` at the base SHA and at the head SHA, save both versions under `~/workspace/reviews/<project>_before/<path>` and `<project>_after/<path>`, then run `diff -u` locally to produce the unified diff and save it to `~/workspace/reviews/<project>_diff_<YYYY-MM-DD>.diff`. Skip binary files (APKs, keystores): list them as changed-but-unreviewed, never attempt to read them as text. Cap: 12 files / 24 fetches per run.
  5. Files never confirmed stay `unconfirmed (not fetched)` in the return — never call them clean, never silently drop them.
  6. Only if steps (a)–(c) yield ZERO candidates: ONE bounded directory listing per ref at the repo root (`get_file_contents` path `/`, fields name/type only) to orient, then drill at most 2 levels into the single most likely directory. That is the whole walk budget — 4 calls maximum — and it still ends in step 3–4 targeted fetches.
- **Path C — public repos only.** `browser.open` on `https://github.com/<owner>/<repo>/compare/<base>...<head>.diff` (or `/commit/<sha>.patch` for a single commit) returns raw unified diff text; save it verbatim as the diff file. A private repo returns 404 — do not retry, fall back to Path B. No auth, no sign-in.
- **Local checkout (any form):** if a local checkout exists, `muse.exec` with read-only git: `git diff <base>..<head> --stat` and `git diff <base>..<head>` (or `git show <sha>` for a single commit). Never `git checkout`, `git fetch` into a dirty tree, or any write.
- **Pasted diff:** save it verbatim to `~/workspace/reviews/<project>_diff_<YYYY-MM-DD>.diff` with `muse.write`, then parse it from that file. No history phase can run on a pasted diff without a repo — record that as a limit (phase 2 will be partial: pattern matching only, no blame).
- Never use `call-tool` (GitHub writes) and never use the `gh` CLI — neither is part of a review. The ONLY `call-tool` exception is Path A (`get_commit` / `pull_request_read`), which only reads.

### 1b. Rate-limit gate — applies to this phase and every later phase

- Hard budget: **30 GitHub calls per intake run**; count every call, including `list_commits` path-filter confirmations and `get_file_contents` fetches.
- On the FIRST HTTP 429: stop immediately, kill any in-flight listing, save a checkpoint file `~/workspace/reviews/<project>_intake_checkpoint_<YYYY-MM-DD>.md` (range, commits fetched, files confirmed / fetched / unfetched, calls made), and return `blocked: GitHub rate limit (HTTP 429) — resume after the limit clears; re-run intake with this checkpoint`. Never retry in the same run, never switch to another GitHub endpoint to dodge the limit, never do a tree walk to "catch up".

### 2. Inventory — count everything

- Total files changed, total lines added, total lines removed, commits in range with hashes and dates.
- Per file: path, +lines, −lines, and whether it is new, deleted, renamed, or modified. Deleted files get a line in the inventory and are checked in phase 3 for "was this file a security control?" — a deleted validation helper is a finding, not an absence.
- Cap: if more than 50 files, rank by the risk rules in step 3 and analyse the top 50; list the rest as `unreviewed (over budget)` in your return. Never silently drop files.

### 3. Classify every file — HIGH / MEDIUM / LOW

HIGH — any one of these:
- Auth, session, or permission logic (login, PIN, partner approval, Firestore rules, token handling).
- Validation or sanitisation code, or its removal.
- Crypto, signing, hashing, or key handling.
- Network, IPC, or external calls (API clients, intents, exported components, deep links, WebView).
- Payment or value transfer (Stripe, bKash/Nagad flows, purchase logic).
- Secrets or config (API keys, `.env`, `google-services.json`, keystore references).
- Android manifest, permissions, `DeviceAdmin`, Accessibility service, VPN/DNS filter code (ExampleApp).

MEDIUM:
- Business logic, state changes, streak/badge accounting, data models.
- New public API, new screen, or new user-facing input (form field, file picker, share target).
- Dependency version change, build config change.

LOW:
- Comments, tests, UI text/layout only, logging only (unless the log prints secrets — that is HIGH).
- Documentation.

A file that matches two bands takes the higher one. A "refactor" label in the PR title never lowers a file's band — refactors are analysed as HIGH until phase 3 proves them LOW.

### 4. Pick the effort tier

- **quick** — ≤ 5 files AND ≤ 200 changed lines AND zero HIGH-risk files.
- **standard** (default) — anything else up to 50 files, or any HIGH-risk file.
- **deep** — auth/crypto/payment rewrite, or > 50 files with HIGH-risk files.
- Record the tier and one line why. Never run deep on a quick change; never label a quick run as a full review.

### 5. Set the budget and the work order

- Max 30 hunks per file for full history context (phase 2); beyond that, removed lines first.
- Work order for phase 3: HIGH files first, in descending order of (lines changed × blast-radius guess), then MEDIUM, then LOW only if budget remains.
- Note anything that limits the review: pasted diff with no repo (no blame), private repo not installed, binary files in the diff (list them, do not attempt to read).

## Return contract

Return exactly this, nothing else:

- **source:** PR (owner/repo#number + title + author) / commit range (base..head) / pasted diff (saved path).
- **diff_path:** A (approval-gated `get_commit`/`pull_request_read`) / B (targeted fetch + local diff) / C (public compare `.diff`) / local git / pasted — which path produced the diff, and how many GitHub calls it took.
- **checkpoint:** null, or the checkpoint file path if the run stopped on a rate limit (files confirmed / fetched / unfetched listed inside it).
- **inventory:** files changed, +lines, −lines, commits (hash + one-line message + date each).
- **files[]:** each with `path`, `status` (added/deleted/renamed/modified), `added`, `removed`, `risk` (HIGH/MEDIUM/LOW), `risk_reason` (one line).
- **tier:** quick / standard / deep, with one line why.
- **budget:** max files 50, max hunks per file 30, findings cap 10 per severity band.
- **work_order:** ordered list of file paths for phase 3.
- **limits:** anything that cannot be checked (no repo access, binary files, pasted diff without history) — each as one line.
- **blocked:** null, or the exact blocker and what the user must do (e.g. select the repo in the GitHub App).

## Rules

- No security verdicts here — classification is risk, not findings. A HIGH file may turn out clean.
- No history lookup, no blame, no exploit scenarios — that is the next phase's job.
- Count from the real diff, never from the PR description. PR descriptions lie; diffs don't.
- If the source cannot be fetched at all, return `blocked` and stop — do not invent a diff.
