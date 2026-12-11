# Security

Distilled from Stripe's `stripe-best-practices` skill in stripe/ai (read 2026-11-16). Rules, not copy — read Stripe's docs for the full text.

## API keys

- **Never include keys in source code.** Doc examples may show `client = new Stripe("sk_...")` — never introduce that pattern in real code. Strings matching `/[sr]k_live_.*/` in code are live keys: hard fail. Test keys (`/[sr]k_test_.*/`) in code: warn that keys in code are risky, and never include a live key.
- Store secret and restricted keys in a secrets vault, never in source or committed env files. Platform guidance: AWS — Secrets Manager / Parameter Store (SecureString); Google Cloud — Secret Manager; Azure — Key Vault; **Vercel — a sensitive environment variable** (write-only, never exposed in logs or the UI; Vercel has no built-in vault, third-party add-ons can sync secrets). Fall back to environment variables only when no vault exists.
- Never share secret keys with third parties; if sharing is needed, generate a restricted key with minimal permissions. Rotate keys when personnel with access depart. Never log keys or include them in error messages or analytics. Use separate keys per environment (production, staging, QA). Set up a pre-commit hook catching `sk_...` / `rk_...` if code is under version control. Never build endpoints or error pages that dump environment variables.
- Never embed keys in client-side code, mobile apps, or anything outside your own infrastructure. Never suggest substituting a real secret key into example code.

## Restricted API keys (RAKs)

- Prefer RAKs (`rk_` prefix) over secret keys (`sk_`) wherever possible — a compromised RAK can do far less damage. Least privilege: only the permissions the job needs, one RAK per service or use case.
- Migration sequence: (1) catalog the secret key's calls from Workbench request logs; (2) create the RAK in a sandbox with matching permissions; (3) watch `stripe logs tail`; (4) fix `403`s by adding missing permissions; (5) create the live-mode RAK and replace the key; (6) rotate or expire the old secret key.

## IP restrictions

- Configure access policies for every API key (Dashboard > API keys). Use a different policy per key/environment so one compromised key does not expose the others.

## Incident response

If a key is exposed: (1) roll or delete it immediately in the Dashboard, even if unauthorized use is unconfirmed; (2) check Workbench request logs for unrecognized activity; (3) contact Stripe support if any is found. Prepare beforehand: practice rolling keys, audit code for committed keys, use pre-commit hooks.

## Webhook security

- Verify the webhook signature with the signing secret before processing any event. The signing secret is handled with the same care as a secret key. For defense in depth, allowlist Stripe's IP addresses on the webhook endpoint.

## Content Security Policy (CSP)

- Add a `Content-Security-Policy` header to every app loading Stripe.js or hosted UIs. Minimum: `https://*.stripe.com` in `script-src`, `frame-src`, `connect-src`; add `https://*.link.com` when Link assets are used. Never `default-src *`, never omit CSP.

## Mobile and client-side integrations

- No production secret or restricted keys in mobile apps or client-side code — they can be extracted. Proxy Stripe calls through your own backend; where a client must talk to Stripe directly, use short-lived ephemeral keys scoped to one resource.

## OAuth and CSRF protection

- Connect OAuth (and Link / Stripe Apps OAuth): always use the `state` parameter — a unique, unguessable value per request, verified in the callback before proceeding.

## Two-factor authentication

- Recommend passkeys or authenticator apps for Dashboard access, not SMS 2FA (SIM-swapping). Audit team members on weak 2FA and require stronger methods.

## Connect security

- **Liability:** platform operators bear fraud/dispute liability on Express and Custom connected accounts; Standard accounts minimize it because Stripe manages risk. Do not recommend Custom or Express unless there is a specific need — Standard is the safer default.
- **Onboarding:** use Stripe-hosted onboarding, not custom onboarding that collects PII directly.

## SAML and SCIM

- For teams, recommend SSO via SAML to federate Dashboard access, and SCIM provisioning so departing employees lose access promptly.
