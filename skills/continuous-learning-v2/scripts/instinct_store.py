#!/usr/bin/env python3
"""Own implementation: atomic instinct store with confidence + scoping.

Store layout (plain files, inspectable):
  <root>/projects.json                 registry: id -> {name, path}
  <root>/instincts/personal/*.json     global instincts
  <root>/projects/<id>/instincts/personal/*.json
  <root>/projects/<id>/observations.jsonl
Confidence moves toward 0.9 on confirmation and toward 0.3 on
contradiction; explicit user statements start at 0.85. Promotion to
global requires evidence in >=2 projects or an explicit flag.
"""
import argparse, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path

SECRET_RE = re.compile(r"(api[_-]?key|token|secret|password|passwd|bearer)\s*[:=]\s*\S+", re.I)

def data_root() -> Path:
    env = os.environ.get("CLV2_HOMUNCULUS_DIR")
    if env and os.path.isabs(env):
        return Path(env)
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg) if xdg else Path.home() / ".local" / "share"
    return base / "ecc-homunculus"

def project_id(cwd: Path) -> tuple[str, str]:
    """Priority: CLAUDE_PROJECT_DIR, git remote URL, repo toplevel, global."""
    override = os.environ.get("CLAUDE_PROJECT_DIR")
    if override:
        return hashlib.sha256(str(Path(override).resolve()).encode()).hexdigest()[:12], Path(override).name
    def git(*args):
        try:
            r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=5)
            return r.stdout.strip() if r.returncode == 0 else ""
        except Exception:
            return ""
    remote = git("remote", "get-url", "origin")
    if remote:
        name = re.sub(r"\.git$", "", remote.rstrip("/").split("/")[-1].split(":")[-1])
        return hashlib.sha256(remote.encode()).hexdigest()[:12], name
    top = git("rev-parse", "--show-toplevel")
    if top:
        return hashlib.sha256(top.encode()).hexdigest()[:12], Path(top).name
    return "global", "global"

def redact(text: str) -> str:
    return SECRET_RE.sub(r"\1=[redacted]", text)

def instinct_dir(root: Path, pid: str, scope: str) -> Path:
    if scope == "global" or pid == "global":
        return root / "instincts" / "personal"
    return root / "projects" / pid / "instincts" / "personal"

def load_all(root: Path, pid: str) -> list[dict]:
    out, seen_paths = [], set()
    for scope in ("project", "global"):
        d = instinct_dir(root, pid, scope)
        if d.is_dir():
            for f in sorted(d.glob("*.json")):
                if str(f) in seen_paths:
                    continue
                seen_paths.add(str(f))
                try:
                    item = json.loads(f.read_text())
                    item["_path"] = str(f)
                    out.append(item)
                except (ValueError, OSError):
                    continue
    return out

def save(item: dict) -> None:
    path = Path(item.pop("_path"))
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(item, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)

def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:64] or "instinct"

def cmd_observe(args) -> int:
    root = data_root(); pid, name = project_id(Path.cwd())
    log = root / "projects" / pid / "observations.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    record = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "project_id": pid, "project_name": name,
              "kind": args.kind, "text": redact(args.text)[:2000]}
    with log.open("a") as fh:
        fh.write(json.dumps(record) + "\n")
    print(f"observed ({pid})")
    return 0

def cmd_add(args) -> int:
    root = data_root(); pid, name = project_id(Path.cwd())
    iid = slug(args.id or args.action)
    item = {"id": iid, "trigger": args.trigger, "action": args.action,
            "confidence": 0.85 if args.explicit else 0.5,
            "domain": args.domain, "scope": args.scope,
            "project_id": pid, "project_name": name,
            "evidence": [redact(e) for e in args.evidence],
            "evidence_count": len(args.evidence),
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    item["_path"] = str(instinct_dir(root, pid, args.scope) / f"{iid}.json")
    save(item); print(iid); return 0

def adjust(args, delta: float) -> int:
    root = data_root(); pid, _ = project_id(Path.cwd())
    for item in load_all(root, pid):
        if item["id"] == args.id:
            c = item.get("confidence", 0.5)
            # move toward bound, diminishing returns
            item["confidence"] = round(min(0.9, max(0.3, c + delta * (0.9 - c if delta > 0 else c - 0.3))), 3)
            item["evidence_count"] = item.get("evidence_count", 0) + 1
            if args.evidence:
                item.setdefault("evidence", []).append(redact(args.evidence))
            save(item); print(item["confidence"]); return 0
    print("not found", file=sys.stderr); return 2

def cmd_status(args) -> int:
    root = data_root(); pid, name = project_id(Path.cwd())
    items = load_all(root, pid)
    print(f"project {name} ({pid}) root {root}")
    for it in sorted(items, key=lambda x: -x.get("confidence", 0)):
        print(f"{it['confidence']:.2f} [{it.get('scope','project')}] {it['id']}: {it.get('action','')}")
    print(f"{len(items)} instincts")
    return 0

def cmd_promote(args) -> int:
    root = data_root(); pid, _ = project_id(Path.cwd())
    # count projects containing this id
    holders = []
    proj_root = root / "projects"
    if proj_root.is_dir():
        for p in proj_root.iterdir():
            if (p / "instincts" / "personal" / f"{args.id}.json").exists():
                holders.append(p.name)
    if not args.force and len(set(holders)) < 2:
        print(f"not promoted: evidence in {len(set(holders))} project(s), need 2+ or --force")
        return 1
    for item in load_all(root, pid):
        if item["id"] == args.id:
            src = Path(item["_path"]); item["scope"] = "global"
            item["_path"] = str(instinct_dir(root, pid, "global") / f"{args.id}.json")
            if args.dry_run:
                print(f"would promote {args.id} -> {item['_path']}"); return 0
            save(item)
            if src != Path(instinct_dir(root, pid, "global") / f"{args.id}.json") and src.exists():
                src.unlink()
            print(f"promoted {args.id}"); return 0
    print("not found", file=sys.stderr); return 2

def cmd_export(args) -> int:
    root = data_root(); pid, _ = project_id(Path.cwd())
    items = [{k: v for k, v in it.items() if not k.startswith("_")} for it in load_all(root, pid)]
    Path(args.file).write_text(json.dumps(items, indent=2) + "\n")
    print(f"exported {len(items)}"); return 0

def cmd_import(args) -> int:
    root = data_root(); pid, _ = project_id(Path.cwd())
    items = json.loads(Path(args.file).read_text())
    n = 0
    for it in items:
        if not isinstance(it, dict) or "id" not in it or "action" not in it:
            continue
        it["confidence"] = min(0.9, max(0.3, float(it.get("confidence", 0.5))))
        it["_path"] = str(instinct_dir(root, pid, it.get("scope", "project")) / f"{slug(it['id'])}.json")
        save(it); n += 1
    print(f"imported {n}"); return 0

def cmd_projects(args) -> int:
    root = data_root(); proj = root / "projects"
    if proj.is_dir():
        for p in sorted(proj.iterdir()):
            count = len(list((p / "instincts" / "personal").glob("*.json"))) if (p / "instincts" / "personal").is_dir() else 0
            print(p.name, count)
    return 0

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("observe"); o.add_argument("--kind", default="note"); o.add_argument("text"); o.set_defaults(fn=cmd_observe)
    a = sub.add_parser("add"); a.add_argument("--id"); a.add_argument("--trigger", required=True)
    a.add_argument("--action", required=True); a.add_argument("--domain", default="workflow")
    a.add_argument("--scope", choices=["project", "global"], default="project")
    a.add_argument("--explicit", action="store_true"); a.add_argument("--evidence", action="append", default=[])
    a.set_defaults(fn=cmd_add)
    for name, delta in (("confirm", 0.35), ("contradict", -0.45)):
        p = sub.add_parser(name); p.add_argument("id"); p.add_argument("--evidence")
        p.set_defaults(fn=lambda args, d=delta: adjust(args, d))
    sub.add_parser("status").set_defaults(fn=cmd_status)
    pr = sub.add_parser("promote"); pr.add_argument("id"); pr.add_argument("--force", action="store_true")
    pr.add_argument("--dry-run", action="store_true"); pr.set_defaults(fn=cmd_promote)
    e = sub.add_parser("export"); e.add_argument("file"); e.set_defaults(fn=cmd_export)
    i = sub.add_parser("import"); i.add_argument("file"); i.set_defaults(fn=cmd_import)
    sub.add_parser("projects").set_defaults(fn=cmd_projects)
    args = ap.parse_args()
    return args.fn(args)

if __name__ == "__main__":
    raise SystemExit(main())
