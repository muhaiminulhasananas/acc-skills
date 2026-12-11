---
name: find-bugs-scoping
description: Phase 1 of find-bugs — resolve the diff source (local git three-dot diff or GitHub PR), fail fast on a bad ref or an empty diff, detect stack and language per file, pick the effort tier, and list the files each hunt reads.
---

# Scoping (Find Bugs, Phase 1)

Pin the diff and describe the ground the hunts walk on. Nothing downstream starts until this phase returns a real, non-empty diff — a bad ref or an empty diff fails here, not inside two parallel hunts.

## Inputs

- The diff source the user named: a branch, commit SHA, tag, `main`, `HEAD~5`, or a PR number/URL. If none was named, the default is the current branch against its merge-base with `main`.
- Where the code lives: a local checkout, or a GitHub repo (owner/repo).

## Steps

1. **If no diff source was given, use the default.** Current branch against the repo's default branch. Resolve the default branch name first — `gh repo view --json defaultBranchRef --jq '.defaultBranchRef.name'`, or `git symbolic-ref refs/remotes/origin/HEAD` — never assume it is `main`. Say which base was used in the return, so the user can see what was audited. Never silently audit a different branch.
2. **Local repo — three-dot diff.** In the checkout, run:
   - `git rev-parse <base>` — must resolve; if it fails, stop and tell the user the ref is bad.
   - `git diff <base>...HEAD` — three-dot, so the comparison is against the merge-base, not the tip of the other branch. If the diff output is truncated, read each changed file individually until every changed line has been seen — never audit from a truncated diff.
   - `git log <base>..HEAD --oneline` — the commit list the hunts need.
   - `git diff <base>...HEAD --stat` — file count and line counts per file.
   - If the diff is empty, stop and say so. An empty diff has nothing to audit.
3. **GitHub PR — connector diff.** If the user named a PR instead of a ref:
   - `get_pull_request` for the PR (base, head, title, body).
   - `get_pull_request_files` for the changed files — this is the diff.
   - `list_commits` on the PR for the commit list.
   - If the PR has no changed files, stop and say so.
4. **Detect stack and language per file.** From file extensions and paths, record: Kotlin/Android files (`.kt`, `AndroidManifest.xml`, `build.gradle.kts`), TypeScript/JavaScript web files (`.ts`, `.tsx`, `.js`), Supabase migrations and SQL, Firestore rules, config and env files. Flag env files, keystores, and credential files by name — the security hunt reads their names and paths, never their contents beyond what the diff already shows.
5. **Pick the effort tier.** Small (≤ 200 changed lines), standard (201–2,000), large (> 2,000). For a large diff, name the 10 highest-risk files the hunts read in full first: files touching auth, payments, secrets, concurrency, or data writes rank above files touching copy, styles, or tests. State which files the hunts sample and which they read in full.
6. **Map the attack surface, per changed file.** For each changed file, list: all user inputs (request params, headers, body, URL components); all database queries; all authentication/authorization checks; all session/state operations; all external calls; all cryptographic operations. Files with no entry in a row say so — an empty row is a statement, not an omission. This map is the security hunt's starting point: every input on it must be traced to a sink, and every row the hunts cannot cover is reported as not checked.
7. **Hand the hunts exactly this:** the diff command (or PR number), the commit list, the file list with languages, the tier, the attack-surface map, and the full-read file list for a large diff, so both hunt agents read the same diff.

## Rules

- The three-dot form (`...`) measures from the merge-base. Two-dot (`..`) compares branch tips and pulls in unrelated work — never use it.
- Uncommitted work is invisible to this diff: staged and working-tree changes are excluded. If the user expected those changes to be audited, tell them to commit first, then re-run.
- Do not start hunting in this phase. This phase pins and describes only; judgement belongs to the hunt agents.
- Never read a secret value. If a changed file is a credential file, record its path and type only.

## Return

Return to the coordinator, in a few lines:

- `diff_source:` the resolved ref or PR (and the merge-base if local).
- `diff:` the command run, or the PR files fetched — plus file count and changed-line count.
- `commits:` the oneline list.
- `files:` each changed file with its language and stack tag.
- `attack_surface:` per changed file — user inputs, database queries, auth/authz checks, session/state operations, external calls, cryptographic operations (empty rows stated, not omitted).
- `tier:` `small`, `standard`, or `large` — plus the 10 full-read files when large.
- `mode:` `local` or `pr`.
