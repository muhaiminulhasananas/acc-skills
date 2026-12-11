---
name: git-pushing
description: "Use when the user asks to push, commit and push, push to GitHub, or open a PR, or when a push was rejected or diverged: branch and safety checks, pre-push verification (tests, lint, no secrets), push with upstream handling, rejected/diverged recovery without force-push disasters, and pull-request creation. Do NOT use for writing a commit message alone (use the commit skill) or for rewriting history."
---

# Git Pushing (Muse)

Push code to the remote without losing work, leaking secrets, or breaking the main branch. The original this is built from (mhattingpete/claude-skills-marketplace, `engineering-workflow-plugin/skills/git-pushing`) was a 1 KB prompt plus a shell script that ran `git add .`, guessed a commit message, and pushed blindly. This version replaces the blind script with four verified phases, an approval gate, and a recovery path for every failure mode.

## When to use

- The user asks to push, commit and push, push to GitHub/remote, or "save and push" their work.
- The user asks to open a pull request after pushing.
- A push was rejected, the branch diverged, or the user fears a force-push will destroy work.

## When NOT to use

- Only a commit message is needed and nothing will be pushed — use the `commit` skill instead.
- Only a PR needs writing for code already pushed — go straight to phase 4.
- History rewriting (rebase, squash, amend an old commit) — that is a separate, explicit request; never rewrite history as a side effect of a push.
- Fixing a failing CI run after the push — use `gh-fix-ci` once the push has landed.

## Rules that never bend

- **Never `git push --force`.** `--force-with-lease` only with the user's explicit approval, only after showing exactly which remote commits would be discarded, and never on `main`, `master`, or a shared branch. A rejected push is a signal, not an error to override.
- **Never push to `main` / `master` directly** unless the user explicitly asked for it by name. Default: push the current feature branch and open a PR.
- **Never push secrets.** Any file matching a secret pattern (`.env`, keys, tokens, credentials) in the diff or the commit range blocks the push until the user removes it or confirms it is a harmless example. Never paste a token or credential in chat, in a commit message, or in a PR description.
- **Never claim a push succeeded unless the push command returned success and the remote was read back.** Never claim tests passed unless they were run. Never claim CI is green unless the GitHub check was read.
- **Approval gate.** The user's "push this" is approval for exactly that push: the named branch, the named remote, the commits listed. Any deviation — a different branch, a force-push, pushing to main, pushing extra commits — needs fresh, explicit approval. Show the exact command before running it.
- **Uncommitted changes are not this skill's job.** If there are uncommitted changes, run the `commit` skill first (review diff → draft message → verify and approve), then return here. Never stage with a blind `git add .`.
- **No GitHub writes except the push and the PR the user asked for.** No repo creation, no branch deletion, no merging from here.

## Two modes — local clone (A) vs connector-only (B)

Detect the mode first, before any phase runs: `git rev-parse --git-dir` in the repo path succeeds → **Mode A**. It fails / there is no local checkout → **Mode B (connector-only)**. State the mode in the first line of every run record.

- **Mode A (local clone):** all four phases run as written below.
- **Mode B (connector-only):** the GitHub connector is the only source of truth. Phase 1 runs its Mode B steps (remote HEAD, branch list, connector secret search — with its stated limits). **Phase 2 cannot run: no local tests or lint exist to execute, so it returns `blocked: unverified`** (a remote CI read, where one exists, is reported as remote-check status only, never as "tests passed"). **Phase 3 cannot run: there is no local checkout to push from** — it returns `blocked: no local checkout` and tells the user the push must happen from a machine with a clone. **Phase 4 can run** (it is connector-based) once the branch is already on the remote.
- In Mode B, never imply a local command ran. Every check the connector cannot do (branch protection, per-commit file lists, workflow/CI config) is recorded as `NOT CHECKED`, never as a pass.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (repo path, branch, remote, what the user asked for) **+ the detected mode (A or B)**. Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the command output on disk before the next phase starts.

| Phase | Sub-skill | Does | Mode B |
|---|---|---|---|
| 1. Branch & safety checks | `skills/branch-and-safety-checks/SKILL.md` | Read-only state: branch, remote, ahead/behind, uncommitted changes, protected-branch guard, secret scan of the push range | Runs connector-only steps; protection and per-commit file list are `NOT CHECKED` |
| 2. Pre-push verification | `skills/pre-push-verification/SKILL.md` | Run the repo's tests and lint/build; record pass/fail honestly; block or warn per the failure policy | **Cannot run** — returns `blocked: unverified` |
| 3. Push & recover | `skills/push-and-recover/SKILL.md` | Push (with upstream when new), read back the remote, recover from rejected/diverged pushes by fetch + rebase/merge — never force | **Cannot run** — returns `blocked: no local checkout` |
| 4. PR & verify | `skills/pull-request-and-verify/SKILL.md` | Create the PR via the GitHub connector, verify it exists, check CI status, confirm the deployed preview where applicable | Runs (connector-based) once the branch is on the remote |

Phases 1–2 run in sequence (phase 2 needs phase 1's push range). Phase 3 waits for both gates. Phase 4 runs only when the user asked for a PR, or when the branch is new and the user confirms they want one.

## Run contract

- **Budget:** one push attempt per phase-3 run. If the push fails for a reason phase 3 cannot recover (auth failure, remote deleted, network down), stop and report — do not retry endlessly. Max 2 recovery attempts (fetch + rebase, then fetch + merge), then stop and hand the decision to the user.
- **Evidence on disk:** each phase returns a structured block (see the sub-skills). The orchestrator keeps the run record in the reply; for a push that will be revisited (e.g. a PR left open), note repo, branch, commit, PR URL.
- **Stop conditions:** secrets found in the push range; tests failing and the user has not approved pushing anyway; push to a protected branch without explicit approval; auth failure; user says stop.

## Worked examples

**Example 1 — ExampleApp feature branch.** the user: "push this". Phase 1 finds branch `feat/banking-bypass`, ahead 2, remote `origin`, no secrets, not main. Phase 2 runs `./gradlew testDebugUnitTest` and `lintDebug` — both pass. Phase 3 pushes, reads back `origin/feat/banking-bypass` at the same commit. Phase 4 (user confirms PR): creates the PR via the GitHub connector with the two commit subjects as the description, reports the PR URL and CI status.

**Example 2 — rejected push.** Phase 3's push is rejected (non-fast-forward). It fetches, shows the 3 remote commits the user does not have, rebases the local 1 commit on top, re-runs the quick test gate, pushes again, and reports the rebase — never a force-push.

**Example 3 — secret in the range.** Phase 1 finds `.env` with a real key added in the second commit. The push is blocked. The report names the file and commit and gives the fix (`git rm --cached`, rotate the key, rewrite only with explicit approval) — the push does not proceed.

**Example 4 — connector-only dry run (Mode B).** the user asks for a push-safety check on the ExampleApp repo, but there is no local clone here. Mode B is detected and stated up front. Phase 1 (connector-only) reads remote HEAD `9c53829b` (v1.3.8) via `list_commits`, finds no open PRs, and records branch protection and the per-commit file list as `NOT CHECKED` — the connector has no read tool for them. The secret search via `search_code` finds 0 hits but reports `incomplete_results`, so the scan is marked PARTIAL, not clean. Phase 2 returns `blocked: unverified` (no local tests can run). Phase 3 returns `blocked: no local checkout` (nothing can be pushed from here). Final answer: **BLOCKED — do not push**, with each limit named, not implied away.

## Tool map (Muse)

- `muse.exec` — read-only git commands (`git status`, `git log`, `git diff`, `git fetch`) and the repo's own test/lint commands. Push commands only in phase 3, only after the approval gate.
- GitHub connector (`/opt/hatch/bin/github`, `call-tool` for `create_pull_request`, `call-read-tool` for PR/CI status) — PR creation and verification. Read its `CONNECTOR.md` before the first call.
- `commit` skill — staging and commit messages for uncommitted changes; this skill never writes a commit message itself.
- `gh-fix-ci` skill — after the push, if CI fails.

## What this skill does not do

It does not deploy. A successful push to a Vercel-connected repo triggers a deployment on Vercel's side; if the user asks to confirm the deployment is live, check the Vercel deployment for that commit — do not claim it from the push alone.
