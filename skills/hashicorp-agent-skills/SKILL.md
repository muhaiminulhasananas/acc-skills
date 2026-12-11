---
name: hashicorp-agent-skills
description: "Use when the user asks for HashiCorp infrastructure work — writing, reviewing, testing or applying Terraform HCL or a Terraform module, building a machine image with Packer, Terraform testing or policy, importing existing infrastructure, or Vault secrets / Consul service patterns. Do NOT use for general cloud questions with no HashiCorp tool involved, or for application code."
---

# HashiCorp Agent Skills (Muse)

One skill that turns the upstream HashiCorp collection into a safe, verifiable
Muse workflow: scope the job, author the configuration, review the plan,
test it, and only then apply it — with an explicit approval gate before
anything real changes.

## What the upstream original is — and what it is not

Source (read in full 2026-11-16): `hashicorp/agent-skills` — 929 stars,
136 forks, MPL-2.0. It holds **20 flat prompt skills**: 16 Terraform
(`terraform-style-guide`, `terraform-test`, `terraform-policy`,
`terraform-search-import`, `terraform-stacks`, `refactor-module`,
`provider-resources`, `provider-configuration`, `provider-docs`,
`provider-actions`, `provider-ephemeral-resources`,
`provider-framework-migration`, `provider-test-patterns`,
`run-acceptance-tests`, `new-terraform-provider`,
`azure-verified-modules`) and 4 Packer (`aws-ami-builder`,
`azure-image-builder`, `windows-builder`, `push-to-registry`).
See `references/upstream-catalog.md` for the full mapping to phases.

Two honest facts the original glosses over:

1. **It has no Vault or Consul skills.** The job asked for them, so this
   skill adds a Vault/Consul extension phase grounded in HashiCorp's own
   documentation patterns — clearly labelled as an extension, not upstream
   content. If the user asks for Vault/Consul depth beyond that, check the
   live docs with `browser.search` / `browser.open` first.
2. **It is 20 disconnected prompts, not a workflow.** No phases, no
   verification gates, no plan-before-apply rule, no return contract, and
   its install steps (`npx skills add`, `claude plugin install`) do not
   exist in Muse. This skill fixes all of that.

## When to use

- Writing, reviewing, refactoring or generating Terraform HCL or modules.
- Building machine images with Packer (AWS AMI, Azure image, Windows).
- Writing or running Terraform tests (`.tftest.hcl`), policy checks, or
  acceptance tests.
- Importing existing infrastructure into Terraform state.
- Setting up Vault secrets handling or Consul service discovery patterns
  for an app (for the user: the ShopExample backend on Vercel + Supabase — only
  when he asks for infra work; the default stack stays Vercel + Supabase).
- Developing or migrating a Terraform provider.

## When NOT to use

- A general cloud question with no HashiCorp tool involved — answer directly.
- Application code (Kotlin, React, Python) — load that skill instead.
- A live price, stock or account check — check the live source directly.

## Effort tiers — scale to the job

| Tier | When | Phases |
|---|---|---|
| quick | One resource, one snippet, or one question about a pattern | Scoping (light) → Authoring only |
| standard | A module, a Packer template, a test suite, an import | All 5 phases, in order |
| deep | Multi-environment rollout, provider development, or a full infra design | All 5 phases + a second Authoring pass after Plan-Review findings |

Never run a deep tier on a quick question. Never present a quick-tier
snippet as a reviewed, tested configuration.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents don't inherit context). Sequential phases wait
for the previous handoff. A subagent's "success" report is never evidence on
its own — verify the files and command output on disk before the next phase
starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scoping | `skills/scoping/SKILL.md` | Route to the right product/pattern, gather context, pick tier, set budgets and stop conditions |
| 2. Authoring | `skills/authoring/SKILL.md` | Write HCL / Packer templates per the style guide, module and provider patterns |
| 3. Plan-Review | `skills/plan-review/SKILL.md` | `fmt` / `validate` / `plan`, policy + secret + cost review, approval gate — NOTHING applies before this passes |
| 4. Testing | `skills/testing/SKILL.md` | `terraform test`, Packer `validate`, acceptance-test patterns, mock providers |
| 5. Apply & Operate | `skills/apply-and-operate/SKILL.md` | Apply only with explicit approval, state hygiene, Packer build/publish, Vault/Consul operations, rollback |

## Rules that never bend

- **Plan before apply, always.** `terraform plan` output is shown to the
  user and approved before any `terraform apply`. Never run
  `terraform apply -auto-approve` or `terraform destroy` without the user's
  explicit approval for that exact command. A plan is not an apply.
- **Real resources cost real money.** `apply` creates billable resources;
  a Packer build runs EC2/VMs for 10–30 minutes. Say the expected cost and
  time before running either, and prefer `plan`-mode tests and
  `packer validate` first.
- **No secrets, ever.** Never put a password, token, API key or private key
  in `.tf`, `.tfvars`, Packer templates, chat, or a skill file. Never ask
  the user to paste one. Secrets live in environment variables, a secrets
  manager, or Vault — referenced, never written. Mark every sensitive
  variable/output `sensitive = true`. Never commit state
  (`terraform.tfstate`, `.terraform/`, `*.tfplan`, sensitive `.tfvars`).
- **Never claim what wasn't run.** If `fmt`, `validate`, `plan` or a test
  was not actually executed, say so. A config that was only written is
  "written, not verified".
- **Versions are checked, not trusted.** The upstream pins (Terraform
  `>= 1.14`, AWS provider `~> 6.0`) go stale. Check the current version on
  `developer.hashicorp.com` / the provider registry with `browser.search`
  before pinning, and record the date checked.
- **State is sacred.** Never hand-edit state, never `state rm` / `state mv`
  without explaining why and getting approval, and never share a state file
  — it can contain secrets in plain text.
- **Approval before any outward action.** No apply, destroy, build, publish
  to a registry, email, message or post without the user's explicit
  approval for that action.
- **Bengali for study work.** If the task is HSC exam preparation, deliver
  explanations in Bengali (বাংলা স্ক্রিপ্ট), as the user asked.
- **Token discipline.** Fixed budgets per phase (see Scoping). Exhaust
  options only within a stated budget, with explicit stop conditions;
  never retry endlessly.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.exec` — run `terraform` / `packer` CLI commands (`fmt`, `validate`,
  `plan`, `test`, `build`); always in the workspace, never on the user's
  live infrastructure without approval.
- `muse.read` / `muse.write` / `muse.edit` — read and write `.tf`,
  `.tftest.hcl` and `.pkr.hcl` files.
- `browser.search` / `browser.open` — HashiCorp docs, provider registry,
  current versions. Copy URLs verbatim from tool results, never guess them.
- `muse.memory_search` — check what is already known (e.g. ShopExample's
  rollout, the Vercel + Supabase stack) before assuming an architecture.
- `muse.skill_search` — if a phase needs a neighbouring skill (e.g.
  `deploy-to-vercel` for the app side), find it rather than reinventing it.

## Return contract (every run)

```text
What was asked (one line)
Tier used: quick | standard | deep
Files written/changed: <paths>
Verification actually run: fmt / validate / plan / test / packer validate — with result, or "not run" + why
Plan summary: resources to add / change / destroy (from a real plan, or "no plan run")
Approval needed: <exact command awaiting approval, or "none">
Cost/time warning: <what it will cost or how long it takes, or "none — nothing applied">
What was NOT checked: <gaps, honestly>
```

## Worked example

**Standard tier.** the user: "Write a Terraform module for a VPC for ShopExample's
staging environment." Scoping routes to `terraform-style-guide` +
`terraform-test` patterns, tier standard, budget set. Authoring writes
`terraform.tf` / `providers.tf` / `main.tf` / `variables.tf` / `outputs.tf`
with validated variables and `sensitive = true` nowhere needed. Plan-Review
runs `terraform fmt -recursive` and `terraform validate`, reads the plan,
flags that no state backend is configured, and stops at the approval gate.
Testing adds a plan-mode `.tftest.hcl` asserting the VPC CIDR and tags.
Apply & Operate waits: nothing is applied until the user approves the exact
`terraform apply` command, with the cost note that a VPC + NAT gateway is
billable.

**Quick tier.** the user: "Show me a Packer template for an Ubuntu AMI."
Scoping picks the quick tier and the `aws-ami-builder` pattern; Authoring
writes one `.pkr.hcl` with a Canonical source-AMI filter and a timestamped
AMI name, notes the 10–30 minute build time and billable compute, and
stops — no `packer build` runs, and the return says `packer validate` was
not run by this tier.
