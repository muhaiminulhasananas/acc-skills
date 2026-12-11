---
name: webapp-testing-errors
description: Phase 3 of webapp-testing — find console errors and network failures in a newly built web app: collect console output from the live browser evidence, check the page and its assets directly with HTTP requests, and classify each failure by whether it blocks a user flow.
---

# Errors (Webapp Testing, Phase 3)

Errors hide where a quick look does not reach — in the console and in failed requests.

## Inputs

- The flows phase's browser evidence (screenshots, page text, console lines the browser reported).
- The smoke phase's URL and control inventory, plus the page's HTML (to find asset URLs).

## Steps

1. **Collect console output from the browser evidence.** List every console error and warning the live browser reported, with the exact message text. If the browser task reported no console output at all, record console status as COULD NOT VERIFY — never as clean. Text fetches cannot see console output, so a missing console report is a gap, not a pass.
2. **Check the network directly.** From the HTML, list the page's own assets — `<script src>`, `<link href>`, `<img src>`, fonts, and any API base URL the app calls. For each, run `curl -s -o /dev/null -w "%{http_code} %{url_effective}" <asset-url>` and record the status. Any asset returning 4xx/5xx, or failing to resolve, is a network failure with the exact URL and status.
3. **Check the internal links.** Extract every internal `<a href>` from the HTML, resolve each to a full URL, and `curl` it the same way. Record each dead link (4xx/5xx or unresolvable) with the exact URL and status. Skip external links — they are not the app's to fix — and say how many were skipped.
4. **Check for mixed content.** On an `https://` page, list any asset or link loaded over `http://`. Each one is a finding — a live browser blocks or warns on it — with the exact URL. On an `http://` page this check does not apply; say so.
5. **Record every check in an evidence table.** One row per check: URL, what was checked (page / asset / link / mixed content), HTTP status or finding. A check with no recorded row did not happen.
6. **Check the page itself once more.** `curl` the page URL and confirm it still returns 2xx after the flows ran (a deploy can break mid-test). Record the status.
7. **Classify each failure.** For every console error and network failure, say whether it blocks a user flow (an error on the main path, a failed script the page needs, a broken image in the main content) or is noise (a warning from a third-party script, a failed favicon, a tracking request). Blocking failures go to the report as FAIL evidence; noise is listed separately and never inflates the verdict.
8. **Match errors to flows.** Where a console error or failed request lines up with a flow that failed in the flows phase, link them — the error is the likely cause, and the report says so. Where an error has no matching flow failure, say that too: the app may be failing silently.

## Return contract

Return to the coordinator:

- `console_status:` CLEAN (with the lines checked) / ERRORS FOUND / COULD NOT VERIFY.
- `console_errors:` each error with the exact message and the flow it belongs to, if any.
- `network_failures:` each failed asset or request with URL and HTTP status.
- `link_checks:` each internal link with its status; dead links listed with URL and status; how many external links were skipped.
- `mixed_content:` each `http://` URL found on an `https://` page, or "not applicable" with the reason.
- `evidence_table:` one row per check — URL, what was checked (page / asset / link / mixed content), status or finding.
- `blocking:` the failures that block a user flow, each linked to its flow.
- `noise:` the failures that do not block anything, listed separately.

## Rules

- Never mark the console clean because nothing was reported. Clean requires the browser to have reported console output and that output to contain no errors.
- Never invent an asset URL. Check only URLs the HTML actually references or the app actually called.
- A failed third-party request (analytics, fonts, ads) is noise unless it stops the page from working — say which one it is and move on.
- Do not re-run the flows to chase an error. This phase reads evidence and checks the network; re-testing a flow belongs to a new flows pass with the coordinator's go-ahead.
