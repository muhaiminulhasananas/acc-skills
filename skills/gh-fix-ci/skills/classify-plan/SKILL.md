---
name: classify-plan
description: "Use after log intake in a gh-fix-ci run: classify each failing check from the saved evidence, find the root cause, and draft a fix plan — then stop for explicit user approval before any code changes."
---

# Classify + Plan (gh-fix-ci, Phase 2)

Your job: turn saved logs into a diagnosis and a fix plan the user can approve or reject. You change no code, write no files in the repo, and run no fix. You stop at the approval gate.

## What you receive

The Phase 1 return (run ID, failing checks, evidence dir) plus the evidence on disk at `~/workspace/ci-runs/<repo>/<run-id>/`. Read the saved logs and workflow files from disk — never from memory, never from a summary alone. If Phase 1's outcome is `no-ci` or `checks-unreadable` with no quoted run-page evidence, stop here: there is nothing to classify.

## Steps

### 1. Read the evidence in full

- Read `checks.json` and every `logs/<job-name>.log` in the evidence dir, plus the saved workflow file for each failing job. On the `gh` path the primary evidence is the script's `logSnippet` (window around the LAST failure-marker line, 30 lines of context) plus `logTail` for each check.
- Find the **first failure** in each log: the earliest error line and the 10–20 lines around it. Later errors are usually consequences — the first one is the cause until proven otherwise. Cross-check it against the script's last-marker window: when they disagree, the last-marker window is usually the fatal error (earlier matches are often warnings or retried steps) — say which one you are trusting and why. If neither contains a clear error line, say so: the failure is `unknown` (see step 2), not a guess.
- If a check's status is `log_pending` (run still in progress) or `log_unavailable`, it has no evidence to classify — report it as `unknown` with a probe to re-fetch the log once the run finishes, never a fix plan.
- If Phase 1's outcome is `no-ci`, there is nothing to classify — return `diagnosis: none, outcome: no-ci` and stop. If the outcome is `checks-unreadable`, do not invent a label from the workflow file alone: the YAML shows what the job would run, not why it failed. The only exception is quoted run-page evidence fetched as text (a run conclusion + annotation quoted verbatim with its run URL) — classify from that quote only, name the source as "run page text fetch, not a connector read", and write a probe/re-run plan, never a code fix. An approval-expired run ("required approval but was not approved before it expired", jobs never started) is `secrets-permissions`: the approval gate is a repo/org permission setting, not a wrong line in the YAML.

### 2. Classify — exactly one label per failing check

| Label | Means | Typical evidence |
|---|---|---|
| `dependency-install` | A package/dependency could not be fetched, resolved, or installed | `Could not resolve`, `404`, version conflict, lockfile mismatch |
| `build-compile` | The code fails to compile or assemble | Compiler error, missing symbol, Gradle/Kotlin build failure |
| `test-failure` | Build succeeds, a test fails | Failing test name + assertion output |
| `lint-format` | Lint, format, or static-analysis check fails | Linter error with file + line |
| `flaky-timeout` | Job timed out, was cancelled, or failed on infra noise with no code error | Timeout, runner lost, network blip mid-run |
| `infra-runner` | Runner, image, or tooling unavailable | `No runner`, image pull failure, tool not found on runner |
| `workflow-config` | The workflow YAML itself is wrong | YAML parse error, bad `uses:` ref, missing `on:` trigger |
| `secrets-permissions` | A secret is missing or permissions are denied | `403`, `secret not found`, permission denied on a protected resource |
| `external-service` | A third-party service the job calls is down or erroring | 5xx from a named external API |
| `unknown` | No label fits the evidence | — |

One label per check, with the exact evidence quote (file + line, or log line) that justifies it. A check labelled `unknown` gets **no fix plan** — only a diagnosis and a proposed probe (see step 4). An `action_required` conclusion (a check GitHub flagged for manual action, e.g. approval-gated or misconfigured) maps to `workflow-config` or `secrets-permissions` — decide from the evidence, never from the conclusion alone.

### 3. Find the root cause

- For each classified check: name the root cause in one sentence, name the file(s) and line(s) involved, and say whether the cause is in the repo code, the workflow file, or the environment.
- If two failing checks share one root cause, say so once and link them — do not write two plans for one cause.
- If the failure does not reproduce from the evidence (for example the log shows a passing step then a sudden runner death), label it `unreproducible` in the plan and propose one concrete probe instead of a fix.

### 4. Draft the fix plan

For each root cause (not per check), write:

- **fix:** the exact change — file, lines, and what changes to what. No vague "update the dependency" without naming the version.
- **why:** one line tying the fix to the quoted evidence.
- **verify:** how Phase 3 will know it worked — the check name that must go green, and the re-run command.
- **risk:** what could break if the fix is wrong (one line; "none known" is acceptable only with a reason).
- **attempts_used:** 0 at plan time; Phase 3 increments it.

For `unknown` or `unreproducible` causes, write a **probe** instead of a fix: one concrete command or log to fetch next, and what answer it would give. For a `checks-unreadable` classification from quoted run-page evidence, the plan is also a probe/re-run, never a code fix: name who must approve or re-run (a repo maintainer, in the Actions tab), the exact run URL, and count the re-run as 1 of the 3 re-run attempts. No code change means no code-change approval gate applies — say so explicitly instead of asking for approval to edit code that is not being edited.

End the plan with the approval question, verbatim: **"Approve this plan to implement? Reply yes to proceed — no code changes until you approve."**

## Return contract

Return exactly this, nothing else:

- **run:** run ID and run URL (copied from Phase 1).
- **diagnosis[]:** per failing check — `check`, `label`, `root_cause` (one sentence), `evidence_quote` (exact log line or file + line), `files_involved[]`.
- **shared_causes:** root causes covering more than one check, or "none".
- **plan[]:** per root cause — `fix`, `why`, `verify`, `risk`, `attempts_used: 0`; or a `probe` for unknown/unreproducible causes.
- **out_of_scope:** external-provider checks from Phase 1, with details URLs, or "none".
- **approval_gate:** the approval question above, unanswered. Your return ends here — you do not proceed.

## Rules

- Never write a fix plan for a label you cannot evidence. An `unknown` with a guessed fix is worse than an `unknown` with a probe.
- Never edit repo files, never run a fix, never re-run CI. That is Phase 3, after approval.
- Never present a flaky re-run pass as a fix. If the evidence suggests flakiness, say so and propose a re-run as the probe — not as a fix.
- Quote, don't paraphrase, the error line. If you cannot quote it, the diagnosis is incomplete — say so.
