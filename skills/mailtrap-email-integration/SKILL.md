---
name: mailtrap-email-integration
description: Integrate transactional email through Mailtrap — Sandbox capture for dev/staging, verified-domain production sending, token handling, DNS (SPF/DKIM/DMARC) setup, and delivery-failure handling. Use when adding signup/reset/receipt email, debugging non-delivery, or reviewing an email integration for environment leaks.
---

# Mailtrap Email Integration

Transactional email fails in two embarrassing ways: test mail reaching real inboxes, and production mail silently landing in spam. Mailtrap's split — Sandbox capture vs. verified-domain sending — exists to prevent both, but only if environments are wired to the right side of it.

> Verify endpoint paths and payload fields against current Mailtrap API docs before shipping; email APIs evolve and this skill describes the shape, not a frozen contract.

## Concepts that decide the design

- **Sandbox** captures messages into a test inbox and delivers nothing. Every non-production environment (local, CI, staging, preview deploys) points here, unconditionally.
- **Production sending** delivers to real recipients and requires a verified sending domain. It is enabled by configuration, never by code path a developer can trigger locally.
- **Tokens are per-environment credentials.** Sandbox and production tokens differ, live in separate env vars/secret entries, and never appear in source, logs, or client-side code.

## Workflow

### 1. Route by environment, in one place
```ts
// mailer/config.ts — the only place endpoints are chosen
const isProd = process.env.APP_ENV === "production";

export const mailtrap = {
  endpoint: isProd
    ? "https://send.api.mailtrap.io/api/send"
    : `https://sandbox.api.mailtrap.io/api/send/${requireEnv("MAILTRAP_INBOX_ID")}`,
  token: requireEnv(isProd ? "MAILTRAP_PROD_TOKEN" : "MAILTRAP_SANDBOX_TOKEN"),
  from: { email: "no-reply@yourverifieddomain.example", name: "Your App" },
};
```
Fail fast at boot if the token for the active environment is missing — a mailer that silently no-ops hides password-reset outages. Note `APP_ENV`, not just `NODE_ENV`: staging often runs `NODE_ENV=production` and must still capture, not deliver.

### 2. One send function, treated as a fallible network call
```ts
export async function sendMail(to: string, subject: string, html: string, text: string) {
  const res = await fetch(mailtrap.endpoint, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${mailtrap.token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ from: mailtrap.from, to: [{ email: to }], subject, html, text }),
  });
  if (!res.ok) {
    const detail = await res.text().catch(() => "");
    throw new MailSendError(res.status, detail.slice(0, 300));
  }
  return res.json();
}
```
Always send a plain-text alternative alongside HTML. Callers decide policy: password reset surfaces failure to the user; a receipt queues a retry. Never swallow the error into a log line nobody reads, and never log the token or full message bodies (reset links are credentials).

### 3. Verify the domain before production launch
Add the DNS records Mailtrap specifies for your domain — SPF, DKIM, and a DMARC policy — then confirm verification status in the dashboard *and* with a real send to external mailboxes (Gmail/Outlook), checking headers for `spf=pass dkim=pass dmarc=pass`. Sending from an unverified or misaligned domain is the top cause of spam-folder placement. Use a dedicated subdomain (e.g. `mail.example.com`) if you want transactional reputation isolated from corporate mail.

### 4. Test like production, capture like sandbox
- Automated tests assert against the Sandbox inbox (or a mocked transport), never the production endpoint.
- Seed/staging data uses obviously fake recipients anyway — defence in depth if routing is ever misconfigured.
- A staging smoke test sends one message and confirms it appears in Sandbox and *not* in a real inbox.

## Debugging non-delivery

Work the chain in order: (1) Did the app call send, and what status came back? (2) Wrong environment routing — is prod traffic landing in Sandbox, or dev traffic erroring against prod auth? (3) Domain verification/DNS alignment. (4) Recipient-side filtering — check spam, and Mailtrap's delivery/bounce logs for the message id. (5) Content triggers — link-heavy HTML with no text part, mismatched from-domain.

## Verification gate

- [ ] Non-production environments can only reach Sandbox; proven by a captured test message.
- [ ] Tokens separate per environment, sourced from env/secrets, absent from repo and logs.
- [ ] Domain verified; SPF/DKIM/DMARC pass on a real external delivery.
- [ ] Send failures throw/queue visibly; reset-style mail never fails silently.
- [ ] HTML + text parts both present; from-address is on the verified domain.

## Pitfalls

- Keying routing off `NODE_ENV` alone, so staging (production build) delivers real mail.
- One shared token across environments "temporarily".
- Launching before DNS propagates, then debugging "spam" that is really misalignment.
- Retrying sends blindly — duplicate reset emails erode trust; make retries idempotent-aware (dedupe key per user+purpose+window).
- Putting user-supplied content into subject/headers unsanitised (header injection, broken encoding).
