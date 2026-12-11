---
name: plan-and-route
description: "Use when starting a firecrawl-agent run, before any fetching: run the mode gate, check Alexandria for a ready-made workflow, turn the goal into a schema and a coverage target, set the fixed budgets and stop conditions, and create the evidence directory."
---

# Plan and Route (Firecrawl Agent, Phase 1)

Your job: turn the user's goal into a loop plan that Phase 2 can run without guessing. You run no agent job and fetch no target pages. You return a plan the orchestrator hands to Phase 2.

## What you receive

The user's goal verbatim, plus any context the orchestrator has (earlier conversation, a handoff from the `firecrawl` skill with evidence gathered so far, the user's own records it already checked).

## Steps

### 1. Run the mode gate

- Run `firecrawl --status` in `muse.exec` to check for Firecrawl auth.
- Record keyed or keyless in your return.
- If the command is missing or auth fails, the mode is keyless. Do not attempt a login, do not ask for a key, do not retry auth more than once.
- State the mode in your return, in one line: "Mode: Keyless — Muse browser tools" or "Mode: Keyed — Firecrawl agent".
- Keyed only: run `firecrawl credit-usage`.
- Keyed only: record the remaining credits. If credits are below the default cap of 100, set the cap to the remaining credits and say so.

### 2. Check Alexandria first

- Keyed only: run `firecrawl search alexandria '<the data needed>'` for a ready-made workflow or data provider.
- If a matching contract covers the task, inspect it with `firecrawl list <provider> <capability> --pretty` and record the exact provider, capability, and input fields. Phase 2 executes it with `firecrawl scrape --alexandria <provider>/<capability> --options '<input JSON>'` — one call, not an agent loop.
- If no contract covers the task, or the task needs autonomous navigation, record "No Alexandria workflow — agent loop required" and continue with the loop plan.
- Keyless: record "Alexandria unavailable in keyless mode" and continue.

### 3. Turn the goal into a schema and a coverage target

- Write the goal verbatim, then a JSON schema for the output: each field with its type and a one-line meaning. If the user gave no schema, derive one from the goal (for example, a pricing task gets `{plan: string, price: number, billing_period: string}`).
- Write a coverage target in one sentence that Phase 3 can test: "every pricing tier on the pricing page", "the name, title, and contact URL of the head of sales". A target that cannot be tested ("all the useful data") is not a target — rewrite it until it names the records or fields.
- Record the start URLs, if the user gave any. If none were given, record "start URLs: to be found in Phase 2, round 1 search".

### 4. Set the budgets and stop conditions

- Copy the default budgets from the main skill: 3 agent iterations, 2 follow-ups per thread, 10 pages keyless, 3 browser rounds keyless, 100 credits keyed, 300-second poll wait at 10-second intervals, 15-minute wall-clock cap.
- Apply any explicit user override (a higher credit cap, a narrower page count). Record each override with the user's words. Never raise a budget on your own.
- Record the stop conditions by number from the main skill (1–7) and the wall-clock start time of this run.

### 5. Create the evidence directory

- Create `.firecrawl/agent/<slug>/` for this run, where `<slug>` is a short kebab-case name for the goal (for example, `pricing-tiers`). Save the plan as `plan.md` in that directory.
- Check for an existing completed run for the same goal in `.firecrawl/agent/`. If one exists and the user did not ask for a fresh run, return "Reuse: <path>" and stop — Phase 2 does not run.

## Return contract

Return exactly this:

- **goal:** verbatim.
- **mode:** Keyless or Keyed, with the one-line evidence (`firecrawl --status` result or "no auth found").
- **alexandria:** the matching provider/capability and input fields, or "none — agent loop required", or "unavailable in keyless mode".
- **schema:** the JSON schema, field by field.
- **coverage_target:** one testable sentence.
- **start_urls:** the URLs, or "to be found in Phase 2".
- **budgets:** each budget with its value and its source (default or user override with the user's words).
- **stop_conditions:** the list by number, plus the wall-clock start time.
- **evidence_dir:** the `.firecrawl/agent/<slug>/` path.
- **reuse:** "Reuse: <path>" or "none".

## Rules

- No agent run, no target-page fetch — planning only.
- Never invent a provider, capability, or input field. Use the exact values from `firecrawl list` output.
- Never write a key, token, or credential anywhere, including the plan file.
- If the goal is a single page, a single scrape, a single quick fact, or a live price check, say so and stop: this skill is the wrong tool for it.
- A plan missing the schema, the coverage target, or the budgets is incomplete — fix it before dispatching Phase 2.
