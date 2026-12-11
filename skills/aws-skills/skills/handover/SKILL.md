---
name: aws-handover
description: "Use at the end of an AWS task: assemble the CLI command drafts the user runs himself, the console steps, the deploy checklist, and the open questions into one handover. Do NOT use for design, code, or cost math — this phase only packages what earlier phases already produced."
---

# Handover (AWS Skills, Phase 5)

Your job: package everything earlier phases produced into one handover the user can act on without you. You create nothing in AWS. You return the finished package and its file path.

## What you receive

The returns of all earlier phases: scope, architecture, IaC draft, cost estimate, security review.

## Steps

### 1. Assemble the handover document

- Write it to `~/workspace/aws/<workload-slug>/HANDOVER.md` (or the file the user asked for, if one was named).
- Structure, in order: (a) what was designed, in 3 lines; (b) the text diagram; (c) the Vercel + Supabase equivalent and the honest one-liner; (d) the cost estimate table with basis and check date; (e) the security verdicts; (f) the CLI command drafts; (g) the console steps; (h) the deploy checklist; (i) the open questions.
- Every AWS fact in the document carries its source URL and check date, or the "unverified — check before building" label. Nothing is presented as verified without a source.

### 2. Draft the CLI commands — for the user to run, never for this skill to run

- Include only commands the earlier phases produced or that follow directly from the design: `aws sts get-caller-identity` (account confirmation, always first), `cdk synth`, `cdk deploy`, `sam deploy`, or `sst deploy` — whichever matches the chosen IaC tool.
- Every destructive or spending command (`deploy`, `remove`, `destroy`) is preceded in the document by the account-confirmation step and a warning line naming what it creates and that it can incur charges.
- Each command carries a one-line comment stating what it does. No command runs in this phase.
- If the user has no AWS CLI installed, add the install step and the `aws configure` note — and the warning that credentials belong in his own terminal and are never pasted to Muse.

### 3. Write the console steps — exact paths, no guessing

- For each console action (create a budget alarm, review Cost Explorer, check a service's regional availability), give the exact console path as verified live, or mark it "verify the path in the console — not checked live".
- Never invent a console URL. If a path was not verified, say so.

### 4. Write the deploy checklist — the order things happen

- Account confirmed (`aws sts get-caller-identity` output matches the intended account) — first, always.
- Region confirmed, budget alarm set, secrets stored (by reference, never by value).
- Local validation green (`cdk synth` / tests / `sst diff`).
- Deploy, then verify: the smoke-test steps that prove the deployed resources work.
- Rollback note: what to run to tear the stack down, and what is retained by design in prod.

### 5. List the open questions — and what each one blocks

- Carry forward every open question from earlier phases, each with what it blocks (a service choice, a cost line, a deploy step).
- End the document with one line: what the user should do first, and what to come back to Muse with (for example "run `cdk synth` and paste any error").

## Return contract

Return to the orchestrator:

- `handover_file:` the full path of the written document.
- `summary:` the design in 3 lines, the monthly cost range, and the 2 biggest open questions.
- `commands:` the list of CLI command drafts in the document, each with its warning where one applies.
- `checklist_status:` which checklist items are complete from this run, and which need the user's account.
- `first_step:` the single action the user should take first.

## Rules

- This phase runs no AWS command, opens no console session, and spends nothing. A handover that claims otherwise is a failure.
- No credentials appear in the handover. If an earlier phase produced a placeholder where a secret belongs, it stays a placeholder (`<from Secrets Manager>`), never a value.
- If the user asked a quick-tier question, this phase does not run — the scope phase answered directly.
- Language: the handover document is in English for commands and code; the summary around it follows the user's language — Bengali script in chat when he writes in Bengali.
