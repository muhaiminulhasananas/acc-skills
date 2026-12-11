#!/usr/bin/env python3
"""SARIF 2.1.0 parser for the static-analysis skill — standard library only.

No uv, no pysarif, no sarif-tools: none of those are installed in this VM,
and the skill must work with what is actually present (python3 3.12).

Implements the severity-resolution rule from SARIF 2.1.0 section 3.27.10:
  1. kind other than "fail" -> "none"
  2. result.level when present
  3. the matched rule's defaultConfiguration.level (via ruleIndex, else
     matching ruleId against the run's rules)
  4. "warning", the SARIF default

CodeQL omits level on every result and records severity on the rule; reading
result.level alone scores a CodeQL error run as clean. pysarif has the same
trap (it fills a missing level with "warning"). This resolver is the only
severity source the triage phase may use.

Dedup key: (rule_id, full normalized path, start_line, message hash).
Basename-only dedup is forbidden: the same rule at the same line in
auth/login.py and admin/login.py is two findings.

Usage:
  sarif_parse.py summarize <sarif...> --out report.json
  sarif_parse.py merge <raw_dir> <merged.sarif> [--scans scans.json]
  sarif_parse.py diff <baseline.sarif> <current.sarif>
"""

import hashlib
import json
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

LEVEL_ORDER = {"error": 0, "warning": 1, "note": 2, "none": 3}


def normalize_path(uri, base=None):
    """Strip file:// scheme, percent-decode, resolve against base, normalize."""
    if not uri:
        return ""
    parsed = urlparse(uri)
    path = parsed.path if parsed.scheme == "file" else uri
    path = unquote(path)
    path = path.replace("\\", "/")
    if base and not Path(path).is_absolute():
        path = str(Path(base) / path)
    # Normalize .. and . without touching the filesystem.
    parts = []
    for part in Path(path).parts:
        if part == "..":
            if parts and parts[-1] != "..":
                parts.pop()
        elif part != ".":
            parts.append(part)
    return "/".join(parts)


def resolve_level(result, run):
    """Severity of one SARIF result, per SARIF 2.1.0 section 3.27.10."""
    if result.get("kind", "fail") != "fail":
        return "none"
    if result.get("level"):
        return result["level"]
    rules = run.get("tool", {}).get("driver", {}).get("rules", [])
    rule = {}
    index = result.get("ruleIndex")
    if isinstance(index, int) and 0 <= index < len(rules):
        rule = rules[index]
    else:
        rule = next(
            (r for r in rules if r.get("id") == result.get("ruleId")), {}
        )
    return rule.get("defaultConfiguration", {}).get("level") or "warning"


def extract_findings(sarif, base=None, source=None):
    """Return a list of finding dicts with severity already resolved."""
    findings = []
    for run in sarif.get("runs", []):
        tool = run.get("tool", {}).get("driver", {}).get("name", "unknown")
        for result in run.get("results", []):
            locations = result.get("locations") or []
            phys = (locations[0].get("physicalLocation") or {}) if locations else {}
            artifact = phys.get("artifactLocation") or {}
            region = phys.get("region") or {}
            message = (result.get("message") or {}).get("text", "")
            findings.append(
                {
                    "tool": tool,
                    "source": source or "",
                    "rule_id": result.get("ruleId", ""),
                    "level": resolve_level(result, run),
                    "message": message,
                    "file": normalize_path(artifact.get("uri", ""), base),
                    "line": region.get("startLine"),
                    "column": region.get("startColumn"),
                    "kind": result.get("kind", "fail"),
                    "fingerprint": fingerprint(result, phys, message),
                }
            )
    return findings


def fingerprint(result, phys, message):
    """Stable identity for a finding: rule + full path + line + message hash."""
    artifact = phys.get("artifactLocation") or {}
    region = phys.get("region") or {}
    # Prefer a tool-supplied fingerprint when present; it is the most stable.
    supplied = (result.get("partialFingerprints") or {}).get(
        "primaryLocationLineHash"
    ) or (result.get("fingerprints") or {}).get("primaryLocationLineHash")
    if supplied:
        return f"supplied:{supplied}"
    key = "|".join(
        [
            result.get("ruleId", ""),
            normalize_path(artifact.get("uri", "")),
            str(region.get("startLine", "")),
            hashlib.sha256(message.encode("utf-8", "replace")).hexdigest()[:16],
        ]
    )
    return hashlib.sha256(key.encode("utf-8", "replace")).hexdigest()[:24]


def deduplicate(findings):
    seen = {}
    for f in findings:
        seen.setdefault(f["fingerprint"], f)
    return list(seen.values())


def sort_by_severity(findings):
    return sorted(
        findings,
        key=lambda f: (
            LEVEL_ORDER.get(f["level"], 9),
            f["rule_id"],
            f["file"],
            f["line"] or 0,
        ),
    )


def load_sarif(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if "runs" not in data:
        raise ValueError(f"{path}: not a SARIF file (no 'runs' array)")
    return data


def cmd_summarize(paths, out_path):
    findings = []
    for p in paths:
        if not Path(p).exists():
            print(f"WARN: {p} does not exist, skipped", file=sys.stderr)
            continue
        findings.extend(extract_findings(load_sarif(p), source=p))
    findings = sort_by_severity(deduplicate(findings))
    counts = {lvl: 0 for lvl in LEVEL_ORDER}
    by_tool, by_rule = {}, {}
    for f in findings:
        counts[f["level"]] = counts.get(f["level"], 0) + 1
        by_tool.setdefault(f["tool"], {}).setdefault(f["level"], 0)
        by_tool[f["tool"]][f["level"]] += 1
        by_rule[f["rule_id"]] = by_rule.get(f["rule_id"], 0) + 1
    report = {
        "counts": counts,
        "counts_by_tool": by_tool,
        "counts_by_rule": dict(
            sorted(by_rule.items(), key=lambda kv: -kv[1])
        ),
        "total": len(findings),
        "findings": findings,
    }
    if out_path:
        Path(out_path).write_text(
            json.dumps(report, indent=2), encoding="utf-8"
        )
    print(json.dumps({k: v for k, v in report.items() if k != "findings"}, indent=2))
    return 0


def cmd_merge(raw_dir, merged_path, scans_path=None):
    failed = set()
    if scans_path and Path(scans_path).exists():
        scans = json.loads(Path(scans_path).read_text(encoding="utf-8"))
        failed = {
            f.get("sarif", "")
            for f in scans.get("failed", [])
            if f.get("sarif")
        }
        print(f"Excluding {len(failed)} SARIF file(s) from failed scans: {sorted(failed)}")
    runs = []
    for p in sorted(Path(raw_dir).glob("*.sarif")):
        if str(p) in failed or p.name in failed:
            print(f"Skipping failed scan output: {p}")
            continue
        runs.extend(load_sarif(p).get("runs", []))
    merged = {
        "version": "2.1.0",
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "runs": runs,
    }
    Path(merged_path).parent.mkdir(parents=True, exist_ok=True)
    Path(merged_path).write_text(json.dumps(merged), encoding="utf-8")
    findings = deduplicate(extract_findings(merged))
    print(f"Merged {len(runs)} run(s), {len(findings)} unique finding(s) -> {merged_path}")
    return 0


def cmd_diff(baseline_path, current_path):
    base = {f["fingerprint"]: f for f in deduplicate(extract_findings(load_sarif(baseline_path)))}
    curr = {f["fingerprint"]: f for f in deduplicate(extract_findings(load_sarif(current_path)))}
    fixed = [base[k] for k in base if k not in curr]
    still_open = [base[k] for k in base if k in curr]
    new = [curr[k] for k in curr if k not in base]
    out = {
        "fixed": sort_by_severity(fixed),
        "still_open": sort_by_severity(still_open),
        "new": sort_by_severity(new),
        "counts": {
            "fixed": len(fixed),
            "still_open": len(still_open),
            "new": len(new),
        },
    }
    print(json.dumps(out, indent=2))
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "summarize":
        paths, out = [], None
        i = 2
        while i < len(argv):
            if argv[i] == "--out":
                out = argv[i + 1]
                i += 2
            else:
                paths.append(argv[i])
                i += 1
        return cmd_summarize(paths, out)
    if cmd == "merge":
        scans = None
        args = argv[2:]
        if "--scans" in args:
            idx = args.index("--scans")
            scans = args[idx + 1]
            args = args[:idx] + args[idx + 2:]
        return cmd_merge(args[0], args[1], scans)
    if cmd == "diff":
        return cmd_diff(argv[2], argv[3])
    print(f"Unknown command: {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
