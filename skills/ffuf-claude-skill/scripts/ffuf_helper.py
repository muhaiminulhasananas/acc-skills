#!/usr/bin/env python3
"""ffuf helper — local-only utilities for the ffuf-claude-skill.

Three commands, all offline. Nothing here sends a request or reads a
credential; it only works on files the user already has on disk.

  analyze    triage ffuf JSON results against a baseline (median-based)
  create-req build a req.txt template (placeholders only, never live secrets)
  wordlist   generate a capped numeric wordlist for ID fuzzing (own apps only)

Usage:
  python3 ffuf_helper.py analyze results.json [--baseline-size N] [--baseline-status 404]
  python3 ffuf_helper.py analyze results.json --summary-out summary.json
  python3 ffuf_helper.py create-req -o req.txt -m POST -u "https://api.example.com/users"
  python3 ffuf_helper.py wordlist -o ids.txt -s 1 -e 1000 [--padded]
"""

import argparse
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

# URL fragments that make a hit worth a human look, even at baseline size.
INTERESTING_KEYWORDS = (
    "admin", "api", "backup", "config", "dev", "test", "staging",
    "git", "env", "sql", "db", "key", "secret", "password", "token",
    "internal", "private", "debug", "dashboard",
)

# Fragments that, at a non-baseline 200, are Critical until proven otherwise.
CRITICAL_KEYWORDS = (".env", ".git/", ".sql", ".bak", ".backup", ".old", ".swp", "config.")


def _median(values):
    return statistics.median(values) if values else 0


def _severity(row, baseline_size, baseline_status, median_size):
    """Severity of one ffuf result row, judged against the baseline."""
    url = str(row.get("url", "")).lower()
    status = row.get("status")
    size = row.get("length", 0)
    is_baseline = status == baseline_status and size == baseline_size
    if is_baseline:
        return "noise"
    if status == 200 and any(k in url for k in CRITICAL_KEYWORDS):
        return "critical"
    if status == 200 and any(k in url for k in INTERESTING_KEYWORDS):
        return "high"
    if status == 200:
        return "medium"
    if status in (301, 302, 307, 401, 403) and size != baseline_size:
        return "medium" if any(k in url for k in INTERESTING_KEYWORDS) else "low"
    if size and median_size and abs(size - median_size) > median_size:
        return "low"
    return "low"


def analyze_results(json_file, baseline_size=None, baseline_status=404,
                    summary_out=None):
    path = Path(json_file)
    if not path.exists():
        print(f"[!] File not found: {json_file}", file=sys.stderr)
        return 1
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        print(f"[!] Not valid JSON: {exc}", file=sys.stderr)
        return 1

    results = data.get("results", []) if isinstance(data, dict) else []
    if not results:
        print("No results found in JSON file")
        return 0

    sizes = [r.get("length", 0) for r in results if isinstance(r.get("length"), int)]
    median_size = _median(sizes)
    if baseline_size is None:
        # Best guess at the baseline: the most common response size.
        baseline_size = Counter(sizes).most_common(1)[0][0] if sizes else 0

    severities = Counter()
    findings = []
    for row in results:
        sev = _severity(row, baseline_size, baseline_status, median_size)
        severities[sev] += 1
        if sev != "noise":
            findings.append({
                "url": row.get("url"),
                "status": row.get("status"),
                "size": row.get("length"),
                "duration_ms": row.get("duration"),
                "severity": sev,
                "input": (row.get("input") or {}).get("FUZZ"),
            })

    # Slow responses: duration above 2x the median, where duration exists.
    durations = [r["duration"] for r in results
                 if isinstance(r.get("duration"), (int, float))]
    slow = []
    if durations:
        median_dur = _median(durations)
        slow = [r for r in results
                if isinstance(r.get("duration"), (int, float))
                and r["duration"] > median_dur * 2]

    status_dist = Counter(r.get("status") for r in results)

    print("=== FFUF Results Analysis ===")
    print(f"Total results: {len(results)}")
    print(f"Baseline assumed: status {baseline_status}, size {baseline_size} bytes "
          f"(pass --baseline-size to override)")
    print(f"Response sizes: median {median_size:.0f}, min {min(sizes)}, "
          f"max {max(sizes)} bytes")
    print("\n[+] Status codes:")
    for code, count in sorted(status_dist.items(), key=lambda kv: str(kv[0])):
        print(f"    {code}: {count}")
    print("\n[+] Severity counts (vs baseline):")
    for sev in ("critical", "high", "medium", "low", "noise"):
        print(f"    {sev}: {severities.get(sev, 0)}")
    print("\n[+] Findings (non-noise, highest severity first):")
    rank = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    for f in sorted(findings, key=lambda x: rank[x["severity"]])[:20]:
        print(f"    [{f['severity']}] {f['status']} {f['url']} "
              f"({f['size']} bytes)")
    if slow:
        print(f"\n[+] Slow responses (>2x median duration): {len(slow)}")
        for r in sorted(slow, key=lambda x: x["duration"], reverse=True)[:5]:
            print(f"    {r['status']} {r.get('url')} ({r['duration']}ms)")

    if summary_out:
        summary = {
            "total": len(results),
            "baseline_status": baseline_status,
            "baseline_size": baseline_size,
            "median_size": median_size,
            "status_distribution": {str(k): v for k, v in status_dist.items()},
            "severity_counts": dict(severities),
            "findings": findings,
            "slow_count": len(slow),
        }
        Path(summary_out).write_text(json.dumps(summary, indent=2))
        print(f"\n[+] Summary written to {summary_out}")
    return 0


def create_request_file(output_file, method="GET", url="/", headers=None, body=None):
    """Write a req.txt template. Headers are placeholders the user fills in.

    Never pass a live token here: use the literal string <redacted> and let
    the user replaces it in their own copy.
    """
    if "://" in url:
        _proto, rest = url.split("://", 1)
        host, _, path = rest.partition("/")
        path = "/" + path
    else:
        host, path = "example.com", url if url.startswith("/") else "/" + url
    lines = [f"{method} {path} HTTP/1.1", f"Host: {host}",
             "User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"]
    lines.extend(headers or [])
    lines.append("")
    if body:
        lines.append(body)
    Path(output_file).write_text("\n".join(lines) + "\n")
    print(f"[+] Created request template: {output_file}")
    print("[!] Add the FUZZ keyword where you want to fuzz, and replace any "
          "<redacted> placeholder with your own credential in your copy only.")


def generate_wordlist(output_file, start=1, end=1000, padded=False):
    """Generate a capped numeric wordlist. Cap is 100000; larger ranges refuse."""
    if end - start > 100000:
        print("[!] Range too large (max 100000 entries). Narrow it and retry.",
              file=sys.stderr)
        return 1
    width = len(str(end)) if padded else 0
    with open(output_file, "w") as fh:
        for i in range(start, end + 1):
            fh.write(f"{str(i).zfill(width)}\n" if padded else f"{i}\n")
    print(f"[+] Generated numeric wordlist: {output_file} (range {start}-{end})")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="ffuf helper — analyze results, build req.txt, make wordlists")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("analyze", help="Triage ffuf JSON results")
    p.add_argument("json_file")
    p.add_argument("--baseline-size", type=int, default=None,
                   help="Known 404 response size in bytes (default: most common size)")
    p.add_argument("--baseline-status", type=int, default=404)
    p.add_argument("--summary-out", default=None,
                   help="Also write a machine-readable JSON summary")

    p = sub.add_parser("create-req", help="Create a req.txt template")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("-m", "--method", default="GET")
    p.add_argument("-u", "--url", default="/")
    p.add_argument("-H", "--header", action="append", dest="headers", default=[])
    p.add_argument("-d", "--data", default=None)

    p = sub.add_parser("wordlist", help="Generate a numeric wordlist")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("-s", "--start", type=int, default=1)
    p.add_argument("-e", "--end", type=int, default=1000)
    p.add_argument("--padded", action="store_true",
                   help="Zero-pad to the width of the end value")

    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0
    if args.command == "analyze":
        return analyze_results(args.json_file, args.baseline_size,
                               args.baseline_status, args.summary_out)
    if args.command == "create-req":
        create_request_file(args.output, args.method, args.url,
                            args.headers, args.data)
        return 0
    if args.command == "wordlist":
        return generate_wordlist(args.output, args.start, args.end, args.padded)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
