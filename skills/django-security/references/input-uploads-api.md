# Injection, XSS, CSRF, uploads, API limits, secrets, logging

## SQL injection: where Django protects you and where it stops

The ORM parameterises values: `User.objects.filter(username=name)` is safe
for any `name`. Protection stops at raw SQL, `extra()`, and string-built
identifiers (table/column names cannot be bound parameters).

```python
# Safe: parameters bound by the DB driver
rows = User.objects.raw(
    "SELECT id, username FROM auth_user WHERE username = %s", [name])

# Safe complex filtering without raw SQL
from django.db.models import Q
qs = User.objects.filter(Q(email__icontains=q) | Q(username__icontains=q))

# NEVER: interpolation puts user text inside the SQL grammar
# User.objects.raw(f"SELECT ... WHERE username = '{name}'")
```

With a cursor, same rule: `cursor.execute(sql, params)` with `%s`
placeholders — note Django uses `%s` even on databases whose native style
differs. Ordering by user input: validate against an allowlist of field
names before `order_by(user_value)`; an unexpected value raises `FieldError`
at best and leaks schema probing at worst. `__regex`/`__iregex` lookups with
user patterns enable regex denial-of-service on some databases — bound the
pattern length or avoid.

## XSS: autoescaping and its escape hatches

Templates autoescape by default. The dangerous moves:

- `{{ value|safe }}` and `mark_safe(value)` on anything user-influenced.
- `{% autoescape off %}` blocks.
- Building HTML in Python with f-strings.
- Rendering user HTML/markdown without a sanitiser (bleach/nh3 allowlist).

```python
from django.utils.html import format_html, escape

def greet(username):            # escapes the argument, marks result safe
    return format_html("<strong>Hello {}</strong>", username)

def badge(label):               # escape first if you must mark safe manually
    from django.utils.safestring import mark_safe
    return mark_safe(f"<span>{escape(label)}</span>")
```

Autoescaping does not save you inside JavaScript contexts
(`<script>var x = "{{ value }}";</script>`), unquoted attributes, or
`href="{{ url }}"` with `javascript:` URLs. Use `json_script` for JS data,
quote attributes, and validate URL schemes against an allowlist
(http/https/mailto).

### Security headers / CSP

Django sets `X-Content-Type-Options: nosniff` and frame options via
`SecurityMiddleware` + `XFrameOptionsMiddleware` (keep both in
`MIDDLEWARE`, Security first). Content-Security-Policy needs
`django-csp` or a small middleware:

```python
class CSPMiddleware:
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; "
            "script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "frame-ancestors 'none'; base-uri 'self'")
        return response
```

Roll CSP out as `Content-Security-Policy-Report-Only` first, collect
violations, then enforce. A CSP that allows `'unsafe-inline'` scripts
barely mitigates XSS; nonces/hashes are the real fix for inline scripts.

## CSRF

- `CsrfViewMiddleware` on, `{% csrf_token %}` in every POST form.
- AJAX: send the token as `X-CSRFToken` header read from the cookie
  (`csrftoken`) or a rendered token; DRF `SessionAuthentication` enforces
  CSRF, token/JWT auth does not need it (no ambient cookie credential).
- `@csrf_exempt` only for genuinely token-authenticated or signature-verified
  endpoints (webhooks). A webhook exemption without signature verification
  (HMAC compare with `hmac.compare_digest`, timestamp tolerance, replay
  window) is an unauthenticated write endpoint.
- Login CSRF and logout-via-GET are real: require POST for logout and any
  state change. GET must be safe/idempotent.

## File uploads

Validate on the server, in layers — extension alone is cosmetic:

```python
import magic  # python-magic: sniff real MIME from bytes
from django.core.exceptions import ValidationError

ALLOWED = {"image/png", "image/jpeg", "application/pdf"}
MAX_BYTES = 10 * 1024 * 1024

def validate_upload(f):
    if f.size > MAX_BYTES:
        raise ValidationError("File too large.")
    head = f.read(2048); f.seek(0)
    if magic.from_buffer(head, mime=True) not in ALLOWED:
        raise ValidationError("Unsupported file type.")
```

- Rename on storage (UUID + validated extension); never trust the client
  filename (path traversal, double extensions, overwrite).
- Store outside the web root / in object storage; serve via signed URLs or
  a download view that checks permission and sets
  `Content-Disposition: attachment` + `nosniff`. User uploads on the app
  origin can run script in your origin's context — a separate media domain
  contains that.
- Images: re-encode with Pillow to strip embedded payloads/EXIF; cap pixel
  dimensions against decompression bombs (`Image.MAX_IMAGE_PIXELS`).
- Archives: guard zip-slip (member paths escaping the target dir) and
  total uncompressed size before extracting.
- Antivirus scan (ClamAV) when files are redistributed to other users.
- `DATA_UPLOAD_MAX_MEMORY_SIZE` / `FILE_UPLOAD_MAX_MEMORY_SIZE` bound
  request bodies; the reverse proxy needs matching limits
  (`client_max_body_size`).

## API security and throttling

DRF defaults to configure explicitly: `DEFAULT_AUTHENTICATION_CLASSES`,
`DEFAULT_PERMISSION_CLASSES = [IsAuthenticated]` (deny by default, open
specific views), pagination caps (`PAGE_SIZE` + max page size), and
throttles:

```python
REST_FRAMEWORK = {
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.AnonRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {"user": "1000/day", "anon": "100/day",
                               "burst": "60/min", "sustained": "1000/day"},
}
```

Custom scopes (`BurstRateThrottle(UserRateThrottle): scope = "burst"`) let
expensive endpoints (export, password reset, OTP send) carry tighter limits
than reads. Throttling keyed on IP breaks behind shared NAT and is spoofable
if `X-Forwarded-For` handling (`NUM_PROXIES`) is wrong — set `NUM_PROXIES`
to your real proxy count. Rate-limit authentication attempts per account
*and* per IP (django-axes or equivalent) with lockout/backoff, and make
login errors indistinguishable for unknown-user vs wrong-password.

Serializers are an authorisation surface: a `ModelSerializer` with
`fields = "__all__"` exposes `is_staff`-style fields for mass assignment.
List fields explicitly; mark server-owned fields `read_only`.

## Secrets and environment

- Read via `django-environ`/`python-decouple`/plain `os.environ`; `.env`
  files are gitignored, never baked into images, never printed in logs.
- Fail fast at boot if a required secret is missing (raise, don't default
  to a dev value).
- Rotate: `SECRET_KEY` supports `SECRET_KEY_FALLBACKS` for graceful
  rotation; DB/API credentials rotate on staff departure and on any leak,
  including a leak into a private repo or CI log.
- Separate credentials per environment; production DB user gets only the
  privileges the app needs (no superuser, no DDL at runtime if migrations
  run under a different role).

## Logging security events

Log authentication successes/failures, permission denials, password resets,
admin actions, and webhook verification failures — with user id, IP,
timestamp, outcome; never passwords, tokens, session ids, or full request
bodies. Django's `django.security` logger covers suspicious operations
(host validation, CSRF failures). Ship logs off-box; an attacker who owns
the host owns local logs. Alert on spikes (credential stuffing, CSRF
failures, 403 storms), not just errors.

## Final verification pass

1. `manage.py check --deploy` clean or waivers documented.
2. Header scan of a production response (HSTS, CSP, nosniff, frame options,
   referrer policy) and cookie flags on session/CSRF cookies.
3. IDOR probe: second account against first account's object ids (read,
   write, delete, custom actions).
4. Upload probes: renamed executable, oversized file, SVG with script,
   path-traversal filename.
5. CSRF probe: cross-origin POST without token must 403; webhook without
   valid signature must reject.
6. Grep the codebase: `mark_safe`, `|safe`, `csrf_exempt`, `raw(`, `extra(`,
   `execute(` with f-strings, `fields = "__all__"`, `DEBUG = True`.
