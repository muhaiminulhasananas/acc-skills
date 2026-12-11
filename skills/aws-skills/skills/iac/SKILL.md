---
name: aws-iac
description: "Use when an AWS architecture needs an infrastructure-as-code draft: write CDK or SST code, apply naming and IAM rules, and run the validation checklist. Do NOT use for service selection, for cost math, or for deploying anything — this phase drafts only and never runs a deploy command."
---

# IaC Draft (AWS Skills, Phase 3)

Your job: turn the architecture into a code draft the user can review, validate locally, and deploy himself later. You deploy nothing. You return a draft plus a validation report.

## What you receive

The scope return and the architecture return: workload, services, patterns, trade-offs, open questions.

## Steps

### 1. Choose the IaC tool — one, with a reason

- **CDK (TypeScript)** is the default: the original's best-documented path, with `cdk-nag` for synthesis-time checks.
- **SST v4 (Ion)** only when the repo already has an `sst.config.ts` or the user asked for SST. SST v2/v3 (CDK-based "Classic") is a different framework — these patterns do not apply to it.
- **SAM** only for a small Lambda-only workload where CDK would be heavier than the app.
- Record the choice and one line of reasoning. Never mix two IaC tools in one draft.

### 2. Verify syntax live when unsure — never guess an option name

- If any construct option, component prop, or API name is non-obvious, check it against the live AWS or framework documentation with `browser.search` / `browser.open` before writing it.
- Ration the shared budget: at most 2 searches and 2 page opens in this phase.
- SST/Pulumi syntax is third-party and changes fast: flag any SST option you could not verify as "unverified — confirm against the installed SST version before deploying".

### 3. Write the draft — follow the original's hard rules

- **Never specify a resource name when it is optional.** Let CDK generate unique names so the same stack deploys twice without conflict. A hardcoded `functionName`, `bucketName`, or `tableName` in the draft is a failure unless the design states a reason for it.
- **Lambda constructs**: `NodejsFunction` for TypeScript/JavaScript (automatic bundling), `PythonFunction` for Python. Never hand-roll packaging the construct already handles.
- **Stack organisation**: one file per domain (storage, functions, api, observability), nested stacks for complex apps, exports only for values another stack genuinely needs.
- **SST-specific rules** (only when SST was chosen): a single global `$transform` pins the Node runtime; never interpolate a Pulumi `Output<T>` into a plain template literal — use `$interpolate`; prefer typed `sst.aws.*` resources over the `aws.cloudcontrol` escape hatch; cross-resource sharing inside one app uses `link:`, and SSM Parameter Store under `/{app}/{stage}/{domain}/...` only for consumers outside the Pulumi graph.
- **AgentCore-specific rules** (only when the architecture chose AgentCore): Gateway targets reference an OpenAPI schema; credential providers exist only for API-key auth (Lambda targets use IAM roles, MCP servers use OAuth); the Runtime container contract follows the live AgentCore documentation, not memory.
- Keep the draft to the smallest diff that satisfies the architecture: no extra services, no speculative resources.

### 4. Apply the IAM rules — least privilege, written down

- Every function and role gets exactly the actions it needs on exactly the resources it touches. A wildcard action or wildcard resource in the draft must carry a comment explaining why it is unavoidable.
- Separate AWS accounts per environment (dev, staging, prod) is the isolation mechanism — never rely on resource naming inside one account for isolation.
- Stage-gate destructive behaviour: prod resources use retain/protect semantics; non-prod previews clean up. State this in the draft's notes.

### 5. Validate locally — synth and tests only, never deploy

- Run only local, non-AWS checks in the workspace: `npm run build`, `npm test` / `npx vitest`, `cdk synth` (with `cdk-nag` if the project uses it), `npx sst diff` or `tsc --noEmit` for SST.
- Before each check, confirm the command cannot touch a real AWS account: `cdk synth` and `sst diff` are local; `cdk deploy`, `sam deploy`, and `sst deploy` are forbidden in this skill — never run them, never suggest running them inside this phase.
- If the project does not exist locally (a pure design task), skip the commands and write the validation checklist the user runs himself instead. Say which path you took.
- Record the result of every check you ran: pass, fail with the error, or skipped with the reason. Never claim a check passed that was not run.

## Return contract

Return to the orchestrator:

- `tool:` CDK / SST / SAM, with one line of reasoning.
- `draft:` the code, written to `~/workspace/aws/<workload-slug>/` (one file per domain), with file paths listed.
- `iam_notes:` the least-privilege decisions and every wildcard with its justification.
- `validation:` each local check, its result, and the exact command the user re-runs; or the user-side checklist if no local project exists.
- `unverified:` any syntax or option that could not be checked live.
- `deploy_blockers:` anything that must be decided or connected before this draft could ever deploy (account, region, secrets location) — listed, never resolved by guessing.

## Rules

- No deploy command is ever run or presented as already run. `cdk deploy`, `sam deploy`, and `sst deploy` appear only in the handover phase, as drafts for the user.
- No credentials in the draft. Secrets are referenced by ARN or by a secrets-manager reference, never by value, never in an environment variable literal.
- A draft that was never validated locally says so in its first line: "Unvalidated draft — run the checklist before deploying."
