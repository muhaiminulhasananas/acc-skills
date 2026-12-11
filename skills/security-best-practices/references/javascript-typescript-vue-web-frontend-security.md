# Vue.js Web Frontend Security Checklist

Load this file when the scope includes a Vue frontend (Vue 3.x,
TypeScript/JavaScript, usually Vite). Load it ALONGSIDE
`javascript-typescript-web-security.md` (shared web rules). Each item
carries the original rule ID so a finding can cite it.

## 1. Secrets and Vite env exposure

- **Look for:** a secret in frontend code or in a `VITE_*` env var;
  `import.meta.env` values assumed secret. (`VUE-SECRETS-001`,
  `VUE-SECRETS-002`)
- **Fix:** the browser bundle is public. Only `VITE_*` values safe to show
  anyone may be exposed; secrets stay server-side. A secret found in the
  bundle is leaked — rotate it.

## 2. XSS — Vue escapes by default; do not bypass it

- **Look for:** `v-html` with unsanitised data; non-trusted templates
  (client-side template compilation from user input); Vue mounted onto DOM
  that may contain user-provided server-rendered HTML; untrusted values in
  URL bindings/navigation; style/CSS injection; user-provided JavaScript
  bound into event-handler attributes. (`VUE-XSS-001`, `VUE-XSS-002`,
  `VUE-XSS-003`, `VUE-XSS-004`, `VUE-XSS-005`, `VUE-XSS-006`)
- **Fix:** rely on Vue's default escaping; sanitise before any `v-html`;
  never compile a user-supplied template; never mount onto
  user-controlled markup; allowlist URL schemes and redirect targets.

## 3. Router and auth are not authorisation

- **Look for:** client-side route guards treated as authorisation; open
  redirects via `return_to` / `next` params; tokens stored where XSS can
  read them; secrets in URLs or navigation logs. (`VUE-ROUTER-001`,
  `VUE-ROUTER-002`, `VUE-AUTH-001`, `VUE-HTTP-001`)
- **Fix:** route guards are UX, not security — every authorisation decision
  is re-checked server-side. Allowlist redirect targets. Prefer httpOnly,
  Secure, SameSite cookies for sessions; never put a secret in a URL.

## 4. CSRF, headers, CSP, and third-party scripts

- **Look for:** cookie-authenticated mutations with no CSRF coordination
  with the backend; missing security headers at the deployment layer; no
  CSP / Trusted Types hardening; dynamically injected third-party scripts;
  CDN scripts without SRI. (`VUE-CSRF-001`, `VUE-HEADERS-001`,
  `VUE-CSP-001`, `VUE-THIRDPARTY-001`, `VUE-SRI-001`)
- **Fix:** CSRF protection agreed with the backend; headers set at the
  deployment layer; CSP + Trusted Types where feasible; prefer static,
  vetted script loading with SRI (or self-host).

## 5. SSR — extra trust boundaries

- **Look for:** untrusted strings concatenated into SSR templates; initial
  state / serialised data injected into `<script>` blocks without robust
  escaping (e.g. `window.__INITIAL_STATE__`). (`VUE-SSR-001`)
- **Fix:** treat everything injected into the SSR HTML document as
  XSS-sensitive; use the SSR stack's safe serialisation patterns; never
  render untrusted HTML — sanitise or isolate it.

## 6. Deployment and supply chain

- **Look for:** a dev/preview server (`vite`, `vite preview`,
  `vue-cli-service serve`) running in production; Vue devtools enabled in
  production; outdated Vue/Vite dependencies with known advisories.
  (`VUE-DEPLOY-001`, `VUE-DEPLOY-002`, `VUE-SUPPLY-001`)
- **Fix:** production builds only, devtools off in production; update
  flagged dependencies or record an accepted risk with the reason.
