---
name: inventory
description: Phase 1 of agnix — use when an agnix lint run starts and the files to check must be collected before any rule runs. Gather every SKILL.md, memory file, hooks file, MCP config, and plugin file under the lint path, apply the fixed excludes and the 100-file and 1-MiB budgets, and return the sorted inventory with the skipped files listed. Do NOT use to check file contents or apply any lint rule; that is phases 2 and 3.
---

# Inventory (Agnix, Phase 1)

Collect the files. Apply no rule yet — a file that is not inventoried is never linted, and a file that is skipped silently is a lie in the report.

## Inputs

- The lint path from the coordinator (default `.`, usually a project root or `~/.claude/skills/`).
- The fixed excludes: `.git/`, `node_modules/`, `target/`, `website/versioned_docs/`, `tests/fixtures/`.
- The fixed budgets: 100 files max, 1 MiB per file.

## Steps

1. **List in-scope files.** Walk the lint path and collect: every `SKILL.md`; `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, `AGENTS.local.md`, `AGENTS.override.md`, `GEMINI.md`; `.claude/settings.json`, `.claude/settings.local.json`, `.mcp.json`, `plugin.json`, `.claude-plugin/marketplace.json`; `.cursor/rules/*.mdc`, `.cursorrules`; `.github/copilot-instructions.md`, `.github/instructions/*.instructions.md`, `.github/agents/*`, `.github/prompts/*`; `.codex/config.toml`, `.codex/hooks.json`; `opencode.json`, `opencode.jsonc`; `.agnix.toml`. Use `muse.exec` with `find`/`ls` for the walk, never a guessed path.
2. **Apply excludes first.** Drop anything under an excluded directory before counting against the budget. Excluded files go in the `skipped` list with reason `excluded`.
3. **Apply the budgets.** If more than 100 files remain, keep the first 100 in sorted path order and list the rest as skipped with reason `budget-100`. If a file is over 1 MiB, list it as skipped with reason `size-1MiB` and its size.
4. **Split the inventory.** `skill_files`: every `SKILL.md`. `config_files`: everything else. Record the parent directory of each `SKILL.md` — phase 2 needs it for AS-017.
5. **Sanity-check the walk.** If zero files were found, say so explicitly and stop — return an empty inventory, never invent files. If the lint path does not exist, return `error: path not found: <path>` and stop.

## Example

Lint path `~/.claude/skills/`: the walk finds 60 `SKILL.md` files and 3 config files, excludes nothing, stays under the 100-file budget, and returns `skill_files` with all 60 paths plus `config_files` with the 3 config paths. Lint path `~/.claude/skills/agnix`: the walk finds 5 `SKILL.md` files and 0 config files — a valid inventory, not an error.

## Return contract

Return to the coordinator:

- `path:` the lint path actually walked.
- `files_total:` count found before excludes; `files_in_scope:` count after excludes and budgets.
- `skill_files:` the sorted list of `SKILL.md` paths, each with its parent directory.
- `config_files:` the sorted list of the other paths, each with its file kind (`memory`, `hooks`, `mcp`, `plugin`, `cursor`, `copilot`, `codex`, `opencode`, `agnix-config`, `other`).
- `skipped:` each skipped file with its reason (`excluded`, `budget-100`, `size-1MiB`).
- `error:` only when the path does not exist or nothing was found.

## Rules

- Never follow a symlink out of the lint path. A symlink that points outside is listed as skipped with reason `symlink-outside`.
- Never read file contents in this phase — listing only. Content is phase 2 and 3.
- Sorted path order is the only order. Deterministic output beats clever output.
