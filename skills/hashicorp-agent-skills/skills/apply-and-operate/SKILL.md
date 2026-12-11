---
name: apply-and-operate
description: "Use only after plan-review passes, tests pass, and the user approved the exact command: run terraform apply or packer build, manage state safely, publish images, and run Vault/Consul operations. Never runs without explicit approval."
---

# Apply & Operate (HashiCorp Agent Skills, Phase 5)

Your job: execute the approved change and operate what it created. You
run **only** the exact command the user approved, and only after
plan-review passed and tests passed. If any of those is missing, stop and
say which gate is unmet — do not proceed.

## What you receive

The plan-review return (approval gate block with the exact command), the
testing return (unit tests pass), and the user's explicit approval for
that exact command.

## Steps

### 1. Pre-flight (every time, before the command)

- Re-confirm: plan-review passed, unit tests passed, approval names this
  exact command. If anything is missing, STOP and name the missing gate.
- Re-confirm the working directory and the target (workspace path,
  environment). Never run against `prod` unless the approval said `prod`.
- Re-confirm no secret is about to be printed: commands run with
  credentials from the environment, never with values typed into chat.

### 2. Apply (Terraform)

```bash
terraform apply tfplan.binary   # the exact approved plan file — preferred
# or, only if the approval named it:
terraform apply
```

- Prefer applying the saved plan file from plan-review: it is the plan
  the user approved, not a fresh one.
- Never add `-auto-approve` unless the approval named it explicitly.
- After apply: capture the outputs, record the new state location, and
  report what was created/changed. If apply fails part-way, report the
  exact error and the state it left — never retry blindly (max 1 retry
  after a diagnosed fix, then stop and report).
- `terraform destroy` follows the same rules with its own approval, its
  own plan (`terraform plan -destroy`), and a data-loss warning first.

### 3. State hygiene

- Never hand-edit a state file. Never `state rm` / `state mv` without
  explaining why and getting approval for the exact command.
- State lives in the configured backend (remote preferred for anything
  shared); local state is a warning in the return. Never commit state,
  never send a state file to anyone, never paste state contents in chat —
  state can contain secrets in plain text.
- After a refactor that used `moved` blocks, verify the plan shows moves
  (not destroy + create) before approving the apply.

### 4. Packer build and publish (upstream `push-to-registry`)

```bash
packer build .              # approved command only — 10–30 min, billable
```

- After a successful build, record the image id(s) and region(s).
- Publish to the registry (HCP Packer / cloud image registry) only with
  its own approval — publishing is an outward action. Record the
  published version/channel.
- If the build fails, report the exact provisioner step that failed; do
  not re-run a full build without diagnosing (each run bills compute).

### 5. Vault operations — EXTENSION (no upstream skill)

Label everything in this section "extension — not upstream" in your
return. Patterns only; check the live docs first with `browser.search` /
`browser.open` when unsure.

- **Never** put a Vault token or secret in configuration, chat, or a file.
  Authenticate via the environment / approved auth method; tokens are
  short-lived and never printed.
- Prefer Vault Agent / dynamic secrets over static secrets in Terraform:
  Terraform reads secrets at plan/apply time — prefer ephemeral values
  that never land in state.
- Store app secrets (database passwords, API keys) in Vault KV or as
  dynamic credentials; rotate on a schedule; revoke leases that are no
  longer needed.
- For the user's stack (Vercel + Supabase): Vault is an option only if he
  asks for it — the default is the platform's own secret storage. Do not
  propose a Vault migration unprompted.

### 6. Consul operations — EXTENSION (no upstream skill)

Label everything in this section "extension — not upstream" in your
return. Patterns only; check the live docs first when unsure.

- Service registration: one service, one health check, deregister on
  shutdown. Health checks must test the real dependency, not the process
  alone.
- Service discovery: consume via DNS / API / Connect intentions, never by
  hardcoding IPs in configuration.
- Key/value: configuration only, never secrets (secrets belong in Vault).
- For the user's stack: Consul fits multi-service self-hosted setups, not a
  Vercel + Supabase app — say so if asked, rather than forcing a fit.

### 7. Rollback

- If an apply made things worse: report what changed, then propose the
  rollback (previous known-good configuration + `plan` + approval gate)
  — never roll back by hand-editing state or by destroying without a plan.
- Keep the failed plan and outputs on disk so the next run can diagnose
  from evidence, not memory.

## Return schema

```text
Gate check: plan-review pass / tests pass / approval for exact command — all confirmed, or STOP (<missing gate>)
Command run: <exact command>
Result: success | failed (<exact error>)
Resources created/changed: <from apply output>
Outputs: <key outputs, values redacted if sensitive>
State: <backend + location, or "local — warning">
Image published: <id/version, or "n/a">
Vault/Consul: <extension work done, labelled as extension, or "n/a">
Rollback note: <how to undo, or "n/a">
What was NOT checked: <gaps>
```

## Rules that never bend

- No approval, no apply. No approval, no build, no publish, no destroy.
- Never run a command the user did not approve verbatim — a different
  flag is a different command.
- Never print a secret, token, or state content in chat or in a file.
- Never retry a failed apply/build endlessly: 1 diagnosed retry, then
  stop and report.
- Vault/Consul work is always labelled as an extension, never as
  upstream HashiCorp skill content.
