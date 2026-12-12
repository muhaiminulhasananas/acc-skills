#!/usr/bin/env python3
"""Portability lint for agent skills.

Checks, per skill folder (or every skill under a tree):
  - SKILL.md exists with parseable frontmatter; name matches the folder
  - frontmatter keys stay within a portable set
  - no host-specific substitution tokens inside executable code fences
  - files referenced as scripts/... or references/... actually exist
  - line-count sanity warning

Usage: host_compat.py <skill-dir|skills-tree> [--strict]
Exit 1 on errors (or on warnings too, with --strict).
"""
import pathlib
import re
import sys

PORTABLE_KEYS = {"name", "description", "license", "metadata", "allowed-tools"}
HOST_TOKENS = [
    "${CLAUDE_SESSION_ID}", "${CLAUDE_SKILL_DIR}", "${CLAUDE_PLUGIN_ROOT}",
    "${CLAUDE_PROJECT_DIR}", "$ARGUMENTS",
]
EXEC_FENCES = {"bash", "sh", "zsh", "shell"}
REF_RE = re.compile(r"(?:scripts|references)/[\w./-]+\.\w+")


def parse_frontmatter(text):
    if not text.startswith("---\n"):
        return None, "missing frontmatter"
    end = text.find("\n---", 4)
    if end == -1:
        return None, "unterminated frontmatter"
    fields = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if m:
            fields[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return fields, None


def lint_skill(folder):
    errors, warnings = [], []
    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        return [f"{folder}: no SKILL.md"], warnings
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    fields, problem = parse_frontmatter(text)
    if problem:
        errors.append(f"{skill_md}: {problem}")
        fields = {}
    name = fields.get("name", "")
    if name != folder.name:
        errors.append(f"{skill_md}: name '{name}' != folder '{folder.name}'")
    if not fields.get("description"):
        errors.append(f"{skill_md}: missing description")
    for key in fields:
        if key not in PORTABLE_KEYS:
            errors.append(
                f"{skill_md}: frontmatter key '{key}' not in portable set "
                f"{sorted(PORTABLE_KEYS)}")
    # Host tokens inside executable fences
    in_fence, fence_lang, fence_start = False, "", 0
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            if in_fence:
                in_fence = False
            else:
                in_fence, fence_lang, fence_start = True, stripped[3:].strip(), lineno
            continue
        if in_fence and fence_lang in EXEC_FENCES:
            for token in HOST_TOKENS:
                if token in line:
                    errors.append(
                        f"{skill_md}:{lineno}: {token} inside {fence_lang} "
                        f"fence (opened line {fence_start})")
            if re.search(r"\$\{?\d", line):
                warnings.append(
                    f"{skill_md}:{lineno}: positional parameter in executable "
                    "fence; verify host semantics")
    for ref in sorted(set(REF_RE.findall(text))):
        if not (folder / ref).exists():
            errors.append(f"{skill_md}: referenced file missing: {ref}")
    lines = text.count("\n") + 1
    if lines > 500:
        warnings.append(f"{skill_md}: {lines} lines; consider splitting references out")
    return errors, warnings


def main(argv):
    strict = "--strict" in argv
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    root = pathlib.Path(args[0])
    if (root / "SKILL.md").is_file():
        folders = [root]
    elif root.is_dir():
        folders = sorted(p for p in root.iterdir() if p.is_dir())
    else:
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    all_errors, all_warnings = [], []
    for folder in folders:
        e, w = lint_skill(folder)
        all_errors += e
        all_warnings += w
    for e in all_errors:
        print(f"ERROR {e}")
    for w in all_warnings:
        print(f"WARN  {w}")
    print(f"{len(folders)} skill(s), {len(all_errors)} error(s), "
          f"{len(all_warnings)} warning(s)")
    if all_errors or (strict and all_warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
