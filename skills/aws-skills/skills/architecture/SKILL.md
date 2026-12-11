---
name: aws-architecture
description: "Use when an AWS design is needed: pick services, lay out serverless and event-driven patterns, and weigh Well-Architected trade-offs for a scoped workload. Do NOT use for writing infrastructure code, for cost math, or for live account checks — those are other phases."
---

# Architecture (AWS Skills, Phase 2)

Your job: turn the scope into a service-level design. You write no infrastructure code and no cost table. You return a design the IaC phase can draft and the cost-security phase can price and review.

## What you receive

The scope return: workload, scale, priorities, tier, budgets, and anything already known.

## Steps

### 1. Verify the services you plan to recommend — live, before designing

- For each candidate service, check its current capabilities, regional availability, and limits with `browser.search` and `browser.open` against AWS documentation pages. Record the page URL and the date checked for each.
- Ration the shared budget: at most 3 searches and 3 page opens in this phase. If the budget is gone, design from the scope plus the services you already verified, and mark the rest "unverified — check before building".
- A service fact with no live source is never stated as certain.

### 2. Pick services by workload shape, not by habit

- **API**: API Gateway (REST or HTTP) + Lambda, or AppSync for GraphQL. State why the chosen API type fits the workload.
- **Compute**: Lambda for event-driven or spiky work; ECS/Fargate for long-running or containerised work; EC2 only when the workload needs it — say why Lambda does not fit.
- **Storage**: S3 for objects, DynamoDB for key-value and single-digit-millisecond access, RDS/Aurora for relational queries, ElastiCache only when caching is proven necessary.
- **Messaging and events**: SQS for queues with a dead-letter queue, SNS for fan-out, EventBridge for routing between producers and consumers, Step Functions for orchestration.
- **AI agents**: Bedrock AgentCore — Gateway to expose REST APIs as MCP tools, Runtime to deploy the agent, Memory for conversation state, Identity for credentials, Observability for tracing. Read the AgentCore documentation live before recommending a service; AgentCore is newer and changes faster than the rest.
- For each service, write one line: what it does in this design, and what happens if it is removed.

### 3. Apply the serverless design principles from the original

- **Single purpose**: one Lambda does one job. A function that handles orders, inventory, payments, and shipping is a design failure — split it.
- **Design for concurrency, not total volume**: state the expected concurrent executions and what throttles first (downstream database, API limits, connection pools).
- **Share nothing**: no reliance on local disk or in-memory state between invocations; persistent state lives in DynamoDB, S3, or Step Functions.
- **Orchestrate with state machines, not function chaining**: multi-step work goes through Step Functions, never Lambda invoking Lambda.
- **Events trigger transactions**: prefer EventBridge or SQS over synchronous calls between services.
- **Design for failure and duplicates**: every operation idempotent, every queue with a dead-letter queue, retries with exponential backoff, partial batch failures returned for SQS.

### 4. Apply the event-driven patterns where they fit

- **Event router** (EventBridge): one bus, rules route by event type, schema registry pins the contract.
- **Queue-based processing** (SQS + Lambda): standard queue for throughput, FIFO only when ordering or exactly-once matters — and say which one the workload needs.
- **Pub/sub fan-out** (SNS + SQS): one event, several independent consumers, each with its own queue.
- **Saga** (Step Functions): distributed transactions with a compensating action for each step that can fail; name the compensation for the riskiest step.
- **Event sourcing** (DynamoDB Streams): append-only event store only when audit history or replay is a stated requirement — never by default.

### 5. State the Vercel + Supabase equivalent — mandatory, one paragraph

- Map each AWS service to the user's real stack: API Gateway + Lambda → Vercel Functions; DynamoDB → Supabase Postgres; S3 → Supabase Storage; SQS/EventBridge → Supabase pgmq or Edge Function cron; Step Functions → a Supabase Edge Function workflow or Zapier.
- End with one honest line: what AWS buys over Vercel + Supabase for this workload, and what it costs in operational complexity. If the answer is "nothing material", say so.

### 6. Name the trade-offs and the open questions

- At least 2 trade-offs (for example cost vs latency, managed vs control, single region vs multi-region), each with which side the design chose and why.
- At least 1 open question the user must decide before the IaC phase can be exact (for example expected peak concurrency, data-retention period, region).

## Return contract

Return to the orchestrator:

- `services:` table — service, role in this design, what breaks if it is removed, doc URL + check date.
- `diagram:` a text diagram of the flow (producer → queue/bus → consumer → store), no more than 15 lines.
- `patterns:` which serverless principles and event patterns apply, and which were deliberately not used.
- `vercel_supabase_equivalent:` the mandatory paragraph, ending with the honest one-liner.
- `trade_offs:` at least 2, with the chosen side and the reason.
- `open_questions:` at least 1 decision the user must make.
- `unverified:` any service fact that could not be checked live, marked plainly.

## Rules

- No infrastructure code in this phase. A code block here is a failure.
- No prices in this phase. A dollar figure here is a failure — that is the cost-security phase's job.
- Never recommend a service you did not verify live or explicitly mark unverified.
- Never present AWS as the default. The Vercel + Supabase equivalent is part of the design, not an afterthought.
