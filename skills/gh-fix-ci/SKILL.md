---
name: gh-fix-ci
description: "Use when a user asks to debug or fix failing GitHub Actions checks on a PR or branch — inspect the checks and logs, classify the failure, draft a fix plan for approval, then implement the approved fix and verify with a re-run. Never implement before explicit approval; external CI providers are out of scope."
---

# gh-fix-ci (Muse)

Turn a red GitHub Actions check into a green one — in three gated phases, with the user approving the fix before a single line of code changes.

This is a Muse-native rebuild of the openai/skills `gh-fix-ci` skill (single flat Codex SKILL.md + bundled `scripts/inspect_pr_checks.py`, read in full 2026-11-16 at commit `49f948fa`). The original's job is kept — inspect checks and logs with `gh`, summarise the failure, draft a fix plan, implement only after explicit approval, and treat external providers (for example Buildkite) as out of scope — but everything around it is rebuilt for Muse: real tool grounding, a failure taxonomy, fixed budgets, an approval gate that cannot be skipped, re-run verification, and explicit stop conditions. The original's inspector script is ported as our own `scripts/inspect_pr_checks.py` (same algorithm — failure sets, last-marker snippet window, field-drift fallback, per-job log fallback — plus a `--out` flag that writes `checks.json` straight into the evidence dir); the original's `create-plan` dependency is replaced by the built-in Phase 2, so no external plan skill is needed.

## When to use

- A PR check or branch build is failing in GitHub Actions and the user asks to debug or fix it.
- The user pastes a failing run URL, a PR number, or says "CI is red, fix it".
- The user asks what is failing and what the fix would be (diagnosis only — stop after the plan).

## When NOT to use

- The failing check runs on an external CI provider (Buildkite, CircleCI, Jenkins, and similar) — out of scope. Report only the check name and its details URL, and stop.
- A local build failure with no GitHub Actions run — use systematic-debugging instead.
- The user only wants a workflow file written from scratch — that is authoring, not fixing; do it directly.
- The user has not given a repo, PR, branch, or run URL — ask for one. Never guess which repo is failing. Exception, from the original: when working inside a repo checkout, the current branch's PR is the default (`gh pr view --json number`) — use that before asking.

## Tool reality — read before starting

Two ways to read CI state exist in Muse, and they are NOT interchangeable:

1. **`gh` CLI** — installed in the VM (`gh` 2.102.0) but **not logged in** (checked 2026-11-16: `gh auth status` reports "You are not logged into any GitHub hosts"). `gh` commands fail until the user runs `gh auth login` themselves (repo + workflow scopes are typically required). Never ask for, accept, or paste a token to log it in.
2. **GitHub connector CLI** — `/opt/hatch/bin/github`, connected via OAuth. **It has zero GitHub Actions tools.** Verified 2026-11-16 by enumerating the live catalog (`list-tools` → 47 tools; `status` → same 47 in `available_tools`): no runs, no checks, no jobs, no logs tool exists, and the tools this skill used to name — `get_pull_request_status` and `get_pull_request` — are **not advertised by the live server**. Calling either returns verbatim: "GitHub MCP server does not currently advertise tool `get_pull_request_status`". The connector doc's read-tool list still claims `get_pull_request_status` exists; it does not — trust the live `list-tools` output, never the doc or memory.

**What the connector CAN read (verified 2026-11-16, `call-read-tool` / `mcp.read`):** `get_file_contents` (workflow files, repo tree), `list_commits`, `list_pull_requests`, `search_code`, `get_me`. That is the whole connector read set for this skill. Tools that look readable but are **not** freely readable — they run under `call-tool` / `mcp.write` and need fresh approval per call — include `pull_request_read`, `get_commit`, `list_branches`, `search_commits`. Do not route a read through them without saying so.

**Consequence:** on the connector path you can prove whether CI exists (`.github/workflows/` listing) and read the workflow YAML — and nothing else about a run. You **cannot** read check status, run status, job status, or logs. A repo that has CI is therefore a `checks-unreadable` outcome (see below), not a diagnosis: say so, name the workflows found, and give the exact unblock step. Never call a connector tool from memory: Phase 1 enumerates `list-tools` first and records the tool count and the zero Actions tools; if any tool call answers that the server "does not currently advertise" it, quote that verbatim, record it in `intake-notes.md`, and stop that branch — do not retry it under another name.

### Phase 1 outcomes — the intake ends in exactly one of these

| Outcome | When | What happens next |
|---|---|---|
| `intake-complete` | Failing checks + logs fetched (gh path) | Phase 2 classifies from the saved logs |
| `no-ci` | No `.github/workflows/` at HEAD and no runs found | Stop. Report the gap honestly; writing a workflow from scratch is authoring, not fixing |
| `checks-unreadable` | Workflow files exist but no live path can read check/run/log status (gh not authed + connector has no Actions tools) | Stop after Phase 1. Report the workflows found, the tool-catalog evidence, and the exact unblock step (`gh auth login` by the user, or the Actions tab in the browser). Phase 2 and Phase 3 do not start. Exception: if a run page was fetched as text (browser text fetch, not a live-browser visit) and it quotes a run conclusion + annotation, Phase 2 may classify from that quoted evidence only, and the plan is a probe/re-run — never a code fix |
| `external-only` | Every failing check is an external-provider check | Report name + details URL only, stop |

**Rule:** Phase 1 checks `gh auth status` first and records which path is live. If `gh` is authed, use it for logs. If it is not, use the connector for the workflow files and repo reads above, tell the user the one-line fix (`gh auth login`, which they run themselves), and never claim a `gh` run that did not happen. A log line you did not actually read does not exist in your report.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents do not inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Log intake | `skills/log-intake/SKILL.md` | Resolve repo/PR/run, check `gh` auth, fetch failing checks and logs, save raw evidence to disk |
| 2. Classify + plan | `skills/classify-plan/SKILL.md` | Classify the failure, find the root cause in the evidence, draft a fix plan — and STOP for approval |
| 3. Fix + verify | `skills/fix-verify/SKILL.md` | Implement ONLY the approved plan, re-run CI, verify green or stop at the attempt budget |

## Budgets and stop conditions — hard limits

- **Log intake:** at most the failing checks of the latest run on the named PR/branch, plus the first failing section of each failing job's log (max 200 lines around the first failure per job). The bundled script's defaults are tighter and preferred on the `gh` path: max 160 lines, 30 lines of context around the **last** failure-marker line (`error`, `fail`, `failed`, `traceback`, `exception`, `assert`, `panic`, `fatal`, `timeout`, `segmentation fault`) — the fatal error usually sits near the end; earlier matches are often warnings or retried steps. Phase 2 cross-checks the first failure against the script's window. Never dump a whole log into chat.
- **Fix attempts:** max **3** fix attempts per failing check. After the third failed re-run, stop, report what was tried, and hand the diagnosis back to the user. Never retry endlessly.
- **Re-runs:** max **3** CI re-runs total for one task (one per fix attempt). A re-run that fails identically with no new information is not a new attempt — it is the same failure, and it counts.
- **Unreproducible failure:** if the failure does not reproduce locally or in a re-run and the logs give no root cause, do NOT guess a fix. Report it as unreproducible with the evidence, suggest the most likely next probe, and stop.
- **Flaky failure:** if a re-run passes with no code change, say so plainly — it was flaky, not fixed. Do not claim a fix you did not make.
- **Approval gate:** no code is edited, no file is written, and nothing is committed or pushed before the user explicitly approves the fix plan. "Looks good, go ahead" counts; silence does not. Pushing to GitHub needs a second, explicit approval and never uses a pasted token — use the GitHub connector push flow or an authed `gh`.

## Failure classification

Phase 2 classifies every failure into exactly one of: `dependency-install`, `build-compile`, `test-failure`, `lint-format`, `flaky-timeout`, `infra-runner`, `workflow-config`, `secrets-permissions`, `external-service`. One label per failing check, with the evidence quote that justifies it. A failure that fits no label is `unknown` — and `unknown` never gets a fix plan, only a diagnosis and a proposed probe. A check counts as failing when its conclusion is `failure`, `cancelled`, `timed_out`, or `action_required`, its state is `failure`, `error`, `cancelled`, `timed_out`, or `action_required`, or its `gh` bucket is `fail` (the script's failure sets). An `action_required` conclusion usually maps to `workflow-config` or `secrets-permissions` — decide from the evidence, never from the conclusion alone. An approval-expired run ("required approval but was not approved before it expired", jobs never started) is `secrets-permissions`: the approval gate is a repo/org permission setting, not a wrong line in the YAML — unless the workflow file itself names a wrong approver or environment, in which case it is `workflow-config` and the file + line is quoted.

## Bundled script

`scripts/inspect_pr_checks.py` — the deterministic inspector, ported from the original. On the `gh` path Phase 1 runs it first (`python scripts/inspect_pr_checks.py --repo <path> --pr <number-or-url> --json --out ~/workspace/ci-runs/<repo>/<run-id>`); it resolves the PR, fetches checks with field-drift fallback, pulls run/job logs, and extracts the failure snippet + log tail per failing check, exiting non-zero while failures remain so it can be used in automation. It needs authed `gh` and cannot run on the connector path. Its pure functions (snippet window, failure sets, run/job ID extraction) are testable without `gh`: `python scripts/inspect_pr_checks.py --self-test` runs those checks and exits 0 only if all pass — run it whenever the script changes, and whenever `gh` is not authed and the full path cannot be exercised.

## Worked example

**ExampleApp has no CI.** User: "Check the ExampleApp CI status." Phase 1 checks `gh auth status` (not authed → connector path), enumerates the live connector tools (47 tools, zero Actions tools), and reads the repo root at HEAD (`9c53829b…`, v1.3.8): no `.github` entry, so the outcome is `no-ci` — reported honestly with the evidence on disk (`~/workspace/ci-runs/ExampleApp/no-run/`), no failure label invented, no fix plan drafted, Phase 3 never starts.

**A repo with CI but unreadable checks.** User: "The cli/cli PR #15031 checks are failing, fix them." Phase 1 finds `.github/workflows/go.yml` ("Unit and Integration Tests") exists, but `gh` is not authed and the connector has no Actions tools, so the outcome is `checks-unreadable` — the skill stops and reports the workflow found, the tool-catalog evidence, and the unblock step. A text fetch of the run page (`https://github.com/cli/cli/actions/runs/43143968573`) quotes the run conclusion directly — Status Failure, annotation "This workflow run required approval but was not approved before it expired" — so Phase 2 may classify from that quoted evidence only: `secrets-permissions` (approval gate, not a code failure; both jobs never started). The plan is a probe/re-run, not a code fix: a maintainer approves and re-runs, costing 1 of the 3 re-run attempts; no code is edited, and no code-change approval gate applies because there is no code change to approve.

## Rules that never bend

- Never claim a log line, a check result, or a run outcome you did not actually read. Quote the run ID and the check name for every claim.
- Never implement before explicit approval of the fix plan. Never push without a second explicit approval.
- Never paste, request, or store a token, password, or secret — in chat, in a skill file, or in a command. `gh auth login` is the user's step, done by them.
- External CI providers are out of scope: name the check and give its details URL, nothing more.
- Evidence lives on disk (`~/workspace/ci-runs/<repo>/<run-id>/`), not in chat alone. Every later phase reads from the saved evidence, never from memory alone.
- Say what was not checked. Every report ends with the run ID, the checks verified, and what was not verified.
