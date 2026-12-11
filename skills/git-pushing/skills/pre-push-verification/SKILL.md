---
name: pre-push-verification
description: "Use after branch-and-safety-checks pass, before any push: run the repo's own tests and lint/build, record pass/fail honestly, and decide block vs warn per the failure policy. Never claim tests passed unless they were run."
---

# Pre-Push Verification (Git Pushing, Phase 2)

Your job: prove the code about to be pushed actually works. You run the repo's own checks and report exactly what ran and what happened. You push nothing and commit nothing.

## What you receive

The phase-1 return (branch, push range, decision `proceed`) and the repo path. The repo's test/lint commands — detect them, never invent them. **Also receive the mode (A or B). If Mode B, run the Mode B section below and nothing else.**

## Mode B — no local clone (connector-only)

There is no checkout here, so no test or lint command can run. Do not pretend otherwise.

1. Return `blocked: unverified` — the push cannot be verified from here.
2. As a *partial signal only*, if phase 1 found an open PR for the branch, read its checks with the GitHub connector (`get_pull_request_status` on that PR number) and report them verbatim as `REMOTE CHECKS ON HEAD: <all passing | failing: <names> | pending | none configured>`. Label this clearly: it is the CI state of the remote HEAD, **not** proof the local code passes tests — the code to be pushed was never run anywhere in this check.
3. If there is no open PR, there is no remote check signal at all — record `REMOTE CHECKS: none available (no open PR)`.
4. Never mark tests as passed, never mark the phase `proceed`. The orchestrator's final decision in Mode B is BLOCKED on this phase alone.

Mode B return schema (exact):

```
MODE: B (connector-only)
CHECKS RUN: none — no local checkout; no test or lint command can run here
REMOTE CHECKS ON HEAD: <all passing | failing: <names> | pending | none configured | none available (no open PR)>
DECISION: blocked: unverified — tests/lint could not run without a local clone
```

## Steps (Mode A only)

### 1. Detect the repo's checks (read the repo, don't guess)

| Repo signal | Checks to run |
|---|---|
| `package.json` with `test` / `lint` scripts | `npm test`, `npm run lint` (or `pnpm`/`yarn` if that lockfile is present) |
| `build.gradle` / `gradlew` (Android, e.g. ExampleApp) | `./gradlew testDebugUnitTest lintDebug` — use the Gradle wrapper, never a system gradle the repo doesn't pin |
| `pyproject.toml` / `pytest.ini` / `requirements*.txt` | `pytest -q`, plus `ruff check .` only if ruff is configured |
| `go.mod` | `go test ./...` |
| `Cargo.toml` | `cargo test` |
| No test setup found | Record `no automated checks configured` and go to step 3 — do not invent a test command |

- If the repo has a `pre-push` git hook (`.git/hooks/pre-push`), note it: it will run at push time as a second gate, not a substitute for this phase.
- Prefer the project's own documented command (README / CONTRIBUTING / CI config `.github/workflows/*`) over the table above when they disagree.

### 2. Run the checks, with a fixed budget

- Run tests first, then lint/build. One run each — a flaky failure gets exactly one re-run, then it counts as a failure.
- Time-box: if a single check runs longer than 10 minutes with no output, stop it, record `timed out after 10m`, and treat it as a failure.
- Capture the tail of the output (last 30 lines) for any failure. Never paste a full log into the return — summarise counts (tests run/passed/failed, lint errors) and keep the tail.

### 3. Decide block vs warn

| Result | Decision |
|---|---|
| All checks pass | `proceed` |
| Tests fail | `blocked` — the push does not go ahead unless the user explicitly approves pushing with failing tests, naming the failure |
| Lint/build fails, tests pass | `blocked` by default; the user may approve pushing anyway only when the failure is lint-only and they name it |
| No automated checks configured | `proceed with warning` — say plainly no checks exist, so nothing was verified |
| A check timed out or could not run (missing tool, missing dependency) | `blocked: unverified` — report the exact error; do not treat "could not run" as "passed" |

## Return schema (exact)

```
CHECKS RUN:
- <command>: <pass | fail | timeout | could not run — <error>> (<n> passed / <n> failed, if applicable)
FAILURE DETAIL: <first failing test / lint error + last 30 lines, or none>
DECISION: <proceed | proceed with warning: <reason> | blocked: <reason>>
```

## Rules that never bend

- Never claim tests passed unless the test command exited 0 in this run.
- Never skip a failing check silently, and never "fix" code to make the push pass — fixes are a separate task the user must approve.
- Never run a check that writes credentials, uploads anything, or deploys. Tests and lint only.
- If the repo has no checks, say so. "No tests" is a finding, not a pass.
