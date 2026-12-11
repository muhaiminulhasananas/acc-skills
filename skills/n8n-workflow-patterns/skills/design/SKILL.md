---
name: n8n-workflow-patterns-design
description: "Phase 2 of n8n-workflow-patterns — turn the selected pattern into a node skeleton, a data contract, and an importable workflow JSON file, reading only the catalog entry the job needs."
---

# Design (n8n Workflow Patterns, Phase 2)

Turn the selection record into a buildable design and a workflow JSON file. Read exactly one catalog entry — the chosen pattern's — plus Pattern 9 if the design needs error-shape detail. Never read the whole catalog.

## Inputs

- The selection record from Phase 1 (route, pattern, tier, unknowns, assumptions).
- `references/pattern-catalog.md` — the chosen pattern's entry only.

## Budgets

- Max 2 reads of the catalog entry; max 1 `browser.search` + 1 `browser.open` for a node or provider doc the catalog does not cover. If the doc cannot be found, record the gap and design with the catalog alone — never guess a node type or a `typeVersion`.
- Workflow JSON: one file per workflow, written under `~/workspace/` with a descriptive name (`<slug>-workflow.json`). Validate it with `python3 -m json.tool` before handing off.

## Steps

1. **Draw the spine.** Trigger → process → deliver, in the pattern's shape, as a one-line diagram and a node list. Name every node with a descriptive name (what it does, not its type — "Verify Stripe signature", not "IF").
2. **Write the data contract.** For each node boundary: what fields arrive, what fields leave, in what shape. Webhook data lives under `$json.body`; the AI agent answers in `$json.output`; write nodes that return nothing need `alwaysOutputData` when downstream needs the result. A boundary with no contract is a guess — write it down or mark it unknown.
3. **Pick nodes, native first.** Filter, IF, Switch, Edit Fields, Summarize, Aggregate, Merge, Remove Duplicates, Sort, Limit before Code. A Code node needs a one-line `Why Code:` note, and it must be "Run Once for All Items" unless the design proves per-item is required.
4. **Author the workflow JSON.** Full node type forms (`n8n-nodes-base.webhook`, `@n8n/n8n-nodes-langchain.agent`), unique node IDs, `connections` object wiring every output to its destination, `settings` (execution order v1, timezone, timeout). Omit the `credentials` block entirely when the real credential ID is unknown — a placeholder ID disables the credential selector in the n8n UI. Never put a secret, token, or password anywhere in the JSON. On Route B, author the Zapier equivalent instead: trigger → action steps → filter/paths, as a step list the user can build in Zapier.
5. **Name the idempotency key.** Every pattern that writes names one (event ID, sync window, job ID, approval request ID). If the design cannot name one, stop and return to Phase 1 — the design is not ready.
6. **Hand off** the JSON path + the spine + the data contract + the idempotency key to Phase 3. Do not activate, do not test — that is Phase 4, after hardening.

## Return contract

```
Workflow file: <path> (Route A) / Zapier step list (Route B)
Spine: <one-line diagram>
Nodes: <count> — <node names in order>
Data contract: <per-boundary fields, or link to the handoff doc>
Idempotency key: <what it is>
Why Code: <one line per Code node, or "no Code nodes">
Open design questions: <list>
```
