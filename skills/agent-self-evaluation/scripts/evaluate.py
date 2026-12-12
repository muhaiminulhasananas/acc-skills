#!/usr/bin/env python3
"""Heuristic self-evaluation scorer (own implementation).

Scans an agent output for surface signals on five axes and suggests
scores with reasons. This cannot judge correctness; it prompts a closer
human/agent look. See references/evaluation-criteria.md for the real
criteria and references/hook-integration.md for usage.

Usage:
    cat response.md | python3 evaluate.py --task "Add retry logic"
    python3 evaluate.py --task-file task.txt --output-file response.md
    python3 evaluate.py --output-file response.md --json

Exit code: 0 if average >= --min-average (default 3.0), else 1.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field

# Tunable thresholds for the heuristics below.
HEDGE_WORDS = ("should work", "probably", "likely works", "i think",
               "maybe", "presumably", "in theory")
VERIFY_MARKERS = ("test", "passed", "verified", "ran ", "output:",
                  "checked", "confirmed", "pytest", "exit code")
ACTION_MARKERS = ("next step", "run ", "command", "file:", "path",
                  "todo", "action:", "merge", "deploy")
JARGON = ("synergy", "leverage", "paradigm", "holistic", "ecosystem",
          "utilize", "facilitate", "robust solution", "cutting-edge")


@dataclass
class AxisScore:
    axis: str
    score: int
    reasons: list[str] = field(default_factory=list)

    def clamp(self) -> "AxisScore":
        self.score = max(1, min(5, self.score))
        return self


def count_words(text: str) -> int:
    return len(re.findall(r"\S+", text))


def _hits(text: str, phrases: tuple[str, ...]) -> list[str]:
    low = text.lower()
    return [p for p in phrases if p in low]


def check_accuracy(text: str) -> AxisScore:
    score, reasons = 4, []
    hedges = _hits(text, HEDGE_WORDS)
    if hedges:
        score -= 1
        reasons.append(f"hedging language present: {', '.join(hedges[:3])}")
    if _hits(text, VERIFY_MARKERS):
        score += 1
        reasons.append("verification evidence mentioned")
    else:
        score -= 1
        reasons.append("no verification evidence mentioned (tests/checks)")
    if re.search(r"\b(TODO|FIXME|XXX)\b", text):
        score -= 1
        reasons.append("unresolved TODO/FIXME markers in output")
    return AxisScore("accuracy", score, reasons).clamp()


def check_completeness(text: str, task: str | None) -> AxisScore:
    score, reasons = 4, []
    words = count_words(text)
    if words < 40:
        score -= 2
        reasons.append(f"very short output ({words} words) for a task deliverable")
    elif words < 120:
        score -= 1
        reasons.append(f"short output ({words} words); check parts are not missing")
    if task:
        task_terms = {w for w in re.findall(r"[a-z]{4,}", task.lower())}
        missing = [t for t in sorted(task_terms) if t not in text.lower()]
        if task_terms and len(missing) > len(task_terms) / 2:
            score -= 1
            reasons.append(f"many task terms unaddressed: {', '.join(missing[:5])}")
    if re.search(r"(?i)\b(not (done|implemented|included)|deferred|out of scope)\b", text):
        reasons.append("deferrals stated explicitly (good, if justified)")
    return AxisScore("completeness", score, reasons).clamp()


def check_clarity(text: str) -> AxisScore:
    score, reasons = 4, []
    jargon = _hits(text, JARGON)
    if len(jargon) >= 2:
        score -= 1
        reasons.append(f"jargon density: {', '.join(jargon[:4])}")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    long_lines = [ln for ln in lines if len(ln) > 240]
    if lines and len(long_lines) > len(lines) / 3:
        score -= 1
        reasons.append("many very long lines/paragraphs; structure may suffer")
    if count_words(text) > 400 and not re.search(r"^#{1,3} ", text, re.M):
        score -= 1
        reasons.append("long output without headings")
    if re.search(r"(?i)^(summary|result|answer|done)\b", text, re.M):
        score += 1
        reasons.append("leads with a summary/result")
    return AxisScore("clarity", score, reasons).clamp()


def check_actionability(text: str) -> AxisScore:
    score, reasons = 3, []
    if _hits(text, ACTION_MARKERS):
        score += 1
        reasons.append("concrete actions/paths/commands present")
    else:
        reasons.append("no concrete next steps, paths, or commands found")
    if re.search(r"`[^`]{3,}`", text):
        score += 1
        reasons.append("specific artefacts/commands in code formatting")
    if re.search(r"(?i)let me know if|feel free to|hope this helps", text):
        score -= 1
        reasons.append("ends with vague hand-off instead of next step")
    return AxisScore("actionability", score, reasons).clamp()


def check_conciseness(text: str, task: str | None) -> AxisScore:
    score, reasons = 4, []
    words = count_words(text)
    task_words = count_words(task) if task else 20
    if words > max(1500, task_words * 60):
        score -= 2
        reasons.append(f"output very long ({words} words) relative to task")
    elif words > max(800, task_words * 30):
        score -= 1
        reasons.append(f"output long ({words} words); check for repetition")
    sentences = [s.strip().lower() for s in re.split(r"[.!?]\s+", text) if len(s) > 30]
    if len(sentences) != len(set(sentences)):
        score -= 1
        reasons.append("repeated sentences detected")
    filler = _hits(text, ("in order to", "due to the fact that",
                           "it is important to note", "as mentioned earlier"))
    if len(filler) >= 2:
        score -= 1
        reasons.append("filler phrases present")
    return AxisScore("conciseness", score, reasons).clamp()


def evaluate(task: str | None, output: str) -> list[AxisScore]:
    return [
        check_accuracy(output),
        check_completeness(output, task),
        check_clarity(output),
        check_actionability(output),
        check_conciseness(output, task),
    ]


def format_report(scores: list[AxisScore]) -> str:
    avg = sum(s.score for s in scores) / len(scores)
    lines = ["Self-evaluation (heuristic — verify against criteria):", ""]
    for s in scores:
        lines.append(f"- {s.axis}: {s.score}/5")
        for r in s.reasons:
            lines.append(f"    - {r}")
    weakest = min(scores, key=lambda s: s.score)
    lines += ["", f"Average: {avg:.1f}/5  Weakest axis: {weakest.axis}"]
    return "\n".join(lines)


def _read(path: str | None, *, required: bool = False) -> str | None:
    if path:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    if required and not sys.stdin.isatty():
        return sys.stdin.read()
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--task", help="task description text")
    parser.add_argument("--task-file", help="file containing the task")
    parser.add_argument("--output-file", help="file containing agent output (default: stdin)")
    parser.add_argument("--min-average", type=float, default=3.0)
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()

    task = args.task or _read(args.task_file)
    output = _read(args.output_file, required=True)
    if not output or not output.strip():
        parser.error("no output text supplied (use --output-file or stdin)")

    scores = evaluate(task, output)
    avg = sum(s.score for s in scores) / len(scores)
    if args.json:
        print(json.dumps({
            "average": round(avg, 2),
            "axes": [{"axis": s.axis, "score": s.score, "reasons": s.reasons}
                     for s in scores],
        }, indent=2))
    else:
        print(format_report(scores))
    return 0 if avg >= args.min_average else 1


if __name__ == "__main__":
    raise SystemExit(main())
