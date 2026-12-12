---
name: terraform-patterns
description: "Terraform and OpenTofu patterns for infrastructure that is reviewable and safe to apply: project layout, remote state with locking, pinned providers and modules, variables and secrets handling, for_each over count, moved/import blocks, and a plan-review-apply workflow with CI. Use when writing or reviewing .tf files or debugging drift and state errors."
---

# Terraform Patterns

Terraform's danger is not syntax — it's blast radius. A one-line change can replace a database. These patterns exist to make every change reviewable before it is real, and reversible when it goes wrong.

## Layout

Separate environments by directory (or workspace, if the team truly shares config), each with its own state:

```text
infra/
  modules/          # reusable building blocks, no provider blocks inside
    network/
    app-service/
  envs/
    staging/        # main.tf calls modules with staging values
    prod/
```

Modules declare `required_providers` and variables; only root modules configure providers and backends. A module that configures its own provider can't be reused across regions or accounts.

## Pin everything

```hcl
terraform {
  required_version = ">= 1.6, < 2.0"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.40" }
  }
}
```

Commit `.terraform.lock.hcl`. Pin registry modules by version, git modules by ref. Unpinned dependencies mean Tuesday's plan differs from Monday's for reasons nobody chose.

## State: remote, locked, encrypted

Local state files get lost, diverge, and leak. Use a remote backend with locking (S3 + DynamoDB / native S3 locking, GCS, Azure Blob, Terraform Cloud) and encryption at rest. One state per environment; never share state between prod and staging. State contains secrets in plaintext — treat backend access as production access.

Never edit state by hand. Use `terraform state mv/rm` sparingly and deliberately, and prefer declarative `moved` and `import` blocks (below), which are reviewable in a diff.

## Variables, outputs, secrets

- Type every variable; add `validation` blocks for values with real constraints (CIDR shape, allowed instance families).
- Mark sensitive variables and outputs `sensitive = true` — and remember this only hides them from CLI output; they still land in state.
- Don't define secret *values* in code or tfvars committed to git. Reference a secrets manager with a data source, or inject via environment (`TF_VAR_…`) from CI secrets.
- Outputs are an API: name them for consumers, output IDs/ARNs rather than whole resource objects.

## Resource patterns

**`for_each` over `count`** for anything with identity. With `count`, removing element "b" from `["a","b","c"]` shifts "c" into b's index — Terraform destroys and recreates. With `for_each` over a map/set, each instance is keyed by name; removing "b" destroys only "b".

**Lifecycle guards** where replacement would hurt:

```hcl
lifecycle {
  prevent_destroy = true        # databases, state buckets
  ignore_changes  = [tags]      # only when something external owns them
}
```

`ignore_changes` is a scalpel, not a habit — every entry is drift you've agreed not to see.

**Secure defaults:** encryption on, public access off, least-privilege IAM (no `*` actions/resources without a written reason), TLS everywhere. If a scanner (Checkov, tfsec, Trivy) is available in CI, run it; fix findings or suppress with an inline justification comment.

## Refactoring without destroying

Renaming a resource in code normally plans a destroy + create. Declare the move instead:

```hcl
moved {
  from = aws_instance.web
  to   = aws_instance.app
}
```

Adopting existing infrastructure: write the resource block to match reality, add an `import` block with the real ID, plan, and iterate until the plan is empty (or only shows changes you intend). An import whose first plan wants to modify the resource means your config doesn't match reality yet — fix config, don't apply.

## Safe workflow

1. `terraform fmt -check` and `terraform validate` — cheap, always.
2. `terraform plan -out=tf.plan` and *read the plan*: count creates/updates/destroys, and eyeball every destroy and every `forces replacement`. A plan you haven't read is not reviewed.
3. Human approval of that specific plan for anything touching prod or stateful resources.
4. `terraform apply tf.plan` — apply the saved plan, not a fresh one, so what was reviewed is what runs.
5. In CI: plan on pull requests (posted as a comment/artifact), apply only from the protected branch with the reviewed plan artifact.

## Debugging

- **Drift:** `terraform plan -refresh-only` shows what changed outside Terraform. Decide per item: codify it, revert it, or ignore it deliberately.
- **"Resource already exists":** it was created outside state — import it, don't rename yours to dodge.
- **State lock stuck:** confirm no apply is genuinely running before `force-unlock`; unlocking under a live apply corrupts state.
- **Provider errors after upgrade:** read the provider changelog for the versions crossed; major provider bumps are migrations, not patches.

## Verification gate

- `fmt -check`, `validate`, and (if configured) lint/scan pass.
- Plan output reviewed: destroys and replacements explicitly accounted for.
- No secret values in code, tfvars, or the plan output shared for review.
- For refactors: plan shows moves/imports, not destroy+create of the same thing.

## Pitfalls

- Applying from a laptop against prod state, bypassing CI review.
- One giant root module for everything — every plan becomes slow and every change risks everything.
- `count` on resources people will later remove from the middle of a list.
- Copy-pasting an environment directory and forgetting to change the backend key — two envs, one state, immediate chaos.

## Deep reference

### Backend configuration examples

```hcl
# S3 backend with locking + encryption
terraform {
  backend "s3" {
    bucket       = "acme-tfstate"
    key          = "prod/network/terraform.tfstate"
    region       = "eu-west-1"
    encrypt      = true
    use_lockfile = true        # native S3 locking (newer TF); or dynamodb_table = "tf-locks"
  }
}
```

GCS: `backend "gcs" { bucket = "...", prefix = "prod/network" }` (locking built in). Azure: `backend "azurerm"` with storage account + container + key. Bootstrap problem: the state bucket itself needs creating once, outside the state it will hold — a small bootstrap config with local state, then migrate. Versioning on the state bucket = state history/rollback; enable it. Restrict backend IAM to the CI role + break-glass humans.

Partial backend config (`-backend-config=prod.hcl`) keeps environment values out of shared code when one root serves several envs.

### Variables in depth

```hcl
variable "instance_count" {
  type        = number
  default     = 2
  description = "App instances per AZ"
  validation {
    condition     = var.instance_count >= 1 && var.instance_count <= 10
    error_message = "instance_count must be 1-10."
  }
}
variable "db_password" { type = string; sensitive = true }  # injected, never defaulted in git
```

Object-typed variables with `optional()` attributes for structured config. `nullable = false` where null would be a footgun. Precedence: CLI `-var` > `*.auto.tfvars` > `terraform.tfvars` > `TF_VAR_*` env > default. Know which file wins before debugging "my change did nothing." Locals for derived values; don't build a second programming language in locals — if logic gets complex, it belongs in a module with tests or in the app.

### Outputs and cross-state references

Outputs expose IDs/ARNs/endpoints for humans and other stacks. Cross-stack: `terraform_remote_state` data source reading another stack's outputs — powerful, coupling: the consumer needs read access to the producer's state (which contains secrets). Prefer SSM Parameter Store / Secrets Manager / service discovery for loose coupling; remote state for tightly-coupled stacks owned by one team. Never read another team's whole state for one value.

### Modules in depth

Module contract: variables (typed, validated, described), outputs, `required_providers` with version constraints, README with usage example, examples/ folder that actually plans. Registry modules: pin version, read changelog before bumping majors. Git modules: pin `?ref=` to a tag/SHA. Local modules for team-specific composition. Module nesting beyond 2–3 levels makes plans unreadable and debugging miserable. `count`/`for_each` on module blocks for repeated stacks. Test modules with `terraform test` (`.tftest.hcl`, mock providers for unit-style runs) where the module is reused widely.

### for_each vs count, precisely

`count`: integer-indexed, fine for truly identical replicas where identity doesn't matter. `for_each` over map: keyed identity, each instance addressable (`aws_instance.web["api"]`), removal destroys only that key. Converting count→for_each on live resources requires `moved` blocks per instance or it recreates everything — plan and verify moves before applying. `for_each` keys must be known at plan time; values can be computed. Sets of strings for simple cases; maps when per-instance config differs.

### Lifecycle and meta-arguments

- `prevent_destroy`: guardrails for stateful resources; remember it also blocks legitimate decommission until removed deliberately.
- `create_before_destroy`: for resources that can coexist (launch templates, certificates); check the provider supports the overlap (unique names!).
- `ignore_changes`: external systems owning attributes (autoscaling desired count, tags from another tool). Each entry documented with why.
- `replace_triggered_by`: force replacement when a related resource changes.
- `depends_on`: explicit dependencies only when implicit references can't express them (IAM policy propagation, etc.) — overuse serializes the graph and slows plans.
- `provider` alias for multi-region/multi-account: pass providers into modules explicitly via `providers = { aws = aws.usw2 }`.

### Dynamic blocks and functions

`dynamic` blocks for repeated nested blocks (security group rules, origins) driven by variables — readable when the list is data, painful when logic creeps in. Functions to know: `merge`, `lookup`/`try`, `coalesce`, `format`, `cidrsubnet`/`cidrhost` for network math, `jsonencode` for policies (never string-templated JSON), `templatefile` for user-data. `try()` swallowing errors can hide misconfiguration — use narrowly.

### Plan reading skill

Plan summary line first (`Plan: 3 to add, 1 to change, 1 to destroy`), then every destroy and every `-/+` (replace) line individually: is this expected? `forces replacement` tells you which attribute change caused it. Attribute changes marked `(known after apply)` on resources you didn't touch can signal drift or provider behavior changes. Save plans (`-out`) for apply; `terraform show -json tf.plan` for machine checks (policy tools: OPA/Conftest, Sentinel, Checkov plan scanning) in CI gates.

### Import and state surgery

Declarative `import` blocks (TF ≥1.5) reviewed in PRs; `terraform plan -generate-config-out=generated.tf` to bootstrap resource config from reality, then clean it up by hand. `moved` blocks for renames/refactors into modules. `removed` blocks to forget resources without destroying. CLI `state mv/rm/import` still exists for emergencies — each use is unreviewed state mutation; prefer blocks, and if CLI surgery happens, record it in the PR/commit message. `terraform state pull` backup before any surgery.

### Workspaces vs directories

Workspaces share code + backend with separate state keys — compact, but one config must serve all envs, and `terraform.workspace` conditionals sprawl. Directory-per-env duplicates some wiring but allows envs to diverge and makes "which env am I in" obvious from the path. Default to directories for prod/staging; workspaces for ephemeral/ephemeral-per-PR environments.

### CI pipeline shape

PR: `fmt -check`, `validate`, lint (tflint), security scan (Checkov/tfsec), `plan` with output posted to PR, policy check on plan JSON. Merge to main: apply the reviewed plan artifact with environment protection (manual approval for prod). Scheduled: drift-detection plan (`-refresh-only` or full plan expecting empty) alerting on non-empty. Credentials: OIDC federation from CI to cloud (no long-lived keys in CI secrets). Concurrency: one apply per state at a time — CI concurrency groups plus backend locking.

### Debugging catalog

- **Lock stuck:** verify no running apply (CI + teammates), then `force-unlock <id>`.
- **Drift:** refresh-only plan; codify/revert/ignore per item.
- **"Already exists":** import it.
- **Provider auth errors:** check which credentials/role the provider resolved (`aws sts get-caller-identity` equivalent), region mismatches.
- **Plan wants to recreate everything:** usually a renamed resource without `moved`, a changed `for_each` key set, or provider major upgrade. Stop, diagnose, don't apply.
- **Slow plans:** huge state (split stacks), many data sources hitting APIs, `-refresh=false` for iteration (never for final plan).
- **Sensitive value in plan output:** mark sensitive; rotate if it reached logs/PR comments.

### Anti-patterns

Local state for shared infra · unpinned providers/modules · secrets in tfvars in git · one mega-stack · `count` on named things · hand-edited state · applying unreviewed plans · `ignore_changes = all` · copy-pasted env dirs with same backend key · IAM `*` with a TODO comment.

## Worked examples

### Example: secure bucket module usage

```hcl
module "assets" {
  source  = "terraform-aws-modules/s3-bucket/aws"
  version = "4.1.2"
  bucket  = "acme-prod-assets"
  acl     = "private"
  versioning = { enabled = true }
  server_side_encryption_configuration = {
    rule = { apply_server_side_encryption_by_default = { sse_algorithm = "aws:kms" } }
  }
  block_public_acls = true; block_public_policy = true
  ignore_public_acls = true; restrict_public_buckets = true
}
```

Pin module + provider versions together; read module changelog on bumps; scanner findings on registry modules get fixed via inputs or documented suppressions, not by forking casually.

### Example: network math with cidrsubnet

```hcl
variable "vpc_cidr" { type = string; default = "10.0.0.0/16" }
locals {
  azs = ["a", "b", "c"]
  private_subnets = [for i, az in local.azs : cidrsubnet(var.vpc_cidr, 8, i)]
  public_subnets  = [for i, az in local.azs : cidrsubnet(var.vpc_cidr, 8, i + 100)]
}
```

Deterministic addressing, no overlap by construction; validate CIDR input with `can(cidrhost(var.vpc_cidr, 0))`.

### Example: IAM policy without wildcards

```hcl
data "aws_iam_policy_document" "app" {
  statement {
    actions   = ["s3:GetObject", "s3:PutObject"]
    resources = ["${module.assets.s3_bucket_arn}/uploads/*"]
  }
  statement {
    actions   = ["secretsmanager:GetSecretValue"]
    resources = [aws_secretsmanager_secret.db.arn]
  }
}
```

Policy documents as data sources (validated, composable), scoped resources, no `*`. Scanner + review both check this; exceptions carry written justification.

### Example: refactor into module with moved blocks

```hcl
moved { from = aws_instance.web      to = module.app.aws_instance.this }
moved { from = aws_security_group.web to = module.app.aws_security_group.this }
```

Plan must show moves with zero destroys; if it shows destroy/create, the moved addresses are wrong — fix before apply, never apply and hope. Remove moved blocks in a later PR once state has settled (they're harmless to keep, noise to accumulate).

### Testing Terraform

`terraform test` with `.tftest.hcl`: plan-mode runs asserting module logic (counts, naming, validation failures via `expect_failures`), mock providers for fast unit-style tests, apply-mode runs against sandbox accounts for integration (cost + cleanup discipline). Policy tests: Conftest/OPA on plan JSON (no public buckets, encryption required, tags required). Tagging standard enforced by policy + `default_tags` in provider config.

### Cost awareness

Plan output reviewed for cost-driving changes (instance sizes, NAT gateways, provisioned throughput); Infracost or equivalent in PR comments where adopted. Ephemeral environments auto-destroy (TTL tags + scheduled cleanup). Right-size from metrics, not guesses; staging scaled down/off-hours where feasible.

### Multi-account / multi-region

Provider aliases per account/region, assume-role per environment, state per account boundary. Landing-zone patterns (AWS Organizations SCPs, Azure management groups) are platform-team territory — consume guardrails, don't reinvent. Cross-region: explicit data-residency decisions documented; replication resources reviewed for failure modes, not just happy path.

### Checklist (pre-apply)

fmt/validate/lint/scan green · plan read, destroys/replacements justified · saved plan is the applied plan · approval for prod/stateful · rollback known · secrets absent from code/plan output · backend key correct for this env · provider/module versions pinned and lockfile committed.

### Drift detection schedule

Nightly `terraform plan -detailed-exitcode` (exit 2 = drift) in CI per environment, alerting with plan summary. Drift triage: codify intentional console changes via PR, revert unauthorized, investigate unknown. Console changes without PRs are process failures, not just config diffs.

### OpenTofu notes

OpenTofu is the open-source fork: largely compatible HCL/state, with its own features (state encryption, early variable evaluation in newer versions). Pin the binary (terraform vs tofu) per repo; don't mix state writes between them without testing. Provider/module compatibility generally holds; verify before switching a prod stack.
