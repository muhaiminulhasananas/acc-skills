---
name: codehealth-mcp
description: Use CodeScene Code Health via its MCP server as a structural maintainability gate — review before editing, check score deltas after changes, safeguard commits, and analyse change sets before PRs. Use when reviewing code quality, refactoring, checking whether AI edits degraded a file, or gating commits/PRs on maintainability.
---

# Code Health MCP (CodeScene)

Lint checks style; tests check behaviour; neither notices a file becoming structurally unmaintainable. Code Health scores (1–10) fill that gap — used as a before/after delta gate around edits, not as a vanity metric.

## Setup and boundaries

- The MCP server is **opt-in**: add it to your harness config yourself (stdio via `npx -y @codescene/codehealth-mcp` or your host's equivalent). Nothing here auto-enables it.
- Auth uses your own `CS_ACCESS_TOKEN` from the environment/secret store. Never commit tokens, paste them into prompts, or put them in repo config files.
- Tools analyse the local paths/branch context you pass. Don't point them at secrets or code you aren't authorised to share with the service; check the vendor's privacy terms for standalone mode.
- **If the server is unavailable** (offline, bad token, crash): say the check was skipped. Never invent scores. Continue only with the user's explicit approval, leaning on lint/tests meanwhile.

## The loop

1. **Before editing** a file — especially hotspots, legacy modules, unfamiliar code — run `code_health_review`. Record baseline score and named smells.
2. **Scope by score**: below 5, minimal diff only, no drive-by cleanup; 5–7, targeted change, no broad refactor; above 7, refactoring is safer — still verify after.
3. **After each change**, run `code_health_score` on the same file and compare with baseline. A regression gets fixed before moving on; "tests pass" does not excuse a structural drop, and the task isn't done while the score is below where it started (unless the user explicitly accepts the trade-off, recorded).
4. **Before commit**, run `pre_commit_code_health_safeguard`.
5. **Before PR**, run `analyze_change_set` against the base branch.

Score bands: 9–10 healthy, 4–8.9 carrying debt, 1–3.9 severe. Use standalone tools only; platform-only features (repo-wide hotspot lists, delta analysis) aren't available in that mode — don't reference them as if they were.

## Interpreting results honestly

- A score is a signal about structure (complexity, coupling, duplication, size), not correctness or security. Pair with tests, lint, and security review; none substitutes for another.
- Chasing 10.0 by contorting code is gaming. The gate is "no regression, smells addressed where the change touches them", not perfection.
- Pre-existing debt in untouched code isn't yours to fix inside an unrelated change — note it, scope narrowly, propose follow-up.

## Example

Refactoring a module scoring 4.8: review names two smells (deep nesting, duplicated validation). Extract validation, flatten nesting in small steps, re-scoring after each: 4.8 → 6.1 → 7.4. Commit safeguard passes; change-set analysis shows no other file regressed. Report includes baseline, final, and what changed — not just "improved".

Project instruction snippet worth adopting:

```markdown
## Code health
Before modifying a file, run code_health_review and note the score.
Below 5: minimal diff. 5–7: no broad refactors.
After changes, run code_health_score; fix regressions before finishing.
Before commit: pre_commit_code_health_safeguard. Before PR: analyze_change_set.
```

## Verification gate

- [ ] Baseline recorded before edits; delta checked after
- [ ] Commit/PR safeguards run, or their absence explicitly reported
- [ ] No score quoted that a tool didn't return
- [ ] Token handling clean; analysed paths authorised

## Pitfalls

Editing first and checking later; ignoring a score drop because tests pass; broad refactors in red-score files; treating the score as a quality proof; enabling the server silently in shared config; committing credentials.

## Deep-dive reference

See [`references/setup-scores-and-loop.md`](references/setup-scores-and-loop.md) for setup and token handling, standalone tools, score bands, review→score→safeguard→change-set loop.
