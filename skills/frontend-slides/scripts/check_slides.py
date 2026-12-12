#!/usr/bin/env python3
"""Own implementation: static checks for a single-file HTML slide deck.
Verifies viewport-fit rules that can be checked without a browser:
viewport-relative sizing, no fixed pixel slide heights, density caps
(words/bullets per slide), keyboard navigation hooks, reduced-motion
support, and alt text. Browser overflow checks remain manual."""
import argparse, json, re, sys
from pathlib import Path

def check(html: str, max_words: int = 90, max_bullets: int = 6) -> dict:
    issues, warnings = [], []
    if "100vh" not in html and "100dvh" not in html and "100svh" not in html:
        issues.append("no viewport-height sizing (100vh/100dvh) found for slides")
    if re.search(r"\.slide[^{]*\{[^}]*height:\s*\d+px", html):
        issues.append("slide height fixed in px; use viewport units with min/max clamps")
    if "prefers-reduced-motion" not in html:
        warnings.append("no prefers-reduced-motion handling")
    if not re.search(r"ArrowRight|ArrowLeft|keydown", html):
        warnings.append("no keyboard navigation handler detected")
    if re.search(r"<img(?![^>]*\balt=)", html):
        issues.append("image without alt attribute")
    slides = re.split(r'class="[^"]*\bslide\b', html)[1:]
    stats = []
    for i, slide in enumerate(slides, 1):
        text = re.sub(r"<[^>]+>", " ", slide)
        words = len(text.split())
        bullets = slide.count("<li")
        stats.append({"slide": i, "words": words, "bullets": bullets})
        if words > max_words:
            issues.append(f"slide {i}: {words} words exceeds density cap {max_words}")
        if bullets > max_bullets:
            issues.append(f"slide {i}: {bullets} bullets exceeds cap {max_bullets}")
    if re.search(r"font-size:\s*(?:[0-9]|1[0-3])px", html):
        warnings.append("very small fixed font-size present; check legibility at smallest viewport")
    if "overflow: hidden" not in html and "overflow:hidden" not in html:
        warnings.append("slides do not clip overflow; verify nothing scrolls inside a slide")
    return {"slides": len(slides), "stats": stats, "issues": issues, "warnings": warnings}

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--max-words", type=int, default=90)
    ap.add_argument("--max-bullets", type=int, default=6)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    html = Path(args.file).read_text(errors="ignore")
    report = check(html, args.max_words, args.max_bullets)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"{report['slides']} slides")
        for s in report["stats"]:
            print(f"  slide {s['slide']}: {s['words']} words, {s['bullets']} bullets")
        for i in report["issues"]:
            print(f"  ISSUE {i}")
        for w in report["warnings"]:
            print(f"  WARN {w}")
    return 1 if report["issues"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
