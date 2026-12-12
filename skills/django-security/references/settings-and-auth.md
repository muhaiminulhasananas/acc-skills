# Django settings, authentication, and authorisation in depth

Use this reference when the main skill points at production configuration.
Every value below is a decision to verify in the deployed environment, not a
snippet to paste blindly: the same setting that is correct behind a TLS
terminating proxy is wrong when Django is exposed directly.

## Production settings checklist

| Setting | Production expectation | Why / failure mode |
|---|---|---|
| `DEBUG` | `False` | Debug pages leak settings, SQL, and source paths |
| `ALLOWED_HOSTS` | Explicit hostnames, never `*` | Host-header attacks poison password-reset links and caches |
| `SECRET_KEY` | From environment/secret manager, rotated on suspicion | Signs sessions, CSRF tokens, password-reset tokens |
| `SECURE_SSL_REDIRECT` | `True` (or redirect at proxy, not both loops) | Plain-HTTP session theft |
| `SECURE_HSTS_SECONDS` | Start 3600, raise to 31536000 after confirming HTTPS everywhere | Locks browsers to HTTPS; a premature long value bricks a broken cert |
| `SECURE_HSTS_INCLUDE_SUBDOMAINS` / `PRELOAD` | Only when every subdomain is HTTPS-ready | Preload is hard to reverse |
| `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` | `True` | Cookies must not travel over HTTP |
| `SESSION_COOKIE_HTTPONLY` | `True` (default) | Limits XSS session theft |
| `SESSION_COOKIE_SAMESITE` | `Lax` default; `Strict` if no cross-site top-level flows needed | CSRF defence in depth |
| `SECURE_CONTENT_TYPE_NOSNIFF` | `True` | Stops MIME sniffing of uploads |
| `SECURE_REFERRER_POLICY` | `same-origin` or stricter | Avoids leaking URLs with tokens |
| `X_FRAME_OPTIONS` | `DENY` unless framing is a product feature | Clickjacking |
| `SECURE_PROXY_SSL_HEADER` | Only behind a proxy that strips/sets `X-Forwarded-Proto` | Otherwise clients can spoof HTTPS |
| `CSRF_TRUSTED_ORIGINS` | Exact scheme+host origins for HTTPS POSTs | Needed behind proxies / split frontend domains |

Run `python manage.py check --deploy` in CI with production-like settings and
treat warnings as failures to triage, not noise. Verify the *effective*
settings in the running process (environment variables differ between shell,
systemd, containers, and PaaS dashboards).

Split settings (`base.py`, `production.py`, `local.py`) or environment-driven
single settings both work; the invariant is that production values cannot be
silently inherited from a developer default. A common incident shape:
`DEBUG = os.environ.get("DEBUG", "True") == "True"` — a missing variable in
production turns debug on. Default to the safe value:
`DEBUG = env_bool("DEBUG", default=False)`.

## Custom user model

Decide before the first migration. Swapping `AUTH_USER_MODEL` later means
rewriting migrations across every app that FKs to the user.

```python
# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    email = models.EmailField(unique=True)
    is_verified = models.BooleanField(default=False)
    # Keep username unless you deliberately switch USERNAME_FIELD to email;
    # that switch requires a custom manager and login-form changes.
```

```python
# settings/base.py
AUTH_USER_MODEL = "accounts.User"
```

If email is the login identifier: set `USERNAME_FIELD = "email"`,
`REQUIRED_FIELDS = []`, implement `create_user`/`create_superuser` on a
manager subclassing `BaseUserManager`, normalise email case on save, and make
uniqueness case-insensitive at the database level (`Lower("email")` unique
constraint on Postgres) — application checks race.

## Password storage and validation

- Django's default PBKDF2 hasher is acceptable; Argon2
  (`django.contrib.auth.hashers.Argon2PasswordHasher`, needs `argon2-cffi`)
  is stronger against GPU cracking. Put the preferred hasher first in
  `PASSWORD_HASHERS`; old hashes upgrade transparently on next login.
- Never write your own hasher, never log passwords, never email them.
- Enable all four stock validators (similarity, minimum length ≥ 12 for
  sensitive apps, common-password, numeric) in `AUTH_PASSWORD_VALIDATORS`,
  and add a breached-password check if the threat model warrants it.
- Password reset tokens are stateless and expire via
  `PASSWORD_RESET_TIMEOUT` (default 3 days; shorten to hours). Reset links
  must be single-purpose: after a password change, existing sessions should
  be invalidated (`update_session_auth_hash` only for the current session;
  other sessions die because the session auth hash no longer matches).

## Sessions

- `SESSION_COOKIE_AGE` (default 2 weeks) is a product decision: banking-like
  apps use hours; consumer apps use weeks. Pair with
  `SESSION_SAVE_EVERY_REQUEST` only if you want sliding expiry — it writes
  to the session store on every request.
- `SESSION_EXPIRE_AT_BROWSER_CLOSE` for shared-device contexts.
- Cycle the session key on login (Django does) and flush on logout; never
  accept a session id from a URL parameter (session fixation).
- Cache-backed sessions need a persistent cache; a per-process locmem cache
  logs users out on every deploy/restart and breaks multi-worker setups.

## Authorisation layers (defence in depth)

Check at three layers; any one alone has holes:

1. **View/endpoint gate** — `LoginRequiredMixin`, `PermissionRequiredMixin`,
   DRF `permission_classes`. Answers "may this role call this at all?"
2. **Queryset scoping** — `get_queryset` filtered to objects the user may
   see. Answers "which rows exist for this user?" This is the layer that
   prevents IDOR (insecure direct object reference): a detail view that
   fetches by pk from an unscoped queryset lets any logged-in user read
   anyone's invoice by incrementing the id.
3. **Object permission** — `has_object_permission` / model method
   `user_can_edit(user)` for owner-or-staff rules.

```python
class InvoiceUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = "billing.change_invoice"

    def get_queryset(self):
        qs = Invoice.objects.all()
        if self.request.user.is_staff:
            return qs
        return qs.filter(owner=self.request.user)
```

Return 404, not 403, for objects outside the user's scope when existence
itself is sensitive; 403 confirms the id is real.

### DRF permission classes

```python
from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.owner_id == request.user.id

class IsVerifiedUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.is_verified)
```

Remember DRF object permissions only run when the view calls
`get_object()`/`check_object_permissions`; custom actions that fetch objects
manually skip them silently. Test each custom action with a non-owner.

### Roles: groups vs flags vs custom permissions

| Need | Mechanism |
|---|---|
| Coarse staff tiers | `is_staff`, `is_superuser` (superuser bypasses all permission checks — grant rarely) |
| Job roles (moderator, support, finance) | Groups bundling model permissions |
| Fine-grained capability (`can_refund`) | Custom permission in model `Meta.permissions` |
| Per-object ownership | Queryset scoping + object permission, not permissions framework |

Role checks scattered as `if user.role == "admin"` strings rot quickly;
centralise in a mixin (`AdminRequiredMixin.dispatch`) or permission class so
the rule has one home and one test.

## Worked example: IDOR found and fixed

Symptom: `GET /api/invoices/1042/` returns another customer's invoice to any
authenticated user. Cause: `InvoiceViewSet.queryset = Invoice.objects.all()`
with only `IsAuthenticated`. Fix: override `get_queryset` to scope by owner
(staff see all), add `IsOwnerOrReadOnly` as belt-and-braces, and add a
regression test asserting a non-owner gets 404 for read, update, and delete.
Verification: run the test as owner (200), other user (404), anonymous
(401/403), staff (200).
