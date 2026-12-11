#!/usr/bin/env python3
"""Proofread a .docx: flag likely mistakes, then print the full text for a
read-through. Heuristics are suspects, not verdicts — a zero-flag run still
requires reading the printed text.

Checks: mojibake, doubled words, space before punctuation, Latin full stop
after Bengali text, Latin digit inside a Bengali number phrase, Bengali runs
missing the complex-script (w:cs) font.

Usage:
    python3 proofread.py document.docx
"""

import re
import sys

MOJIBAKE = ["Ã", "Â", "Ð", "�", "â€"]
DOUBLED_LATIN = re.compile(r"\b([A-Za-z]+)\s+\1\b", re.IGNORECASE)
# Bengali doubled words: match whole words only, so a shared letter across
# two different words (e.g. the final ন of রসায়ন + the first ন of নোট)
# never flags. Lookarounds anchor the match to full Bengali words.
DOUBLED_BENGALI = re.compile(
    r"(?<![\u0980-\u09FF])([\u0980-\u09FF]+)\s+\1(?![\u0980-\u09FF])"
)
SPACE_BEFORE_PUNCT = re.compile(r"\s+[,.;:!?।]")
BENGALI = re.compile(r"[\u0980-\u09FF]")
BENGALI_DIGIT = re.compile(r"[০-৯]")
LATIN_DIGIT = re.compile(r"[0-9]")
LATIN_STOP_AFTER_BENGALI = re.compile(r"[\u0980-\u09FF]\s*\.")
BENGALI_NUMBER_WITH_LATIN_DIGIT = re.compile(r"[০-৯][0-9]|[0-9][০-৯]")


def check_line(text, n, findings):
    for mark in MOJIBAKE:
        if mark in text:
            findings.append((n, f"mojibake '{mark}': {text.strip()[:80]}"))
            break
    for m in DOUBLED_LATIN.finditer(text):
        findings.append((n, f"doubled word '{m.group(0)}': {text.strip()[:80]}"))
    for m in DOUBLED_BENGALI.finditer(text):
        findings.append((n, f"doubled word '{m.group(0)}': {text.strip()[:80]}"))
    if SPACE_BEFORE_PUNCT.search(text):
        findings.append((n, f"space before punctuation: {text.strip()[:80]}"))
    if LATIN_STOP_AFTER_BENGALI.search(text):
        findings.append((n, f"Latin full stop after Bengali text (use ।): {text.strip()[:80]}"))
    if BENGALI_NUMBER_WITH_LATIN_DIGIT.search(text):
        findings.append((n, f"mixed Bengali/Latin digits: {text.strip()[:80]}"))


def extract(doc):
    parts = []
    for p in doc.paragraphs:
        parts.append(p.text)
        for run in p.runs:
            if BENGALI.search(run.text or ""):
                rPr = run._r.find(
                    "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rPr"
                )
                cs_ok = False
                if rPr is not None:
                    rFonts = rPr.find(
                        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts"
                    )
                    if rFonts is not None and rFonts.get(
                        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}cs"
                    ):
                        cs_ok = True
                if not cs_ok:
                    parts.append(f"[FLAG: Bengali run without w:cs font: {run.text[:40]}]")
    for table in doc.tables:
        for row in table.rows:
            parts.append("\t".join(c.text for c in row.cells))
    return "\n".join(parts)


def main():
    if len(sys.argv) != 2:
        print("usage: python3 proofread.py <document.docx>")
        sys.exit(1)
    from docx import Document

    doc = Document(sys.argv[1])
    text = extract(doc)
    findings = []
    for n, line in enumerate(text.splitlines(), 1):
        check_line(line, n, findings)
    seen, unique = set(), []
    for f in findings:
        if f not in seen:
            seen.add(f)
            unique.append(f)
    print("=" * 70)
    print(f"PROOFREAD — {len(unique)} possible issue(s) flagged")
    print("=" * 70)
    if unique:
        for n, msg in unique:
            print(f"  line {n}: {msg}")
    else:
        print("  (no automatic suspects — still READ the text below)")
    print("\n" + "-" * 70)
    print("FULL TEXT (read it for mistakes the heuristics cannot catch):")
    print("-" * 70)
    print(text)


if __name__ == "__main__":
    main()
