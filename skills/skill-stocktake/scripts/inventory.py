#!/usr/bin/env python3
"""Read-only skill inventory for stocktakes.

Usage:
  inventory.py <skills-root> [more roots...]            -> JSON inventory
  inventory.py <skills-root> --changed-since results.json
      -> JSON list of skill paths new or changed since the saved results
         (results format: {"skills": {"<path>": {"mtime": "<iso8601>"}}})

Trash/archive folders (.trash, archive, archived) are excluded.
Never modifies anything.

Usage counts: if an observations JSONL exists (env
SKILL_STOCKTAKE_OBSERVATIONS, else ~/.claude/observations.jsonl),
Read events per skill path give use_7d/use_30d; when the file is
absent both are null (unmeasured), never 0. Env overrides
SKILL_STOCKTAKE_GLOBAL_DIR / SKILL_STOCKTAKE_PROJECT_DIR exist for
tests only.
"""
import datetime
import json
import pathlib
import re
import os
import signal
import sys

signal.signal(signal.SIGPIPE, signal.SIG_DFL)

EXCLUDED = {".trash", "archive", "archived", ".git"}


def frontmatter_field(text, field):
    if not text.startswith("---\n"):
        return ""
    end = text.find("\n---", 4)
    block = text[4:end] if end != -1 else ""
    m = re.search(rf"^{field}:\s*(.+)$", block, re.M)
    return m.group(1).strip().strip('"').strip("'") if m else ""


def usage_counts():
    obs = os.environ.get("SKILL_STOCKTAKE_OBSERVATIONS") or str(
        pathlib.Path.home() / ".claude" / "observations.jsonl")
    path = pathlib.Path(obs).expanduser()
    if not path.is_file():
        return None
    now = datetime.datetime.now(datetime.timezone.utc)
    counts = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("tool") != "Read" or not isinstance(event.get("path"), str):
            continue
        stamp = event.get("timestamp", "")
        entry = counts.setdefault(event["path"], {"use_7d": 0, "use_30d": 0})
        for days, key in ((7, "use_7d"), (30, "use_30d")):
            cutoff = (now - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
            if stamp >= cutoff:
                entry[key] += 1
    return counts


def scan(roots):
    skills = []
    counts = usage_counts()
    for root in roots:
        root = pathlib.Path(root).expanduser()
        if not root.is_dir():
            print(f"warning: root not found: {root}", file=sys.stderr)
            continue
        for skill_md in sorted(root.rglob("SKILL.md")):
            if any(part in EXCLUDED for part in skill_md.parts):
                continue
            text = skill_md.read_text(encoding="utf-8", errors="replace")
            mtime = datetime.datetime.fromtimestamp(
                skill_md.stat().st_mtime, datetime.timezone.utc)
            skills.append({
                "path": str(skill_md),
                "root": str(root),
                "name": frontmatter_field(text, "name") or skill_md.parent.name,
                "description": frontmatter_field(text, "description"),
                "lines": text.count("\n") + 1,
                "mtime": mtime.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "use_7d": (counts.get(str(skill_md), {}).get("use_7d", 0)
                           if counts is not None else None),
                "use_30d": (counts.get(str(skill_md), {}).get("use_30d", 0)
                            if counts is not None else None),
            })
    return skills


def main(argv):
    changed_since = None
    roots = []
    i = 0
    while i < len(argv):
        if argv[i] == "--changed-since" and i + 1 < len(argv):
            changed_since = argv[i + 1]
            i += 2
        else:
            roots.append(argv[i])
            i += 1
    if not roots:
        print(__doc__)
        return 2
    skills = scan(roots)
    if changed_since:
        saved = json.loads(pathlib.Path(changed_since).read_text(encoding="utf-8"))
        evaluated_at = saved.get("evaluated_at", "")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", evaluated_at or ""):
            print(f"error: invalid or missing evaluated_at: {evaluated_at!r}",
                  file=sys.stderr)
            return 1
        previous = saved.get("skills", {})
        by_path = {entry.get("path", key): entry for key, entry in previous.items()}
        changed = []
        for s in skills:
            cached = by_path.get(s["path"])
            if cached is None:
                changed.append({"path": s["path"], "mtime": s["mtime"], "is_new": True})
            elif cached.get("mtime") is not None:
                if cached["mtime"] != s["mtime"]:
                    changed.append({"path": s["path"], "mtime": s["mtime"],
                                    "is_new": False})
            elif s["mtime"] > evaluated_at:
                changed.append({"path": s["path"], "mtime": s["mtime"],
                                "is_new": False})
        print(json.dumps(changed, indent=2))
    else:
        print(json.dumps({
            "scanned_roots": roots,
            "count": len(skills),
            "skills": skills,
        }, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except BrokenPipeError:
        import os
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        raise SystemExit(0)
