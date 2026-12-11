---
name: agnix
description: "Use when the user asks to lint agent configs, validate skills, check CLAUDE.md or AGENTS.md, validate hooks or MCP configs, audit a SKILL.md, or fix broken skill frontmatter. Runs Agnix's lint method natively in Muse — file inventory, skill rules, config rules, safe fixes, and a structured report — without needing the Agnix binary. Do NOT use for writing a new skill from scratch (use skill-creator), for a live price or account check, or for any task that is not about agent configuration files."
---

# Agnix (Muse)

Lint agent configurations before they break a workflow — Agnix's method, rebuilt for Muse's real tools.

## What Agnix is, honestly

Agnix is a Rust CLI linter by avifenesh (repo `avifenesh/agnix`, now under `agent-sh/agnix`) that validates agent configuration files against 761 rules across Claude Code, Codex CLI, OpenCode, Kiro, Cursor, GitHub Copilot and more: `SKILL.md` frontmatter and body, `CLAUDE.md` / `AGENTS.md` memory files, hooks, MCP configs, plugins, and marketplaces. Its own Claude Code skill (`skills/agnix/SKILL.md`) is a thin wrapper around the binary: run `agnix .`, read the diagnostics, optionally run `agnix --fix .`.

**What does NOT transfer to Muse:** the `agnix` binary itself, the `/agnix` slash command, the `Task` tool, `allowed-tools: Bash(agnix:*)`, `${CLAUDE_PLUGIN_ROOT}`, and Claude Code hooks machinery. None of those exist here. Never claim an `agnix` command ran in Muse when it did not.

**What DOES transfer, and what this skill is:** the rule method (ported rule table in `references/rule-table.md`), the severity model, the fix-safety model, the report format, and the discipline of checking every file against a fixed checklist instead of eyeballing it. This skill lints by reading the files with `muse.read` / `muse.exec` and applying the table — no install needed, works on any project, including this workspace's own `~/.claude/skills/`.

**Optional real-binary cross-check:** if the user explicitly asks for the real Agnix run, try `agnix --version` via `muse.exec` first. If the binary is missing, offer the install (`npm install -g agnix`, or `cargo install agnix-cli`, or `pip install agnix`) and let the user decide — never install it silently. If it is present, run `agnix --format json <path>` and reconcile its output with the native lint; report both counts separately and say which one ran. The native lint is the default and is sufficient on its own.

## When to use

- The user asks to lint agent configs, validate skills, check `CLAUDE.md` / `AGENTS.md`, validate hooks, or lint MCP configs.
- A skill undertriggers, is invisible, or was newly written and needs a validation pass before delivery.
- A project has several agent-config files and the user wants the cross-file conflicts found (build commands, tool constraints, instruction layers that disagree).

## When NOT to use

- Writing a new skill from scratch — use skill-creator; improving an existing skill's content — use skill-improver. Agnix finds config defects; it does not rewrite prose.
- A single quick fact, a live price, stock, availability, booking, or account check.
- Anything that is not about agent configuration files.

## Budgets — fixed, never exceeded silently

| Budget | Limit |
|---|---|
| Files per run | 100 (stop at 100, report the cap and the files skipped) |
| File size | 1 MiB per file (larger files are listed as skipped, never truncated silently) |
| Directories skipped always | `.git/`, `node_modules/`, `target/`, `website/versioned_docs/`, `tests/fixtures/` (fixtures intentionally contain invalid configs) |
| Sub-skills | 4, one per phase below |

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files and diagnostics on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Inventory | `skills/inventory/SKILL.md` | Collect every in-scope agent-config file, apply excludes and budgets, return the file inventory |
| 2. Lint skills | `skills/lint-skills/SKILL.md` | Apply the AS / CC-SK / XP-SK rule table to every `SKILL.md` |
| 3. Lint configs | `skills/lint-configs/SKILL.md` | Apply memory, hooks, MCP, plugin, and cross-file rules to the rest |
| 4. Fix and report | `skills/fix-and-report/SKILL.md` | Safe fixes only with approval, re-lint, deliver the report |

## Severity model — fixed mapping, no invention

Agnix rule severities are HIGH / MEDIUM / LOW. Map them to diagnostics exactly like this: HIGH is `error`, MEDIUM is `warning`, LOW is `info`. `--strict` turns every `warning` into an `error` for the exit verdict only; it never changes a rule ID or a message. Never invent a rule ID: a diagnostic cites only a rule ID from `references/rule-table.md`. If a defect has no rule in the table, report it as `info` with rule `AGNIX-NOTE` and say plainly it is a judgement call, not an Agnix rule.

## Fix-safety model — the user approves every change

- **Safe fixes** (rename to kebab-case when only the case changes, add missing `name:` / `description:` from the directory name and first body paragraph, strip `<` `>` from a Codex description, remove leading/trailing hyphens): applied only after the user says fix. Read-only is the default.
- **Unsafe fixes** (anything that changes meaning — rewriting a description, deleting a file, changing a model value, touching a hook command): listed as proposals with the exact edit, never applied by this skill. The user applies them or asks for them explicitly.
- After any fix, re-run phases 1–3 on the changed files and report what remains. A fix that is not re-checked is not a fix.

## Worked examples

**Example 1 — validate this workspace's skills.** User: "Lint all my custom skills." Inventory finds every `SKILL.md` under `~/.claude/skills/` (100-file budget, fixtures excluded). Lint-skills flags a skill whose frontmatter `name` is `Review-Code` (AS-004, error, safe fix: `review-code`) and one whose description has no trigger phrase (AS-020, info). Lint-configs finds nothing else. Fix-and-report applies the safe rename only after approval, re-lints, and reports: 2 errors, 1 warning, 1 fixable, 1 fixed, 0 remaining.

**Example 2 — check one memory file.** User: "Check my CLAUDE.md." Inventory returns the single file. Lint-configs flags the generic instruction "Be helpful and accurate" (PE-005, warning) and an unclosed code fence (AGM-001, warning). No skill files exist, so phase 2 returns an empty diagnostic list — never a fabricated finding. The report lists both issues with line numbers and the exact replacement text.

## Rules that never bend

- Read-only until the user approves a fix. No file is edited, no package installed, no command run outside the lint path, without that approval.
- Never claim the `agnix` binary ran unless `muse.exec` actually ran it in this session. The native lint says "native lint" in every report.
- Every diagnostic carries file, line, level, rule ID, message, and fixable yes/no. A diagnostic without a line number says `line: unknown` — never a guessed line.
- A secret found by XP-SK-003 is reported by file and line only. Never print, quote, or copy the secret value anywhere — not in chat, not in a report, not in a file.
- A search snippet is not a fact and a single read is not proof of a cross-file conflict: cross-file findings (XP-004/005/006) need the conflicting lines quoted from both files.
- Say what was not checked. Every report ends with files skipped (budget, size, excludes) and rules not run.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, brief = sub-skill file + full context.
- `muse.read` / `muse.exec` — read the config files; `muse.exec` only for listing files, counting lines, and the optional real-binary check.
- `muse.skill_search` — overlap check in phase 4: a duplicate skill name (AS-025) is confirmed against the live inventory, not guessed.
- Artifact tools — write the report as a document only when the user asked for a file.
