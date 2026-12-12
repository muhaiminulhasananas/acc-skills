---
name: plankton-code-quality
description: Set up and tune Plankton-style write-time code quality enforcement — formatters and linters running on every file edit via hooks, tiered model delegation for violations that can't be auto-fixed, and guards against weakening linter configs to pass. Use when adding edit-time formatting/linting/auto-fix hooks, protecting lint configs from agent edits, or routing fix work by violation complexity.
---

# Plankton Code Quality

Catch style and lint problems at the moment a file is written, not at commit
time. The pattern: a post-edit hook formats silently, collects whatever
remains as structured violations, delegates fixes to a model tier matched to
the violation's difficulty, then re-checks. The main agent only hears about
what could not be fixed.

## The three passes

1. **Format** — run the project's formatters (e.g. Ruff format, Biome,
   shfmt, Taplo, markdownlint). Silent; this alone clears a large share of
   findings.
2. **Collect** — run linters, gather unfixable violations as JSON
   (`line, column, code, message, linter`). Still silent.
3. **Delegate + verify** — hand the JSON to a subprocess model:
   - small/fast tier: formatting, imports, simple style codes
   - mid tier: complexity and refactoring findings
   - strongest tier: type-system and deep-reasoning findings
   Give each tier a timeout and turn cap; escalate when violation volume is
   high. Re-run passes 1–2 afterwards. Clean → exit 0 silently; leftovers →
   exit non-zero with a short count so the main agent fixes them itself.
   Advisory findings (duplication, legacy tooling) report without blocking.

## Guard the rules, not just the code

Agents under pressure edit the linter config instead of the code. Defend in
depth:

- Pre-edit hook blocks changes to lint/format configs (`.ruff.toml`,
  `biome.json`, `.shellcheckrc`, `.yamllint`, `.hadolint.yaml`, …).
- Session-end check diffs configs against git and flags tampering.
- Any config change that suppresses a violation needs explicit human review
  before merge — treat it as a policy change, not a fix.

Optionally enforce one package manager per ecosystem via a pre-command hook
(block the legacy tools, allow read-only exceptions like audit/view). Make
every enforcement bypassable by an explicit, documented env switch
(e.g. skip delegation, skip package-manager guard, debug model routing) so
humans are never trapped by the hook.

## Setup workflow

1. Inventory languages actually present; install only their tools
   (Python: Ruff + uv, optional type/dead-code/security checkers;
   JS/TS: Biome, oxlint if using its complexity rule; Shell: ShellCheck +
   shfmt; YAML/TOML/Markdown/Dockerfile/JSON: their single-purpose linters).
   Review any third-party hook code before installing it — hooks execute on
   every edit.
2. Wire the post-edit hook and the config-protection hooks in the agent's
   settings; disable languages you don't use to keep edits fast.
3. Resolve formatter conflicts: one formatter per file type. If another
   hook already formats JS/TS, pick one owner.
4. Mirror the same commands in CI (format check → lint/type check → fail
   fast in strict mode → publish a remediation summary). Local hooks and CI
   disagreeing is worse than either alone.
5. Tune: delegation off = report-only mode for teams that distrust
   subprocess fixes; volume threshold controls auto-escalation.

## Complexity ratchet (JS/TS example)

Turning on a complexity rule at the linter's default ceiling usually fails
the whole repo on day one. Instead: measure the current worst score, set
the enforced ceiling at or slightly above it as an error, and lower it by
hand in its own commit each time hotspots are simplified. No per-file
suppressions, no grandfathering — the ceiling stops growth everywhere while
it ratchets toward the real target. Note the caveat: a global ceiling
doesn't stop a mid-size function growing up to it. Staging through a
warn-only run first is prudent if the codebase has never been measured.

## Pitfalls

- Subprocess fixes without re-verification — always re-run the linters.
- Timeouts too short for the tier, turning fixable findings into noise.
- Hook latency on every edit: prune languages and heavy checkers.
- Blocking config edits with no legitimate path to change a rule.
- Formatting generated/vendored files; exclude them explicitly.

## Verification gate

- [ ] Edit a file with a deliberate style error: it is fixed silently or
      reported once, not both.
- [ ] Introduce an unfixable violation: main agent sees a concise remainder.
- [ ] Try editing a protected config: blocked or flagged for review.
- [ ] CI runs the same checks and agrees with the local result.
- [ ] Track edits flagged, remediation time, repeat categories, gate blocks.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
