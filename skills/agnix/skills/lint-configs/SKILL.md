---
name: lint-configs
description: Phase 3 of agnix — use when an agnix lint run has config files beyond SKILL.md and each memory file, hooks file, MCP config, plugin manifest, and agent file must be checked against the cross-cutting rule table, including conflicts between files that disagree with each other. Return one diagnostic per defect with file, line, level, rule ID, and fixability. Do NOT use for SKILL.md files; those are phase 2. Do NOT run any hook command, script, or MCP server to check it.
---

# Lint Configs (Agnix, Phase 3)

Read each config file in full and check it against `references/rule-table.md`. Cross-file findings need the conflicting lines quoted from both files — one file is never proof of a conflict.

## Inputs

- `config_files:` the sorted list from phase 1, each with its file kind.
- The rule table: `~/.claude/skills/agnix/references/rule-table.md` — read it in full before checking the first file.

## Steps

1. **Read the rule table first.** The table is the authority on rule IDs, levels, and checks.
2. **Memory files** (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, and their `.local` / `.override` variants): check AGM-001 (unclosed fenced code block, broken Markdown structure), PE-005 (generic instruction such as "Be helpful and accurate" — quote the exact line), PE-002 (heavy reasoning instructions on a trivial task). Record every build command, tool constraint, and instruction stated in each file — phase 3 step 5 compares them.
3. **Hooks** (`.claude/settings.json`, `.codex/hooks.json`, `.github/hooks/*.json`): parse the JSON first — invalid JSON is one `error` diagnostic with rule `CC-HK-001` and the parser's message, and checking stops for that file. Then check CC-HK-001 (event name is known), CC-HK-006 (every hook has a `command`), CC-HK-007 (prompt hooks have a `prompt`), CC-HK-008 (a script named in a command exists on disk), CC-HK-009 (dangerous command pattern such as `rm -rf`, forced overwrite, credential dump — quote the command, never run it).
4. **MCP** (`.mcp.json` and MCP server blocks in client configs): parse the JSON first — invalid JSON is one `error` diagnostic with rule `MCP-018` and the parser's message. Then check each server entry has a `command` or a `url`, a non-empty name, and no duplicated server name in the same file.
5. **Plugins and agents** (`plugin.json`, `.claude-plugin/marketplace.json`, agent files under `.claude/agents/`, `.github/agents/`, `.cursor/agents/`): check CC-PL-005 (empty plugin name), CC-PL-004 (missing required field), CC-AG-001/CC-AG-002 (agent missing `name` / `description`), CC-AG-005 (an agent references a skill file that does not exist — verify the path on disk), CC-AG-006 (a tool both allowed and disallowed for the same agent).
6. **Cross-file conflicts** — only when two or more memory/config files exist: compare the build commands (XP-004), tool constraints (XP-005), and instruction layers (XP-006) recorded in step 2. A conflict is reported only with both conflicting lines quoted verbatim with file and line. Files that agree, or that cover different topics, produce no finding.
7. **Version awareness:** if a `.agnix.toml` exists in the lint path, check VER-001 (no tool versions pinned) and note invalid rule IDs in `disabled_rules` — an ID that matches no known prefix (`AS-`, `CC-SK-`, `CC-HK-`, `CC-AG-`, `CC-MEM-`, `CC-PL-`, `XML-`, `MCP-`, `REF-`, `XP-`, `AGM-`, `COP-`, `CUR-`, `CLN-`, `OC-`, `CDX-`, `PE-`, `VER-`) is one `warning` diagnostic per bad ID. If no `.agnix.toml` exists, VER-001 is not reported — its absence is not a defect in Muse.

## Example

Input: `CLAUDE.md` containing the line "Be helpful and accurate" at line 15 and an unclosed fenced code block at line 40. Output: one `warning` diagnostic (`PE-005`, line 15, proposal: delete the line) and one `warning` diagnostic (`AGM-001`, line 40, proposal: close the fence). A `.mcp.json` with valid JSON and one server entry carrying a `command` returns zero diagnostics.

## Return contract

Return to the coordinator:

- `files_checked:` count of config files actually read.
- `errors:` / `warnings:` / `infos:` counts (HIGH is error, MEDIUM is warning, LOW is info).
- `fixable:` count of diagnostics with `fixable: true` (only JSON structural fixes that do not change meaning count as fixable here; hook commands and MCP entries are never auto-fixable).
- `diagnostics:` one object per defect — `{"file": ..., "line": ..., "level": "error|warning|info", "rule": ..., "message": ..., "fixable": true|false, "proposal": ...}` — in file order, then line order.
- `cross_file:` the XP-004/005/006 findings, each with both quoted lines, or the sentence "no cross-file conflicts found".
- `not_checked:` any rule from the table that could not be run and why.

## Rules

- Never run a hook command, a script, or an MCP server to "check" it. Reading is the check.
- Never cite a rule ID that is not in the table.
- Invalid JSON stops checking for that file only — the rest of the run continues.
- An empty diagnostic list is a valid result. Never invent a finding to fill a report.
