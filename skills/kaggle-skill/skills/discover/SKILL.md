---
name: kaggle-skill-discover
description: Phase 1 of kaggle-skill — find a Kaggle dataset, competition, notebook, or model on public Kaggle pages with browser.search and browser.open, and record its exact slug, URL, licence, size, and usability, without any API key.
---

# Discover (Kaggle Skill, Phase 1)

Find the Kaggle resource on public pages. No API key is used in this phase and none is needed.

## Inputs

- the user's request: topic, dataset name, competition name, notebook title, or model name.
- The work directory: `~/workspace/kaggle/<slug>/` (create it with `muse.exec` `mkdir -p`).

## Steps

1. Run `browser.search` with 2–4 word queries first (for example `Kaggle titanic dataset`, `Kaggle house prices competition`), then narrow with the exact name the user gave.
2. Open the top public Kaggle result with `browser.open`, copying the URL verbatim from the search result. Open at most 6 pages in total.
3. Read each page in full and record: exact slug (`owner/name`), full URL, title, description in one sentence, row count or file size, licence, last update date, download count or upvotes, and whether the page says an API token or competition acceptance is required.
4. Rank the candidates: exact-name match first, then most downloads or upvotes, then most recent update. Pick one primary candidate and name one fallback.
5. Write `discover.md` in the work directory with the table from step 3, the primary pick, the fallback, and the sentence "No API key was used in this phase."
6. Return the primary slug, its URL, its licence, and whether an authenticated step is needed next. If nothing matching was found, return the exact queries tried and the sentence "No matching Kaggle resource was found in the pages checked."

## Budget

- At most 6 `browser.search` queries and 6 `browser.open` reads. Stop at 6 and report what was found.

## Rules that never bend

- Copy every URL verbatim from a tool result. Never guess a Kaggle URL from a name.
- Never claim a dataset was downloaded. This phase finds pages only.
- Never ask the user for a Kaggle API key. If a page says a token is required, record that fact and stop the authenticated part.

## Return contract

Return to the coordinator:

- `primary:` slug + URL + licence + size or row count.
- `fallback:` slug + URL.
- `auth_needed:` yes or no, with the exact page sentence that says so.
- `file:` path of `discover.md`.
- `not_found:` the queries tried, only when no match was found.
