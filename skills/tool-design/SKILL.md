---
name: tool-design
description: "Design tools agents can actually use — tool naming, argument schemas, descriptions agents can route on, error messages that enable self-correction, idempotency, safe defaults, and deciding when to merge, split, or remove a tool. Use when the unit of work is a single tool or a tool catalog: writing a new tool, debugging wrong-tool or malformed-call failures, auditing an existing catalog, or designing a script under ~/workspace that an agent will call. Do NOT use for deciding whether work should split across sub-agents, for pipeline architecture, or for trajectory-level token optimisation."
---

# Tool Design (Muse)

Design every tool as a contract between deterministic code and a non-deterministic agent. The agent never reads your source code, your docs, or your intent — it reads one description block and generates a call from it. Every ambiguity in that block is a failure mode no amount of prompt engineering can fix. Every parameter the agent must guess is a wrong call waiting to happen.

The unit of work is a single tool or a tool catalog. Pipeline architecture and project shape belong elsewhere; whether work splits across sub-agents belongs elsewhere; trajectory-level token weight belongs elsewhere. This skill owns the interface layer: the name, the schema, the description, the errors, and the decision to add, merge, split, or remove a tool.

## When to use

- Writing a new tool: a connector CLI wrapper, a Python script under `~/workspace` an agent will call, a new function in an app (ShopExample order lookup, a Stripe refund helper, a ExampleApp sync step).
- Debugging failures: the agent picked the wrong tool, generated a malformed call, or retried the same failing call in a loop.
- Auditing a catalog: overlapping tools, names that collide, descriptions that have rotted as the API changed.
- Deciding whether to add a tool at all — or to delete one and let a primitive do the job.
- Designing error messages so the agent can self-correct instead of failing silently.

## When NOT to use

- Deciding whether the work should split across sub-agents — that is a multi-agent question, not a tool question.
- Pipeline or project architecture ("what stages should this workflow have").
- Reducing the token weight of accumulated tool outputs across a long trajectory.
- A single quick fix to one description with no audit needed — fix it directly, don't run the full skill.

## The contract — what every tool must carry

A tool ships only when all six are true. The Verify phase enforces them with `scripts/tool_audit.py`; a tool that fails a P0 gate does not ship.

1. **Name** — verb-noun, `snake_case`, namespaced when the catalog spans domains (`stripe_refund`, `shop-example_order_get`). One name, one job.
2. **Description** — answers four questions: what it does, when to use it (triggers), what inputs it takes (with format examples), what it returns (success and error shapes).
3. **Schema** — every parameter has a type, a constraint, a default or a reason it has none, and a format example. ≤ 10 parameters; if it needs more, split it. Required parameters ≤ 5.
4. **Returns** — success payload documented with field names and types; large outputs offer a concise mode or a file-reference mode (write the full result to a file, return the path).
5. **Errors** — every error has a stable `UPPER_SNAKE` code, a category, what was received vs what was expected, a concrete correction, and whether retrying can help. No bare "failed".
6. **Safety** — destructive or money-moving tools are idempotent (an `idempotency_key` parameter, same key → same result, never a double charge or double send) and default to `dry_run=true` or require an explicit confirm flag. Nothing irreversible runs on a default.

## Core principles

- **Consolidation.** If a human engineer cannot say definitively which tool to use in a given situation, an agent cannot either. Merge overlapping tools until each has one unambiguous purpose. Merge sequential steps of one workflow into one tool so the agent never has to chain calls in the right order. Keep tools separate only when they do fundamentally different things or must be callable independently.
- **Reduction.** Before adding a specialised tool, ask whether a primitive already does the job. A shell plus `grep`/`cat`/`find` over well-documented files beats seventeen narrow tools — the Vercel d0 text-to-SQL rebuild cut a 17-tool agent to 2 primitive tools and measured faster, more reliable runs. Prefer primitives when the data layer is well documented and the model can navigate it; keep specialised tools when the data is messy, the domain needs knowledge the model lacks, or safety must constrain the action.
- **Descriptions are prompts.** The description is injected into the agent's context and steers its reasoning. Write it for the agent, not for a human reader: concrete triggers, concrete formats (`CUST-######`, `YYYY-MM-DD`), concrete examples — never "helps with" or "can be used for".
- **Safe defaults.** A default must produce a useful, harmless result. The safe action is the default action; the dangerous action requires an explicit flag.
- **Composability.** A tool's output must be usable as another tool's input: stable field names, machine-readable shapes, file paths instead of pasted blobs for large results.
- **Descriptions rot.** A description is code: version it, review it whenever the underlying API changes, and re-audit it on a schedule. A description that no longer matches the tool is worse than no description.

## Phases — one subagent per phase

Every phase reads `references/tool-spec-template.md` and follows it. Every agent brief carries WHO, WHY, WHAT (with boundaries), TODAY's date, and HOW.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Inventory | `skills/inventory/SKILL.md` | Map the real tool surface the agent will actually call; find overlaps, collisions, and dead tools |
| 2. Contract | `skills/contract/SKILL.md` | Draft the tool contract: name, schema, description, defaults, idempotency, return shape |
| 3. Errors | `skills/errors/SKILL.md` | Design the error taxonomy and every error message with recovery guidance |
| 4. Consolidate | `skills/consolidate/SKILL.md` | Merge / split / keep decision per tool, overlap matrix, reduction test |
| 5. Verify | `skills/verify/SKILL.md` | Dry-run test cases, `scripts/tool_audit.py` gate (≥ 0.80, zero P0 failures), description-rot check |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files on disk before the next phase starts. Inventory and Contract may overlap in one turn only when the catalog is a single new tool with nothing to inventory.

## Budgets — fixed, stated up front

- One tool design run covers **one catalog or one new tool**. A second catalog is a second run.
- Inventory reads at most **30 existing tool definitions**; beyond that, sample the most-used 30 and say so.
- Contract drafts at most **3 candidate names** per tool and **1 schema**; alternatives go in the notes, not in parallel drafts.
- Verify runs at most **12 dry-run test cases** per tool (happy path, each error code once, one malformed call, one retry-after-failure).
- Stop conditions: if the underlying API or CLI the tool wraps does not exist or cannot be read, stop and say so — never design a tool around an imagined capability. If two tools genuinely overlap and neither can be removed for a stated reason, record the reason; do not pretend the overlap is resolved.

## Worked examples

**Example 1 — a new tool, ShopExample order lookup.** the user needs an agent-callable way to check a ShopExample order's status. Inventory finds no existing tool; the Supabase orders table is the source. Contract drafts `shop-example_order_get` with one required parameter (`order_id`, format `ORD-######`) and a `format` parameter defaulting to `concise`. Errors covers `ORDER_NOT_FOUND` with the expected format and a suggestion to list recent orders. Verify runs the dry-run cases including a malformed ID and a missing order; `tool_audit.py` scores 0.92; the tool ships with its spec saved under `~/workspace/tools/`.

**Example 2 — a money tool, Stripe refund.** A refund tool is destructive and money-moving, so Contract requires an `idempotency_key` parameter and `dry_run=true` by default; the agent must pass `dry_run=false` explicitly to execute. Errors distinguishes `REFUND_ALREADY_PROCESSED` (not retryable — return the original result) from `RATE_LIMITED` (retryable after the stated wait). Verify includes a double-call test with the same key: the second call must not create a second refund.

**Example 3 — consolidation.** An agent keeps picking the wrong tool among `list_users`, `list_events`, and `create_event`. Inventory maps the overlap; Consolidate merges them into `schedule_event` (find availability and schedule in one call) and deletes the three narrow tools; Verify re-runs the failing requests against the new catalog and confirms the agent now routes correctly.

## Rules that never bend

- Never invent a tool Muse doesn't have. Ground every design in the real surface: `references/muse-tool-surface.md` lists it. A design that assumes a capability that doesn't exist is a failed design.
- Never design a tool that sends email, messages, posts, or payments without an approval gate and a dry-run default. Approval before any outward action.
- Never put a password, token, or secret in a tool description, a schema, an example, or a script. Examples use placeholders (`CUST-000001`, `sk_test_...` is never written out).
- Never claim a tool was tested unless the dry-run cases actually ran. "Designed" is not "verified".
- A tool description is not documentation for humans — it is the agent's only contract. If it doesn't answer what / when / inputs / returns, it isn't finished.
- Token discipline: descriptions stay short and concrete (aim ≤ 150 words for the routing description); large results return by file reference, not by pasting.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.read` / `muse.exec` — read the real tool surface: connector CLIs under `/opt/hatch/bin`, scripts under `~/.claude/skills/*/scripts/`, existing tool definitions.
- `muse.skill_search` — check whether a neighbouring skill already owns part of the job before designing a tool for it.
- `scripts/tool_audit.py` — deterministic audit gate; run in Verify, never skipped.
- `artifact` tools — write the finished tool spec as a document when the user asked for a file.

## References

- `references/tool-spec-template.md` — the JSON spec template, description template, error taxonomy, and the audit checklist every phase uses.
- `references/muse-tool-surface.md` — Muse's real tool surface: what a designed tool can actually call.
