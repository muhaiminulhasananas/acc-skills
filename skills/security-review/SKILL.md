---
name: security-review
description: Review code, APIs, auth flows, uploads, payments, secrets handling, and cloud or CI configuration for exploitable flaws before they ship, with severity-ranked findings tied to file and line. Use when adding authentication, handling user input, exposing endpoints, integrating third parties, or deploying infrastructure.
---

# Security Review

A review is not a checklist recital. Start from what an attacker wants, trace
how untrusted data and privilege move through the change, and report only
findings you can connect to a concrete abuse — plus the hardening gaps that
make the next flaw likely.

## Workflow

### 1. Frame the change

- What new trust boundary appears? (new endpoint, role, tenant, file type,
  third-party callback, background job, cloud resource)
- Whose data and money are at stake, and what is the worst credible outcome:
  account takeover, cross-tenant read, payment fraud, code execution, outage?
- Read the diff **and** the code it calls. Most serious flaws live in the seam:
  a safe controller calling an unsafe helper, or a check done in the UI only.

### 2. Trace the four flows

For each, follow data end to end and note where checks happen — server-side,
every time, on the object actually being acted on.

**Identity and authorization.** Authentication proves who; authorization
decides what they may do *to this object*. Verify ownership/tenant/role on
every read and write, not just on list endpoints. Watch for: IDs taken from
the request body instead of the session, admin checks on the route but not
the service method reused elsewhere, password-reset and invite tokens that
never expire or are not single-use, sessions not revoked on password change.

**Input to sink.** Every user-controlled value that reaches SQL, shell,
filesystem paths, outbound URLs, templates, HTML, or a deserializer needs the
sink-appropriate defense: parameterized queries, argument arrays (never shell
strings), path normalization plus an allowlisted root, URL allowlists with
redirect re-validation, context-aware output encoding, and signed/typed
deserialization. Validation at the edge (schema, length, type) complements —
never replaces — sink defenses.

**Secrets and sensitive data.** No credentials in source, logs, error
responses, analytics events, or client bundles. Secrets come from the
platform's secret store or environment, are scoped per environment, and can
be rotated without a code change. Error messages to users stay generic;
detail goes to server logs with passwords, tokens, and payment data redacted.
Encrypt sensitive data in transit always and at rest where the platform
offers it; hash passwords with a dedicated password hash (Argon2id/bcrypt),
never a fast digest.

**State-changing requests.** Browser-authenticated mutations need CSRF
defense (SameSite cookies plus a token where the threat model requires it).
Pure bearer-token APIs generally do not, but must not also accept cookie auth
on the same routes. Add rate limits and lockout/backoff on login, reset, OTP,
and expensive or enumerable endpoints; make responses indistinguishable where
enumeration matters (account existence, reset, invite).

### 3. Files, payments, and third parties

- **Uploads:** enforce size and count, verify content type by sniffing (not
  just extension or declared MIME), store outside the web root with generated
  names, serve with safe content types, scan when the risk warrants it.
- **Payments:** never trust client-supplied amounts, prices, or success flags;
  recompute server-side, verify webhook signatures, make fulfillment
  idempotent, and reconcile against the provider's record.
- **Webhooks and callbacks:** verify signatures over the raw body, enforce
  timestamp tolerance, and treat payload fields as untrusted input.
- **Dependencies:** lockfiles committed, audit in CI, updates on a cadence,
  and extra scrutiny for install scripts and newly added packages.

### 4. Cloud, network, and CI (when the change touches them)

- Least-privilege IAM: named actions on named resources; no wildcard admin
  for app roles; short-lived credentials via OIDC/roles instead of static keys.
- Databases and admin ports are never public; security groups open the
  minimum; storage buckets default private with public access blocked.
- CI runs with minimal token permissions, pinned actions, secret scanning,
  and branch protection; deploy credentials are environment-scoped.
- Logging covers auth events and admin actions, is tamper-evident, and alerts
  on anomalies; backups are automated **and restore-tested**.
- Security headers (CSP without `unsafe-inline` where feasible,
  `X-Content-Type-Options`, frame restrictions, referrer policy) and strict
  TLS at the edge; CORS allowlists exact origins, never `*` with credentials.

## Example finding

```text
[HIGH] Cross-tenant invoice read — src/routes/invoices.ts:41
The handler loads the invoice by the path id and returns it without checking
that invoice.workspaceId matches the caller's workspace. Any authenticated
user can read another tenant's invoices by enumerating ids.
Fix: scope the query by workspace (where: { id, workspaceId: session.workspaceId })
and return 404 on miss. Add a regression test with two workspaces.
```

Note the shape: severity, location, the missing check, the abuse, the smallest
fix, and the test that keeps it fixed.

## Severity guide

- **Critical/High:** unauthenticated or low-privilege path to account
  takeover, cross-tenant data, payment manipulation, or code execution.
- **Medium:** authenticated abuse with real but bounded impact, stored XSS in
  a limited surface, sensitive data in logs.
- **Low/Hardening:** missing headers, verbose errors without sensitive data,
  defense-in-depth gaps. Report them separately so they do not dilute highs.

## Pitfalls

- Reviewing only the diff and missing the reused helper that skips the check.
- Accepting "the frontend hides that button" as authorization.
- Flagging every scanner hit without reachability — noise hides the real flaw.
- Recommending a rewrite when a scoped query or allowlist closes the hole.
- Forgetting the negative tests: the forbidden request must be proven to fail.

## Verification gate

- [ ] Each finding names location, attacker, boundary crossed, and fix
- [ ] Authz checked per object; input defenses match each sink
- [ ] No secrets in code/logs/errors; rotation path exists
- [ ] Upload, payment, and webhook rules verified where present
- [ ] Cloud/CI changes reviewed for privilege, exposure, and backup restore
- [ ] Regression tests cover the abuse case, not only the happy path

## References

- `references/code-patterns.md` — secure/insecure code shapes, security tests, pre-deployment checklist.
- `references/cloud-infrastructure.md` — IAM, network, CI/CD, backup and edge review detail.
