---
name: workspace-surface-audit
description: "Read-only audit of what a workspace and machine can actually do right now — repo, MCP servers, plugins, connectors, environment surfaces, harness setup — ending in prioritized recommendations for skills, hooks, agents, and workflows to add or enable. Use when setting up an agent environment or asking what capabilities are available."
---

# Workspace Surface Audit

Users accumulate tools: MCP servers half-configured, plugins installed and forgotten, connectors authorized for projects long done. This audit inventories the real surface — what's present, what's actually working, what's missing — and turns it into a short, prioritized list of next steps. It is read-only: recommendations, not modifications, unless the user explicitly asks for follow-up implementation.

## Rules

- **Read-only.** Inspect config files, list installed things, run status/health commands. Don't install, enable, disable, or edit anything during the audit.
- **Verify, don't trust listings.** A connector appearing in a config file is not proof it works. Where a cheap, safe status check exists, run it; otherwise mark the item "present, unverified."
- **Never print secrets.** Config files contain tokens. Report that a credential is configured (and where), never its value. If you encounter a secret in plaintext where it shouldn't be, flag the location without reproducing it.
- **Recommend from evidence.** Every recommendation traces to something observed: a gap, a duplication, a broken entry, a workflow the repo implies (e.g. a test suite with no test-running skill/hook).

## Phase 1: Inventory

- **Repo:** language/stack, package manager, test/build/lint commands, CI presence, monorepo or single project, agent instruction files (`CLAUDE.md`, `AGENTS.md`, `.cursorrules`…) and whether they're current.
- **Harness:** which agent tools are in use, installed skills (project + user level), subagents/personas, hooks, slash commands, permission settings that affect workflow.
- **MCP servers:** configured servers, transport, which tools they expose, health if checkable.
- **Connectors/integrations:** authorized services (GitHub, Linear, Drive, chat…), scope of access where visible.
- **Environment:** OS, shell, key CLIs on PATH and versions (git, node/python, docker…), environment variables *names* relevant to tooling (not values).
- **Duplication/overlap:** two tools doing the same job, stale configs pointing at moved paths, plugins for stacks the repo doesn't use.

## Phase 2: Benchmark

Compare the inventory against (a) what the repo's work actually needs and (b) the harness's available catalog of skills/hooks/agents. The interesting output is mismatches: capability needed but absent (no way to run the test suite), capability present but broken (MCP server failing to start), capability present but redundant (three formatters), capability present but risky (over-broad permissions, plaintext tokens).

## Phase 3: Recommendations

Prioritized, each with: what to add/enable/fix/remove, why (the observed evidence), effort (minutes/hours), and expected payoff. Cap the headline list at what the user can act on — five strong recommendations beat twenty observations. Separate "fix what's broken" from "add what's missing" from "remove what's dead weight."

## Output shape

```text
SURFACE      repo/stack · harness · headline counts (skills, MCP, connectors)
WORKING      verified-capable items, briefly
BROKEN/RISKY present but failing, stale, or unsafe — with evidence
GAPS         needed capabilities absent, tied to repo workflows
RECOMMENDATIONS  prioritized: action · why · effort · payoff
NOT CHECKED  anything you couldn't verify and why
```

## Example finding

"MCP server `postgres` is configured in `.mcp.json` but its command points to `./tools/pg-mcp` which doesn't exist — every session logs a startup failure. Fix: update the path or remove the entry (2 minutes). Separately, the repo has a Playwright suite but no skill/hook runs it; adding a pre-PR verification hook would catch UI regressions the current setup misses."

## Verification gate

- Every "working" claim backed by a status check or observed behavior; the rest labeled unverified.
- No secrets reproduced anywhere in the report.
- No files modified during the audit (state this explicitly).
- Recommendations prioritized with effort/payoff, each tied to observed evidence.

## Pitfalls

- Recommending fashionable tools unrelated to this repo's actual workflows.
- Treating config presence as capability.
- Auditing so broadly the report is unusable; depth on the surfaces the user asked about, headlines elsewhere.
- Slipping from audit into implementation because a fix looked easy. Offer; don't just do it.

## Deep reference

### Inventory checklists

**Repo:** languages/frameworks (manifests), package manager + lockfile, build/test/lint/typecheck commands and whether they run, CI provider + workflows, monorepo tooling, env example files, agent instruction files (existence, length, staleness vs current stack), docs structure, git state (branch, remotes, hooks installed).
**Harness:** agent tools in use, skills installed (project/user, count + names), subagents/personas, hooks configured (events + actions), slash commands, permission mode/settings, model configuration where visible.
**MCP:** config files locations, servers listed, transport (stdio/http), command paths exist?, env vars referenced (names only), tools exposed per server if listable, health via safe status/ping where available.
**Connectors:** authorized services, account/workspace scope, last-used signals if available, over-broad scopes (full drive vs folder, admin vs read).
**Environment:** OS/shell, PATH CLIs + versions (git, node, python, docker, cloud CLIs), version managers, disk/toolchain oddities, env var names relevant to tooling.
**Duplication/dead weight:** overlapping formatters/linters, plugins for absent stacks, configs pointing at moved paths, duplicate skills with same trigger, abandoned MCP entries failing every startup.

### Verification techniques (read-only)

Run `--version`/`--help`/status commands; list directories; parse config files (redacting secret values in your notes); check referenced paths exist; check instruction files against reality (commands they cite still exist in package scripts?). Avoid: invoking tools that mutate (deploy, send, delete), authenticating as the user to new services, reading secret values. Where verification would require mutation or credentials, mark "present, unverified" with the reason.

### Benchmarking against need

Derive needed capabilities from the repo's workflows: test suite → test-running skill/hook; UI project → browser/screenshot capability; DB project → migration tooling; content repo → publishing pipeline; team repo → PR/review automation. Compare against catalogs available to the harness (skills, hooks, agents, connectors) — recommend from what exists and is installable, not vaporware. Note licensing/cost where a recommendation involves paid services; flag free-tier limits.

### Recommendation scoring

Each recommendation: action, evidence (what you observed), effort (S <30min / M hours / L days), payoff (time saved, risk reduced, capability unlocked), risk of change. Order: broken-but-relied-upon first, then high-payoff gaps, then dead-weight removal, then nice-to-haves. Cap headline list ~5; appendix the rest. Explicitly separate: fix / add / remove / leave-alone (things that look odd but are fine — saying so prevents churn).

### Output example (condensed)

```text
SURFACE  Next.js monorepo · Claude Code · 23 skills, 4 MCP servers, 6 connectors
WORKING  GitHub + Linear connectors verified; test/lint/build scripts present; 19/23 skills load
BROKEN   MCP `postgres` command path missing (startup error each session);
         CLAUDE.md cites `npm run test:e2e` which no longer exists
RISKY    plaintext API token in .mcp.json (location noted, value not reproduced);
         Drive connector scoped to full account
GAPS     Playwright suite exists, no skill/hook runs it; no DB migration tooling
RECOMMEND 1) Fix/remove postgres MCP (S) 2) Rotate token to env var (S, security)
          3) Add pre-PR verification hook incl. E2E smoke (M) …
NOT CHECKED  connector scopes beyond listing (would need account access)
No files were modified.
```

### Follow-up handling

If user approves recommendations: implement in a separate, explicitly-scoped step (install skill, fix config, add hook), verifying each change works (skill loads, MCP starts, hook fires on a test event). Re-audit the changed surface only. Never bundle implementation into the audit silently.

### Anti-patterns (expanded)

Catalog-driven recommendations unrelated to repo work · presence = capability · secret values in report · audit that modifies · 30-item undifferentiated list · recommending paid tools without cost note · ignoring instruction-file staleness (agents follow it daily).
