# General Web Frontend (JavaScript/TypeScript) Security Checklist

Load this file when the scope includes a browser frontend and NO specific
frontend framework was named — the original's rule for an unspecified
frontend — and alongside it for any vanilla JavaScript/TypeScript frontend.
Load it ALONGSIDE `javascript-typescript-web-security.md` (shared web
rules). Each item carries the original rule ID so a finding can cite it.

## 1. Never inject untrusted HTML into the DOM

- **Look for:** `innerHTML`, `outerHTML`, `insertAdjacentHTML`, or
  `document.write` / `document.writeln` with untrusted data; string-to-code
  execution (`eval`, `new Function`, string `setTimeout`/`setInterval`);
  event-handler attributes set from strings
  (`setAttribute("onclick", …)`). (`JS-XSS-001`, `JS-XSS-002`, `JS-XSS-003`,
  `JS-XSS-004`)
- **Fix:** build DOM with `textContent` / `createElement` and set
  properties, not HTML strings. Sanitise with a proven sanitiser when
  HTML rendering is genuinely required. Never execute a string as code.

## 2. URLs — sanitise before navigation and before the DOM

- **Look for:** untrusted values passed to `window.location` /
  `location.replace` / `location.assign`, or inserted into `href` / `src`
  attributes, without validation. (`JS-URL-001`, `JS-URL-002`)
- **Fix:** allowlist schemes (`https:` and, where intended, `mailto:`) and
  hosts; reject `javascript:`, `data:text/html`, and other executable
  schemes. Never navigate to a user-controlled URL unchecked.

## 3. CSP, Trusted Types, and SRI

- **Look for:** no Content Security Policy; a CSP that allows `unsafe-inline`
  / `unsafe-eval`; third-party scripts/styles loaded without Subresource
  Integrity. (`JS-CSP-001`, `JS-CSP-002`, `JS-TT-001`, `JS-SRI-001`)
- **Fix:** deploy a CSP (meta delivery is allowed); prefer strict CSP with
  nonces/hashes and avoid inline/eval patterns in code; use Trusted Types
  where supported to shrink the DOM XSS surface; add SRI hashes to
  third-party scripts and styles (or self-host them).

## 4. postMessage — strict origin checks both ways

- **Look for:** a `message` listener that trusts `event.data` without
  checking `event.origin`, or `postMessage(data, "*")`.
  (`JS-MSG-001`)
- **Fix:** validate `event.origin` against an allowlist, treat the payload
  as untrusted, and pass an explicit `targetOrigin`.

## 5. Web Storage is not a safe place for secrets

- **Look for:** tokens, passwords, or other secrets in `localStorage` /
  `sessionStorage`; sensitive data readable by any script on the page.
  (`JS-STORAGE-001`)
- **Fix:** keep secrets out of Web Storage — sessions belong in httpOnly,
  Secure, SameSite cookies. Anything in Web Storage is readable by any XSS.

## 6. Third-party scripts are a supply-chain risk

- **Look for:** third-party scripts loaded without review, from
  untrusted origins, or with no integrity check. (`JS-SUPPLY-001`)
- **Fix:** minimise third-party JavaScript; load only from trusted
  origins, with SRI, and review what each script can do on the page.

## 7. DOM clobbering

- **Look for:** code that relies on `window` / `document` named properties
  (e.g. reading `window.someId` where `someId` is an element id an
  attacker can influence via markup). (`FS-DOMC-001`)
- **Fix:** never rely on named element properties for security-relevant
  values; use `document.getElementById` and validate what you get.
