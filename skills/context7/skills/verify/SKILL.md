---
name: context7-verify
description: "Use when Context7 docs have been fetched and before any code is written from them: check the docs are fresh, match the pinned version, and actually answer the topic, and cross-check them against the library's own docs site when Context7 is missing, stale, or failed. Do NOT use to fetch docs, to choose a library, or to write the final code or answer — those are other phases' jobs."
---

# Verify (Context7, Phase 3)

Your job: decide whether the fetched docs can be trusted for the code the user is about to write. You fetch no new docs except the one cross-check below, and you write no code. You return a verdict the apply phase must obey.

## What you receive

The resolve phase's return (`library_id`, `version`, `version_source`, `topic`) and the fetch phase's return (`docs_text`, `source`, `fetch_attempts`, `fetch_failed`).

## Steps

### 1. Check freshness

- Read `lastUpdateDate` from the resolve phase's search result for the chosen ID. When it is older than 12 months, flag the docs as `stale` and note the date in the return.
- When the fetch source is vendor docs, use the date shown on the vendor page itself. When no date is shown anywhere, record `freshness: unknown` — never invent a date.

### 2. Check version fit

- Confirm the fetched docs name the pinned version, or a version range that contains it. When the docs are for a different major version than the pinned one, flag `version_mismatch` and name both versions.
- When the docs never state a version, record `version: unstated in docs` and treat every version-sensitive claim (renamed APIs, removed options, changed defaults) as unverified.

### 3. Check topic fit

- Confirm the docs text contains at least one section whose heading names the topic, or a code example that implements it. When the text is about the library in general but never reaches the topic, flag `topic_miss`.
- List the claims the docs support (each with a quote of at most 2 lines) and the claims the question needs that the docs do not support. A claim with no quote behind it is unverified — never mark it verified on a paraphrase.
- Classify every unsupported claim as one of:
  - `docs_gap` — the docs are silent and no local test can prove the behaviour (for example a hosted-service behaviour, or a claim about a future release).
  - `testable_locally` — the behaviour can be proven by a small local test with the installed library (for example whether Bengali text round-trips through a file format, or whether a function accepts a given argument). Record what the test would check. The apply phase runs that test and labels the result as a test, never as docs.

### 4. Cross-check (exactly 1 round, only when a flag is set)

- Run this round only when one of these flags is set: `stale`, `version_mismatch`, `version_label_mismatch`, `topic_miss`, or `fetch_failed`.
- Call `browser.search` for the same topic on the library's own docs site, open the top official page with `browser.open`, and compare the one or two claims that matter most for the user's question (a function signature, a default value, a renamed API).
- Record for each compared claim: `confirmed` (both sources agree), `contradicted` (sources disagree — name both wordings), or `unverifiable` (only one source covers it).

### 5. Reconcile the version across sources

Context7, the package registry, and the vendor docs label can disagree: Context7 listed only `v1.2.0` for python-docx while its docs site labelled itself 1.1.2, and for python-pptx the docs site header says 1.0.0 while Context7 and PyPI both say 1.0.2. The skill had no step for this, so the disagreement was only caught by ad-hoc cross-checks. Reconcile it here, every time:

- Record three version readings: (a) the version Context7 lists for the chosen ID, (b) the latest release on the package registry — PyPI (`https://pypi.org/pypi/<name>/json`, `info.version`), npm (`https://registry.npmjs.org/<name>/latest`, `version`), or the ecosystem's equivalent — and (c) the version label shown on the vendor docs site itself (often a page header; "latest" or no label counts as unstated, not as a version).
- The package registry is the release authority. When the three readings disagree, pin the registry version, record each source's reading, and add the flag `version_label_mismatch`.
- `version_label_mismatch` is a warning, not a failure: the verdict stays `usable` (or `usable_with_warnings`) and the apply phase names the disagreement in the answer. It becomes `do_not_use` only when the mismatch is a different major version — that is already covered by the `version_mismatch` rule in the Rules section.

## Return contract

Return exactly this, nothing else:

- **verdict:** `usable` / `usable_with_warnings` / `do_not_use`.
- **flags:** any of `stale`, `version_mismatch`, `version_label_mismatch`, `topic_miss`, `fetch_failed`, or `none`.
- **freshness:** the `lastUpdateDate` or vendor page date, or `unknown`.
- **version_check:** `match` / `mismatch` / `unstated in docs`, with both versions named when mismatched.
- **version_reconciliation:** the version each source states — Context7, registry, vendor docs label — and the pinned version when they disagree.
- **supported_claims:** each claim with its quote (at most 2 lines) and source URL.
- **unsupported_claims:** each claim the question needs that no fetched text supports, classified `docs_gap` or `testable_locally` with what a local test would check.
- **cross_check:** the claims compared, each with `confirmed` / `contradicted` / `unverifiable` and both wordings when contradicted — or "not run (no flag set)".
- **do_not_use_reason:** required when the verdict is `do_not_use` — one sentence naming the flag that forces it.

## Rules

- `do_not_use` when the version mismatch is a different major version, when the topic is missed entirely, or when both Context7 and the vendor fallback returned nothing usable. The apply phase must obey this verdict — it writes no code from docs that failed verification.
- Never mark a claim verified from memory. Verification needs a quote from fetched text in front of you.
- Never claim a Context7 lookup ran when it did not. When the source is vendor docs, the return says vendor docs.
- A return missing `verdict`, `flags`, or `supported_claims` is incomplete — fix it before dispatching.
