---
name: agent-sort
description: Decide what an agent setup should actually load for a specific repository by sorting skills, commands, rules, hooks, and extras into an always-loaded DAILY set and a searchable LIBRARY set, every decision backed by evidence from the codebase. Use when a full bundle install is noisy, a repo drifted into the wrong stack's rules, or a team wants a repeatable, defensible trim instead of hand-curating.
---

# Agent Sort: Load What the Repo Earns

A full agent bundle loads guidance for every stack you *might* use. The
cost is real: context spent on irrelevant rules, hooks firing for languages
you don't write, advice that contradicts your actual framework. Sorting
fixes that with evidence, not taste: the repository itself says what it
needs.

## The Two Buckets

- **DAILY** — loaded every session. Earned by clear evidence the repo uses
  that stack/workflow constantly, or by being genuinely stack-agnostic
  (e.g. careful-debugging guidance).
- **LIBRARY** — kept, searchable, loadable on demand, but not in the
  default context. LIBRARY is not deletion; it's a demotion from
  "always" to "when relevant".

Two buckets only. A third "maybe" bucket is where decisions go to die —
if it's not clearly daily, it's library until evidence changes.

## Non-Negotiables

- The current repo is the source of truth — not the team's other projects,
  not what the stack "usually" includes, not personal preference.
- Every DAILY call cites concrete evidence (file counts, configs,
  manifests). No evidence, no promotion.
- Never install hooks/rules/scripts the repo cannot run (wrong OS, missing
  runtime, absent tooling).
- Work within the install system already in use; don't invent a second one.

## Step 1: Read the Repo Before Sorting Anything

Establish the real stack:

```bash
rg --files | sed 's/.*\.//' | sort | uniq -c | sort -rn | head -30
ls package.json pyproject.toml Cargo.toml go.mod pubspec.yaml 2>/dev/null
rg -n "typescript|react|next|django|spring|flutter|swift|kotlin" \
  --glob '*.{json,toml,yaml,yml}' | head -40
```

Capture: languages by volume, frameworks, package manager + lockfile, test
and lint/format stack, CI/hooks already configured, deployment surface,
and any docs that explicitly describe the stack. Also note what's *absent*
— zero Python files is evidence too.

## Step 2: Review in Passes

Sort each surface separately so nothing hides: agents, skills, commands,
rules, hooks/scripts, extras (contexts, templates, MCP configs, examples).
Run passes in parallel subagents if available; sequentially is fine.
Each pass produces rows in one shared evidence table:

```
component                    | type  | bucket  | evidence                              | why
skills/frontend-patterns     | skill | DAILY   | 214 .tsx files, next.config.ts        | core stack
skills/django-patterns       | skill | LIBRARY | no .py files, no pyproject.toml       | off-stack
rules/typescript/*           | rules | DAILY   | tsconfig.json, package.json           | active TS repo
hooks/python-format          | hook  | LIBRARY | no Python in repo; hook can't fire    | incompatible
skills/debugging-discipline  | skill | DAILY   | stack-agnostic, used weekly           | general value
```

## Step 3: Apply the Promotion Test

Promote to DAILY only if at least one holds:

- The repo demonstrably uses the matching language/framework/workflow.
- The component is stack-agnostic and used in most sessions.
- The repo already depends on the runtime/integration it supports.

Demote to LIBRARY when it's off-stack, plausible-but-rare ("we might add
mobile someday"), or context-expensive relative to its hit rate. When torn,
demote: library items are one search away, while daily bloat taxes every
single session. You can always promote later with fresh evidence.

Watch for drift specifically: rules/hooks for a language the repo migrated
away from are worse than useless — they actively mislead. Flag those for
removal from the active set even if they stay in the library.

## Step 4: Turn the Sort Into an Install Plan

- DAILY skills/rules → installed/kept in the project's agent config;
  rules only for languages actually present.
- DAILY commands → keep as explicit entry points only if still used.
- DAILY hooks/scripts → only the compatible, runnable ones.
- LIBRARY → reachable via search or a small router skill (below); not loaded.
- If a selective-install plan already exists, update it in place.

Optional **library router**: one small skill that explains DAILY vs LIBRARY,
groups library items by trigger keywords, and says where they live. It must
*point at* library content, never copy it — a router that duplicates every
skill body recreates the bloat you just removed.

## Step 5: Verify the Result

- Every DAILY item exists where the plan says it does.
- No stale-language rules or incompatible hooks remain active.
- A fresh session loads the daily set and nothing from the library.
- Spot-check two or three evidence claims against the repo (counts drift).

## Report

```
STACK:      languages/frameworks/runtime in one or two lines
DAILY:      count + items, each with its evidence
LIBRARY:    count + items, each with its reason
PLAN:       install / remove / route actions taken or proposed
VERIFIED:   checks run, stale surfaces removed, open questions
```

## Pitfalls

- Sorting by what feels useful instead of what the repo shows.
- Treating LIBRARY as a trash can and deleting things people still need.
- Promoting for a hypothetical future stack ("we'll add Rust eventually").
- Sorting once and never again — re-sort after major stack changes.
- A router skill that inlines the library it was meant to point to.

Handoffs: interactive install/repair → your configure/install skill;
overlap/catalog cleanup → a stocktake skill; broader context trimming →
a compaction skill.
