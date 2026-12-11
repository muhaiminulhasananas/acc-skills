---
name: create-pr-verify
description: "Use after prepare in a create-pr run, before any draft: run the pre-PR checklist — tests, build, secret scan, branch name, base branch, and diff review — and return a pass-or-block verdict with verbatim evidence for every item."
---

# Verify (Create PR, Phase 2)

Your job: prove the change is safe to put up for review. You write no PR title or body. You return a verdict — pass or block — with verbatim evidence for each checklist item.

## What you receive

The prepare phase return: owner, repo, head, base, commits, change groups, unread files, and the linked issue.

## Steps

### 1. Run the tests and the build

- First check for a local checkout: run `git rev-parse --show-toplevel` with `muse.exec` in the project root. When there is no checkout, try cloning the repo only when it is public — a public clone needs no credentials. A private repo cannot be cloned without credentials, and this skill never asks for one; record `tests: no local checkout — private repo, clone needs credentials` and block with that reason. Never present "Tests not run" as a pass, and never substitute a different command and call it the test run.
- Run the repo's test command from the project root with `muse.exec` and capture its full output. For ExampleApp (Android, Kotlin) the commands are `./gradlew test` and `./gradlew assembleDebug`.
- When the repo has no test command you can identify, state that and record `tests: no command found` — never substitute a different command and call it the test run.
- Record the exact command run and one verbatim result line (for example `BUILD SUCCESSFUL`) plus the failure lines when it fails. A paraphrase of the result is not evidence.
- A failing test or build blocks the run. A test run that could not start blocks the run with the reason recorded.

### 2. Scan the diff for secrets

- Read every changed file listed in the prepare return and check for tokens, passwords, API keys, private keys, `.env` files, keystores, and credential files.
- For Android, flag `google-services.json` and any `.jks` or `.keystore` file for the user to confirm, even when the file looks routine.
- When a secret is found, block the run, name the file and the line, and tell the user to remove the secret before the PR proceeds. Never quote the secret value itself in any report or PR body.
- When a file from `unread_files` could not be read, block the run with that file named — an unread file cannot pass the secret scan.

### 3. Check the branch name

- The head branch must match `<type>/<short-kebab-description>` where `type` is one of `feat`, `fix`, `ref`, `perf`, `docs`, `test`, `build`, `ci`, `chore`, `style`, `meta`, `license`, `revert` — the same list as the title types. The short description is kebab-case, ASCII-only, ideally 3–6 words.
- When it does not match, record the mismatch and block the run with the suggested rename (for example `fix/blocker-pin-approval`). The user renames the branch or waives the rule in explicit words.

### 4. Check the base branch

- Confirm the base from the prepare return is the repo's default branch or the branch the user named. When it is neither, block the run and name the correct base.

### 5. Check the diff for unrelated files

- Compare the changed files against the change groups from prepare. A file with no link to the PR's purpose is listed under `unrelated_files`.
- When unrelated files exist, block the run and list them for the user to remove or confirm as intended.

### 6. Confirm the linked issue

- Confirm the issue number and title from prepare match the issue record. When the issue is `none`, record `issue: none` and note the PR body will carry no `Closes` line.

## Return contract

Return exactly this, nothing else:

- **verdict:** `pass` or `block`, with the blocking reason when `block`.
- **tests:** the exact command run, the verbatim result line, and the full output path or pasted output.
- **build:** the exact command run and the verbatim result line.
- **secret_scan:** `clean` or `blocked`, with the file and line for each finding (never the secret value).
- **branch_name:** `ok` or the mismatch plus the suggested rename.
- **base_branch:** `ok` or the correct base.
- **unrelated_files[]:** paths, or "none".
- **issue_check:** `ok`, `none`, or the mismatch.
- **waivers[]:** each waiver in the user's explicit words, or "none".

## Rules

- A failed item blocks the draft until it is fixed or the user waives it in explicit words. A waiver is recorded verbatim, never paraphrased.
- Verbatim output or it did not happen: a test claim with no quoted result line is treated as unrun.
- Never invent a test result, a build result, or a clean scan. When a check could not run, say so and block.
- Never write the PR title or body in this phase — that is the draft phase's job.
