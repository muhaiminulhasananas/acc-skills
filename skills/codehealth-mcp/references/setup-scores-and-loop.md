# Setup, score bands, and the feedback loop

Companion to the main skill. Real-time structural Code Health via the
CodeScene MCP server: review before edits, verify score deltas after
changes, gate commits and PRs. It complements style/lint skills with
design-level health scores and regression gates. Upstream:
`codescene-oss/codescene-mcp-server`; package `@codescene/codehealth-mcp`
(stdio via npx).

## Security and boundaries

Opt-in only: the `codescene` block in `mcp-configs/mcp-servers.json` is a
template; plugin installs do not auto-enable bundled MCP servers. Copy the
entry into your config only if you want it; exclude during install/sync with
`ECC_DISABLED_MCPS=codescene,...`. No bundled token: set `CS_ACCESS_TOKEN`
yourself per the upstream getting-a-personal-access-token doc; never commit
tokens. When invoked, tools analyze files and git state in the local
repository you point them at (paths you pass, plus branch context for
`analyze_change_set`); they do not run by themselves. For standalone-mode
privacy, follow the upstream README FAQ and CodeScene policies. Do not point
it at secrets, credentials, or paths you do not want analyzed.

If the MCP is unavailable (offline, bad token, server crash): do not invent
scores. Tell the user the check was skipped, continue only with explicit
approval, prefer lint/tests/verification-loop for gating meanwhile, and
re-enable checks once the server connects.

## When to use

Reviewing code quality; refactoring a file; checking whether AI changes
degraded maintainability; before editing a hotspot, legacy module, or
unfamiliar file; before commit or PR as a maintainability safeguard; after a
large agent-written diff. Pair with verification-loop, tdd-workflow, or a
quality gate as a structural check — not a replacement for tests or lint.

## Connect the server

Claude Code (`~/.claude.json` → `mcpServers`), or merge the same block into
project-scoped `.mcp.json` at the repo root:

```json
"codescene": {
  "command": "npx",
  "args": ["-y", "@codescene/codehealth-mcp"],
  "env": { "CS_ACCESS_TOKEN": "YOUR_CS_ACCESS_TOKEN_HERE" }
}
```

Standalone mode needs no paid CodeScene platform account for the four tools
below. Restart the session and confirm the `codescene` server is connected
before relying on scores. Keep MCP count low: enable it for substantive
edits, disable when not needed.

## Standalone tools only

| Tool | When |
|---|---|
| `code_health_review` | Full structural analysis before modifying a file |
| `code_health_score` | Quick numeric score after each change (delta check) |
| `pre_commit_code_health_safeguard` | Block commits introducing regressions |
| `analyze_change_set` | Branch-level check before opening a PR |

Do not call platform-only tools (e.g. repository-wide technical-debt hotspot
lists). Do not reference `delta_analysis` — unavailable on standalone.

## Interpreting scores (1–10)

| Range | Meaning | Behaviour |
|---|---|---|
| 9.0–10.0 | Green, healthy | Safer to extend; still prefer vertical slices |
| 4.0–8.9 | Yellow, debt | Tread carefully; no drive-by refactors |
| 1.0–3.9 | Red, severe debt | Narrow scope only |

Finer scoping inside the loop: below 5, minimal diff only; 5–7, no broad
refactors; above 7, safer to refactor but verify after each edit.

## The feedback loop

Before touching a file: run `code_health_review` on the target path; record
baseline score and listed smells; plan the smallest change that addresses
the task, scoped by the bands above.

After each change: run `code_health_score` on the same file; compare with
the baseline; if the score regressed, fix before continuing — never mark the
task done while the score is lower than at the start. "Tests pass" does not
excuse a health drop.

Before every commit: `pre_commit_code_health_safeguard` on the repository
path. Before a PR: `analyze_change_set` against the base branch (e.g.
`main`).

## Examples

Flask maintainability loop (standalone tools only): `code_health_review` on a
target module in `pallets/flask` gave baseline 4.82; targeted refactor
addressing listed smells; `code_health_score` after each edit;
`pre_commit_code_health_safeguard` before commit; `analyze_change_set`
before PR. Result: 4.82 → 9.1 on a free standalone token.

Enforcement block for a project's `AGENTS.md`/`CLAUDE.md`: before modifying
any file run `code_health_review` and note score/issues (below 5 narrow
scope; 5–7 no broad refactors); after each change run `code_health_score`
and fix regressions before continuing, never declaring done on a dropped
score; before commit run the safeguard; before PR run `analyze_change_set`.

Anti-patterns vs correct loop: editing first and checking later; ignoring a
score drop because tests pass; broad drive-by cleanup on a red-score file
(below 5). Correct: review → small change → score → commit safeguard →
analyze_change_set.

## Pairing with neighbouring skills

| Skill/flow | Division of labour |
|---|---|
| coding-standards | Style/naming vs Code Health structure/complexity |
| plankton-code-quality | Write-time lint/format vs pre/post structural gate |
| verification-loop / quality gate | Add structural regression check before "done" |
| security-review | Security vs maintainability; use both when relevant |
| tdd-workflow | Tests pass ≠ healthy design; check score after refactors |
| documentation-lookup | Library docs; orthogonal |

## Verification gate

- [ ] Server confirmed connected; token from environment, never committed
- [ ] Baseline review recorded before first edit to each target file
- [ ] Score checked after each change; no net regression left unfixed
- [ ] Commit safeguard and change-set analysis run at their gates
- [ ] If MCP unavailable: skip declared to the user, no invented scores,
      lint/tests used as the interim gate
