---
name: skill-host-compat
description: Check that a skill written for one agent host will load and behave correctly on others — frontmatter fields each host accepts, host-specific variable substitutions in executable code blocks, name and directory agreement, and size or structure limits. Use before publishing a skill, copying it between Claude Code, Codex, Cursor, or similar hosts, or when CI flags a portability failure.
---

# Skill Host Compatibility

A skill is a small program whose interpreter is whichever agent host loads it.
Hosts differ in what frontmatter they parse, which template variables they
substitute, and where they look for skills. A skill that works on the host it
was written for can silently degrade — or fail to load — on another. This
check catches that before users do.

## The three failure classes

### 1. Frontmatter the target host rejects or ignores

Hosts accept different key sets. A conservative portable core is `name` and
`description`; many hosts also accept `license`, `metadata`, and
`allowed-tools`. Keys like `origin`, `version`, or `argument-hint` may be
fine on the authoring host and an error — or silently dropped — elsewhere.
Decide per target: keep the canonical copy rich if your repo's tooling wants
it, but strip non-portable keys from copies shipped to stricter hosts.
`name` must match the folder name everywhere; a mismatch is the single most
common reason a copied skill never triggers.

### 2. Host-specific substitutions in executable blocks

Template tokens such as `${CLAUDE_SKILL_DIR}`, `${CLAUDE_PROJECT_DIR}`,
`${CLAUDE_SESSION_ID}`, or `$ARGUMENTS` are expanded by one host and left as
literal text by others. Inside a bash fence that means commands run against
a directory literally named `${CLAUDE_PROJECT_DIR}`. Rules:

- In portable copies, replace host variables with explicit paths, `$(pwd)`,
  or instructions to resolve the skill's own directory first.
- Prose mentions are harmless; executable fences are where it breaks. Lint
  the fences, not the whole file.
- POSIX positional parameters (`$1`, `${1}`) are ambiguous across hosts —
  flag them for human review rather than auto-failing.

### 3. Discovery and structure mismatches

Each host scans its own locations (for example `skills/`, `.agents/skills/`,
`.cursor/skills/`). A skill present in the canonical tree but missing from a
host's tree simply does not exist there. Check: every skill you claim to
support on a host is present in that host's location, with matching name,
a description that fits the host's length expectations, and any referenced
sub-files (scripts, references) copied along — a SKILL.md pointing at a
script that did not travel is a broken skill.

## Workflow

1. **Declare targets.** List the hosts this skill must support. "Portable"
   without a target list is untestable.
2. **Run the bundled lint** (`scripts/host_compat.py`) over each copy:
   frontmatter keys against the portable set, name/folder agreement,
   host-variable tokens inside executable fences, referenced-file existence,
   and line-count sanity.
3. **Fix at the right layer.** Canonical copy keeps authoring-host features;
   per-host copies get substitutions resolved and keys stripped. Never
   hand-edit a generated copy without also fixing its source, or the next
   sync reintroduces the bug.
4. **Smoke-test on the target host** when possible: install the copy, trigger
   it with a realistic prompt, and confirm it loads and its commands resolve.
   A lint pass proves shape, not behavior.
5. **Wire it into CI** for shared skill repos so a new skill cannot land
   non-portable by accident; keep warnings (structure, length) separate from
   hard failures (unloadable frontmatter, unresolved substitutions).

## Example

```bash
# Lint one skill copy for portability problems
python3 scripts/host_compat.py path/to/skills/my-skill

# Lint a whole tree, failing on errors only
python3 scripts/host_compat.py path/to/skills --strict
```

```text
ERROR my-skill/SKILL.md: frontmatter key 'origin' not in portable set
ERROR my-skill/SKILL.md:42: ${CLAUDE_SKILL_DIR} inside bash fence (line 40)
WARN  my-skill/SKILL.md: 640 lines — consider splitting references out
```

Fix: drop `origin` from the portable copy; rewrite the fence to resolve the
script path relative to the skill folder the reader is told to locate first.

## Pitfalls

- Assuming a passing validator on the authoring host implies portability —
  it only proves that host can read it.
- Requiring every skill on every host. Optional hosts stay optional; the
  check enforces consistency for the hosts you claim, not universal coverage.
- Stripping keys blindly: if a host uses `allowed-tools` to sandbox the
  skill, removing it widens permissions. Portability must not weaken safety.
- Forgetting sub-files and scripts when copying; lint for dangling references.

## Verification gate

- [ ] Target hosts declared; each claimed copy present in that host's location
- [ ] Frontmatter keys within each target's accepted set; name equals folder
- [ ] No unresolved host variables inside executable code fences
- [ ] Referenced scripts/references exist in every copy
- [ ] At least one real trigger test on a non-authoring host, or the gap stated

## Reference

Detailed material: `references/host-matrix.md` — read it when implementing or reviewing in depth.
