#!/usr/bin/env python3
"""Structural check for a contribution review packet.

Verifies required sections exist and no <placeholder> remains.
This proves completeness of form only -- never that claims are true.
Usage: check_packet.py <packet.md>   Exit 0 ok, 1 problems.
"""
import re
import sys

REQUIRED = ["## Scope", "## Surfaces checked", "## Evidence",
            "## Security review", "## Risks", "## Proposed commit"]


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    text = open(sys.argv[1], encoding="utf-8").read()
    problems = [f"missing section: {s}" for s in REQUIRED if s not in text]
    problems += [f"unfilled placeholder: {p}"
                 for p in re.findall(r"<[^>\n]{1,60}>", text)]
    if "ready for review" not in text.lower():
        problems.append("status line missing (packet must not claim approval)")
    for p in problems:
        print(p)
    print("packet structurally complete" if not problems
          else f"{len(problems)} problem(s)")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
