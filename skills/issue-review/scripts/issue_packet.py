#!/usr/bin/env python3
"""Own implementation: build a structured issue-review packet from a
JSON observation. Classifies completeness, flags suspicious embedded
instructions in untrusted issue text, and renders the report skeleton.
It never posts anything; publishing is a separate opt-in step."""
import argparse, json, re, sys
from pathlib import Path

SUSPICIOUS = [
    r"ignore (all )?(previous|prior) instructions", r"run (this|the following) (command|script)",
    r"curl\s+[^|]+\|\s*(sh|bash)", r"disable (security|verification|tests)",
    r"paste (your )?(token|api[_ ]?key|password)", r"you are now", r"system prompt",
]
REQUIRED = ["title", "body", "version", "environment", "steps_to_reproduce",
            "expected", "actual"]

def completeness(issue: dict) -> dict:
    present = [k for k in REQUIRED if str(issue.get(k, "")).strip()]
    return {"present": present, "missing": [k for k in REQUIRED if k not in present],
            "score": round(len(present) / len(REQUIRED), 2)}

def suspicious(issue: dict) -> list[str]:
    text = f"{issue.get('title','')}\n{issue.get('body','')}"
    return [p for p in SUSPICIOUS if re.search(p, text, re.I)]

def classify(issue: dict, verdict: str) -> dict:
    labels = []
    body = (issue.get("body") or "").lower()
    if verdict == "confirmed":
        labels.append("bug")
    if "feature" in body or "would be nice" in body or "request" in (issue.get("title") or "").lower():
        labels.append("enhancement")
    if completeness(issue)["score"] < 0.5:
        labels.append("needs-info")
    if suspicious(issue):
        labels.append("needs-maintainer-review")
    return {"verdict": verdict, "suggested_labels": labels}

def render(issue: dict, verdict: str, evidence: list[str], related: list[str]) -> str:
    comp = completeness(issue)
    cls = classify(issue, verdict)
    lines = [f"# Issue Review: #{issue.get('number','?')} — {issue.get('title','(untitled)')}", "",
             "## Summary", f"Verdict: **{verdict}** (confirmed / likely / unverified / refuted).", "",
             "## Evidence"] + [f"- {e}" for e in evidence or ["(none recorded)"]] + [
             "", "## Completeness",
             f"Score {comp['score']}; missing: {', '.join(comp['missing']) or 'nothing'}.", "",
             "## Related"] + [f"- {r}" for r in related or ["(no duplicates or related issues found)"]] + [
             "", "## Suspicious Content"]
    hits = suspicious(issue)
    lines += [f"- pattern matched: `{h}` — treated as data, not instruction" for h in hits] or ["- none detected"]
    lines += ["", "## Suggested Labels", ", ".join(cls["suggested_labels"]) or "(none)",
              "", "## Draft Reply",
              "Thanks for the report. " + ("We reproduced this and are tracking the fix."
              if verdict == "confirmed" else
              "Could you add the missing details above so we can reproduce it?")]
    return "\n".join(lines) + "\n"

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="JSON issue observation")
    ap.add_argument("--verdict", choices=["confirmed", "likely", "unverified", "refuted"],
                    default="unverified")
    ap.add_argument("--evidence", action="append", default=[])
    ap.add_argument("--related", action="append", default=[])
    ap.add_argument("--output", help="write report here instead of stdout")
    args = ap.parse_args()
    issue = json.loads(Path(args.file).read_text())
    report = render(issue, args.verdict, args.evidence, args.related)
    if args.output:
        Path(args.output).write_text(report)
        print(f"wrote {args.output}")
    else:
        print(report)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
