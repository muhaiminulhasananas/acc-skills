# React Web Frontend Security Checklist

Load this file when the scope includes a React frontend (JavaScript /
TypeScript). Load it ALONGSIDE `javascript-typescript-web-security.md`
(shared web rules) and, for a Next.js app,
`javascript-typescript-nextjs-web-server-security.md`. Each item carries
the original rule ID so a finding can cite it.

## 1. Secrets never reach the client bundle

- **Look for:** an API key, token, or password in client code or in an env
  var bundled into the app; `process.env` values assumed secret on the
  client. (`REACT-CONFIG-001`)
- **Fix:** the client bundle is public. Secrets live server-side only
  (Vercel server env vars); the browser gets only values safe to show
  anyone. A secret found in the bundle is leaked — rotate it.

## 2. XSS — React escapes by default; do not bypass it

- **Look for:** `dangerouslySetInnerHTML` with unsanitised data; direct
  DOM sinks (`innerHTML`, `document.write`, `eval`, `new Function`,
  `setAttribute("onclick", …)`) in React code; user data interpolated into
  a URL or attribute without validation. (`REACT-XSS-001`, `REACT-XSS-002`,
  `REACT-DOM-001`, `REACT-URL-001`)
- **Fix:** rely on React's escaping; sanitise (e.g. DOMPurify) before any
  `dangerouslySetInnerHTML`, or avoid it. Validate and constrain untrusted
  URLs used in `href`, `src`, navigation, and redirects — allowlist schemes
  (`https:`, `mailto:` where intended), never `javascript:`.

## 3. Markdown and rich text

- **Look for:** a markdown/rich-text renderer with raw HTML passthrough
  enabled (`rehype-raw`, `allowDangerousHtml`, `sanitize: false`) on
  user- or CMS-supplied content; user-provided SVG/MathML/HTML rendered
  inline without sanitisation. (`REACT-MARKUP-001`)
- **Fix:** disable raw HTML passthrough; sanitise rendered output with a
  proven sanitiser before it reaches the DOM.

## 4. Tokens, storage, and frontend-only authorisation

- **Look for:** access tokens or session data in `localStorage` /
  `sessionStorage` (readable by any XSS); authorisation that lives only in
  the UI ("hide the button" as the only control); route guards treated as
  authorisation. (`REACT-AUTH-001`, `REACT-AUTHZ-001`)
- **Fix:** prefer httpOnly, Secure, SameSite cookies for sessions; assume
  XSS is possible when choosing where a token lives. Every authorisation
  decision is re-checked server-side — the frontend never decides access.

## 5. CSRF and outbound requests

- **Look for:** cookie-authenticated, state-changing requests with no
  CSRF protection; dynamic outbound requests (`fetch(url)` with a
  user-influenced URL) that can exfiltrate data or leak credentials.
  (`REACT-CSRF-001`, `REACT-NET-001`)
- **Fix:** use the backend's CSRF protection for cookie-auth mutations;
  never build an outbound request URL from untrusted input without an
  allowlist, and never attach credentials to a user-chosen origin.

## 6. postMessage and cross-window communication

- **Look for:** a `message` event listener that does not check
  `event.origin`, or `postMessage(data, "*")` with a sensitive payload.
  (`REACT-POSTMSG-001`)
- **Fix:** validate `event.origin` against an allowlist, treat the payload
  as untrusted data, and pass an explicit `targetOrigin` — never `"*"`.

## 7. Third-party scripts, SRI, CSP, and Trusted Types

- **Look for:** third-party scripts / tag managers loaded without review;
  CDN scripts without Subresource Integrity; no CSP on pages that render
  untrusted content. (`REACT-3P-001`, `REACT-SRI-001`, `REACT-CSP-001`,
  `REACT-TT-001`)
- **Fix:** minimise third-party JavaScript and govern what is allowed;
  use SRI (or self-host) for third-party scripts and styles; deploy a CSP
  as defence-in-depth, and Trusted Types where feasible to harden DOM XSS
  sinks.

## 8. Service workers

- **Look for:** a service worker registered for an authenticated app that
  caches "everything", including authenticated API responses or PII, with
  no update strategy. (`REACT-SW-001`)
- **Fix:** serve service workers over HTTPS only; cache static assets
  (JS/CSS/images) only — never user-specific or authenticated responses
  unless explicitly designed and threat-modelled; version caches, remove
  old ones on activate, and provide a clear update mechanism.

## 9. File uploads and previews

- **Look for:** a file preview that renders an uploaded file as active
  content (HTML/SVG served inline, `URL.createObjectURL` injected into
  the DOM without checks). (`REACT-FILE-001`)
- **Fix:** treat uploads as untrusted: preview as inert content only
  (e.g. download, or render in a sandboxed context), never as executable
  HTML/JS in the app's origin.

## 10. Headers and supply chain

- **Look for:** missing security headers on the app shell (CSP,
  `X-Content-Type-Options`, `frame-ancestors`); pinned ancient frontend
  or build-tooling dependencies with known advisories.
  (`REACT-HEADERS-001`, `REACT-SUPPLY-001`)
- **Fix:** set the headers in the app or at the edge (Vercel); update
  flagged dependencies or record an accepted risk with the reason.
