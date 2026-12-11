---
name: contract
description: "Use in a tool-design run after Inventory, when the gap is known: draft the tool contract — verb-noun name, argument schema with types, constraints, defaults and format examples, routing description answering what/when/inputs/returns, return shape, and idempotency plus safe defaults for destructive tools. Returns one JSON tool spec the Errors and Verify phases build on."
---

# Contract (Tool Design, Phase 2)

Your job: turn the gap Inventory found into one precise contract an agent can call correctly from the description alone. You write the name, the schema, the description, and the return shape. You do not write error messages (Errors phase) and you do not decide merges or splits (Consolidate phase).

## What you receive

Inventory's report (the gap, the overlaps, the ground check), the user's goal, and today's date. Read `references/tool-spec-template.md` — the spec template and description template are mandatory, not suggestions.

## Steps

### 1. Name it — at most 3 candidates, pick 1

- Verb-noun, `snake_case`: `shop-example_order_get`, `stripe_refund_create`, `csv_facts_extract`.
- Namespaced when the catalog spans domains (`stripe_*`, `shop-example_*`); flat only when the catalog is single-domain.
- Test each candidate: say it aloud as an instruction ("Use X to …"). If the sentence needs extra words to say what X does, the name is vague — discard it.
- Record the 2 rejected candidates and why, in one line each.

### 2. Schema — every parameter earns its place

- For each parameter: name (self-documenting, full words, consistent with sibling tools — always `customer_id`, never sometimes `id`), type, constraints (pattern, range, enum), default or an explicit reason it has none, and a format example (`CUST-######`, `YYYY-MM-DD`).
- Limits: ≤ 10 parameters total, ≤ 5 required. More than that means the tool does two jobs — note it for Consolidate instead of forcing it.
- Group rarely-used options into one `options` object; never inflate the top-level parameter list.
- Enums use one vocabulary across the catalog: `format` is `concise` | `detailed` everywhere, never `short` | `long` in one tool and `brief` | `complete` in another.

### 3. Description — the four questions, in order

Write the routing description (aim ≤ 150 words) so it answers, in this order: what the tool does (no "helps with"), when to use it (direct triggers and indirect signals), what inputs it takes (with format examples), what it returns (success shape and the error codes it can raise). A description that misses any of the four is unfinished — say which one is missing rather than shipping it.

### 4. Return shape — composable, not chatty

- Success payload: field names, types, and one example object. Field names are stable across tools (`id`, `status`, `created_at` mean the same thing everywhere).
- Large outputs: default to `format=concise` (key fields only) or file-reference mode (write the full result to a file under `~/workspace`, return the path). Never design a tool that pastes a large blob into context by default.
- The output must be usable as another tool's input: machine-readable JSON, no prose wrapper around the payload.

### 5. Safety — idempotency and defaults, decided here

- Destructive or money-moving tool (send, charge, refund, delete, publish): add an `idempotency_key` parameter (same key → same result, never a double effect) and default `dry_run=true` — the agent must pass `dry_run=false` explicitly to execute. No exceptions.
- Read-only tool: no idempotency key needed; say so in one line.
- Record the safety decision in the spec (`destructive: true/false`, `idempotent: true/false`, `dry_run_default: true/false`).

## Return schema

One JSON tool spec, exactly per `references/tool-spec-template.md` (`name`, `description`, `triggers`, `parameters`, `returns`, `errors: []` left empty for the Errors phase, `safety` block, `rejected_names`), plus a one-paragraph note stating the design choices that need Consolidate's or Errors' attention.

## Rules that never bend

- Ground every parameter in the real capability Inventory verified. A parameter the underlying API does not accept is a lie in the contract — remove it.
- Never invent a tool Muse doesn't have. Check `references/muse-tool-surface.md` before assuming a capability.
- Never put a password, token, or secret in the spec, the description, or an example. Placeholders only.
- A default must be safe and useful. If no safe default exists, the parameter is required and the spec says why.
