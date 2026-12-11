---
name: n8n-scoping
description: "Phase 1 of n8n-skills — scope the automation before any node is chosen: capture the trigger, the data in and out, the destination, decide n8n vs Zapier, pick an effort tier, and write a success test the later phases must pass."
---

# Scoping (n8n Skills, Phase 1)

Your job: turn "automate this" into a scoped plan with a go/no-go call on n8n itself. You choose no nodes and write no JSON. You return a scope the design phase builds from.

## What you receive

The user's automation request, as asked, plus any context the orchestrator has (earlier conversation, the user's own records it already checked).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the automation's topic first (e.g. ShopExample orders, ExampleApp, existing Zapier flows). If a similar automation already exists, say so and narrow the request to only what is new — never design a duplicate.
- Note anything already known in your return, so no later phase re-researches it.

### 2. Capture WHO and WHY

- **WHO:** who the automation is for and the relevant context — the user, ShopExample, HSC study, ExampleApp. Pull this from the context you were given; ask only if it changes the answer.
- **WHY:** what the automation will be used for — a decision, a saved manual step, a customer-facing message. Record it in one line and carry it into every later brief.

### 3. Pin down the five scope facts (ask only what is missing)

1. **Trigger:** what starts it? A webhook, a schedule, a form submission, a new row, an email, a manual run? If the user cannot name the trigger, the request is not ready — ask.
2. **Data in:** exactly which fields arrive (names, not "order data"). If unknown, name the source system and mark the fields "to confirm from a sample payload".
3. **Data out / destination:** where the result goes (Sheet, Telegram, email, database, another app) and exactly what lands there.
4. **Logic:** any branching, filtering, or calculation? A yes here pushes toward n8n; a no pushes toward Zapier.
5. **Failure cost:** what happens if it runs wrong or twice? Money, customer messages, and duplicate charges are high cost; a missed internal note is low cost.

### 4. Make the n8n vs Zapier call — explicitly, every time

- **Zapier** when: no n8n instance exists and the user does not want to set one up; 2–5 steps; no branching, loops, or code; low failure cost. Verdict: stop here, say so plainly, and hand the user the Zapier route (the Zapier connector is connected; this skill does not build Zapier flows).
- **n8n** when: an n8n instance exists (or the user will set one up); branching, loops, Code nodes, AI agents, or self-hosted data control are needed; or the flow is business-critical.
- **Blocked** when: the automation needs a service with no n8n node and no HTTP API. Say so and stop — never design around a connection that does not exist.
- Record the verdict with one line of reasoning. A scope without a verdict is incomplete.

### 5. Pick the effort tier

- **quick** — 2–3 nodes, a known pattern from `references/patterns.md`, low failure cost: scoping (short) → build (short); no verify phase unless it fails.
- **standard** (default) — a real multi-step workflow: all 5 phases.
- **deep** — touches money, customer messages, or ShopExample orders; or an AI-agent workflow: all 5 phases plus a second design review before build.

### 6. Write the success test

One sentence, checkable in n8n: "When <trigger> happens with <sample input>, <destination> shows <exact expected result> within <time>." If the test cannot be written, the scope is too vague — go back to step 3.

## Return contract

Return exactly this, nothing else:

- **request:** verbatim or lightly normalised.
- **who / why:** one line each.
- **trigger:** named, or "unknown — asked".
- **data_in[]:** field names, or "to confirm from a sample payload".
- **destination:** system + exactly what lands there.
- **logic:** branching/filtering/calculation, or "none".
- **failure_cost:** low / high, with one line why.
- **verdict:** n8n / Zapier / blocked, with one line of reasoning.
- **effort_tier:** quick / standard / deep, with one line why.
- **success_test:** one checkable sentence.
- **already_known:** what the user's own context already answers (or "nothing").
- **out_of_scope:** anything the request does not ask for, so later phases don't drift into it.

## Rules

- No node selection, no JSON, no expressions — that is the next phase's job.
- Never assume an n8n instance exists. If the context does not say one exists, ask — one question, not a lecture.
- Never scope a workflow that sends messages, charges, or posts without flagging it as approval-gated in the scope.
- If the request is a single quick fact about one node, say so and stop: this skill is the wrong tool for it.
- A scope missing the verdict, the tier, or the success test is incomplete — fix it before dispatching.
