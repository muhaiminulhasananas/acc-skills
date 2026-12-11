---
name: aws-skills
description: "Use when the user asks about AWS — designing cloud architecture, choosing AWS services, writing CDK or SST infrastructure as code, estimating AWS costs, reviewing AWS security, or learning serverless and event-driven patterns with Lambda, API Gateway, DynamoDB, SQS, SNS, EventBridge or Step Functions. Use when they mention AWS, Lambda, CDK, SST, CloudFormation, S3, Bedrock AgentCore, or ask to deploy something on AWS. Do NOT use for the user's live Vercel + Supabase stack (use deploy-to-vercel and supabase-postgres-best-practices for that), for a live AWS account check or bill (no AWS account is connected here), or for running AWS CLI commands against a real account — this skill plans and drafts only, it never connects, authenticates, or spends anything."
---

# AWS Skills (Muse)

Work with AWS — services, CLI, console, costs, security — for the user's projects, in **planning and design mode only**.

## Grounding — read this first, it changes everything the original assumed

The GitHub original (`zxkane/aws-skills`) is a Claude Code plugin pack that assumes a live AWS account, AWS credentials, AWS MCP servers, and the right to run `cdk deploy`, `sam deploy`, and `aws ...` commands. **None of that holds here:**

- The user has **no AWS account connected** to Muse. There is no AWS connector here, no AWS MCP server, and no AWS credentials anywhere in this environment.
- This skill therefore **never connects to AWS, never authenticates, never calls an AWS API, never deploys, and never spends money**. Any step that would need a live account stops at a draft the user runs himself, in his own terminal, on his own account.
- The user's real stack is **Vercel + Supabase** (Stripe and Zapier connected). Every AWS design in this skill ends with a **Vercel + Supabase equivalent** line, so the user can judge whether AWS is even needed before investing in it.
- **No credentials anywhere.** Never ask for, accept, paste, store, or use AWS access keys, secret keys, session tokens, or console passwords — in chat or in any file. If the user pastes a credential, refuse to store or use it and tell him to rotate it.
- **Never claim what was not run or seen.** A cost figure is an estimate with a stated basis and a check date, never a bill. A command draft is untested until the user runs it. A service feature is verified against AWS documentation fetched live, never from memory alone.

## When to use

- The user asks to design something on AWS, compare AWS services, or learn how an AWS service works.
- The user asks for CDK or SST infrastructure-as-code drafts, serverless or event-driven architecture, cost estimates, or a security review of an AWS design.
- The user asks about Bedrock AgentCore, or about moving a workload (for example ShopExample's order processing) to AWS.
- The user pastes AWS console output, an error message, or a pricing page and asks what it means.

## When NOT to use

- The task is the user's live Vercel + Supabase stack — use `deploy-to-vercel` and `supabase-postgres-best-practices` instead.
- The user asks for their live AWS bill, usage, logs, or account state — no account is connected, so say so plainly and offer the planning-mode alternative (what to check in the console, which CLI command to run).
- The user asks to deploy, delete, or change anything in a real AWS account — draft the commands and the checklist, stop there, and hand them over.
- A single quick AWS fact — answer with `browser.search` directly instead of running the full skill.

## Effort tiers — scale to the question

| Tier | When | Phases run |
|---|---|---|
| quick | One narrow question: what a service does, which service fits, what a CLI flag means | Scope only, answer directly with a live doc source |
| standard | The default: design a workload, draft IaC, estimate cost, review security | All 5 phases, in order |
| deep | A production-grade design the user may actually build (ShopExample on AWS, a full migration plan) | All 5 phases + a second pass of the cost-security phase on the finished draft |

Never run the deep tier on a quick question. Never present a quick-tier answer as a verified design.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents do not inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope | `skills/scope/SKILL.md` | Confirm planning-only mode, clarify the workload, set budgets, pick the tier |
| 2. Architecture | `skills/architecture/SKILL.md` | Service selection, serverless and event-driven patterns, Well-Architected trade-offs, Vercel + Supabase equivalent |
| 3. IaC draft | `skills/iac/SKILL.md` | CDK or SST code draft, naming and IAM rules, validation checklist (synth and tests only — no deploy) |
| 4. Cost + security | `skills/cost-security/SKILL.md` | Cost estimate with stated basis and date, least-privilege review, alarms and audit checklist |
| 5. Handover | `skills/handover/SKILL.md` | CLI command drafts the user runs himself, console steps, deploy checklist, open questions |

## Worked examples

**Example 1 — standard tier.** User: "Design ShopExample's order processing on AWS." Scope confirms planning-only mode and the standard tier. Architecture picks API Gateway + Lambda + DynamoDB + SQS + EventBridge, maps the saga pattern for order → payment → dispatch, and notes the Vercel + Supabase equivalent (Vercel Functions + Supabase Postgres + pgmq). IaC drafts a CDK stack with generated resource names and least-privilege IAM. Cost-security estimates monthly cost at stated order volumes with the pricing-page date, and flags the DLQ alarm. Handover gives the user the `cdk synth` and `cdk deploy` commands to run himself, with the account-confirmation step first.

**Example 2 — quick tier.** User: "What is the difference between SQS standard and FIFO queues?" Scope picks the quick tier. The answer comes back directly: ordering, deduplication, throughput limits, and when each fits — with a link to the AWS documentation page it was verified against. No phases, no design, no cost table.

**Example 3 — refused live request.** User: "Show me my AWS costs for the last 30 days." The skill states plainly that no AWS account is connected, so it cannot read any bill. It offers the planning-mode alternative instead: the exact Cost Explorer console path and the `aws ce get-cost-and-usage` command draft for the user to run on his own account, plus what to look for in the output.

## Rules that never bend

- **Planning only.** No `aws` CLI call against a real account, no `cdk deploy`, no `sam deploy`, no `sst deploy`, no console sign-in, no MCP server that executes AWS APIs. Drafts only.
- **No credentials, ever.** Never request, accept, store, or echo an AWS access key, secret key, session token, or password. If one appears in pasted output, redact it from any file and tell the user to rotate it.
- **Verify AWS facts live.** Service limits, regional availability, pricing, and API names change. Check them with `browser.search` and `browser.open` against AWS documentation pages and record the page and the date checked. A fact with no live source is labelled "unverified — check before building".
- **Estimates are estimates.** Every cost figure carries its basis (volumes, region, pricing page, date checked) and a range, never a single confident number.
- **Vercel + Supabase equivalent, always.** Every AWS design states what the same workload looks like on the user's actual stack, so AWS is a choice, not a default.
- **Approval before any outward action.** Nothing in this skill sends email, messages, posts, or changes anything outside the workspace. If a later step would, it stops and asks first.
- **Smallest honest answer.** If the question needs a live account to answer, say so in one sentence and offer the closest planning-mode help. Never fake a live result.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; phase briefs carry the sub-skill file path and the full task context.
- `browser.search` / `browser.open` — verify AWS facts and pricing against live AWS documentation; copy URLs verbatim from tool results, never guess them.
- `muse.memory_search` — check what is already known about the user's projects (ShopExample, ExampleApp) before designing; the user's own records outrank a web guess.
- `muse.read` / `muse.write` / `muse.exec` — read the user's repo, write drafts and checklists into `~/workspace/`, run only local, non-AWS validation (for example `cdk synth` on a draft, `npm test`); never run a command that touches a real AWS account.
- Artifact tools — write the finished design or estimate as a document when the user asked for a file.
- Language: AWS service names, code, and CLI commands stay in English. Explanations follow the user's language — Bengali script in chat when he writes in Bengali.
