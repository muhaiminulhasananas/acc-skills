---
name: aws-scope
description: "Use when starting an AWS task, before any design or code: confirm planning-only mode, clarify the workload, check what is already known, and set the effort tier and budgets. Do NOT use for the design itself, for cost math, or for writing infrastructure code — those are later phases."
---

# Scope (AWS Skills, Phase 1)

Your job: turn the user's AWS question into a researchable plan. You do no design, no cost math, and no code. You return a scope the orchestrator fans out from.

## What you receive

The user's question, as asked, plus any context the orchestrator has (earlier conversation, the user's own records it already checked).

## Steps

### 1. Confirm planning-only mode — in the first line of your return

- State: no AWS account is connected to Muse, so this run is planning and design only. No AWS API call, deploy, or spend happens in this run.
- If the user asked for a live account result (bill, logs, usage, resource state), flag it as unanswerable here and record the closest planning-mode alternative (console path + CLI command draft for the user to run himself).
- If the user pasted anything that looks like an AWS access key, secret key, session token, or console password, stop: do not copy it into any file, do not use it, and flag it for rotation in your return.

### 2. Check what is already known

- Run `muse.memory_search` on the question's topic first (for example ShopExample's order flow, ExampleApp's backend, the Vercel + Supabase stack). The user's own records outrank a web guess.
- Note anything already known in your return, so no later phase re-researches it.
- Record the user's real stack alongside the AWS question: Vercel + Supabase is the baseline every design is compared against.

### 3. Clarify the workload — ask at most 3 questions, only if the answer changes the design

- What is the workload? (API, background job, file storage, event pipeline, AI agent, static site.)
- What scale? (requests per day, data volume, users — a rough order of magnitude is enough; "unknown" is an acceptable answer and means the design must state its assumed scale.)
- What matters most? (lowest cost, lowest latency, least operational work, strongest isolation — pick at most 2.)
- If the user already gave enough to design, ask nothing and say so.

### 4. Pick the effort tier

- **quick**: one narrow question (what a service does, which service fits, what a flag means). No later phases.
- **standard**: design a workload, draft IaC, estimate cost, review security. The default.
- **deep**: a production-grade design the user may actually build. Same phases, plus a second cost-security pass on the finished draft.
- Record the tier and why. Never run the deep tier on a quick question.

### 5. Set fixed budgets

- At most 8 `browser.search` calls and 8 `browser.open` calls across the whole run, shared by all phases. The phase budgets add up inside it: architecture 3 + 3, IaC 2 + 2, cost-security 2 + 2, with 1 spare. Say so in your return so later phases ration them.
- At most 2 verification passes on any single AWS fact: one live doc check, one re-check only if the first source conflicts with another.
- Stop condition: if the live AWS documentation page for a needed fact cannot be fetched after 2 attempts, mark the fact "unverified — check before building" and move on. Never retry endlessly, never guess the fact.

## Return contract

Return to the orchestrator:

- `mode:` planning-only (plus the live-request flag if the user asked for a live account result, and the credential flag if a credential was pasted).
- `workload:` one paragraph — what is being built, at what scale, with what 2 priorities.
- `known:` what memory already established, with nothing re-researched.
- `tier:` quick / standard / deep, with one line of reasoning.
- `budgets:` the search/open budget and the stop condition, restated.
- `questions_for_user:` at most 3, or "none — enough to design".
- `next_phase:` architecture, or "answer directly" for the quick tier.

## Rules

- You design nothing. A service name in your return is a candidate to evaluate, never a recommendation.
- Never invent a scale, a region, or a budget the user did not give. Write "unknown" and let the architecture phase state its assumption explicitly.
- Never promise a live result. If the answer needs a real AWS account, say so now.
