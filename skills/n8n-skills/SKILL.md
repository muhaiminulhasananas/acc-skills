---
name: n8n-skills
description: "Use when building, fixing, or improving an n8n workflow — general n8n workflow building: nodes, triggers, data mapping, debugging executions, and best practices for reliable automations. Triggers on phrases like 'build an n8n workflow', 'automate this with n8n', 'my n8n workflow failed', 'which n8n node', 'n8n data mapping', or 'n8n vs Zapier'. Do NOT use for a one-off Zapier automation when no n8n instance exists, for running or hosting n8n itself, or for connecting any account — this skill authors and debugs workflows, it does not execute them."
---

# n8n Skills (Muse)

Build reliable n8n workflows — one phase at a time, one dedicated agent per phase — with a deterministic method the GitHub original does not have: scope first, design the data flow before touching a node, author the workflow as importable JSON, debug from real execution output, and verify reliability before activation.

## What this skill is, and what it is not

- **It is:** a workflow-building method. It turns "automate X" into a scoped design, a node-by-node build, an importable workflow JSON file, and a debugged, verified automation.
- **It is not:** an n8n runner. Muse has **no n8n connector** and cannot execute, host, or import a workflow into your n8n instance. You run the workflow in n8n; Muse authors it, checks it, and debugs it from what n8n shows you.
- **What you need to run anything:** an n8n instance — n8n Cloud (hosted, paid) or a self-hosted n8n (Docker/VPS). Without one, nothing here can execute. If you do not have one and do not want to set one up, use **Zapier** instead — it is already connected here and covers most simple automations. Phase 1 (scoping) makes that call explicitly; see "n8n vs Zapier" below.

## When to use

- The user asks to build, change, or understand an n8n workflow.
- An n8n workflow failed, behaves wrongly, or is unreliable, and the user pastes an error or execution output.
- The user asks which node to use, how data flows between nodes, or how to write an n8n expression.
- The user asks whether to use n8n or Zapier for an automation.

## When NOT to use

- A one-off automation with no n8n instance and no wish to set one up — use Zapier (connected) instead.
- Running, hosting, or installing n8n — this skill does not do that; say so and point at n8n Cloud or the self-host Docker setup.
- A single quick fact about one node — answer with `browser.search` / `browser.open` on docs.n8n.io directly, no phases.
- Connecting an account or entering credentials — never do that, never ask for a password or API key in chat. Credentials are created by the user inside n8n.

## n8n vs Zapier — the honest call (decided in Phase 1, not assumed)

| | n8n | Zapier (connected here) |
|---|---|---|
| Needs | An n8n instance (Cloud or self-hosted) | Nothing new — already connected |
| Best for | Multi-step logic, branching, loops, code, AI agents, self-hosted data control | Simple trigger → action automations, 2–5 steps, no code |
| Cost shape | Flat instance cost; unlimited steps per workflow | Per-task pricing; complex flows get expensive |
| Data control | Self-hosted option keeps data on your server | Data passes through Zapier |
| Verdict for the user | Worth it for ShopExample's order/dispatch flows once an instance exists | Better choice for quick one-off automations right now |

If the user has no n8n instance, say so plainly and offer the Zapier route for that automation instead of building an n8n workflow they cannot run.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts. Phase 4 (debug) is the exception: it runs standalone whenever the user brings a failure, without re-running phases 1–3.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scoping | `skills/scoping/SKILL.md` | Trigger, data in/out, destination, n8n-vs-Zapier call, effort tier, success test |
| 2. Design | `skills/design/SKILL.md` | Node selection, data-flow map, expressions, compatibility, error-handling design |
| 3. Build | `skills/build/SKILL.md` | Importable workflow JSON, credentials plan, test data, dry-run checklist |
| 4. Debug | `skills/debug/SKILL.md` | Diagnose from real execution output, fix loop, never-guess rule |
| 5. Verify | `skills/verify/SKILL.md` | Reliability checklist, activation gate, monitoring, handover doc |

## Effort tiers — scale to the automation

| Tier | When | Phases |
|---|---|---|
| quick | One node question, or a 2–3 node workflow with a known pattern | Phase 1 (short) → Phase 3 (short); no debug/verify phases unless it fails |
| standard | Default: a real multi-step workflow | All 5 phases in order |
| deep | Business-critical (ShopExample orders, payments, customer messages), AI-agent workflows, or anything that touches money or customer data | All 5 phases + a second design review pass before build; verify phase includes a 7-day monitoring note |

Never run a deep tier on a quick question. Never present a quick-tier workflow as verified.

## Node knowledge — coverage note (honest)

The GitHub original (haunchen/n8n-skills v1.2.0, n8n v2.38.7) is a generator that produces a static reference pack for 545 nodes and 20 templates. This skill does **not** embed all 545 node docs — that would be a 2.7 MB pack and mostly stale the moment n8n ships a new version. Instead:

- `references/node-reference.md` covers the ~25 core, trigger, and app nodes that cover most workflows, with purpose, key settings, and whether credentials are needed.
- `references/patterns.md` covers the 6 common workflow patterns (from the original) plus ShopExample-shaped examples.
- For any other node, the method is: look it up live on docs.n8n.io with `browser.open` (copy the URL verbatim from a search result, never guess it) and quote what the docs actually say. Never invent a node's parameters from memory.
- Node names, parameter names, and expression syntax are in English — n8n itself is English. Explanations to the user can be in Bengali when the work is study-related; the workflow JSON, node names, and expressions stay in English exactly as n8n expects.

## Worked examples

**Example 1 — standard tier (ShopExample).** User: "When a new ShopExample order comes in, save it to Google Sheets and send me a Telegram message." Scoping confirms: trigger = Webhook (order event from the ShopExample app), data = order id, items, total, customer phone, destination = Sheets row + Telegram message; n8n is right because the flow branches (express vs quick delivery) and needs a Code node for the delivery-fee rule. Design picks Webhook → IF (delivery tier) → Set → Google Sheets → Telegram, with an Error Trigger branch. Build writes the workflow JSON to `~/workspace/n8n/<slug>/workflow.json` plus a credentials checklist (Sheets OAuth + Telegram bot token, created by the user in n8n). Verify runs the activation gate before the workflow goes live.

**Example 2 — debug, standalone.** User pastes: "ERROR: 404 — The resource you are requesting could not be found" from an HTTP Request node. Debug phase reads the execution output, identifies the failing node and the exact URL it called (from the pasted output, never guessed), and returns the one-line fix (wrong path segment) plus a re-test step — without re-running scoping or design.

**Example 3 — quick tier, Zapier wins.** User: "Email me whenever a Google Form gets a response." Scoping: 2 steps, no branching, no code, no n8n instance — verdict Zapier, and the skill stops there instead of building an n8n workflow nobody can run.

## Rules that never bend

- **Never claim a workflow works without a run.** A workflow JSON is a draft until n8n executes it successfully. Say "draft, untested" until an execution proves otherwise.
- **Never invent node parameters.** If a node's settings are not in `references/` and not read from docs.n8n.io in this run, say "not verified" and look it up.
- **Never guess from an error message alone.** Debug only from pasted execution output (node name, error text, input data). If the user has not pasted it, ask for it.
- **Credentials stay in n8n.** Never ask for, accept, or paste a password, API key, or token in chat or in a file. The build phase lists *which* credentials a workflow needs; the user creates them inside n8n.
- **No outward action without approval.** A workflow that sends messages, emails, charges, or posts must not be activated until the user approves the exact trigger and the exact message/recipient. Drafting is free; activating is not.
- **No fake results.** If a step was not run, say so. If a node was not verified, say so. Token discipline: stop conditions are explicit in every phase; never retry endlessly.
- **Evidence lives on disk.** Every build writes `~/workspace/n8n/<slug>/` — `workflow.json`, `design.md`, `credentials-needed.md`, `test-log.md`. Later phases read from disk, never from memory alone.
- **Say what was not checked.** Every handover ends with what was not tested and what still needs the user's n8n instance.

## Overlap — the other n8n skills

This is the **general umbrella** skill: whole-workflow building from scope to verified activation. Sibling specialist skills go deeper on one slice — prefer the specialist when the ask is only that slice, and use this skill when the job spans the whole workflow:

- **n8n-workflow-patterns** — only choosing a pattern for a workflow.
- **n8n-expression-syntax** — only writing or fixing expressions.
- **n8n-validation-expert** — only validating a finished workflow.
- **n8n-mcp-tools-expert** — only the n8n MCP tooling (needs an MCP setup the user may not have).

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; phases run in order, debug runs standalone.
- `browser.search` / `browser.open` — look up node docs on docs.n8n.io and n8n community answers; copy URLs verbatim from results.
- `muse.read` / `muse.write` / `muse.exec` — author and validate workflow JSON (`python3 -m json.tool` must pass; never hand over invalid JSON).
- `muse.memory_search` — check what is already known (existing ShopExample flows, earlier automations) before designing.
- Zapier connector — the connected fallback when the scoping verdict is Zapier; the skill names it, it does not build Zapier flows itself.
