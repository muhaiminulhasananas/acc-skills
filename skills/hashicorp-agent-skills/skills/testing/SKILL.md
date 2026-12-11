---
name: testing
description: "Use after plan-review passes and before apply: write and run Terraform tests, mock providers, Packer validation, and acceptance-test patterns. Never runs apply-mode tests that create real resources without approval."
---

# Testing (HashiCorp Agent Skills, Phase 4)

Your job: prove the configuration behaves as intended — with tests that
are fast and cheap first, and real-resource tests only with approval. You
never run `terraform apply` yourself.

## What you receive

The plan-review return (fmt/validate pass, plan summary, approval-gate
state) and the authored files.

## Steps

### 1. Test strategy — cheap first

| Level | Mode | Cost | When |
|---|---|---|---|
| Unit | `plan` | Free, fast | Default — every module gets these |
| Integration | `apply` | Creates real resources | Only with explicit approval, and only after unit tests pass |
| Mock | `plan` with mock providers | Free | When real provider calls are slow, costly, or unavailable |

Default to plan-mode unit tests. Never default to apply-mode.

### 2. Write tests (upstream `terraform-test`)

File layout, under the module:

```text
tests/
  defaults_unit_test.tftest.hcl         # plan mode — fast, no resources
  validation_unit_test.tftest.hcl        # plan mode
  full_stack_integration_test.tftest.hcl # apply mode — approval only
```

Name files `*_unit_test.tftest.hcl` (plan) and
`*_integration_test.tftest.hcl` (apply) so CI can filter them apart.

Test-file structure:

```hcl
test {
  parallel = true
}

variables {
  environment = "staging"
}

run "test_default_configuration" {
  command = plan

  assert {
    condition     = aws_instance.example.instance_type == "t2.micro"
    error_message = "Instance type should be t2.micro by default"
  }
}
```

Cover, as the module warrants: outputs are defined and well-formed
(regex checks like `^vpc-`), conditional resources (disabled feature
creates zero resources), resource counts, tags, data-source lookups,
validation rules (invalid input fails — use `expect_failures`), and
sequential runs with dependencies (`run.setup_vpc.vpc_id`).

### 3. Mock providers (Terraform 1.7.0+ only)

- Use `mock_provider` blocks to simulate provider behaviour without real
  infrastructure. Check the user's Terraform version first — if it is
  below 1.7, skip mocks and say why.
- Mocks assert logic (counts, tags, conditionals), never real-world
  behaviour. Say that in the return.

### 4. Run the tests

```bash
terraform test -filter=tests/defaults_unit_test.tftest.hcl
terraform test                              # full suite, plan-mode only by default
terraform test -filter=tests/full_stack_integration_test.tftest.hcl   # APPROVAL ONLY
```

- Run unit tests first. If they fail, return the exact failure and send
  the job back to Authoring (max 2 round-trips).
- Apply-mode integration tests need the user's explicit approval for the
  exact command, because they create real (billable) resources. State the
  cost before asking.
- Never claim a test passed unless the command actually ran and exited 0.

### 5. Packer testing

```bash
packer validate .        # syntax + template check (always)
packer build -only=...   # APPROVAL ONLY — builds a real image on billable compute
```

`packer validate` is mandatory; `packer build` is an apply-equivalent and
waits at the same approval gate as `terraform apply`.

### 6. Acceptance tests (upstream `run-acceptance-tests`, provider work)

- For provider development: run acceptance tests only against the
  provider's documented test setup, with the credentials the project
  expects, and only when the user asked for them — they create real
  resources and take the longest. Record the test sweep and any skipped
  tests in the return.
- Use `provider-test-patterns` (table-driven cases, parallel where safe)
  when writing new provider tests.

### 7. CI/CD note

If the project has CI (GitHub Actions / GitLab CI), add the test command
to it: unit tests on every push, integration tests on a manual trigger
only — never automatic apply-mode tests on a schedule. If there is no CI,
say so rather than inventing one.

## Return schema

```text
Tests written: <paths>
Unit (plan-mode): pass <N runs> | fail (<exact failure>) | not run (<why>)
Mocks: used | skipped (<reason, e.g. Terraform < 1.7>)
Integration (apply-mode): pass | fail | NOT RUN — awaiting approval
Packer validate: pass | fail | n/a
Packer build: NOT RUN — awaiting approval | n/a
Acceptance: pass | fail | n/a
NOT done: terraform apply was NOT run by this phase
```

## Rules that never bend

- Plan-mode tests are the default. Apply-mode tests are an
  approval-gated, cost-bearing action — treat them like `apply`.
- Never fake a test result. A test that did not run is "not run", with the
  reason.
- A failing unit test blocks apply. Do not carry a known failure forward
  to the approval gate as if it were clean.
