# Attack Classes (Security Audit — condensed reference)

Adapted from Cloudflare `security-audit-skill`'s `ATTACK-CLASSES.md` and its
eleven domain companions (web/auth, client-side, cloud/deployment, AI/LLM,
supply chain, memory safety, protocols/RPC, resource exhaustion, data
isolation, desktop/mobile/IPC). The original's class prompts are long; this
reference keeps the class list, what invariant each class tests, and when to
select it. Recon selects blocks per coverage unit; hunting applies the block
plus its `Core discipline`, `Universal moves`, and `Validation rules`.

## How to use

Each coverage unit names one `attack_class_block` as
`FILE.md#Class name` — here the file is always this reference, e.g.
`attack-classes.md#Web authentication`. Select every applicable block for a
unit; record every considered-but-unselected block in `excluded_blocks` with
the source fact that excludes it. A block with no source-visible surface in
the target is excluded, never hunted speculatively.

## Core classes (apply to most targets)

- **Web authentication** — invariant: only the authenticated principal, with
  the session/token the code issued, reaches the protected action. Breaks:
  missing auth check, session fixation, token confusion, weak reset/recovery.
- **Authorization and IDOR** — invariant: every object access checks the
  caller's ownership/scope. Breaks: direct object reference without a scope
  check, tenant id taken from client input, privilege check on the wrong layer.
- **Injection (SQL / command / template / LDAP / XPath)** — invariant:
  untrusted input never becomes code or a query structure. Breaks:
  string-built queries/commands, unparameterised sinks, unsanitised template
  input.
- **Cross-site scripting (stored / reflected / DOM)** — invariant: untrusted
  data is encoded for its output context. Breaks: unescaped interpolation,
  `innerHTML` / `dangerouslySetInnerHTML` with user data, DOM sink without
  encoding.
- **CSRF / state-changing requests** — invariant: a state change requires a
  token or check the attacker's site cannot produce. Breaks: missing token,
  token not bound to session, GET that mutates.
- **Sensitive-data exposure** — invariant: secrets, tokens, and personal data
  are never logged, returned, or stored in cleartext where a lower-trust
  principal can read them. Breaks: secrets in logs/responses, weak storage,
  over-broad API responses.
- **Broken access control on APIs** — invariant: every endpoint enforces the
  same auth and scope checks as the UI path. Breaks: unprotected endpoints,
  mass assignment, missing rate/ownership checks on batch operations.
- **Insecure deserialisation / parsing** — invariant: untrusted bytes never
  instantiate arbitrary types or resolve external entities. Breaks: unsafe
  deserialisers, XXE, archive traversal (zip-slip), prototype pollution.
- **Input validation and canonicalisation** — invariant: the value checked is
  the value used. Breaks: check-then-use gaps, double encoding, path
  traversal, Unicode/overlong forms, type confusion at parser handoffs.

## Domain classes (select only when the target has the surface)

- **Client-side and browser** — DOM injection, postMessage trust, UI redress
  (clickjacking), prototype pollution, extension/webview bridge trust.
  Select for web front-ends, WebViews, browser extensions.
- **Cloud and deployment** — IAM over-permission, infrastructure-as-code
  misconfig, container escape paths, serverless event trust, ingress and
  runtime config. Select when IaC, Docker, serverless, or cloud config is
  in the repo. Deployment facts absent from source become
  `needs_validation`, never assumptions.
- **Supply chain and release** — dependency confusion, unpinned or fetched
  dependencies, CI secret exposure, unsigned or unverifiable releases,
  plugin/extension loading. Select for any target with dependencies, CI, or
  a release process.
- **AI and LLM** — prompt injection via untrusted content, tool-call
  confusion, output handling that turns model text into action, context
  poisoning. Select for LLM-backed targets (including Gemini/AI Studio
  integrations and agent tool calls).
- **Memory safety and binary** — buffer handling, integer errors, use-after-free,
  unsafe native interop. Select for native code, NDK/JNI, or binary parsers.
- **Protocols, RPC, and messaging** — request framing, replay, serialization
  trust, queue/broker ACLs, webhook signature verification, streaming
  protocol state. Select for RPC, queues, webhooks, or custom protocols.
- **Resource exhaustion and availability** — unbounded input, missing quotas,
  algorithmic complexity, queue/worker saturation, operator-spend paths
  (unbounded paid API calls). Select where a lower-trust principal can make
  the target spend time, memory, or money.
- **Data isolation and lifecycle** — tenant isolation in caches, search,
  exports, backups, migrations, deletion and restore. Select for multi-tenant
  or shared-data targets. Deletion that is not really deletion is a finding
  here, not a hardening note.
- **Desktop, mobile, and local IPC** — exported components, deep links,
  WebView bridges, helper/daemon trust, local IPC authentication. Select for
  Android/iOS/desktop apps (including ExampleApp-style Kotlin apps:
  exported activities/services/receivers, deep-link handling, WebView
  `addJavascriptInterface`, local storage of tokens).

## Universal moves (every class)

1. Name the lower-trust principal and the boundary crossed.
2. Trace entrypoint → propagation → sink in source; check parallel paths.
3. Find the strongest visible control on the path before claiming a break.
4. Confirm with the narrowest bounded local check, dummy data only.
5. If the decisive fact is a deployment/provider/browser fact absent from
   source, stop: `needs_validation` with the exact missing fact.

## Validation rules (every class)

- A candidate needs a complete trace and a stated affected principal/resource.
- Severity follows demonstrated impact, never checklist deviation.
- A missing best practice with no boundary violation is `hardening`, not a
  finding.
- One root cause, one fingerprint; variants share the fingerprint only when
  the root cause is genuinely the same.
