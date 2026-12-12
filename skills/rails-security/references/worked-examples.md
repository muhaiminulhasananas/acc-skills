# Worked Examples and Review Method (Rails Security)

Control detail: `references/controls-in-detail.md`.

## Review method for a PR

1. Diff-first: `config/`, `app/controllers/`, `Gemfile` changes get full
   attention; grep the diff for `html_safe`, `raw`, `Arel.sql`, string
   interpolation in queries, `skip_before_action`, `permit` additions.
2. For each new endpoint: authentication? authorization (scoped lookup or
   policy)? strong params allowlist? rate limit if auth-adjacent?
3. For each new input: validated, escaped on output, bound in SQL, scheme-
   checked if a URL, size/type-checked if a file.
4. Negative tests: other user's record, crafted admin param, `javascript:`
   URL, oversized/wrong-type upload, replayed webhook.
5. Scanners: brakeman + bundle-audit clean or exceptions reasoned.

## Worked example: invoice endpoint, before/after

Before: any signed-in user loads any invoice by ID; update permits
`status` and `account_id`; index sorts by raw `params[:sort]`; response
renders the whole record. After: lookup scoped through `current_account`,
permit-list reduced to customer-writable fields, sort mapped through an
allowlist hash, serializer allowlists fields, request specs prove user B
gets 404 on user A's invoice and cannot move it to another account.
Four distinct vulnerability classes (IDOR, mass assignment, SQL injection
via ORDER BY, over-exposure) in one small controller is typical — review
for the set, not the first one found.

## Worked example: direct-upload avatar

Client requests direct upload, stores object, submits signed blob ID.
Server before attaching: blob exists and is analysable (else reject —
fail closed), byte size ≤ cap, Marcel-sniffed type in image allowlist,
blob not already attached to another user's record. Serve through an
authorized controller or short-lived signed URL; default Active Storage
routes disabled if unused. Test: rename an executable to `.png` with
declared `image/png` — sniffing rejects it; declared type alone would not.

## Decision table: where a check lives

| Check | Layer |
|---|---|
| Identity | Authentication (session/token) |
| Record access | Owner-scoped query or policy |
| Writable fields | Strong parameters |
| Value validity | Model validations (+ DB constraints) |
| Output safety | Escaping/CSP/serializer allowlist |
| Abuse volume | Rate limiting (rack-attack / `rate_limit`) |
| Async re-check | Inside job `perform`, IDs re-scoped |

## Edge cases

- **Admin impersonation/support access:** audited, time-boxed, visibly
  indicated; never a silent backdoor param.
- **Multi-tenancy:** tenant scoping in every query including jobs, cable
  channels, and caches; cross-tenant ID guessing is the test.
- **Password reset via email change:** changing email requires current
  password and confirms to both addresses.
- **Timing oracles:** token comparisons constant-time
  (`ActiveSupport::SecurityUtils.secure_compare`) for webhooks/API keys.

## Verification gate

Checklist in `controls-in-detail.md` all green, negative tests present,
scanners clean, exceptions documented with reasons.
