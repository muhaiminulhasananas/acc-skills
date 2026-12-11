# jQuery Frontend Security Checklist

Load this file when the scope includes a jQuery frontend (jQuery 4.0.x).
Load it ALONGSIDE `javascript-typescript-web-security.md` (shared web
rules) and `javascript-general-web-frontend-security.md` (vanilla frontend
rules — CSP, Trusted Types, SRI, postMessage). Each item carries the
original rule ID so a finding can cite it.

## 1. Patched jQuery, loaded safely

- **Look for:** a known-vulnerable jQuery version (below 3.4.0 has the
  CVE-2019-11358 prototype-pollution flaw); jQuery loaded from an
  untrusted origin without integrity. (`JQ-SUPPLY-001`, `JQ-SUPPLY-002`)
- **Fix:** run a supported, patched jQuery version; load it from a trusted
  origin with Subresource Integrity (or self-host).

## 2. XSS — jQuery DOM methods with untrusted data

- **Look for:** untrusted data inserted as HTML via `.html()`, `.append()`,
  `.prepend()`, `.before()`, `.after()`, or `.wrap()`; `$(untrustedString)`
  or `jQuery.parseHTML` processing attacker-controlled markup; `.load()`
  fetching HTML (an HTML+script injection surface); user-controlled HTML
  rendered without a sanitiser. (`JQ-XSS-001`, `JQ-XSS-002`, `JQ-XSS-003`,
  `JQ-XSS-004`)
- **Fix:** insert untrusted data as text (`.text()`), never as HTML. When
  rendering user-controlled HTML is genuinely required, sanitise it with a
  proven HTML sanitiser first. Never pass attacker-controlled markup to
  `$()` or `parseHTML`.

## 3. Dynamic script execution and JSONP

- **Look for:** dynamic script execution or script fetching reachable from
  untrusted input (`$.getScript`, `dataType: "script"`); JSONP
  (`dataType: "jsonp"`, `callback=?`) to a target that is not fully
  trusted. (`JQ-EXEC-001`, `JQ-AJAX-001`)
- **Fix:** never let untrusted input choose a script URL. Prefer JSON over
  HTTPS with server-side CORS; set `dataType: "json"` and `jsonp: false`.

## 4. AJAX, CSRF, attributes, selectors

- **Look for:** state-changing AJAX with cookie auth and no CSRF token;
  untrusted values written into dangerous attributes (`href`, `src`,
  `onclick`, `style`) without validation; user-controlled selector
  fragments used unescaped. (`JQ-AJAX-002`, `JQ-ATTR-001`,
  `JQ-SELECTOR-001`)
- **Fix:** CSRF-protect cookie-authenticated mutations; allowlist values
  for dangerous attributes; escape user-controlled selector fragments with
  `jQuery.escapeSelector`.

## 5. Prototype pollution

- **Look for:** deep merges of untrusted objects — `$.extend(true, …)`
  with data from a URL, JSON body, or storage. (`JQ-PROTOTYPE-001`)
- **Fix:** shallow merges with an allowlisted set of keys, or a safe merge
  helper that explicitly rejects `__proto__`, `prototype`, and
  `constructor` (including nested occurrences). Keep jQuery patched.

## 6. CSP and Trusted Types

- **Look for:** no CSP / Trusted Types hardening on pages that render
  untrusted content. (`JQ-CSP-001`)
- **Fix:** deploy a CSP as defence-in-depth and use Trusted Types where
  supported to make DOM XSS harder to introduce.
