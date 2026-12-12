# Plankton code quality — deep reference

Companion to SKILL.md. Write-time formatting/linting/auto-fix on every file
edit via hooks (Plankton, credit @alxfazio): three-phase architecture,
config protection against rule-gaming, package-manager enforcement, setup,
language tooling, coexistence with other hook systems, configuration,
complexity ratchet, metrics, and verification.

## When to use

Automatic formatting/linting on every edit (not just commit time); defence
against agents weakening linter configs to pass instead of fixing code;
tiered model routing for fixes (small model for style, mid for logic, large
for types); multi-language repos (Python, TypeScript, Shell, YAML, JSON,
TOML, Markdown, Dockerfile). Manual installation from its repository —
review the code before installing; there is no magic install command, hooks
in `.claude/settings.json` activate when the agent runs in that directory.

## Three-phase architecture

Every edit/write triggers a PostToolUse hook (`multi_linter.sh`):
1. **Format** — deterministic formatters fix style silently.
2. **Lint** — linters report violations by category/severity.
3. **Delegate fixes** — remaining violations go to a subprocess model chosen
   by complexity (tiered routing), which edits and re-lints.

What the main agent sees:

| Scenario | Agent sees | Hook exit |
|---|---|---|
| No violations | nothing | 0 |
| All fixed by subprocess | nothing | 0 |
| Violations remain | `[hook] N violation(s) remain` | 2 |
| Advisory (duplicates, old tooling) | `[hook:advisory] …` | 0 |

Design intent: most quality problems resolve transparently; the main
agent's context is spent only on what automation could not fix. Exit 2
surfaces the remainder as actionable feedback rather than silent failure.

## Config protection (anti rule-gaming)

Agents (and tired humans) will edit `.ruff.toml` or `biome.json` to disable
rules rather than fix code. Three layers block this:
1. PreToolUse hook (`protect_linter_configs.sh`) blocks edits to linter
   configs before they happen.
2. Stop hook (`stop_config_guardian.sh`) detects config changes via
   `git diff` at session end — catches anything layer 1 missed.
3. Protected-files list: `.ruff.toml`, `biome.json`, `.shellcheckrc`,
   `.yamllint`, `.hadolint.yaml`, and peers (`.eslintrc*`,
   `prettier.config*`, `tsconfig.json`, `pyproject.toml` in the tamper-guard
   variant).

Legitimate config changes are still possible — as explicit, reviewed changes
in their own commit, never bundled silently with the code that needed the
rule weakened. During quality enforcement, flag config changes in the same
iteration; if a config change suppresses violations, require explicit review
before merge.

## Package-manager enforcement

Canonical tools only, to stop lockfile chaos: Python `pip/pip3/poetry/pipenv`
blocked in favour of `uv`; JS `npm/yarn/pnpm` blocked in favour of `bun`,
with allowed exceptions `npm audit`, `npm view`, `npm publish`. Bypass env
`HOOK_SKIP_PM=1` exists for emergencies — its use should be visible in logs,
not routine. Adapt the table to your stack; the principle is one lockfile,
one tool, enforced at write/command time rather than in review comments.

## Setup

Quick start: install core dependencies + per-language linters (below), start
the agent in the Plankton directory — hooks activate automatically.
Per-project integration: copy `.claude/hooks/`, copy the hook configuration
from `.claude/settings.json` (merge, do not replace existing hooks), copy
linter config files. Then verify with a deliberately misformatted file.

| Language | Required | Optional |
|---|---|---|
| Python | `ruff`, `uv` | `ty` (types), `vulture` (dead code), `bandit` (security) |
| TypeScript/JS | `biome`; `oxlint` ≥1.37.0 when using `complexity` | `semgrep`, `knip` (dead exports) |
| Shell | `shellcheck`, `shfmt` | — |
| YAML | `yamllint` | — |
| Markdown | `markdownlint-cli2` | — |
| Dockerfile | `hadolint` ≥2.12.0 | — |
| TOML | `taplo` | — |
| JSON | `jaq` | — |

Language gate preferences: TS/JS Biome preferred, Prettier fallback; Python
Ruff format/check; Go `gofmt`. Disable languages you do not use — every
enabled linter is latency on every edit.

## Coexistence with other hook systems (ECC example)

Complementary, not overlapping, when divided by concern: general agent
toolkit (agents/skills/commands, PostToolUse Prettier/tsc, security review,
package-manager detection) vs Plankton (20+ linters + subprocess fixes,
Bandit/Semgrep, config protection, package-manager *enforcement*, pre-commit
CI hooks, automatic model routing). Recommended combination: toolkit for
workflow, Plankton for write-time quality. Avoiding conflicts: two
formatters on the same file type fight (e.g. Prettier hook vs Biome) —
disable the overlapping one (Biome is more comprehensive for JS/TS) and let
each system own distinct file types/concerns. One formatter per language,
one owner per hook event, documented.

## Configuration reference

`.claude/hooks/config.json` controls behaviour: per-language enable/disable
(speed), `volume_threshold` (violations above this auto-escalate to a higher
model tier), `subprocess_delegation: false` (skip phase 3, report only).
Environment overrides:

| Variable | Purpose |
|---|---|
| `HOOK_SKIP_SUBPROCESS=1` | skip phase 3, report violations directly |
| `HOOK_SUBPROCESS_TIMEOUT=N` | override tier timeout |
| `HOOK_DEBUG_MODEL=1` | log model-selection decisions |
| `HOOK_SKIP_PM=1` | bypass package-manager enforcement |

Model routing by violation class: style/format → small/fast tier; logic and
complexity (Python ruff C901/PLR, JS/TS oxlint `complexity`) → mid tier;
type errors → large tier. Volume escalates tier via `volume_threshold`.
Timeouts per tier prevent a fix subprocess hanging the edit loop; on timeout,
violations are reported to the main agent instead.

## Complexity ratchet (JS/TS worked example)

oxlint's `complexity` rule (ported from ESLint's) lives in the restriction
category, not enabled by default; available in oxlint ≥1.37.0, default
`max: 20`. When adopting it, oxlint becomes a required dependency; add the
rule to the project's existing oxlint config (`.oxlintrc.json`,
`.oxlintrc.jsonc`, `oxlint.config.ts/.mts`) — never create a second config
file in the same directory. Route its violations to the same mid tier as
Python C901/PLR: a complexity violation is a refactoring job either way.

Ratchet technique, from a real adoption (Hunk PR #861, merged 2026-08-26):
worst function scored 78, next 76; they enforced `"error", { "max": 80 }` —
an initial regression ceiling with headroom, wired into existing lint CI.
Procedure:
1. Measure the current worst score (the linter reports it when the rule is
   on). Never start at the linter default 20 on a legacy codebase — that
   floods CI with pre-existing violations and teaches everyone to ignore it.
2. Set the enforced ceiling at/above the measured worst (+ small headroom),
   as `"error"`. Optionally stage one CI run at `"warn"` first if the team
   has never measured — reasonable practice, though the cited PR went
   straight to error; attribute honestly.
3. Never grandfather: the ceiling is global, no per-function exemptions —
   a function at 40 today still cannot cross the ceiling later.
4. Never blanket-suppress with disable comments to make the gate pass.
5. Each time a hotspot is refactored down, re-measure the global maximum and
   lower the ceiling by hand (own commit) to a value still ≥ every remaining
   score. The ceiling walks toward 20 over time instead of sitting at 80.
Caveat: a global ceiling does not stop a below-ceiling function growing up
to it — pair with review attention on complexity deltas in PRs.

The same ratchet applies to any metric: coverage floors, bundle size,
warning counts — measure, set ceiling at reality, tighten monotonically.

## CI integration and health metrics

Write-time hooks are the fast loop; CI is the proof: same linters in
pre-commit/CI so `--no-verify` or a missing local setup cannot merge
violations. Track: edits flagged by gates, average remediation time, repeat
violations by category (signals a rule to automate or a guideline to teach),
merge blocks due to gate failures. Rising advisory counts (duplicates, old
tooling) are backlog, not noise.

## Pitfalls

- Formatter wars from two systems owning one language (pick one owner).
- Subprocess fixes that change semantics: lint-fix diffs still need tests;
  run the affected test suite after auto-fix, not just re-lint.
- Hook latency: 20 linters × every edit adds up — disable unused languages,
  cache, and keep phase 1/2 deterministic and fast; reserve model calls for
  real violations.
- Config protection blocking legitimate work without an escape hatch:
  document the reviewed-change path.
- Treating advisory output as failure (exit 0) or remaining violations as
  ignorable (exit 2 must be addressed).

## Verification gate

- Misformatted file → auto-formatted, agent sees nothing, exit 0.
- Lint violation fixable by subprocess → fixed, nothing surfaced.
- Unfixable violation → `[hook] N violation(s) remain`, exit 2.
- Edit to protected config → blocked pre-tool; config change via shell →
  caught by stop guardian diff.
- Blocked package manager → refused with canonical alternative named;
  allowed exceptions (`npm audit`) pass.
- CI runs identical gates; complexity ceiling matches measured maximum.
