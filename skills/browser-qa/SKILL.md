---
name: browser-qa
description: Verify a deployed web UI in a real browser — smoke checks, console and network errors, Core Web Vitals, form/auth interactions, responsive screenshots at key breakpoints, and accessibility audit — ending in a ship / ship-with-fixes / do-not-ship verdict. Use after staging/preview deploys, before shipping frontend changes, or when reviewing a frontend PR.
---

# Browser QA

Unit tests prove components; this proves the deployed page a user actually meets. Drive it with whatever browser automation is available (Playwright, Puppeteer, or a browser MCP) and report evidence, not impressions.

## Safety boundary first

Default to **read-only**. Mutating journeys (checkout, payment, delete, mass update) run only against staging/preview with explicit opt-in — never production. Use seeded test credentials, never real user logins. Redact credentials, tokens, and personal data before saving screenshots or logs.

## Phase 1 — Smoke

- Load each target URL; record status, redirects, time to interactive.
- Collect console errors; separate first-party failures from third-party/analytics noise, but list both.
- Flag failed network requests (4xx/5xx, CORS, mixed content).
- Screenshot above-the-fold at desktop and mobile widths.
- Core Web Vitals against thresholds: LCP < 2.5s, CLS < 0.1, INP < 200ms. Report measured values, not just pass/fail, and note the throttling/network profile used.

## Phase 2 — Interactions

- Follow every primary nav link; dead ends and wrong destinations are findings.
- Forms: valid submission reaches the success state; invalid submission shows field-level errors and preserves entered data.
- Auth with test credentials: login → protected page → logout; expired-session behaviour if reachable.
- The critical journeys named for this release (search, onboarding, checkout on staging) end to end, including empty, loading, and error states — not just the happy path.

## Phase 3 — Visual regression

Screenshot key pages at 375 / 768 / 1440 px (adjust to the product's real breakpoints) and compare with committed baselines. **No baseline means INCONCLUSIVE for visual regression — never a silent pass.** Flag overflow, overlap, clipped text, layout shift > ~5px, missing imagery, and dark-mode inconsistencies where dark mode exists.

## Phase 4 — Accessibility

Run axe-core (or equivalent) per page and report WCAG 2.2 AA violations with element references. Automated checks catch roughly a third of issues, so also verify manually: full keyboard traversal with visible focus, logical focus order, landmarks/headings structure, form labels, and alt text quality. Never report "accessible" from an automated pass alone.

## Report and verdict

```markdown
## QA — <URL> — <timestamp, environment, build/commit>
Smoke: console errors n (first-party m) · network failures … · LCP/CLS/INP values
Interactions: ✓/✗ per journey, with the failing step named
Visual: per breakpoint; baseline present? shifts found?
Accessibility: violations by severity; manual checks done
Verdict: SHIP | SHIP WITH FIXES | DO NOT SHIP | INCONCLUSIVE
Blockers: …  Non-blocking fixes: …
```

Verdict rules: any broken critical journey, first-party console error on a primary page, or AA violation blocking task completion ⇒ DO NOT SHIP. Cosmetic/visual issues with workarounds ⇒ SHIP WITH FIXES, listed. Missing baseline or unreachable environment ⇒ INCONCLUSIVE with the reason — do not upgrade it to a pass under deadline pressure.

## Example finding

> ✗ Contact form, 375px: invalid email submits silently, no error text, entered message cleared. Expected: inline error, data preserved. Blocks ship for the contact journey.

## Pitfalls

Testing only the happy path; screenshots without baselines presented as regression proof; production mutations; real credentials in artefacts; vitals from an unthrottled local network quoted as user experience; reporting counts without naming the failing element/step.
