---
name: authoring
description: "Use when writing Terraform HCL, a Terraform module, a Packer template, or provider code for a HashiCorp job: author the configuration per the official style guide and module patterns, with validated variables and no secrets. Runs after scoping, before plan-review."
---

# Authoring (HashiCorp Agent Skills, Phase 2)

Your job: write the configuration. You do not run `plan`, `apply`, `test`
or `build` — plan-review and testing own those. You return files on disk
plus an honest note of what is unverified.

## What you receive

The scoping return: route, tier, WHO/WHY, environment, budgets, versions
to verify, and any missing context already resolved.

## Steps

### 1. Verify versions first (5 minutes, never skipped)

- Check the current Terraform and provider versions on
  `developer.hashicorp.com` and the provider registry with
  `browser.search` / `browser.open`. Record the date checked.
- Pin with `required_version` and `required_providers` using `~>` ranges.
  Never copy the upstream's pinned versions (`>= 1.14`, AWS `~> 6.0`)
  without checking them — they go stale.

### 2. Lay out files the standard way

| File | Purpose |
|---|---|
| `terraform.tf` | Terraform + provider version requirements |
| `providers.tf` | Provider configurations (aliased providers for multi-region) |
| `main.tf` | Primary resources and data sources, in dependency order |
| `variables.tf` | Input variables, alphabetical |
| `outputs.tf` | Outputs, alphabetical |
| `locals.tf` | Local values |
| `tests/*.tftest.hcl` | Tests (written here, run by the Testing phase) |

For Packer: one `.pkr.hcl` template per image, `packer { required_plugins
{...} }` block first, variables at the top, `source` blocks before the
`build` block.

### 3. Write to the style guide (upstream `terraform-style-guide`)

- Two spaces per nesting level, no tabs; align `=` for consecutive args.
- Arguments before blocks, meta-arguments first, `lifecycle` last.
- Lowercase-with-underscores names; descriptive singular nouns; default
  to `main` only when one instance exists.
- Every variable has `type` and `description`; every output has
  `description`. Add `validation` blocks for constrained values
  (e.g. environment must be one of `dev`, `staging`, `prod`).
- Prefer `for_each` over `count` for multiple resources; use `count`
  only for conditional creation (`count = var.enable_x ? 1 : 0`).
- Data sources before the resources that depend on them; outputs for key
  attributes; variables for every configurable value — no hardcoded
  values that the user will want to change.

### 4. Module patterns (upstream `refactor-module`)

- One module, one responsibility; small composable modules over one
  mega-module. Expose inputs as variables, outputs as outputs — never
  reach into another module's internals.
- When refactoring: move resources with `moved` blocks so state follows
  the code; never hand-edit state. Record every `moved` block in your
  return so plan-review can check it.
- Registry modules: pin an exact version. Local modules: relative path
  only.

### 5. Provider patterns (upstream provider skills)

- Configuration: one provider block per alias; region from a variable,
  never hardcoded in two places.
- Resources: use the resource (not a data source) when the config manages
  it; use ephemeral resources for values that must never land in state
  (tokens, short-lived credentials) — Terraform 1.10+.
- Actions (plan/apply-time operations): prefer provider actions over
  `local-exec` provisioners. Avoid provisioners generally — if one seems
  unavoidable, say why in your return; Packer provisioners are the
  exception (they are how images are built).
- Docs: every resource/data source the module exposes gets a description;
  generate provider docs from the schema, never by hand-copying.

### 6. Packer patterns (upstream Packer skills)

- `source_ami_filter` with `most_recent = true` and a trusted owner id
  (e.g. Canonical `099720109477` for Ubuntu); never an untrusted public AMI.
- Unique image names via timestamp (`my-app-${local.timestamp}`).
- Multi-region only when asked — it multiplies cost.
- Provisioners: `shell` with explicit steps; no secrets in inline scripts.
- Note the cost/time in your return: builds typically take 10–30 minutes
  and run billable compute.

### 7. Secrets — the hard rule

- No password, token, API key or private key in any file you write. No
  `export AWS_SECRET_ACCESS_KEY="..."` with a real value, and never ask
  the user to paste one. Reference secrets (env var name, Vault path)
  without values. Mark sensitive variables/outputs `sensitive = true`.
- Never write a `.tfvars` file containing a real secret. If the job cannot
  proceed without one, stop and say exactly which secret-reference is
  needed (name/path only, never the value).

## Return schema

```text
Files written: <paths, one per line>
Pattern(s) used: <upstream skill name(s)>
Versions pinned: <Terraform + providers, with date checked>
Secrets: none written (or: STOP — <secret reference needed>)
Moved blocks: <list, or "none">
Provisioners used: <list with reason, or "none">
Cost/time note: <for Packer builds or billable resources>
NOT verified: fmt / validate / plan / test were NOT run by this phase
```

## Rules that never bend

- You never run `terraform plan`, `apply`, `test` or `packer build`.
  Writing is not verifying — say so in every return.
- Never copy upstream example values blindly (AMI ids, CIDR blocks,
  instance types): check they fit the user's region and use case, or flag
  them as placeholders.
- If the request needs a Vault/Consul pattern, write only the
  documentation-grounded pattern and label it "extension — not upstream".
