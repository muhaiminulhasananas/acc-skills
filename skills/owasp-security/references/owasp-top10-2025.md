# OWASP Top 10:2025 — Attack Vectors, Mitigations, Worked Examples

Category names are verbatim from [owasp.org/Top10/2025](https://owasp.org/Top10/2025/).
Three categories were renamed from 2021 and two are new (A03, A10). Use the
2025 names and numbers; much OWASP material online still cites the 2021 list.

## Summary

| Rank | Category | Change from 2021 |
|------|----------|------------------|
| A01 | Broken Access Control | Unchanged #1 |
| A02 | Security Misconfiguration | Up from #5 |
| A03 | Software Supply Chain Failures | New (expanded from A06:2021) |
| A04 | Cryptographic Failures | Down from #2 |
| A05 | Injection | Down from #3 |
| A06 | Insecure Design | Down from #4 |
| A07 | Authentication Failures | Renamed from "Identification and Authentication Failures" |
| A08 | Software or Data Integrity Failures | Renamed — "or", not "and" |
| A09 | Security Logging and Alerting Failures | Renamed from "...and Monitoring Failures" |
| A10 | Mishandling of Exceptional Conditions | New |

---

## A01:2025 — Broken Access Control

**What breaks:** access control lets a user act outside their intended
permissions — viewing or changing another user's data, reaching an admin
function as a normal user, or calling an API that was meant to be protected.

**Common failures:** modifying a URL or application state to reach another
record (IDOR/BOLA); privilege escalation by changing a role field; missing
access control on POST, PUT, DELETE APIs; CORS misconfiguration that lets an
unauthorised site call the API; SSRF — a user-supplied URL the server fetches
(SSRF moved into A01 in 2025).

**Prevention:**
```python
# UNSAFE: no authorization check — any signed-in user reads any user
@app.route('/api/user/<user_id>')
def get_user(user_id):
    return db.get_user(user_id)

# SAFE: ownership enforced server-side (note <int:user_id>: a plain
# <user_id> arrives as a str, so != against an int id is always true)
@app.route('/api/user/<int:user_id>')
@login_required
def get_user(user_id):
    if current_user.id != user_id and not current_user.is_admin:
        abort(403)
    return db.get_user(user_id)
```

**Mitigations:** deny by default; enforce access control once and reuse it;
verify record ownership instead of accepting user-supplied IDs; disable
directory listing and remove sensitive files from web roots; log access
control failures and alert on repeats; rate-limit API access.

**SSRF prevention:** resolve a user-supplied URL and validate it against an
allowlist of hosts and schemes; block private, loopback, and link-local
ranges including after DNS resolution; connect to the IP that was validated
(resolve-then-fetch-by-hostname is open to DNS rebinding); re-validate each
redirect hop; keep cloud metadata endpoints (`169.254.169.254`)
unreachable from the app.

---

## A02:2025 — Security Misconfiguration

**What breaks:** hardening is missing, cloud permissions are wrong,
unnecessary features stay enabled, or default accounts remain active.

**Common failures:** debug mode in production; default credentials
unchanged; error handling that reveals stack traces; outdated or vulnerable
components; insecure cloud storage permissions (public S3 buckets); XXE —
XML parsers with external entity resolution enabled (filed under A02 in
2025).

**Prevention:**
```python
# UNSAFE: debug in production, predictable secret, open hosts
DEBUG = True
SECRET_KEY = "development-key"
ALLOWED_HOSTS = ["*"]

# SAFE: production hardened
DEBUG = False
SECRET_KEY = os.environ["SECRET_KEY"]  # from a vault, never committed
ALLOWED_HOSTS = ["app.example.com"]
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
```

**XXE prevention:** configure every XML parser with external entity
resolution disabled before it parses untrusted input. In Python use
`defusedxml`; in Java set the SAX/DOM factory features that disable
external general entities and external parameter entities; never parse
untrusted XML with a default-configured parser.

**Mitigations:** automated, repeatable hardening across environments;
minimal platform without unnecessary features; regular config review;
segmented architecture; security headers (CSP, HSTS, `X-Content-Type-Options:
nosniff`, `Referrer-Policy`); automated verification of configurations in
every environment. Detail: `config-and-supply-chain.md`.

---

## A03:2025 — Software Supply Chain Failures

**What breaks:** risk arrives through third-party dependencies, compromised
build pipelines, and insecure package management. New as its own category in
2025, expanded from A06:2021.

**Common failures:** components with known vulnerabilities; dependency
confusion attacks; typosquatting in registries; compromised CI/CD pipelines;
unsigned or unverified packages; no software bill of materials (SBOM).

**Prevention:**
```bash
# UNSAFE: install without verification
npm install some-package

# SAFE: lock versions, verify integrity, audit
npm install some-package@1.2.3 --save-exact
npm audit
npm audit signatures
```

**Mitigations:** maintain an inventory of all components (SBOM); remove
unused dependencies; monitor continuously for vulnerabilities (Dependabot,
Renovate, Snyk, `osv-scanner`); obtain components from official sources
over secure links; sign packages and verify signatures; lock files with
verified integrity hashes. Per-ecosystem lockfile enforcement, dependency
confusion, install scripts, and CI/CD attacks: `config-and-supply-chain.md`.

---

## A04:2025 — Cryptographic Failures

**What breaks:** cryptography that exposes sensitive data — weak algorithms,
poor key management, missing encryption, unauthenticated modes, weak
randomness.

**Common failures:** transmitting data in clear text (HTTP, SMTP, FTP);
deprecated algorithms (MD5, SHA1, DES); weak or default keys; missing
certificate validation; encryption without authenticated modes;
insufficient entropy for random values.

**Prevention:**
```python
# UNSAFE: weak hashing, unauthenticated encryption
password_hash = hashlib.md5(password.encode()).hexdigest()
cipher = AES.new(key, AES.MODE_ECB)

# SAFE: modern password hashing, authenticated encryption
from argon2 import PasswordHasher
password_hash = PasswordHasher().hash(password)
from cryptography.fernet import Fernet
cipher = Fernet(key)  # AES-128-CBC + HMAC; prefer AES-256-GCM where available
```

**Mitigations:** classify data by sensitivity and apply controls to match;
do not store sensitive data unnecessarily; encrypt all data in transit
(TLS 1.2+) and at rest; use current algorithms (AES-256-GCM, Argon2,
bcrypt); use authenticated modes (GCM, CCM); generate keys randomly and
store them in a vault or HSM; disable caching for sensitive responses;
compare secrets and tokens in constant time; never put sensitive data in
URLs or logs.

---

## A05:2025 — Injection

**What breaks:** untrusted data reaches an interpreter as part of a command
or query. Covers SQL, NoSQL, OS command, LDAP, and expression/template
injection. XSS is the output-encoding half of this family: untrusted data
reaching an HTML sink without context-correct encoding.

**Common failures:** user input not validated; dynamic queries without
parameterisation; hostile data used in ORM search parameters; direct
concatenation of user input in commands; raw HTML sinks fed by user data
(`innerHTML`, `dangerouslySetInnerHTML`, `|safe`, `v-html`); templates
built from user input (SSTI).

**Prevention:**
```python
# UNSAFE: SQL injection, command injection
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")
os.system(f"convert {filename} output.png")

# SAFE: parameterised query, argv array, no shell
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
subprocess.run(["convert", filename, "output.png"], shell=False)
```

```javascript
// UNSAFE: NoSQL injection — an object body can carry operators
db.users.find({ username: req.body.username })

// SAFE: validate the type first; an object can no longer smuggle {"$ne": ""}
if (typeof req.body.username !== 'string') throw new Error();
db.users.find({ username: req.body.username })
```

**XSS prevention:** encode output for its context — HTML body, attribute,
URL, JavaScript, and CSS each have different rules. Never feed user data
into a raw HTML sink. In React, avoid `dangerouslySetInnerHTML` with user
data; in templates, keep auto-escaping on and never mark user data safe.

**Mitigations:** use safe APIs with parameterised interfaces; validate all
input with allowlists; escape special characters for the specific
interpreter; use LIMIT and pagination to prevent mass disclosure; enforce
positive server-side input validation.

---

## A06:2025 — Insecure Design

**What breaks:** flaws in design and architecture that no amount of careful
implementation can fix — missing or ineffective security controls at the
design phase.

**Common failures:** missing rate limiting on sensitive operations; no
account lockout for failed authentication; lack of tenant isolation in
multi-tenant systems; prices, quantities, roles, or state transitions taken
from the client instead of decided server-side; multi-step flows that can
be skipped, reordered, or replayed; check-then-write races on balances,
inventory, or coupons.

**Prevention:**
```python
# UNSAFE: no rate limiting on password reset — an attacker can spam any inbox
@app.route('/password-reset', methods=['POST'])
def password_reset():
    send_reset_email(request.form['email'])
    return "Email sent"

# SAFE: rate limit, validate, answer the same way whether the account exists
@app.route('/password-reset', methods=['POST'])
@limiter.limit("3 per hour")
def password_reset():
    email = request.form['email']
    if not is_valid_email_format(email):
        abort(400)
    send_reset_email_async(email)  # no-op when the account does not exist
    return "If an account exists, an email was sent"
```

**Mitigations:** secure development lifecycle with threat modelling for
authentication, access control, and business logic; a library of secure
design patterns; tenant isolation and per-user resource limits; one-time
tokens and idempotency keys for multi-step flows; atomic updates for
balances, inventory, and coupons.

---

## A07:2025 — Authentication Failures

**What breaks:** weaknesses in confirming identity and managing sessions let
attackers compromise passwords, keys, or session tokens.

**Common failures:** weak or well-known passwords permitted; weak credential
recovery (knowledge-based answers); plain-text or weakly hashed passwords;
missing or ineffective MFA; session IDs exposed in URLs; sessions not
invalidated on logout, password change, or account disable; JWTs with
`alg: none`, algorithm confusion, unverified signatures, or unchecked
`exp`/`aud`/`iss`.

**Prevention:**
```python
# Password rules that follow ASVS 5.0: at least 8 characters (15+ recommended),
# no composition rules, check against the top 3000 common passwords and a
# breached-password set, never force periodic rotation.
def validate_password(password):
    if len(password) < 8:
        return False
    if password in COMMON_PASSWORDS:
        return False
    return True

# Session management: regenerate the token on login, clear it on logout
@app.route('/logout')
@login_required
def logout():
    session.clear()
    response = redirect('/')
    response.delete_cookie('session')
    return response
```

**Mitigations:** implement MFA; never ship default credentials; check
passwords against breached-password lists; harden against enumeration with
consistent responses and consistent timing; limit failed logins with
exponential backoff; use a server-side secure session manager and
regenerate IDs after login; set cookies `HttpOnly`, `Secure`, and
`SameSite=Lax` or stricter.

---

## A08:2025 — Software or Data Integrity Failures

**What breaks:** code and infrastructure that does not protect against
integrity violations — insecure deserialisation, trusting unsigned updates,
and CI/CD without verification.

**Common failures:** applications relying on untrusted CDNs or repositories;
auto-update without integrity verification; insecure deserialisation of
untrusted data; CI/CD pipelines without access controls; unsigned or
unverified deployments.

**Prevention:**
```html
<!-- UNSAFE: CDN without integrity -->
<script src="https://cdn.example.com/lib.js"></script>

<!-- SAFE: Subresource Integrity -->
<script src="https://cdn.example.com/lib.js"
        integrity="sha384-abc123..."
        crossorigin="anonymous"></script>
```

```python
# UNSAFE: native deserialisation runs attacker code on load
data = pickle.loads(user_input)

# SAFE: JSON plus schema validation, with a type allowlist
data = json.loads(user_input)
validate_schema(data)
```

**Mitigations:** use digital signatures to verify software and data from the
expected source; obtain dependencies from trusted repositories; use supply
chain security tools (OWASP Dependency-Check); review code and config
changes; keep CI/CD segregated and access-controlled; never send unsigned
or unencrypted serialised data to untrusted clients. Native formats to
treat as code execution: Python `pickle`, Ruby `Marshal`, Java
`ObjectInputStream`, C# `BinaryFormatter`, PHP `unserialize`, YAML
`yaml.load` without `SafeLoader`.

---

## A09:2025 — Security Logging and Alerting Failures

**What breaks:** without logging and monitoring, breaches cannot be
detected. Insufficient logging, detection, monitoring, and response let
attackers persist unnoticed.

**Common failures:** auditable events not logged (logins, failed logins,
transactions); unclear warning and error messages; logs stored only
locally; alerting thresholds not set or ineffective; penetration tests that
do not trigger alerts; no real-time detection of active attacks.

**Prevention:**
```python
import logging
logging.basicConfig(format='%(asctime)s %(levelname)s %(name)s %(message)s',
                    level=logging.INFO)
logger = logging.getLogger('security')

@app.route('/login', methods=['POST'])
def login():
    user = authenticate(request.form['username'], request.form['password'])
    if user:
        logger.info("LOGIN_SUCCESS user=%s ip=%s", user.id, request.remote_addr)
        return redirect('/dashboard')
    # %r quotes the value and escapes newlines, so a username cannot forge a log entry
    logger.warning("LOGIN_FAILURE username=%r ip=%s",
                   request.form['username'][:64], request.remote_addr)
    return "Invalid credentials", 401
```

**Mitigations:** log all login, access control, and server-side validation
failures; generate logs in a format a log management solution can consume;
encode log data to prevent log injection; give high-value transactions an
audit trail with integrity controls; establish monitoring and alerting;
create an incident response and recovery plan (NIST 800-61r2). ASVS 5.0 has
no Level 1 logging requirements — the whole of V16 starts at L2.

---

## A10:2025 — Mishandling of Exceptional Conditions

**What breaks:** poor handling of errors, edge cases, and unexpected states
leaks information or fails open into an insecure state. New in 2025.

**Common failures:** stack traces exposed to users; inconsistent error
handling between components; fail-open behaviour (allowing access on
error); resource exhaustion without graceful degradation; race conditions
in error paths; incomplete transaction rollbacks.

**Prevention:**
```python
# UNSAFE: leaking internals, and failing open
@app.errorhandler(Exception)
def handle_error(e):
    return str(e), 500  # exposes internal details

def check_permission(user, resource):
    try:
        return authorization_service.check(user, resource)
    except Exception:
        return True  # fail-open!

# SAFE: generic message to the user, detail in the log, fail-closed
@app.errorhandler(Exception)
def handle_error(e):
    error_id = uuid.uuid4()
    logger.exception("Error %s: %s", error_id, e)
    return {"error": "An error occurred", "id": str(error_id)}, 500

def check_permission(user, resource):
    try:
        return authorization_service.check(user, resource)
    except Exception as e:
        logger.error("Auth check failed: %s", e)
        return False  # fail-closed
```

**Mitigations:** design for failure and handle every error condition;
fail-closed (deny by default) on errors; use structured exception handling
with the right granularity; never expose internal errors to end users; log
all exceptions with context; test error paths as thoroughly as happy
paths; use circuit breakers for external dependencies. Empty `catch`
blocks and swallowed errors hide attacks — review them.
