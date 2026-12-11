---
name: stripe-best-practices-secure
description: "Phase 2 of stripe-best-practices — lock down Stripe keys and webhooks: restricted API keys with least privilege, secrets-vault storage, webhook signature verification, CSP, and incident response, with every finding tied to a file and line."
---

# Secure (Stripe Best Practices, Phase 2)

Keys and webhooks are where Stripe integrations get compromised. This phase finds the exposure before code ships.

## Inputs

- The route from phase 1 (surface, stack, platform — Vercel + Supabase for the user).
- The code under review, or the integration plan if no code exists yet. If there is no code, this phase returns a key plan instead of findings.

## Steps

1. **Scan every file for keys.** Search the code, config, env examples, logs, and docs for strings matching `/[sr]k_(live|test)_/` and for `whsec_` webhook signing secrets. Report each hit with file, line, and key type. A live key in code is a hard fail: stop and tell the user to roll it immediately (Dashboard > API keys) before any other work. A test key in code is a warning: keys in code are risky, move it to the vault.
2. **Check the key pattern.** Flag the deprecated global pattern in every SDK (`stripe.api_key = …`, `Stripe.setApiKey`, `stripe.Key = …`, `StripeConfiguration.ApiKey = …`). The fix is always: instantiate a `StripeClient` and call methods on that instance.
3. **Recommend restricted keys.** For every secret key the integration uses, specify the replacement RAK: prefix `rk_`, one RAK per service or use case, only the permissions that job needs (principle of least privilege). Give the migration sequence: catalog the secret key's calls from Workbench request logs, create the RAK in a sandbox with matching permissions, watch `stripe logs tail`, fix `403`s by adding missing permissions, create the live-mode RAK, replace the key, then rotate or expire the old secret key.
4. **Check storage.** Keys go in a secrets vault, never in source or committed env files. Platform guidance: Vercel — a sensitive environment variable (write-only, never exposed in logs or UI); AWS — Secrets Manager / Parameter Store as SecureString; Google Cloud — Secret Manager; Azure — Key Vault. Environment variables are the fallback only when the platform offers no vault. Set up a pre-commit hook that catches `sk_...` and `rk_...` strings if the code is under version control.
5. **Check webhook security.** Every webhook handler must verify the event signature with the webhook signing secret before processing anything. The signing secret is handled with the same care as a secret key. Recommend allowlisting Stripe's IP addresses on the webhook endpoint as defense in depth.
6. **Check the remaining surfaces.** CSP header on every page loading Stripe.js or hosted UIs (`https://*.stripe.com` in `script-src`, `frame-src`, `connect-src`; add `https://*.link.com` when Link assets are used; never `default-src *`). No production secret or restricted keys in mobile apps or client-side code — proxy through the backend, or use short-lived ephemeral keys scoped to one resource. Connect OAuth: `state` parameter, unique and unguessable per request, verified in the callback. Dashboard 2FA: passkeys or authenticator apps, not SMS. Connect: Standard accounts are the safer default — platform operators bear fraud and dispute liability on Express and Custom accounts; use Stripe-hosted onboarding, not custom onboarding that collects PII.
7. **Prepare incident response.** If a key is exposed: roll or delete it immediately in the Dashboard even if unauthorized use is unconfirmed, check Workbench request logs for unrecognized activity, and contact Stripe support if any is found. Before an incident: practice rolling keys and audit for committed keys.

## Return contract

Return to the coordinator:

- `key_findings:` each hit as file + line + key type + severity (hard fail / warning), or "no keys found in code".
- `rak_plan:` one RAK per service/use case with its permissions, or "no secret key in use".
- `storage:` where each key must live (vault + variable name pattern, never a value).
- `webhook_security:` signature verification present / missing, IP allowlist present / missing.
- `other_findings:` CSP, client-side key use, OAuth `state`, 2FA, Connect liability — each pass / fail with evidence.
- `incident_actions:` anything that must happen immediately (for example "roll the exposed live key now").

## Rules

- Never write a real key value into any output, file, or chat message. Refer to keys by prefix and last context only (for example "the `sk_live_` key in `config.js:12`").
- Never ask the user for a key or password in chat. If a key is needed, tell him which one and where to put it himself.
- A hard fail (live key in code, missing webhook signature verification) blocks the implement phase until it is fixed.
- Never suggest substituting a real secret key into example code.
