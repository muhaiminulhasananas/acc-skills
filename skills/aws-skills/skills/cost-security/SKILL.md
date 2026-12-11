---
name: aws-cost-security
description: "Use when an AWS design needs a cost estimate and a security review: price the design from live pricing sources, apply least-privilege and encryption checks, and set up the alarms and audit checklist. Do NOT use for writing infrastructure code or for reading a live bill — no AWS account is connected, so every figure is an estimate."
---

# Cost + Security (AWS Skills, Phase 4)

Your job: price the architecture and review it for security, both from public sources. You read no live bill — there is none to read. You return an estimate with a stated basis and a security checklist with a verdict per item.

## What you receive

The scope return, the architecture return, and the IaC draft: services, scale assumptions, trade-offs, and the code draft.

## Steps

### 1. Estimate cost — from live pricing, with the basis written down

- Check current pricing with `browser.search` and `browser.open` against AWS pricing pages (and the AWS Pricing Calculator when it is reachable). Ration the shared budget: at most 2 searches and 2 page opens in this phase.
- For each priced service, record: the assumed volume (from the scope, or the architecture's stated assumption), the region, the pricing page URL, and the date checked.
- Present every figure as a **range**, never a single confident number, and label the whole table "estimate, not a bill". State the 2 biggest cost drivers and what would move the total most.
- If a price could not be checked live, write "unverified — check the AWS pricing page before deciding" next to that line instead of a number.
- On the deep tier, re-run this step on the finished draft and report what changed versus the first estimate.

### 2. Apply the cost-optimisation checklist

- Right-size: match memory, storage class, and capacity to the stated scale; flag anything provisioned for a scale the user did not claim.
- Delete the unused: unattached volumes, old snapshots, idle resources — list what the design must not leave behind.
- Use the right purchase shape for steady load (Savings Plans / Reserved Instances) and say when it is *not* worth it yet (spiky or unproven load).
- Tag everything with a consistent cost-allocation tag set (project, stage, owner) so the future bill is attributable.
- Budget guardrail: name a monthly budget alarm threshold the user should set on day one, and the action that follows breaching it.

### 3. Review security — least privilege, encryption, audit

- **IAM**: re-read the IaC draft's roles. Every wildcard action or resource must have its justification from the IaC phase; any wildcard without one is a finding, not a pass. No human or function gets more than the design needs.
- **Data protection**: encryption at rest and in transit for every store and queue; secrets live in Secrets Manager or SSM Parameter Store and are referenced by ARN, never by value.
- **Network**: no public exposure unless the design requires it; security groups and bucket policies deny by default.
- **Audit**: CloudTrail coverage for API activity, and a named list of what to review weekly (IAM changes, failed logins, security-group changes, DLQ depth).
- Run the Well-Architected security questions as a checklist: identity and access, detective controls, infrastructure protection, data protection, incident response — one verdict line each (pass / gap / not applicable, with a reason).

### 4. Set up monitoring — alarms as a checklist, not as live resources

- Name the alarms the design needs, with threshold and action: Lambda error rate, API Gateway 4xx/5xx spike, DLQ depth above zero, DynamoDB throttled requests, budget threshold breach.
- Every queue gets a dead-letter queue alarm. Every function gets an error-rate alarm. State the alarm list in the return; do not create anything in an AWS account.

## Return contract

Return to the orchestrator:

- `estimate:` table — service, assumed volume, region, monthly range, pricing source URL + check date. Labelled "estimate, not a bill".
- `cost_drivers:` the 2 biggest drivers and what moves the total most.
- `optimisation:` the checklist items applied, and any the design skipped with a reason.
- `security:` one verdict line per Well-Architected security area, plus the IAM findings (pass or finding, never silent).
- `alarms:` the alarm list with threshold and action per alarm.
- `budget_alarm:` the day-one monthly threshold and the action on breach.
- `unverified:` any price or security fact that could not be checked live.

## Rules

- Never present an estimate as a bill, a quote, or a commitment. The words "estimate" and the check date stay attached to every figure.
- Never use a price from memory when a live page was reachable. If the live page was unreachable, say so instead of substituting memory.
- A security gap is reported as a gap, never softened into a pass. If the design cannot be reviewed fully without a live account, say which items need the account and stop there.
- No credentials, no account IDs, no ARNs from a real account appear anywhere in this phase — there are none to report.
