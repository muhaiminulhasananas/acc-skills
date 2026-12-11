#!/usr/bin/env python3
"""Heuristic first pass over a draft agent response.

Flags surface signals that usually cap self-evaluation scores: hedging
without verification, leftover TODOs, missing proof, walls of text, and
vague calls to action. This is a lint for honesty, not a judge — read the
flags, then score with references/scoring-anchors.md.

Usage:
    python3 score_output.py response.txt
    cat response.txt | python3 score_output.py
"""
import re
import sys

CHECKS = [
    ("hedging without verification",
     r"(?i)\b(should work|probably (fine|ok)|i think|i believe|might be)\b",
     "Accuracy cap 4 unless verified elsewhere"),
    ("explicitly untested",
     r"(?i)\b(untested|not tested|haven'?t tested)\b",
     "Accuracy/Completeness cap 3"),
    ("leftover TODO/FIXME",
     r"\b(TODO|FIXME|XXX)\b",
     "Accuracy/Completeness/Actionability cap 3"),
    ("vague delegation to user",
     r"(?i)\byou (should|can|might want to) (test|check|add|update|handle)\b",
     "Actionability cap 3 if no specifics follow"),
    ("meta-commentary filler",
     r"(?i)(let me know if you need anything|hope this helps|feel free to)",
     "Conciseness nit"),
]
PROOF = re.compile(
    r"(?i)(\d+ passed|tests? pass|exit code[:= ]+0|lint.*clean|"
    r"verified (with|against|by)|build succeeded)")


def main() -> int:
    text = (open(sys.argv[1], encoding="utf-8").read()
            if len(sys.argv) > 1 else sys.stdin.read())
    words = len(text.split())
    flags = []
    for label, pattern, note in CHECKS:
        hits = re.findall(pattern, text)
        if hits:
            flags.append(f"- {label}: {len(hits)}x  ({note})")
    if not PROOF.search(text):
        flags.append("- no verification cited (test/build/lint output)  "
                     "(Accuracy cap 4)")
    longest = max((len(p.split()) for p in text.split("\n\n")), default=0)
    if longest > 200:
        flags.append(f"- longest paragraph {longest} words  (Clarity cap 3)")
    if words > 600 and "#" not in text:
        flags.append(f"- {words} words, no headings  (Clarity cap 3)")
    print(f"words: {words}   longest paragraph: {longest} words")
    print("\n".join(flags) if flags else "no surface flags — score on merit")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
