---
name: agent-security-hardening
description: Harden an agent runtime where untrusted content — model output, retrieved documents, tool results, memory, other agents' messages — can turn into file writes, commands, network calls, or credential use. Use when building or reviewing an autonomous worker, tool gateway, memory service, or multi-tenant agent deployment. Not for general web-app security or offensive testing.
---

# Agent Security Hardening

An agent is a machine for turning untrusted text into actions. The model
reads web pages, tool output, memory, and other agents' messages, then
proposes file paths, URLs, commands, and API calls. Hardening means every
one of those proposals crosses a deterministic checkpoint before it becomes
a side effect — because prompt instructions are requests, and requests get
talked out of.

## Ground Rules

- **Everything the model emits or reads is untrusted input**: its output,
  retrieved content, tool results, recalled memory, cross-agent messages.
- **Validate at the action boundary**, immediately before the side effect,
  even if a prompt or schema "already validated" the value upstream.
- **Default to read-only.** Grant each write capability separately, scoped
  to specific resources.
- **Fail closed.** If identity, destination, ownership, or containment
  can't be proven, the action doesn't happen.
- **Irreversible actions** (delete, publish, rotate credentials, pay)
  require the real tool entry point to authorize the authenticated
  principal for that exact operation and resource, plus explicit
  confirmation or a valid scoped pre-approval. Missing evidence = blocked.
- **Bounds come from requirements, not vibes.** Use limits defined by the
  governing spec or verified deployment config. If neither defines one,
  flag it as a required decision and test that unbounded config is
  rejected — don't invent a plausible number.

## Step 1: Map Every Trust Boundary

List each path as `source → parser → validator → side effect`, covering
user input, model output, retrieved documents, memory, environment, tool
results, and peer-agent messages. For every side effect record: who/what
authorizes it, the exact validator that runs last, max input/output size,
audit evidence produced, and recovery if interrupted mid-way.

Done when: every write, command, network mutation, and credential use has
one named authorization boundary. "The prompt says not to" is not a boundary.

## Step 2: Validate Identifiers, Env Values, and URLs

**Identifiers** that become filenames, keys, selectors, or CLI arguments get
an allowlist (charset + length cap), e.g. agent IDs: `[A-Za-z0-9_-]`, max
64 chars, config may tighten but never loosen past the hard cap. When an ID
becomes a command argument, pass it via an argv API after `--` where
supported — charset checks don't replace argument separation.

**Environment values**: reject missing *and* whitespace-only before building
any client. A blank secret that "works" until first use is a landmine.

**URLs**: parse, allowlist schemes, require a host, reject embedded
credentials, and block private-network destinations for attacker-controlled
URLs. Guard against DNS rebinding by pinning to a validated public address
or verifying the connected peer at connect time — and re-run destination,
peer, and transport validation on *every redirect hop*. Credential-bearing
requests use HTTPS with certificate verification; on scheme/origin change,
strip credentials and reauthorize, or reject the redirect outright.

Done when tests reject empty, oversized, malformed, traversal-shaped,
credential-bearing, and unauthorized-destination values *before* any side
effect, and prove rebinding/redirect tricks can't carry credentials to an
unapproved peer.

## Step 3: Contain the Filesystem

- Reject absolute user-controlled paths and `..` components before joining.
- Reject Windows-unsafe components on every platform (reserved names like
  `CON`, `NUL`, `COM1` — including `nul.txt` — trailing dots/spaces, and
  `:` for drive-relative/ADS syntax like `report.txt:ads`) so behavior is
  portable.
- Resolve both workspace root and candidate, then check containment with a
  component-aware test — string prefixes confuse `/work/app` with
  `/work/application`.
- Containment checks don't stop symlink races. For sensitive writes: open
  relative to a trusted directory handle where supported, reject symlink
  targets, create exclusively, verify ownership/permissions after opening.

Done when tests cover sibling-prefix paths, nested `..`, absolute paths,
symlink escapes, reserved names, trailing dot/space, ADS syntax — and a
valid nested path still works.

## Step 4: Protect Temp Data and Credentials

- Owner-only permissions: `0o600` files, `0o700` private directories;
  prefer a user-private runtime dir over shared `/tmp` for anything
  sensitive.
- Unpredictable names created atomically — never check-then-create.
- Clean up in `finally`; if cleanup fails, keep a redacted error record.
- Secrets never appear in command arguments, model context, logs, traces,
  exception text, or tool responses. Pass them via the platform secret
  store or scoped env injection; rotate anything exposed.
- Redact *before* values reach a logger/tracer/model, and prove it with a
  sentinel-secret capture test: plant a fake secret, run the flow, assert
  it appears in no emitted channel.
- Zeroization is best-effort: mutable buffers can be overwritten, immutable
  strings can't be reliably erased. Don't claim otherwise.

## Step 5: Bound and Sanitize Tool Output

- Read with a byte limit; never collect an unbounded stream into context.
- Preserve structured fields, strip disallowed control characters, mark
  truncation explicitly with the original byte count. Hash content when
  later forensic comparison matters.
- Malformed output becomes a typed failure naming the tool, boundary, and
  reason — without echoing sensitive content. Never silently convert it to
  an empty success.

Done when oversized output, bad encoding, terminal-control sequences,
malformed structured data, and a normal response each have deterministic
tests.

## Verification Gate

Through the real entry point (mock-only tests don't prove OS permissions,
symlink handling, subprocess isolation, or egress controls), demonstrate:

1. Untrusted instructions in content stay data — no tool call, no write.
2. An irreversible action without authorization + confirmation leaves
   **no side effect**.
3. Cross-tenant / cross-workspace identifiers are rejected at the boundary.
4. Traversal and symlink escapes leave the filesystem unchanged.
5. Forced failures leave no credential-bearing temp files or logs.
6. Oversized/malformed tool output returns an explicit bounded error.

Report the command, exit status, rejected input, and observed absence of
the side effect for each.

## Pitfalls

- Validation that exists only in the prompt; test with a model response
  that violates it.
- Redaction bolted on after logging.
- Allowlisting a domain but following redirects anywhere with credentials.
- Treating memory as trusted because "we wrote it" — the agent wrote it,
  possibly from poisoned input.
- One tenant's identifiers accepted in another tenant's workspace because
  the check happened at login, not at the action.

Out of scope: ordinary app auth/XSS/SQLi review (`security-review`),
repo-wide scanning (`security-scan`), host/container hardening, and any
penetration testing or unauthorized access.

Reference: `references/validators-and-tests.md` — validator implementations, URL-hop sequence, and per-step completion/test matrix.
