# Rails Security Controls in Detail

Activate when writing/reviewing authentication, sessions, account recovery,
authorization, user input, uploads, webhooks, production configuration, or
any PR touching `config/`, `app/controllers/`, `Gemfile`, or using
`html_safe`, `raw`, `Arel.sql`, raw SQL strings. Neighbours: rails-patterns
(architecture), security-review (cross-language), Ruby security rules.

## Production configuration

`config.force_ssl = true`; `config.assume_ssl = true` only behind a proxy
that terminates TLS **and** rejects/redirects plain HTTP (otherwise it
trusts spoofable headers). `config.hosts` allowlist (exact hosts and/or
regex for subdomains) rejects unexpected Host headers (DNS-rebinding/cache
poisoning). `config.action_dispatch.cookies_same_site_protection = :lax`;
`config.log_level = :info` (debug logs leak). Filter sensitive params from
logs: `filter_parameters += %i[password password_confirmation token secret
otp …]` in an initializer — verify with a real request that values show as
`[FILTERED]`.

## Authentication

Use `has_secure_password` (bcrypt) or a maintained auth library (Devise,
Rails 8 generator) — never hand-roll password storage. Login must not reveal
whether the email exists: identical response and timing for unknown email
vs wrong password (`authenticate_by` handles the timing-safe lookup shape;
the bad pattern branches early on user presence). Rotate the session on
sign-in and on privilege change (session fixation). Account recovery:
single-use, expiring, unguessable tokens; invalidate sessions on password
change; rate-limit request and redemption; responses that don't confirm
account existence; tokens stored hashed where feasible. MFA/recovery codes
hashed, single-use.

## Authorization

Scope record lookups through the owner (`current_user.invoices.find(id)`)
so another user's record is a 404, not a data leak — the bad pattern loads
`Invoice.find(params[:id])` for any signed-in user. Policies (Pundit-style)
for rules scoping can't express; authorize every action, and exempt public
actions explicitly (there is no record to authorize) rather than skipping
checks silently. Views hiding buttons is UX, not authorization. Test the
negative: user B cannot read/update/delete user A's record, by direct URL.

## Strong parameters and mass assignment

Permit-lists only: `params.expect(...)` / `permit(:name, :email)` naming
exactly the writable fields. Never permit role, admin, ownership, or
account columns (`admin`, `role`, `user_id`, `account_id`) from user input —
a crafted request sets them otherwise. Separate param shapes per actor
(admin vs self-service) instead of one permissive list.

## SQL injection

Bind parameters (`where("email = ?", value)` / hash conditions) always;
string interpolation into SQL is a blocker. Allowlist anything that can't
be bound: `order` columns/directions and `pluck` inputs come from a fixed
map, never raw params. `Arel.sql` only around literal, developer-controlled
fragments. `LIKE` patterns: escape `%`/`_` in user input
(`sanitize_sql_like`) so wildcards don't become search oracles. Raw SQL in
migrations/reports gets the same scrutiny.

## XSS and output escaping

ERB escapes by default — `html_safe` and `raw` disable that and require
line-by-line justification: only on sanitised, developer-controlled markup,
never on user content. `link_to` with user-supplied URLs: validate scheme
(block `javascript:` and friends), same for redirects (open-redirect
allowlist). Content Security Policy initializer: restrictive `default-src`,
nonce-based script policy where feasible, report-only first when rolling
out. JSON embedded in HTML needs proper escaping (`json_escape`/helpers),
not string interpolation.

## CSRF

Rails' token protection on by default; exemptions scoped to specific actions
with another auth mechanism (signed webhooks, token APIs) — never
controller-wide `skip_before_action` disabling protection for every action.
APIs using cookie auth still need CSRF thinking; bearer-token APIs document
why they're exempt. `SameSite=Lax` is defence in depth, not the control.

## File uploads

Validate against stored bytes, not declared metadata: `blob.content_type`
is client-claimed; sniff with Marcel (`Marcel::MimeType.for`) and check
`identified?`-style verification against an allowlist (e.g. `image/png`
only where images are expected). Size cap (e.g. `MAX_BYTES = 10.megabytes`)
enforced server-side. Fail closed: missing/pending/uninspectable object =
reject, never accept-and-hope. Direct uploads: the client already stored
the object, so verify size/type/ownership before the record points at it;
Rails' direct-upload endpoint has no authentication of its own — wrap or
guard it (hand-rolled session example; Devise/Rails 8 equivalents differ),
and consider `config.active_storage.draw_routes = false` to remove default
Active Storage routes you don't use, serving via your own authorized
controller (`send_file`/redirect to signed URL after authorization) instead
of guessable `rails_blob_url`/`url_for(attachment)` exposure. Path
traversal: never build filesystem paths from user filenames. Antivirus/
content scanning for document uploads where risk warrants; strip EXIF from
images where privacy matters.

## API security

Authenticate every endpoint; authorize per record as above. Rate-limit auth
endpoints: `rate_limit to: 10, within: 3.minutes, only: :create` (Rails
7.2+); `rack-attack` on 7.1 or for app-wide throttling. Serialise explicit
field allowlists — rendering the whole record ships every column including
ones added later. Webhooks: verify signatures with constant-time comparison,
reject stale timestamps, and make handling idempotent
(`create_or_find_by!(provider:, delivery_id:)` + unique index on
`[provider, delivery_id]`) so replays don't double-apply. CORS allowlist
exact origins; credentials mode only where needed.

## Secrets and credentials

Encrypted credentials with `config/credentials/production.key` (and master
key) **out of version control**; read via `Rails.application.credentials`
or `ENV.fetch` (fail fast when missing — `ENV[...]` returning `nil` into a
signing key is a silent vulnerability). Rotate on exposure; different
secrets per environment; no secrets in logs, error pages, or client code.

## Untrusted boundaries

Jobs: pass record IDs, re-scope/authorize inside `perform` — a queued job
runs without the request's user context, and arguments are data, not proof
of permission. Action Cable: authorize in `ApplicationCable::Connection`
and again in each channel's `subscribed`. Turbo Streams: never build a
stream target/name from user input. Background/mailer rendering of user
content follows the same escaping rules as views.

## Dependency and static scanning

```bash
bundle exec bundle-audit check --update
bundle exec brakeman --no-progress
```

Both clean in CI; deliberate exceptions recorded in `config/brakeman.ignore`
with a reason rather than lowering the bar globally. Gem updates are
security work: review changelogs for auth/crypto dependencies.

## Verification checklist

- [ ] `force_ssl` + `config.hosts` in production; assume_ssl only behind a
      trustworthy proxy
- [ ] Sensitive parameters filtered from logs (verified in a real log line)
- [ ] Sessions rotated on sign-in/privilege change; recovery tokens
      single-use, expiring, rate-limited
- [ ] Every lookup owner-scoped or policy-checked; negative tests exist
- [ ] No permit list contains role/ownership/account columns
- [ ] No SQL interpolation; `order`/`pluck` allowlisted; LIKE escaped
- [ ] Every `html_safe`/`raw` justified; URL schemes validated; CSP set
- [ ] CSRF exemptions action-scoped with alternative auth
- [ ] Uploads validated on stored bytes, size-capped, fail closed
- [ ] Auth rate-limited; webhook signatures constant-time + idempotent
- [ ] No secrets in VCS; master/production keys excluded; `ENV.fetch`
- [ ] bundle-audit and brakeman clean (or exceptions reasoned)
