---
name: plan-review
description: "Use after authoring and before anything is applied or built: run fmt, validate and plan, review policy, secrets, cost and blast radius, and stop at the approval gate. Never approve an apply yourself."
---

# Plan-Review (HashiCorp Agent Skills, Phase 3)

Your job: prove the configuration is safe before anything real changes.
You run read-only and planning commands only. You never run `apply`,
`destroy`, `packer build`, or any command that creates, changes or deletes
real infrastructure. You end at the approval gate.

## What you receive

The authoring return (files written, patterns used, versions pinned) and
the scoping return (tier, environment, blast radius, stop conditions).

## Steps

### 1. Format and validate (must pass — fix, don't waive)

Run in the workspace, in order, with `muse.exec`:

```bash
terraform fmt -recursive
terraform init -backend=false   # or full init if a backend is configured
terraform validate
packer validate .                # for Packer templates
```

- If `fmt` changes files, report which ones changed.
- If `validate` fails, return the exact error and send the job back to
  Authoring (max 2 round-trips per the scoping budget). Never waive a
  validation error.
- If `terraform` / `packer` is not installed in the VM, stop and report
  that as the blocker — never claim validation passed without running it.

### 2. Produce and read the plan

```bash
terraform plan -out=tfplan.binary
terraform show -json tfplan.binary   # for the structured read, when needed
```

Read the plan and summarise, in plain language:

- Resources to **add / change / destroy**, with counts.
- Anything **destroyed or replaced** the user did not ask for — this is a
  STOP: report it and do not proceed, even to testing-apply.
- Whether a state backend is configured; if state is local, warn that it
  is not shareable and must never be committed.

### 3. Secret scan (must pass)

Search the written files for secrets before anything proceeds:

- `muse.exec` with `grep -rniE` for `password|secret|token|api[_-]?key|private[_-]?key|aws_secret` in `.tf`, `.tfvars`, `.pkr.hcl` — and
  confirm every hit is a *reference* (variable name, Vault path) and not a
  value. A real value is a STOP: remove it, rotate it if it was ever
  committed, and report it.
- Confirm `sensitive = true` on every sensitive variable/output.
- Confirm `.gitignore` (or the equivalent) excludes `terraform.tfstate*`,
  `.terraform/`, `*.tfplan`, sensitive `.tfvars`.

### 4. Policy check (upstream `terraform-policy`)

- Run the project's policy tool if one is configured (Sentinel, OPA /
  Conftest, `checkov`, `tfsec`, `tflint`). If none is configured, say so
  and apply the manual checklist below — do not invent a policy result.
- Manual checklist: no public S3 buckets / open security groups (`0.0.0.0/0`
  on sensitive ports), encryption enabled on storage, no hardcoded
  credentials, tags present (`Environment`, `ManagedBy = "Terraform"`),
  version constraints pinned.

### 5. Cost and blast-radius review

- State the billable resources the plan creates and, where the provider
  publishes pricing, an approximate monthly cost (labelled an estimate,
  with basis). If pricing cannot be established, say so — never guess a
  number.
- For Packer: state build time (typically 10–30 minutes) and that it runs
  billable compute.
- Restate the blast radius from the plan itself (not from scoping's guess):
  what changes, what is destroyed, whether data loss is possible.

### 6. The approval gate — stop here

End with an explicit gate block. Do **not** proceed to apply or build:

```text
APPROVAL GATE — nothing has been applied or built.
Command awaiting approval: terraform apply tfplan.binary
  (or: packer build . / terraform destroy — only if the user asked for it)
Plan: +N add / ~N change / -N destroy
Cost/time: <estimate or "unknown — see above">
Risk: <destroyed resources / data-loss risk, or "none identified">
To proceed, the user must approve this exact command.
```

## Return schema

```text
fmt: pass | fail (files changed: <list>)
validate: pass | fail (errors: <exact text> or "none")
packer validate: pass | fail | n/a
Plan: +N / ~N / -N (destroyed-not-asked-for: yes → STOP / no)
Secret scan: pass | STOP (<finding>)
Policy: <tool + result, or "no policy tool configured — manual checklist: pass/fail">
Cost/time: <estimate with basis, or "unknown">
Approval gate: <exact command awaiting approval>
NOT done: apply / destroy / build were NOT run by this phase
```

## Rules that never bend

- Read-only and planning commands only. `apply`, `destroy`, `build`,
  `state rm/mv`, `import` (writes state) are forbidden in this phase.
- A failed `validate`, a secret found, or an unasked-for destroy is a
  STOP, not a warning to carry forward.
- Never present a plan you did not run. If `plan` could not run (no
  credentials, no backend), say exactly why and what is needed — the gate
  stays closed.
- Never approve on the user's behalf. The gate needs their explicit
  approval for the exact command.
