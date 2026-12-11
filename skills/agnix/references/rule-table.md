# Agnix rule table — ported subset (Muse-native)

Source: `avifenesh/agnix` (now `agent-sh/agnix`), `knowledge-base/rules.json` (761 rules) and `knowledge-base/VALIDATION-RULES.md`, read in full 2026-11-16. This file ports the rules this skill can actually check by reading files in Muse. It is a subset: the full 761-rule set covers 15+ tools (Pi, Antigravity, Grok Code, Kiro, Copilot, Cursor, Cline, OpenCode, Codex, Gemini, Windsurf, Amp) whose native config formats Muse does not validate here. Rules outside this table are out of scope — never cite them.

Severity mapping (fixed): HIGH is `error`, MEDIUM is `warning`, LOW is `info`.

Removed rules — never cite these: AS-007, AS-010, AS-014 were removed upstream. If a user cites one, say it was removed and give the replacement from the table.

## AS-* — Agent Skills (agentskills.io baseline)

| ID | Level | Rule | Check |
|---|---|---|---|
| AS-001 | error | Missing frontmatter | `SKILL.md` must start with `---` YAML frontmatter and a closing `---` |
| AS-002 | error | Missing `name` | Frontmatter must contain a non-empty `name` |
| AS-003 | error | Missing `description` | Frontmatter must contain a non-empty `description` |
| AS-004 | error | Invalid name format | Name is 1–64 chars, `^[a-z0-9]+(-[a-z0-9]+)*$` (lowercase, digits, hyphens only) |
| AS-005 | error | Name starts/ends with hyphen | Name must not start or end with `-` |
| AS-006 | error | Consecutive hyphens | Name must not contain `--` |
| AS-008 | error | Description too short | Description is 1–1024 chars; empty or over 1024 fails |
| AS-009 | error | Description has angle brackets (Codex only) | Codex skills only: description must not contain `<` or `>` |
| AS-011 | error | Invalid compatibility length | `compatibility`, if present, is 1–500 chars |
| AS-012 | warning | Content exceeds 500 lines | `SKILL.md` body is over 500 lines — move detail to `references/` |
| AS-013 | warning | Reference chain too deep | Every bundled file must be linked directly from `SKILL.md`, not only from another reference |
| AS-015 | warning | Upload size over 30 MB | Skill directory over 30 MB uncompressed (Claude API upload cap) |
| AS-016 | error | Skill parse error | Frontmatter is valid YAML with the expected field types (unquoted colons are the usual cause) |
| AS-017 | error | Name must match parent directory | Non-Claude-Code skills: `name` equals the parent directory name |
| AS-020 | info | Description lacks a when-to-use trigger | Description contains no trigger phrase (`use when`, `use for`, `when`, `whenever`, `if the user`, `trigger`, `asks for`) |
| AS-021 | warning | Body exceeds 5,000 tokens | Body chars / 4 over 5,000; skip when AS-012 already fired |
| AS-022 | warning | Bundled script prompts for input | Scripts under `scripts/` use `input()`, `read -p`, `Read-Host`, `inquirer`/`prompts` — scripts must take flags, env, or stdin |
| AS-023 | info | Bundled file not mentioned | A file under `scripts/` or `references/` is named nowhere in the skill — list it or remove it |
| AS-024 | info | Unpinned package-runner command | `npx` / `bunx` / `pnpm dlx` / `uvx` / `pipx run` without an exact version in the skill text |
| AS-025 | info | Duplicate skill name across roots | Two different skill roots hold the same `name` with different content |
| AS-026 | info | Generic reference pointer | A line ends with "see references/" or "see the docs folder" with no condition word (`if`, `when`, `before`, `after`, `unless`) |
| AS-027 | warning | Unfinished TODO placeholder | Description starts with `[TODO:` or a body line is a bare `[TODO: ...]` line |

## CC-SK-* — Claude Code skills

These apply to Claude Code skills and to Muse skills only where the field exists in Muse. Fields Muse does not have (`model`, `context: fork`, `agent`, `disable-model-invocation`, `hooks`, `user-invocable`, `argument-hint`) are checked only when present in the file — their absence is never a finding in Muse.

| ID | Level | Rule | Check |
|---|---|---|---|
| CC-SK-001 | error | Invalid model value | `model`, if present, is a documented alias (`sonnet`, `opus`, `haiku`, `default`, `best`, `inherit`) or a `claude-*` ID |
| CC-SK-002 | error | Invalid context value | `context`, if present, is `fork` or omitted |
| CC-SK-004 | error | Agent without context | `agent` present requires `context: fork` |
| CC-SK-005 | error | Invalid agent type | `agent`, if present, names a known agent type |
| CC-SK-006 | warning | Side-effect skill without `disable-model-invocation` | A skill that edits, sends, or deletes without the safety flag |
| CC-SK-007 | warning | Unrestricted Bash | Unrestricted shell access claimed without scoping |
| CC-SK-008 | error | Unknown tool name | A named tool in frontmatter is not a real Muse tool |
| CC-SK-010 | error | Invalid hooks in frontmatter | `hooks`, if present, is a valid hooks block |
| CC-SK-013 | warning | Fork context without actionable instructions | `context: fork` with no concrete instructions for the forked agent |
| CC-SK-014 | error | Invalid `disable-model-invocation` type | Must be boolean when present |
| CC-SK-015 | error | Invalid `user-invocable` type | Must be boolean when present |
| CC-SK-016 | info | Indexed `$ARGUMENTS` without `argument-hint` | Body uses `$ARGUMENTS` but frontmatter has no `argument-hint` |
| CC-SK-017 | warning | Unknown frontmatter field | Frontmatter key outside `name`, `description`, `license`, `allowed-tools`, `metadata`, `compatibility` (plus the Claude Code fields above when the skill targets Claude Code) |
| CC-SK-018 | warning | Invalid effort value | `effort`, if present, is a valid value |
| CC-SK-019 | info | Invalid paths format | `paths`, if present, is a list of valid paths |
| CC-SK-020 | warning | Invalid shell value | `shell`, if present, is a valid value |
| CC-SK-021 | warning | Hardcoded user directory path | Body contains a hardcoded home path such as `/home/<user>/` or `/Users/<name>/` |
| CC-SK-022 | error | Reserved Claude skill name | Name collides with a reserved Claude skill name |
| CC-SK-023 | warning | Argument placeholder inside code | `$ARGUMENTS` or `$1`-style placeholder inside a code block where it will not be substituted |
| CC-SK-024 | info | Skill without description | No `description` anywhere (frontmatter or first body paragraph) |
| CC-SK-025 | info | Skill listing over budget | Description plus `when_to_use` over the 1,536-char listing cap |
| CC-SK-027 | info | Legacy custom command file | A legacy command file that should be a skill |
| CC-SK-028 | warning | Injected command not run | A command the skill injects is never run by its own instructions |
| CC-SK-030 | info | Skill name uses a reserved word | Name uses a word reserved by the target client |
| CC-SK-031 | info | XML tag in name or description | `<...>` markup inside `name` or `description` |
| CC-SK-032 | info | Description not in third person | Description written in first/second person instead of third person |
| CC-SK-033 | info | Skill name is vague | Name does not say what the skill does (`helper`, `utils`, `misc`) |
| CC-SK-034 | info | Long reference without table of contents | A reference file over ~200 lines with no table of contents |

## XP-SK-* — Cross-platform skill rules

| ID | Level | Rule | Check |
|---|---|---|---|
| XP-SK-001 | info | Client-specific features | Skill uses features only one client has (e.g. Claude Code `argument-hint`, `allowed-tools: Bash(...)`) — flag it so the author knows it does not transfer |
| XP-SK-002 | warning | Hardcoded user directory path in skill | Same as CC-SK-021, cross-client scope |
| XP-SK-003 | warning | Hardcoded secret in skill files | A token, key, password, or credential value in any skill file — report file and line only, never the value |
| XP-SK-004 | info | Backslash path in skill | Windows-style `\` path separators in a skill that should be portable |

## Selected cross-cutting rules (verified in SPEC.md)

| ID | Level | Rule | Check |
|---|---|---|---|
| CC-HK-001 | error | Invalid hook event | Hook `event` is not a known event name |
| CC-HK-006 | error | Missing command field | Hook block has no `command` |
| CC-HK-007 | error | Missing prompt field | A prompt hook has no `prompt` |
| CC-HK-008 | error | Script file not found | A hook `command` names a script file that does not exist |
| CC-HK-009 | warning | Dangerous command pattern | Hook command contains a destructive pattern (`rm -rf`, forced overwrite, credential dump) |
| CC-AG-001 | error | Missing agent name field | An agent file has no `name` |
| CC-AG-002 | error | Missing agent description field | An agent file has no `description` |
| CC-AG-005 | error | Referenced skill not found | An agent references a skill file that does not exist |
| CC-AG-006 | error | Tool / disallowed conflict | A tool is both allowed and disallowed for the same agent |
| CC-PL-004 | error | Missing plugin field | `plugin.json` is missing a required field |
| CC-PL-005 | error | Empty plugin name | `plugin.json` has an empty `name` |
| MCP-018 | error | Invalid MCP server block | An `.mcp.json` server entry is malformed (missing `command`/`url`, bad JSON) — see `agnix explain MCP-018` upstream |
| AGM-001 | warning | Invalid Markdown structure | Unclosed fenced code block or broken Markdown structure in `AGENTS.md` / `CLAUDE.md` |
| PE-002 | info | Chain-of-thought on simple task | A simple task is given heavy reasoning instructions it does not need |
| PE-005 | warning | Redundant generic instruction | Generic instruction such as "Be helpful and accurate" that the model already follows |
| XP-004 | warning | Conflicting build commands | Two config files give different build commands — quote both lines |
| XP-005 | warning | Conflicting tool constraints | Two config files constrain the same tool differently — quote both lines |
| XP-006 | warning | Conflicting instruction layers | `CLAUDE.md`, `AGENTS.md`, and tool rules disagree on the same instruction — quote each line |
| VER-001 | warning | Missing version pinning | `.agnix.toml` (or the project equivalent) pins no tool versions |
