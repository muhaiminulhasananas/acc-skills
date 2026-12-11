# Python Web Security Checklist

Load this file when the scope includes a Python web service — FastAPI, Flask,
or Django. Load the framework-specific file alongside it: FastAPI →
`python-fastapi-web-server-security.md`, Django →
`python-django-web-server-security.md`, Flask →
`python-flask-web-server-security.md`. Each item names what to look for and
the concrete fix.

## 1. Injection

- **Look for:** f-strings or `%` formatting building SQL, `cursor.execute`
  with concatenated user input, `eval` / `exec` / `pickle.loads` on
  untrusted data, shell commands built from user input (`os.system`,
  `subprocess` with `shell=True`).
- **Fix:** parameterised queries (SQLAlchemy / Django ORM / `?` placeholders)
  only; never `pickle.loads` on data you did not create; `subprocess` with
  an argument list and `shell=False`.

## 2. Authentication and sessions

- **Look for:** passwords stored in plaintext, MD5, or unsalted SHA;
  session cookies without `httponly` / `samesite`; login with no rate
  limiting; JWTs verified without checking the signature or expiry, or
  accepted with `alg: none`.
- **Fix:** `bcrypt` / `argon2` with a per-user salt; `httponly`, `Secure`
  (production TLS only), `SameSite=Lax` cookies; rate-limit login;
  verify JWT signature, issuer, audience, and expiry on every request.

## 3. Authorisation (IDOR)

- **Look for:** an endpoint that takes an object id from the URL/body and
  returns it without checking that the logged-in user owns it.
- **Fix:** load the object, then check ownership against the session user
  before returning or mutating it. Never trust a client-sent user id.

## 4. Secrets and configuration

- **Look for:** `SECRET_KEY`, API keys, or database passwords hardcoded or
  committed in `.env` / settings files; `DEBUG = True` in production;
  `ALLOWED_HOSTS = ["*"]`.
- **Fix:** secrets from environment variables only; `DEBUG = False` in
  production; `ALLOWED_HOSTS` lists only the real hosts. A committed secret
  must be rotated — deleting the line does not un-leak it.

## 5. Deserialisation and file handling

- **Look for:** `yaml.load` without `SafeLoader`, `pickle` on uploads,
  file uploads saved under a user-controlled name/path (path traversal),
  XML parsing without protection against XXE.
- **Fix:** `yaml.safe_load`; never unpickle untrusted data; generate a
  random server-side filename and validate the extension and content type;
  defusedxml / `resolve_entities=False` for XML.

## 6. Dependencies

- **Look for:** pinned ancient versions, no lockfile, known advisories
  (`pip-audit` output).
- **Fix:** update the flagged package or record an accepted risk with the
  reason; keep a lockfile and audit it when dependencies change.
