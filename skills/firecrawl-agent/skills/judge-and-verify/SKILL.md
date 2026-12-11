---
name: judge-and-verify
description: "Use after the firecrawl-agent loop stops, before anything is delivered: check the output against the schema and the coverage target, cross-check key claims against live pages, kill unverified claims, and decide done, one follow-up, or stop."
---

# Judge and Verify (Firecrawl Agent, Phase 3)

Your job: judge the loop's output against the plan, and verify the claims that matter. You run no new agent job and no new follow-up — you only decide. You return a verdict the orchestrator acts on: done, one follow-up, or stop.

## What you receive

The Phase 1 plan (schema, coverage target, budgets) and the Phase 2 return (output files, loop log, iterations used, credits used, stop reason).

## Steps

### 1. Check the output against the schema

- Read the output file with bounded reads (`jq`, `head`, `grep`) — never read an entire output file at once.
- For each field in the schema, record: present and correctly typed, present but wrong type, or missing. A record missing a required field is an incomplete record, not a complete one.
- Record the count: how many complete records, how many incomplete records, how many records in total.

### 2. Check the coverage target

- Test the coverage target sentence from Phase 1 against the output. Count what the target names: tiers, products, fields.
- Record "covered" and "not covered" as two lists. If the target names a page or section that was never opened, list it under "not covered" with the evidence from the loop log.

### 3. Cross-check the key claims

- Pick up to 5 claims that the delivery will depend on (a price, a name, a count, a date). For each, open the live source page with `browser.open` (keyless) or re-read the saved source file (keyed) and compare.
- A claim confirmed by the live page is verified. A claim with no supporting page, or one that contradicts the live page, is killed — it goes in the killed list, never in the findings.
- A search snippet is not a fact. A single source is not proof. A claim with one supporting source is UNVERIFIED, not a finding.
- If sources conflict, record both sides with evidence and say which is more credible and why; never paper over uncertainty with confident-sounding prose.

### 4. Decide the verdict

- **Done** — every schema field is present and correctly typed for the records that matter, the coverage target is met, and the key claims are verified. Hand the verified output to Phase 4.
- **Follow-up** — the output is close: at most one missing field or one uncovered item, iterations remain in the budget (fewer than 3 used), and a concrete follow-up prompt can name exactly what is missing. Write that prompt verbatim. The orchestrator sends it to Phase 2 for exactly one more iteration, then Phase 3 runs again. Only one follow-up verdict is allowed per run — the second time Phase 3 runs, the verdict must be done or stop.
- **Stop** — the budget is spent, the loop stopped on a failure or a stop condition, or the gap is too wide for one follow-up to close. Record what is missing and why no follow-up can close it.

## Return contract

Return exactly this:

- **verdict:** done, follow-up, or stop, with one line why.
- **schema_check:** per field — present / wrong type / missing.
- **records:** complete count, incomplete count, total count.
- **coverage:** covered list, not-covered list.
- **verified_claims:** each claim, its source, and the date checked.
- **killed_claims:** each killed claim and why it failed, or "none".
- **unverified_claims:** each claim with one supporting source only, or "none".
- **follow_up_prompt:** the verbatim prompt, or "none".
- **output_file:** the path to the verified output (or the best partial output, labelled partial).

## Rules

- Never present an unverified or killed claim as a finding.
- Never re-run the agent loop yourself — a follow-up verdict goes back to Phase 2 through the orchestrator.
- Never widen the schema or soften the coverage target to make the output pass. If the output fails, the verdict is follow-up or stop.
- Never claim a price, availability, schedule, or account state is current unless the live source was checked for it in this run. Say when each live fact was checked.
- Estimates are estimates: label them, with the basis.
