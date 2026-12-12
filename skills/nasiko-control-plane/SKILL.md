---
name: nasiko-control-plane
description: Inspect, install, or remove the pinned Nasiko CLI through the ECC bridge with read-only status first, dry-run preview, explicit consent, digest verification, and no telemetry or secret exposure. Use when someone asks whether Nasiko is present, wants it installed, or wants an ECC-managed copy removed.
---

# Nasiko CLI: status, install, remove

This skill covers only the lifecycle of the CLI binary as managed by ECC. It is
not a way to run a control plane, connect agents, change routing, or prove that
any server is healthy. Keep those questions separate and answer them with the
tool that actually owns them.

## Ground rules

- The only installable build is the ECC-qualified pin (currently `v0.1.0`,
  from the Nasiko-Labs/nasiko project, Apache-2.0). Never substitute `latest`,
  a nightly, or a binary found somewhere on `PATH`.
- Verification is part of the install, not an optional extra: platform,
  architecture, manifest, archive digest, extracted-binary digest, and
  destination must all check out before anything executes.
- Consent is per action. Agreeing to install is not agreeing to telemetry,
  data sharing, sign-in, or deployment; each of those needs its own explicit
  opt-in, disclosed in plain language first.
- Credentials never travel in command-line arguments, logs, install metadata,
  or chat output. If a step seems to need a secret inline, stop and use the
  product's own authenticated flow instead.
- Never fetch and run a bootstrap shell/PowerShell script as a shortcut around
  the qualified path.

## Workflow

### 1. Look before touching

```bash
ecc nasiko status --json
```

Status is read-only, so it is always the first move — even when the request is
"install it". Report what it actually says: present or absent, which version,
and whether ECC manages that copy. A binary that exists but is not the
qualified ECC-managed one is a finding to report, not something to silently
adopt or overwrite.

### 2. Preview the install

```bash
ecc nasiko install --version v0.1.0 --dry-run --json
```

Show the user the four facts that matter before asking for a yes: version,
registry origin, digest, and destination path. If any of them surprises either
of you, resolve that before proceeding.

### 3. Install only on an explicit yes

```bash
ecc nasiko install --version v0.1.0 --yes --json
```

Then re-run `status` and report the verified result. "The command exited 0"
and "the qualified binary is installed and verified" are different claims;
make only the one you checked.

### 4. Removal mirrors install

Preview with `--dry-run`, confirm, then:

```bash
ecc nasiko uninstall --version v0.1.0 --yes --json
```

Removal applies only to a still-qualified, ECC-managed binary. If ownership
cannot be established, stop and say so rather than deleting a file that might
belong to another installation method.

## Failure handling

- Any validation failure (wrong platform/arch, manifest mismatch, digest
  mismatch, unexpected destination) ends the attempt. Do not execute the
  artifact, do not retry with a different version, and do not fall back to a
  manual download.
- A partial or ambiguous result is reported as exactly that, with the status
  output attached, not rounded up to success.
- For development verification, an explicit absolute path via
  `ECC_NASIKO_CLI_EXECUTABLE` is acceptable; scanning arbitrary `PATH`
  entries is not.

## What "installed" does not prove

Say this plainly when relevant: a verified CLI says nothing about a running
control-plane server, governed agents, working ACLs/routing, complete
observability, enabled telemetry, or connected compute. Each needs its own
check through the canonical Nasiko CLI, whose verbs you should not guess —
read its help or docs for the installed version.

## Verification gate

Before reporting done, confirm: status was checked first; the pin (not
`latest`) was used; dry-run output was shown and consent given for install or
removal; post-action status matches the claim; no secret or telemetry opt-in
was smuggled into the step.

## Example

> "Is Nasiko installed? If not, put it on."
> → status shows absent → dry-run shows v0.1.0, origin, digest, destination →
> user confirms → install with `--yes` → status re-checked → "Qualified
> v0.1.0 is installed at <path>. No telemetry was enabled; nothing is
> connected yet."
