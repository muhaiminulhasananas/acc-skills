---
name: lint-skills
description: Phase 2 of agnix — use when an agnix lint run has an inventory with SKILL.md files and each one must be checked against the AS, CC-SK, and XP-SK rule table. Check frontmatter, name, description, body size, bundled files, and secrets, and return one diagnostic per defect with file, line, level, rule ID, message, and fixability. Do NOT use for non-skill config files such as CLAUDE.md, hooks, or MCP configs; those are phase 3.
---

# Lint Skills (Agnix, Phase 2)

Read each `SKILL.md` in full and check it against `references/rule-table.md`. No rule outside that table is cited. No defect without a line number is reported as if it had one.

## Inputs

- `skill_files:` the sorted list from phase 1, each with its parent directory.
- The rule table: `~/.claude/skills/agnix/references/rule-table.md` — read it in full before checking the first file.

## Steps

1. **Read the rule table first.** Do not check from memory: the table is the authority on rule IDs, levels, and checks.
2. **Check each file in sorted order.** Read the whole file with `muse.read`. Run every AS-*, CC-SK-*, and XP-SK-* check that applies:
   - Frontmatter first: AS-001 (present and closed), AS-016 (valid YAML), AS-002/AS-003 (name, description), CC-SK-017 (unknown field), AS-004/AS-005/AS-006 (name shape), AS-017 (name matches parent directory — non-Claude-Code skills only; Muse skills are Claude-Code-style, so AS-017 is a warning here, never an error).
   - Description next: AS-008 (1–1024 chars), AS-020 (trigger phrase), CC-SK-024/CC-SK-025 (missing or over the listing cap), CC-SK-031/CC-SK-032 (markup, person).
   - Body next: AS-012 (over 500 lines), AS-021 (over 5,000 tokens, chars / 4), AS-027 (TODO placeholder), AS-013 (reference chain deeper than one level), AS-026 (generic "see references/" pointer), CC-SK-034 (long reference without contents), CC-SK-016/CC-SK-023 (argument placeholders).
   - Bundled files next: AS-022 (interactive input in `scripts/`), AS-023 (bundled file never mentioned), AS-024 (unpinned runner command).
   - Whole directory next: AS-015 (directory over 30 MB), AS-025 (duplicate name across roots — confirm with `muse.skill_search` or a second root listing, never guess).
   - Safety last: XP-SK-003 (hardcoded secret — report file and line only, never the value), XP-SK-002/CC-SK-021 (hardcoded home path), XP-SK-004 (backslash path), XP-SK-001 (client-specific features — flag, do not fail).
3. **Claude-Code-only fields are conditional.** `model`, `context`, `agent`, `disable-model-invocation`, `hooks`, `user-invocable`, `argument-hint`, `effort`, `shell`, `paths` are checked only when present (CC-SK-001/002/004/005/006/007/008/010/013/014/015/016/018/019/020). Their absence in a Muse skill is never a finding — Muse has no such fields.
4. **Count precisely.** Line numbers are 1-based from the file as read. Character counts count the frontmatter value as written, quotes included for the length check only when the YAML value itself includes them. Token estimate is body chars / 4, labelled as an estimate.
5. **Mark fixability.** `fixable: true` only for AS-001, AS-002, AS-003, AS-004 (case-only change), AS-005, AS-006, AS-009. Everything else is `fixable: false` with a `proposal` field carrying the exact replacement text.

## Example

Input: `SKILL.md` with frontmatter `name: Review-Code`, `description: "A skill."`. Output: one `error` diagnostic (`AS-004`, line 3, fixable, proposal `review-code`) and one `info` diagnostic (`AS-020`, line 3, not fixable — the description has no trigger phrase). A second file with valid frontmatter, a 60-word description starting "Use when...", and a 120-line body returns zero diagnostics.

## Return contract

Return to the coordinator:

- `files_checked:` count of `SKILL.md` files actually read.
- `errors:` / `warnings:` / `infos:` counts (HIGH is error, MEDIUM is warning, LOW is info).
- `fixable:` count of diagnostics with `fixable: true`.
- `diagnostics:` one object per defect — `{"file": ..., "line": ..., "level": "error|warning|info", "rule": "AS-004", "message": ..., "fixable": true|false, "proposal": ...}` — in file order, then line order.
- `not_checked:` any rule from the table that could not be run and why (for example AS-025 when only one skill root exists).

## Rules

- Never cite a rule ID that is not in the table. Never cite removed rules AS-007, AS-010, AS-014.
- A defect with no rule in the table is reported once as `info` with rule `AGNIX-NOTE` and the words "judgement call, not an Agnix rule".
- Never print a secret value found by XP-SK-003 — file and line only.
- An empty diagnostic list is a valid result. Never invent a finding to fill a report.
