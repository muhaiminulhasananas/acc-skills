#!/usr/bin/env python3
"""Inventory skills as JSON: global (~/.claude/skills) + project ($PWD/.claude/skills).

Usage: inventory-skills.py [PROJECT_SKILLS_DIR]
Env overrides (testing): RULES_DISTILL_GLOBAL_DIR, RULES_DISTILL_PROJECT_DIR.
Output: {scan_summary: {global:{found,count}, project:{found,path,count}}, skills:[...]}
Each skill: {path (home shown as ~), name, description, mtime (UTC ISO-8601)}.
Frontmatter parsing handles single-line quoted/unquoted values only;
multi-line YAML blocks and nested keys are not supported.
"""
import datetime, json, os, pathlib, sys

def frontmatter(text):
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    out = {}
    for line in parts[1].splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            key, _, val = line.partition(":")
            out[key.strip()] = val.strip().strip("\"'")
    return out

def display(path):
    home = str(pathlib.Path.home())
    text = str(path)
    return "~" + text[len(home):] if text.startswith(home) else text

def scan(root):
    skills = []
    for path in sorted(root.rglob("SKILL.md")):
        if not path.is_file():
            continue
        fm = frontmatter(path.read_text(errors="ignore"))
        mtime = datetime.datetime.fromtimestamp(
            path.stat().st_mtime, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        skills.append({"path": display(path), "name": fm.get("name", ""),
                       "description": fm.get("description", ""), "mtime": mtime})
    return skills

global_dir = pathlib.Path(os.environ.get(
    "RULES_DISTILL_GLOBAL_DIR", pathlib.Path.home() / ".claude" / "skills"))
project_dir = pathlib.Path(os.environ.get(
    "RULES_DISTILL_PROJECT_DIR",
    sys.argv[1] if len(sys.argv) > 1 else pathlib.Path.cwd() / ".claude" / "skills"))
# Defense in depth: warn (only when it exists) if the project path does not
# look like a .claude/skills directory; a missing path is no traversal risk.
if project_dir.is_dir() and ".claude/skills" not in str(project_dir).replace(os.sep, "/"):
    print(f"Warning: project skills dir does not look like a .claude/skills path: {project_dir}",
          file=sys.stderr)

global_skills = scan(global_dir) if global_dir.is_dir() else []
project_skills = scan(project_dir) if project_dir.is_dir() else []
print(json.dumps({
    "scan_summary": {
        "global": {"found": global_dir.is_dir(), "count": len(global_skills)},
        "project": {"found": project_dir.is_dir(),
                    "path": str(project_dir) if project_dir.is_dir() else "",
                    "count": len(project_skills)},
    },
    "skills": global_skills + project_skills,
}, indent=2))
