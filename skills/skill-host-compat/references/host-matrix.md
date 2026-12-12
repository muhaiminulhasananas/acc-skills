# Host Matrix (skill-host-compat reference)

Verify against current host documentation before relying on any cell;
hosts evolve quickly. The matrix records what to check per host.

## What varies between hosts
| Dimension | Examples of variation |
| --- | --- |
| Discovery paths | `skills/`, `.agents/skills/`, `.cursor/skills/`, plugin bundles |
| Frontmatter keys | portable core (name, description) vs host extras (origin, version, argument-hint, allowed-tools, license, metadata) |
| Template substitution | `${CLAUDE_SKILL_DIR}`, `${CLAUDE_PROJECT_DIR}`, `${CLAUDE_SESSION_ID}`, `$ARGUMENTS`, positional `$1` |
| Invocation | automatic by description, slash command, explicit mention |
| Tool naming | tool names in instructions may not exist on another host |
| Size limits | description length, file line caps, context budgets |
| Script execution | whether bundled scripts run, with what interpreter/permissions |

## Canonical vs projection copies
Keep one canonical skill (richest metadata, authoring-host conveniences)
and generate or hand-maintain per-host projections:
- Strip non-portable frontmatter keys on strict hosts (origin/version/
  argument-hint class keys); keep name/description identical everywhere.
- Resolve host variables in executable fences to explicit paths or
  `$(pwd)`-style resolution; prose mentions may stay.
- Copy referenced scripts/references; adjust interpreter assumptions.
- Never edit a projection without fixing the canonical source, or the next
  sync reintroduces the defect. Prefer a sync script over manual copying
  once more than a handful of skills are projected.

## CI gate design
- Hard failures: missing SKILL.md, unparseable frontmatter, name/folder
  mismatch, host tokens in executable fences on projection copies, dangling
  referenced files, a skill claimed for a host missing from its tree.
- Warnings: missing When-to-Use/Anti-Patterns sections, line count over
  budget (500 soft / 800 hard is a common convention), positional parameters
  in fences, description too long/short to trigger reliably.
- Inventory mode: print counts per host tree without failing, to see
  warning volume before promoting warnings to errors (strict mode).
- A validator for the authoring host alone does not prove portability;
  the cross-tree check is a separate gate.

## Slash-command and inventory conventions
Where the host supports it, expose the check as a command
(`/skill-host-compat`, `--inventory`, `--strict-checklist` style flags)
so authors run it before opening a PR, not after CI rejects it.

## Smoke test protocol per host
1. Install the projection copy in a clean profile/project.
2. Trigger with a realistic user phrasing (not the skill name).
3. Confirm it loads, instructions render without literal template tokens,
   and any bundled script path resolves.
4. Record host + version + date in the PR; portability claims expire.

## Common defects found by this check
- `origin:`/`version:` keys copied to a host that rejects unknown keys.
- `${CLAUDE_PROJECT_DIR}` left in a bash fence on a non-Claude host —
  commands run in a literally-named directory and fail confusingly.
- Skill present in canonical tree, absent from a claimed host tree.
- Description edited in one copy only; triggers diverge between hosts.
- Scripts referenced but not copied; skill loads, then fails mid-task.
