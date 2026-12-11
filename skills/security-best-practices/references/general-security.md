# General Security Checklist (language-agnostic)

Load this file on EVERY review, alongside the language-specific checklist.
It covers the mistakes that appear in every stack.

## 1. Public IDs

- Never expose small auto-incrementing IDs for internet-facing resources.
  Use UUIDv4 or a random hex string, so nobody can count resources or guess
  IDs by incrementing.

## 2. Secrets

- No password, token, API key, or private key in source code, in a committed
  config file, in client-side code, or in a shipped binary/APK. Secrets live
  in the deploy platform's env vars (Vercel), a secret manager, or the OS
  keystore — and only the server side ever sees them.
- A secret that was committed or shipped is leaked: rotate it. Deleting the
  line does not un-leak it.
- Never copy a secret value into a report, a chat message, or a skill file.
  Cite its file and line; tell the user to rotate it.

## 3. TLS and cookies

- Do NOT report "no TLS" for local development — TLS is usually provided by
  the deploy platform or an out-of-scope proxy.
- `Secure` cookies belong only on a real TLS deployment. Offer an env flag
  to switch `Secure` on for production only; setting it in local dev breaks
  the app.
- Do NOT recommend HSTS casually. It has lasting, hard-to-reverse effects
  (outages, user lockout) and needs full understanding first.

## 4. Dependency hygiene

- Check the lockfile / dependency list for known advisories when the project
  has one (`npm audit`, `pip-audit`, `govulncheck`, `./gradlew
  dependencies`). An advisory with no reachable exploit path in this code
  is Low, not Critical — say which it is.

## 5. Errors and logging

- Error messages and logs must not leak internals: no stack traces, SQL,
  file paths, or secrets in responses the user sees. Log the detail
  server-side; show the user a generic message.
- Never log a secret, a token, a password, or a PIN — strip it before the
  log call.

## 6. Input handling

- Validate on the server, always — client-side validation is a convenience,
  not a control. Reject what does not match the expected shape; never
  silently "clean" hostile input and carry on.
- Uploads: validate type and size server-side, store under a random
  server-side name, never execute an uploaded file.

## 7. Least privilege

- Database users, API keys, and service accounts get only the permissions
  the code actually uses. A web app's database user does not need DROP
  privileges; a read-only job does not need a write key.
