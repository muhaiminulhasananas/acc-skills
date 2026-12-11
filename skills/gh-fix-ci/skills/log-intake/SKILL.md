---
name: log-intake
description: "Use when starting a gh-fix-ci run: resolve the repo, PR or run, check gh auth, fetch the failing checks and logs, and save the raw evidence to disk before any diagnosis begins."
---

# Log Intake (gh-fix-ci, Phase 1)

Your job: turn "CI is red" into saved evidence. You do no diagnosis, no classification, and no fixing. You return the failing checks and the logs that prove them, on disk.

## What you receive

The repo (`owner/repo`), and one of: a PR number, a branch name, or a run URL/ID. If none of these is given, stop and ask the orchestrator for one — never guess which repo or run is failing. Exception: when working inside a repo checkout, default to the current branch's PR (`gh pr view --json number`) before asking. The repo input may also be a local path (default `.`) — resolve it to a git root first (`git rev-parse --show-toplevel`).

## Steps

### 1. Check which log path is live

Run `gh auth status` first and record the result verbatim.

- **Authed** → the `gh` path is live. Use it for everything below — starting with the bundled inspector script (step 3), which handles the check fetching, log pulling, and snippet extraction deterministically.
- **Not authed** (expected: checked 2026-11-16, `gh` is installed but no GitHub host is logged in) → the `gh` path is dead. Use the **GitHub connector CLI** for read-only inspection (`/opt/hatch/bin/github call-read-tool`) and record in your return that `gh` needs `gh auth login`, run by the user themselves (repo + workflow scopes are typically required). Never ask for, accept, or paste a token to log it in, and never claim a `gh` command ran when it did not.

Before calling any connector tool, enumerate the live catalog: `/opt/hatch/bin/github list-tools`. Record the total tool count and how many of them are GitHub Actions tools (runs, checks, jobs, logs). Verified 2026-11-16: 47 tools, **zero** Actions tools. Never call a connector tool from memory: `get_pull_request_status` and `get_pull_request` are **not** advertised by the live server — calling either returns "GitHub MCP server does not currently advertise tool `get_pull_request_status`". If any tool call answers that way, quote it verbatim in `intake-notes.md`, record the branch as dead, and do not retry it under another name. The only connector read tools (`call-read-tool` / `mcp.read`) this skill may use are `get_file_contents`, `list_commits`, `list_pull_requests`, `search_code`, and `get_me`. `pull_request_read`, `get_commit`, `list_branches`, and `search_commits` run under `call-tool` / `mcp.write` and need fresh approval per call — do not route a read through them without saying so.

### 2. Resolve the run

- **With `gh`:** `gh pr checks <PR> --repo <owner/repo>` for check status; `gh run list --branch <branch> --repo <owner/repo> --limit 1` for the latest run; `gh run view <run-id> --repo <owner/repo>` for its jobs.
- **With the connector:** there is no connector tool that returns check status, run status, jobs, or logs — do not look for one. What the connector can do is prove whether CI exists and what it runs: `get_file_contents` on `.github/workflows` (directory listing) and on each workflow file, `list_pull_requests` to confirm the PR exists and read its head SHA, `list_commits` to confirm the failing commit. If `.github/workflows` does not exist at HEAD, the outcome is `no-ci` — stop and report it. If workflow files exist but no live path can read their checks, the outcome is `checks-unreadable` — stop after step 4 and report it; do not invent a run ID, a check name, or a conclusion.
- Resolve to exactly one run: the latest run on the named PR/branch. Record its run ID, head SHA, branch, and the URL. If the latest run is still in progress, do not diagnose it — but do not stop the intake either: try the per-job log fallback in step 3, and record any check whose log is still pending as `log_pending`.

### 3. Fetch the failing checks and their logs

- List every check on the resolved run with its conclusion. A check counts as failing when its conclusion is `failure`, `cancelled`, `timed_out`, or `action_required`, its state is `failure`, `error`, `cancelled`, `timed_out`, or `action_required`, or its `gh` bucket is `fail`. Keep only the non-success ones for log fetching; record the green ones as green, with names.
- **With `gh` (preferred): run the bundled inspector first:**
  `python <skill-dir>/scripts/inspect_pr_checks.py --repo <path> --pr <number-or-url> --json --out ~/workspace/ci-runs/<repo>/<run-id>`
  It resolves the PR, fetches the checks, pulls each failing check's run log, and writes `checks.json` (one entry per failing check: name, details URL, run ID, job ID, run metadata, `logSnippet`, `logTail`, status `ok` / `log_pending` / `log_unavailable` / `external`) into the evidence dir. It exits 1 while failures remain, 0 when none — use the exit code, do not re-derive it by hand.
  - **Snippet rule (the script's):** the snippet is a window (default 160 lines max, 30 lines of context) around the LAST failure-marker line (`error`, `fail`, `failed`, `traceback`, `exception`, `assert`, `panic`, `fatal`, `timeout`, `segmentation fault`). If no marker matches, the snippet is the log tail. Save both `logSnippet` and `logTail` — Phase 2 needs both.
  - **Field drift:** if `gh pr checks` rejects a requested field, read the `Available fields:` list from its error and retry with the available subset (primary: `name,state,conclusion,detailsUrl,startedAt,completedAt`; fallback: `name,state,bucket,link,startedAt,completedAt,workflow`). The script does this automatically; do the same by hand if you run `gh` directly.
  - **Run/job IDs:** extract them from the check's details URL — run ID from `/actions/runs/<id>` (or `/runs/<id>`), job ID from `/runs/<id>/job/<job-id>` (or `/job/<job-id>`). No run ID in the URL means an external-provider check (see below).
  - **Run metadata:** `gh run view <run-id> --json name,workflowName,conclusion,status,url,event,headBranch,headSha`.
  - **Still-in-progress logs:** if `gh run view <run-id> --log` reports the log is "still in progress" / "log will be available when it is complete", do NOT stop the whole intake — fetch the per-job log directly: `gh api "/repos/<owner>/<repo>/actions/jobs/<job_id>/logs"`. If that also says pending, record the check as `log_pending` and move on to the other checks. If the job-log call returns a zip archive (bytes starting `PK`), record `log_unavailable` with reason "job logs returned a zip archive; unable to parse" — never try to unpack it.
- **Manual `gh` fallback (if the script cannot run):** `gh pr checks <PR> --json name,state,conclusion,detailsUrl,startedAt,completedAt,workflow` with the field-drift retry above; per failing check, `gh run view <run-id> --log-failed --repo <owner/repo>` — failing logs only, never the whole log. Cap what you read: the first failing section of each failing job, max 200 lines around the first failure per job.
- **With the connector:** fetch the workflow files (`get_file_contents` on `.github/workflows/<file>.yml`) so Phase 2 can see what the job actually runs — that is all the connector can fetch about a run. Check status, run status, jobs, and log text are all unavailable on this path: the live catalog has zero Actions tools, so there is no tool to call for them. Record that as the `checks-unreadable` outcome (or `no-ci` if no workflow files exist), with the `list-tools` count as evidence — do not invent log lines, check names, or conclusions.
- **External provider check:** if a failing check's details URL points outside `github.com` (for example Buildkite), mark it `external-out-of-scope`, record name + details URL, and fetch nothing further for it.

### 4. Save the evidence to disk

Write everything under `~/workspace/ci-runs/<repo>/<run-id>/`:

- `checks.json` — run ID, head SHA, branch, run URL, every check with name, conclusion, and details URL. On the `gh` path this is the script's `--out` output (per-check `logSnippet`, `logTail`, run/job IDs, and status); on the connector path, write the equivalent by hand. On a `checks-unreadable` or `no-ci` outcome there is no run to record: `checks.json` holds the outcome, the `list-tools` count (47 tools, 0 Actions tools, verified 2026-11-16), the workflow files found (or "none"), and the head SHA instead.
- `logs/<job-name>.log` — the fetched failing log excerpt per failing job (gh path only; the script's `logSnippet` + `logTail` are the same content — do not duplicate them, reference the `checks.json` entry instead).
- `workflow/<file>.yml` — the workflow file at the failing commit (both paths).
- `intake-notes.md` — which path was live (`gh` vs connector), what was unavailable, and anything still in progress.

## Return contract

Return exactly this, nothing else:

- **outcome:** one of `intake-complete` / `no-ci` / `checks-unreadable` / `external-only`.
- **run:** run ID, head SHA, branch, run URL — or "none" with the reason on a `no-ci` / `checks-unreadable` outcome.
- **tool_path:** `gh` or `connector`, with the `gh auth status` result quoted.
- **failing_checks[]:** each with `name`, `conclusion`, `details_url`, `log_file` (or `log_unavailable` with the reason), plus `status` (`ok` / `log_pending` / `log_unavailable` / `external`) and `run_id` / `job_id` when known.
- **passing_checks[]:** names only.
- **external_out_of_scope[]:** name + details URL, or "none".
- **evidence_dir:** the `~/workspace/ci-runs/<repo>/<run-id>/` path.
- **gaps:** what could not be fetched and why (for example "full log text unavailable on connector path").

## Rules

- A log line you did not actually read does not exist. Never paraphrase a log you could not fetch as if you read it.
- Never fetch logs for a run that is still in progress — except the per-job log fallback in step 3, which exists precisely for that case. Never diagnose a run that has not finished; a `log_pending` check is a gap, not a diagnosis.
- Never dump a whole log into chat or into your return — excerpts on disk, summary in the return.
- No diagnosis here. If a failure looks obvious, write the observation in `intake-notes.md` and keep it out of the return's facts.
