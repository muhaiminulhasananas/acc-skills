#!/usr/bin/env python3
"""Own implementation: audit Markdown docs for broken relative links,
missing anchors, orphan pages and role-contract coverage.
Read-only: reports, never edits. Exit 1 when broken links exist."""
import argparse, json, re, sys
from pathlib import Path

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+)$", re.M)

def slug(heading: str) -> str:
    s = re.sub(r"[`*_]", "", heading.strip().lower())
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    return re.sub(r"\s+", "-", s)

def audit(root: Path) -> dict:
    pages = sorted(root.rglob("*.md"))
    anchors = {}
    for p in pages:
        anchors[p.resolve()] = {slug(h) for h in HEADING_RE.findall(p.read_text(errors="ignore"))}
    broken, linked = [], set()
    for p in pages:
        text = p.read_text(errors="ignore")
        # strip fenced code so example links are not audited
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        for target in LINK_RE.findall(text):
            if re.match(r"^(https?://|mailto:|tel:)", target):
                continue
            path_part, _, anchor = target.partition("#")
            dest = (p.parent / path_part).resolve() if path_part else p.resolve()
            if path_part and not dest.exists():
                broken.append({"page": str(p.relative_to(root)), "target": target, "reason": "missing file"})
                continue
            linked.add(dest)
            if anchor and dest in anchors and anchor not in anchors[dest]:
                broken.append({"page": str(p.relative_to(root)), "target": target, "reason": "missing anchor"})
    orphans = [str(p.relative_to(root)) for p in pages
               if p.resolve() not in linked and p.name.lower() not in ("readme.md", "index.md")]
    return {"pages": len(pages), "broken": broken, "orphans": orphans}

def role_coverage(root: Path, mapping: Path | None) -> dict:
    if not mapping or not mapping.exists():
        return {"mapping": None, "unmapped": []}
    data = json.loads(mapping.read_text())
    mapped = set(data.get("roles", {}).keys()) if isinstance(data, dict) else set()
    unmapped = [str(p.relative_to(root)) for p in sorted(root.rglob("*.md"))
                if str(p.relative_to(root)) not in mapped]
    return {"mapping": str(mapping), "mapped": len(mapped), "unmapped": unmapped}

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--role-map", help="JSON mapping of path -> artifact role")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    root = Path(args.root)
    report = audit(root)
    report["roles"] = role_coverage(root, Path(args.role_map) if args.role_map else None)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"{report['pages']} pages, {len(report['broken'])} broken links, {len(report['orphans'])} orphans")
        for b in report["broken"]:
            print(f"  BROKEN {b['page']} -> {b['target']} ({b['reason']})")
        for o in report["orphans"]:
            print(f"  ORPHAN {o}")
        for u in report["roles"]["unmapped"]:
            print(f"  UNMAPPED ROLE {u}")
    return 1 if report["broken"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
