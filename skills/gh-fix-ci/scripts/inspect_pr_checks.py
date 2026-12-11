#!/usr/bin/env python3
"""Inspect failing GitHub Actions checks on a PR and extract failure snippets.

Muse-native adaptation of the bundled inspector from the openai/skills
``gh-fix-ci`` skill, rebuilt for the gh-fix-ci skill's Phase 1 (log intake).

What it does
------------
1. Resolves the PR (given number/URL, or the current branch's PR).
2. Fetches the PR checks with ``gh`` and keeps the failing ones.
3. For each failing GitHub Actions check, pulls the run log (falling back
   to the per-job log API while a run is still in progress) and extracts
   a failure snippet: a window around the LAST failure-marker line, plus
   the log tail.
4. Prints human-readable text, or ``--json`` for machine-friendly output
   that Phase 1 can save straight to the evidence dir (``--out`` writes
   a ``checks.json`` alongside it).

Exit codes: 0 = no failing checks; 1 = failing checks remain (or an error).
Requires an authenticated ``gh`` (``repo`` + ``workflow`` scopes). If ``gh``
is not logged in, this script cannot run — the skill's connector path
applies instead; never paste a token to log it in.

Usage:
    python scripts/inspect_pr_checks.py --repo . --pr 123
    python scripts/inspect_pr_checks.py --repo . --pr https://github.com/org/repo/pull/123 --json
    python scripts/inspect_pr_checks.py --repo . --max-lines 200 --context 40 --out ~/workspace/ci-runs/my-repo/<run-id>
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from shutil import which
from typing import Any, Iterable, Sequence

# A check counts as failing when any of these match (conclusion, state,
# or the gh "bucket" field). Kept in sync with the skill's Phase 1 list.
FAILURE_CONCLUSIONS = {"failure", "cancelled", "timed_out", "action_required"}
FAILURE_STATES = {"failure", "error", "cancelled", "timed_out", "action_required"}
FAILURE_BUCKETS = {"fail"}

# Substrings that mark a failure line in a log. The snippet is centred on
# the LAST such line, because the fatal error usually sits near the end
# and earlier matches are often warnings or retried steps.
FAILURE_MARKERS = (
    "error",
    "fail",
    "failed",
    "traceback",
    "exception",
    "assert",
    "panic",
    "fatal",
    "timeout",
    "segmentation fault",
)

DEFAULT_MAX_LINES = 160
DEFAULT_CONTEXT_LINES = 30
PENDING_LOG_MARKERS = (
    "still in progress",
    "log will be available when it is complete",
)

# Fields requested first; if gh rejects one (field drift across gh
# versions), the error's "Available fields:" list drives the retry.
PRIMARY_CHECK_FIELDS = ["name", "state", "conclusion", "detailsUrl", "startedAt", "completedAt"]
FALLBACK_CHECK_FIELDS = ["name", "state", "bucket", "link", "startedAt", "completedAt", "workflow"]
RUN_METADATA_FIELDS = ["conclusion", "status", "workflowName", "name", "event", "headBranch", "headSha", "url"]


class GhResult:
    def __init__(self, returncode: int, stdout: str, stderr: str):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


def run_gh(args: Sequence[str], cwd: Path) -> GhResult:
    process = subprocess.run(["gh", *args], cwd=cwd, text=True, capture_output=True)
    return GhResult(process.returncode, process.stdout, process.stderr)


def run_gh_raw(args: Sequence[str], cwd: Path) -> tuple[int, bytes, str]:
    process = subprocess.run(["gh", *args], cwd=cwd, capture_output=True)
    return process.returncode, process.stdout, process.stderr.decode(errors="replace")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Inspect failing GitHub PR checks, fetch GitHub Actions logs, and extract a failure snippet.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--repo", default=".", help="Path inside the target Git repository.")
    parser.add_argument("--pr", default=None, help="PR number or URL (defaults to current branch PR).")
    parser.add_argument("--max-lines", type=int, default=DEFAULT_MAX_LINES)
    parser.add_argument("--context", type=int, default=DEFAULT_CONTEXT_LINES)
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of text output.")
    parser.add_argument("--out", default=None, help="Directory to write checks.json evidence into (created if needed).")
    parser.add_argument("--self-test", action="store_true", help="Run the pure-function checks (snippet window, failure sets, run/job ID extraction) without gh and exit 0 only if all pass.")
    return parser.parse_args()


def self_test() -> int:
    """Exercise the pure functions without gh. Returns 0 only if all pass."""
    failures: list[str] = []

    def check(name: str, condition: bool, detail: str = "") -> None:
        print(f"{'PASS' if condition else 'FAIL'}  {name}" + (f" — {detail}" if detail and not condition else ""))
        if not condition:
            failures.append(name)

    # 1. Snippet window centres on the LAST failure marker, not the first.
    log_lines = (
        ["starting build", "error: a warning-like early error"]
        + [f"step {i} ok" for i in range(50)]
        + ["fatal: out of memory", "build aborted"]
    )
    log_text = "\n".join(log_lines)
    snippet = extract_failure_snippet(log_text, max_lines=160, context=30)
    check("snippet-centres-on-last-marker", "fatal: out of memory" in snippet, "fatal line missing from snippet")
    check("snippet-within-max-lines", len(snippet.splitlines()) <= 160, f"{len(snippet.splitlines())} lines")
    check("snippet-tail-when-no-marker", extract_failure_snippet("a\nb\nc", max_lines=2, context=1) == "b\nc")

    # 2. Failure sets: conclusion, state, bucket.
    check("is_failing-conclusion-failure", is_failing({"conclusion": "failure"}))
    check("is_failing-conclusion-action_required", is_failing({"conclusion": "action_required"}))
    check("is_failing-conclusion-timed_out", is_failing({"conclusion": "timed_out"}))
    check("is_failing-state-error", is_failing({"state": "error"}))
    check("is_failing-bucket-fail", is_failing({"bucket": "fail"}))
    check("is_failing-success-is-not-failing", not is_failing({"conclusion": "success", "state": "completed"}))
    check("is_failing-empty-is-not-failing", not is_failing({}))

    # 3. Run/job ID extraction from details URLs (incl. the real re-test run).
    check("extract_run_id-actions-runs", extract_run_id("https://github.com/cli/cli/actions/runs/43143968573") == "43143968573")
    check("extract_run_id-runs", extract_run_id("https://github.com/o/r/runs/123") == "123")
    check("extract_run_id-external-is-none", extract_run_id("https://buildkite.com/o/p/builds/1") is None)
    check("extract_job_id-actions-runs-job", extract_job_id("https://github.com/cli/cli/actions/runs/43143968573/job/987654321") == "987654321")
    check("extract_job_id-job", extract_job_id("https://github.com/o/r/job/789") == "789")
    check("extract_job_id-no-job-is-none", extract_job_id("https://github.com/cli/cli/actions/runs/43143968573") is None)

    # 4. Field-drift fallback parsing.
    drift_msg = "error: field 'conclusion' not found\nAvailable fields:\nname\nstate\nbucket\nlink\n"
    check("parse_available_fields", parse_available_fields(drift_msg) == ["name", "state", "bucket", "link"])

    # 5. Tail + last-marker index.
    check("tail_lines", tail_lines("a\nb\nc\nd", 2) == "c\nd")
    check("find_failure_index-last", find_failure_index(["error early", "ok", "fatal late"]) == 2)
    check("find_failure_index-none", find_failure_index(["ok", "done"]) is None)

    if failures:
        print(f"self-test: {len(failures)} check(s) failed: {', '.join(failures)}", file=sys.stderr)
        return 1
    print("self-test: all checks passed.")
    return 0


def main() -> int:
    args = parse_args()
    if args.self_test:
        return self_test()
    repo_root = find_git_root(Path(args.repo))
    if repo_root is None:
        print("Error: not inside a Git repository.", file=sys.stderr)
        return 1
    if not ensure_gh_available(repo_root):
        return 1
    pr_value = resolve_pr(args.pr, repo_root)
    if pr_value is None:
        return 1
    checks = fetch_checks(pr_value, repo_root)
    if checks is None:
        return 1
    failing = [c for c in checks if is_failing(c)]
    if not failing:
        print(f"PR #{pr_value}: no failing checks detected.")
        return 0
    results = [
        analyze_check(c, repo_root, max_lines=max(1, args.max_lines), context=max(1, args.context))
        for c in failing
    ]
    payload = {"pr": pr_value, "results": results}
    if args.out:
        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "checks.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        render_results(pr_value, results)
    return 1


def find_git_root(start: Path) -> Path | None:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], cwd=start, text=True, capture_output=True
    )
    if result.returncode != 0:
        return None
    return Path(result.stdout.strip())


def ensure_gh_available(repo_root: Path) -> bool:
    if which("gh") is None:
        print("Error: gh is not installed or not on PATH.", file=sys.stderr)
        return False
    result = run_gh(["auth", "status"], cwd=repo_root)
    if result.returncode == 0:
        return True
    message = (result.stderr or result.stdout or "").strip()
    print(message or "Error: gh not authenticated.", file=sys.stderr)
    print("Ask the user to run `gh auth login` (repo + workflow scopes) themselves; "
          "the skill's connector path covers read-only inspection meanwhile.", file=sys.stderr)
    return False


def resolve_pr(pr_value: str | None, repo_root: Path) -> str | None:
    if pr_value:
        return pr_value
    result = run_gh(["pr", "view", "--json", "number"], cwd=repo_root)
    if result.returncode != 0:
        message = (result.stderr or result.stdout or "").strip()
        print(message or "Error: unable to resolve PR.", file=sys.stderr)
        return None
    try:
        data = json.loads(result.stdout or "{}")
    except json.JSONDecodeError:
        print("Error: unable to parse PR JSON.", file=sys.stderr)
        return None
    number = data.get("number")
    if not number:
        print("Error: no PR number found for the current branch.", file=sys.stderr)
        return None
    return str(number)


def fetch_checks(pr_value: str, repo_root: Path) -> list[dict[str, Any]] | None:
    result = run_gh(
        ["pr", "checks", pr_value, "--json", ",".join(PRIMARY_CHECK_FIELDS)], cwd=repo_root
    )
    if result.returncode != 0:
        message = "\n".join(filter(None, [result.stderr, result.stdout])).strip()
        available = parse_available_fields(message)
        if available:
            selected = [f for f in FALLBACK_CHECK_FIELDS if f in available]
            if not selected:
                print("Error: no usable fields available for gh pr checks.", file=sys.stderr)
                return None
            result = run_gh(
                ["pr", "checks", pr_value, "--json", ",".join(selected)], cwd=repo_root
            )
            if result.returncode != 0:
                message = (result.stderr or result.stdout or "").strip()
                print(message or "Error: gh pr checks failed.", file=sys.stderr)
                return None
        else:
            print(message or "Error: gh pr checks failed.", file=sys.stderr)
            return None
    try:
        data = json.loads(result.stdout or "[]")
    except json.JSONDecodeError:
        print("Error: unable to parse checks JSON.", file=sys.stderr)
        return None
    if not isinstance(data, list):
        print("Error: unexpected checks JSON shape.", file=sys.stderr)
        return None
    return data


def is_failing(check: dict[str, Any]) -> bool:
    if normalize(check.get("conclusion")) in FAILURE_CONCLUSIONS:
        return True
    if normalize(check.get("state") or check.get("status")) in FAILURE_STATES:
        return True
    return normalize(check.get("bucket")) in FAILURE_BUCKETS


def analyze_check(
    check: dict[str, Any], repo_root: Path, max_lines: int, context: int
) -> dict[str, Any]:
    url = check.get("detailsUrl") or check.get("link") or ""
    run_id = extract_run_id(url)
    job_id = extract_job_id(url)
    base: dict[str, Any] = {
        "name": check.get("name", ""),
        "detailsUrl": url,
        "runId": run_id,
        "jobId": job_id,
    }
    if run_id is None:
        # No GitHub Actions run id in the URL: an external provider's check.
        base["status"] = "external"
        base["note"] = "No GitHub Actions run id detected in detailsUrl."
        return base
    metadata = fetch_run_metadata(run_id, repo_root)
    log_text, log_error, log_status = fetch_check_log(run_id, job_id, repo_root)
    if log_status == "pending":
        base["status"] = "log_pending"
        base["note"] = log_error or "Logs are not available yet."
        if metadata:
            base["run"] = metadata
        return base
    if log_error:
        base["status"] = "log_unavailable"
        base["error"] = log_error
        if metadata:
            base["run"] = metadata
        return base
    base["status"] = "ok"
    base["run"] = metadata or {}
    base["logSnippet"] = extract_failure_snippet(log_text, max_lines=max_lines, context=context)
    base["logTail"] = tail_lines(log_text, max_lines)
    return base


def extract_run_id(url: str) -> str | None:
    if not url:
        return None
    for pattern in (r"/actions/runs/(\d+)", r"/runs/(\d+)"):
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def extract_job_id(url: str) -> str | None:
    if not url:
        return None
    for pattern in (r"/actions/runs/\d+/job/(\d+)", r"/job/(\d+)"):
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def fetch_run_metadata(run_id: str, repo_root: Path) -> dict[str, Any] | None:
    result = run_gh(["run", "view", run_id, "--json", ",".join(RUN_METADATA_FIELDS)], cwd=repo_root)
    if result.returncode != 0:
        return None
    try:
        data = json.loads(result.stdout or "{}")
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def fetch_check_log(
    run_id: str, job_id: str | None, repo_root: Path
) -> tuple[str, str, str]:
    """Returns (log_text, error, status) with status ok/pending/error."""
    log_text, log_error = fetch_run_log(run_id, repo_root)
    if not log_error:
        return log_text, "", "ok"
    if is_log_pending_message(log_error) and job_id:
        job_log, job_error = fetch_job_log(job_id, repo_root)
        if job_log:
            return job_log, "", "ok"
        if job_error and is_log_pending_message(job_error):
            return "", job_error, "pending"
        if job_error:
            return "", job_error, "error"
        return "", log_error, "pending"
    if is_log_pending_message(log_error):
        return "", log_error, "pending"
    return "", log_error, "error"


def fetch_run_log(run_id: str, repo_root: Path) -> tuple[str, str]:
    result = run_gh(["run", "view", run_id, "--log"], cwd=repo_root)
    if result.returncode != 0:
        error = (result.stderr or result.stdout or "").strip()
        return "", error or "gh run view failed"
    return result.stdout, ""


def fetch_job_log(job_id: str, repo_root: Path) -> tuple[str, str]:
    repo_slug = fetch_repo_slug(repo_root)
    if not repo_slug:
        return "", "Error: unable to resolve repository name for job logs."
    endpoint = f"/repos/{repo_slug}/actions/jobs/{job_id}/logs"
    returncode, stdout_bytes, stderr = run_gh_raw(["api", endpoint], cwd=repo_root)
    if returncode != 0:
        message = (stderr or stdout_bytes.decode(errors="replace")).strip()
        return "", message or "gh api job logs failed"
    if stdout_bytes.startswith(b"PK"):
        return "", "Job logs returned a zip archive; unable to parse."
    return stdout_bytes.decode(errors="replace"), ""


def fetch_repo_slug(repo_root: Path) -> str | None:
    result = run_gh(["repo", "view", "--json", "nameWithOwner"], cwd=repo_root)
    if result.returncode != 0:
        return None
    try:
        data = json.loads(result.stdout or "{}")
    except json.JSONDecodeError:
        return None
    name_with_owner = data.get("nameWithOwner")
    return str(name_with_owner) if name_with_owner else None


def normalize(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip().lower()


def parse_available_fields(message: str) -> list[str]:
    if "Available fields:" not in message:
        return []
    fields: list[str] = []
    collecting = False
    for line in message.splitlines():
        if "Available fields:" in line:
            collecting = True
            continue
        if not collecting:
            continue
        field = line.strip()
        if field:
            fields.append(field)
    return fields


def is_log_pending_message(message: str) -> bool:
    lowered = message.lower()
    return any(marker in lowered for marker in PENDING_LOG_MARKERS)


def extract_failure_snippet(log_text: str, max_lines: int, context: int) -> str:
    lines = log_text.splitlines()
    if not lines:
        return ""
    marker_index = find_failure_index(lines)
    if marker_index is None:
        return "\n".join(lines[-max_lines:])
    start = max(0, marker_index - context)
    end = min(len(lines), marker_index + context)
    window = lines[start:end]
    if len(window) > max_lines:
        window = window[-max_lines:]
    return "\n".join(window)


def find_failure_index(lines: Sequence[str]) -> int | None:
    # Scan backwards: the last failure marker is usually the fatal error;
    # earlier matches are often warnings or retried steps.
    for idx in range(len(lines) - 1, -1, -1):
        lowered = lines[idx].lower()
        if any(marker in lowered for marker in FAILURE_MARKERS):
            return idx
    return None


def tail_lines(text: str, max_lines: int) -> str:
    if max_lines <= 0:
        return ""
    return "\n".join(text.splitlines()[-max_lines:])


def render_results(pr_number: str, results: Iterable[dict[str, Any]]) -> None:
    results_list = list(results)
    print(f"PR #{pr_number}: {len(results_list)} failing checks analyzed.")
    for result in results_list:
        print("-" * 60)
        print(f"Check: {result.get('name', '')}")
        if result.get("detailsUrl"):
            print(f"Details: {result['detailsUrl']}")
        if result.get("runId"):
            print(f"Run ID: {result['runId']}")
        if result.get("jobId"):
            print(f"Job ID: {result['jobId']}")
        print(f"Status: {result.get('status', 'unknown')}")
        run_meta = result.get("run", {})
        if run_meta:
            workflow = run_meta.get("workflowName") or run_meta.get("name") or ""
            conclusion = run_meta.get("conclusion") or run_meta.get("status") or ""
            print(f"Workflow: {workflow} ({conclusion})")
            branch = run_meta.get("headBranch", "")
            sha = (run_meta.get("headSha") or "")[:12]
            if branch or sha:
                print(f"Branch/SHA: {branch} {sha}")
            if run_meta.get("url"):
                print(f"Run URL: {run_meta['url']}")
        if result.get("note"):
            print(f"Note: {result['note']}")
        if result.get("error"):
            print(f"Error fetching logs: {result['error']}")
            continue
        snippet = result.get("logSnippet") or ""
        if snippet:
            print("Failure snippet:")
            print(indent_block(snippet, prefix="  "))
        else:
            print("No snippet available.")
    print("-" * 60)


def indent_block(text: str, prefix: str = "  ") -> str:
    return "\n".join(f"{prefix}{line}" for line in text.splitlines())


if __name__ == "__main__":
    raise SystemExit(main())
