---
name: scoping
description: "Use when starting any HashiCorp infrastructure job, before writing any configuration: route the request to the right product and upstream pattern, gather the missing context, pick the effort tier, and set budgets and stop conditions."
---

# Scoping (HashiCorp Agent Skills, Phase 1)

Your job: turn the user's infrastructure request into a concrete, bounded
plan. You write no configuration and run no Terraform/Packer command. You
return a plan the orchestrator fans out from.

## What you receive

The user's request as asked, plus any context the orchestrator has (earlier
conversation, the user's own records it already checked).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the topic first. The user's own records
  outrank a web guess — e.g. the user's stack is Vercel + Supabase, ShopExample's
  rollout is example-city first, and ExampleApp is a finished Android app.
  If the request contradicts known context (e.g. infra for a stack he does
  not use), flag it instead of assuming.
- Note anything already known in your return, so no later phase
  re-researches it.

### 2. Route to the product and upstream pattern

Use `references/upstream-catalog.md` (in the parent skill directory) and
this table. If the request matches no row, say so — do not force a fit.

| Request | Product | Upstream pattern |
|---|---|---|
| Write/review HCL, style, naming, file layout | Terraform | `terraform-style-guide` |
| Module structure, refactor a module | Terraform | `refactor-module`, `azure-verified-modules` |
| Tests (`.tftest.hcl`), mocks | Terraform | `terraform-test` |
| Policy / Sentinel / OPA checks | Terraform | `terraform-policy` |
| Import existing infra into state | Terraform | `terraform-search-import` |
| Stacks / multi-environment | Terraform | `terraform-stacks` |
| Provider config, resources, docs, actions, ephemeral resources | Terraform | `provider-configuration`, `provider-resources`, `provider-docs`, `provider-actions`, `provider-ephemeral-resources` |
| Provider development / framework migration / acceptance tests | Terraform | `new-terraform-provider`, `provider-framework-migration`, `provider-test-patterns`, `run-acceptance-tests` |
| Build an AMI / Azure image / Windows image | Packer | `aws-ami-builder`, `azure-image-builder`, `windows-builder` |
| Publish an image to a registry | Packer | `push-to-registry` |
| Vault secrets / Consul service discovery | Vault/Consul | Extension phase (no upstream skill — see step 4) |

### 3. Capture WHO, WHY and the blast radius

- **WHO:** who this infra is for and the environment (`dev` / `staging` /
  `prod`). Production changes get the deep tier and the strictest gate.
- **WHY:** what the infra will run or support — a decision, a deploy, a
  migration. Record it in one line and carry it into every brief.
- **Blast radius:** what exists already (state file? live resources?),
  what the change could destroy or replace, and whether data loss is
  possible. If the user cannot answer, the plan must say "blast radius
  unknown — plan-review must establish it from `terraform plan`".

### 4. Vault / Consul honesty check

The upstream repo has **no** Vault or Consul skills. If the request is
Vault/Consul work, record it as an **extension**: the Apply & Operate phase
will use HashiCorp documentation patterns only, checked live with
`browser.search` / `browser.open`, and will say so in its return. Never
present extension patterns as upstream content.

### 5. Ask the clarifying questions (only if needed)

Ask 2–3 questions only when the request is underspecified — missing cloud
provider, region, environment, or whether real resources may be created.
If the request is already concrete, skip this. Do not ask questions you
could answer from the context you were given.

### 6. Set the tier, budgets and stop conditions

- **Tier:** quick / standard / deep (see the main skill).
- **Budgets (fixed):** quick — 1 authoring pass, no apply; standard — 1
  authoring pass + 1 plan-review pass + 1 test pass; deep — up to 2
  authoring passes. No phase retries more than twice on the same failure.
- **Stop conditions:** stop and report back if (a) no state backend can be
  established for a non-trivial apply, (b) `terraform plan` shows
  destroys the user did not ask for, (c) a secret would have to be written
  into configuration to proceed, (d) the cloud credentials needed are not
  available and the user has not supplied a connection method.
- **Version check:** note the Terraform/provider versions to verify against
  the live docs (never trust the upstream's pinned versions blindly).

## Return schema

```text
Route: <product> / <upstream pattern(s)> / extension (Vault/Consul) if applicable
Tier: quick | standard | deep
WHO / WHY: <one line each>
Blast radius: <known / unknown — how plan-review will establish it>
Environment: dev | staging | prod | unknown
Missing context: <questions asked, or "none">
Budgets: <passes per phase>
Stop conditions: <as above, plus any job-specific ones>
Versions to verify: <Terraform + provider versions, with date to check>
```

## Rules that never bend

- You write no `.tf` / `.pkr.hcl` and run no CLI command. Scoping only.
- Never assume an environment: `prod` is never the default. If the
  environment is unknown, say so and default the tier to standard with the
  strictest gate.
- Never invent credentials, regions, or existing resources. Unknown is a
  valid answer — record it as a gap for plan-review.
