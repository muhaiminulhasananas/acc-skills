---
name: fetch
description: "Use when starting an article-extractor run: validate the article URL, fetch its page text with browser.open, and detect blocks, paywalls and JS-only pages within a fixed retry budget."
---

# Fetch (Article Extractor, Phase 1)

Your job: get the page text, or prove honestly that it cannot be got. You do no cleaning, no summarising, no saving. You return the raw fetched text (or the exact block evidence) for the clean phase.

## What you receive

The article URL verbatim as the user gave it (or as the orchestrator resolved it), plus today's date and the user's language for the eventual summary.

## Steps

### 1. Validate the URL

- Copy the URL character for character from the task. Never guess, expand, shorten, or "fix" a URL.
- It must start with `http://` or `https://` and point at a specific page (not a homepage, not a search-results page, unless the user explicitly asked for that page).
- If the user gave a title/topic instead of a URL, use `browser.search` once to find the article, take the URL from the search result verbatim, and record that the URL came from search. If no result matches, stop and report NOT FOUND — do not substitute a different article.
- If the URL is malformed or missing, stop and report INVALID URL with the exact string received.

### 2. Fetch with `browser.open` — the only fetch tool

- Fetch the page text with `browser.open`, passing the URL verbatim.
- Never use `curl`, `wget`, a shell scraper, an install (`npm`/`pip`), or any other fetch method. The original skill's reader/trafilatura installs and curl fallback do not belong in Muse.
- Record: attempt number, what was returned (full text, partial text, error, empty), and the fetch time.

### 3. Classify what came back

| Result | Evidence | Verdict |
|---|---|---|
| Full text | Headings + body paragraphs present, readable | FETCHED — pass the text on |
| Partial text | Some body, but cut off mid-article or missing sections | PARTIAL — pass on, flag the cut point |
| Paywall / login gate | "Subscribe", "Sign in to continue", "Members only", truncated preview + paywall notice, or a full-looking page whose body stops after the first paragraph with a subscribe prompt (a soft paywall — classify by where the body stops, not by how clean the page looks) | BLOCKED (paywall) |
| Bot / access block | Captcha notice, "Access denied", 403/429 text, "unusual traffic" | BLOCKED (access) |
| JS-only / empty | Page shell with no article body, "enable JavaScript", near-empty text | BLOCKED (unreadable) |
| Not found / dead link | 404, "page not found", domain error | NOT FOUND |
| Wrong page | The fetched page is not the article asked for | WRONG PAGE — report, do not clean it as if it were |

- A failed or incomplete text fetch does not prove the article does not exist — it proves this fetch failed. Say exactly that.
- Never try to defeat a paywall, login, or bot check. A block is a result, not a problem to work around. Never retry through another route to bypass it.

### 4. Retry — fixed budget, then stop

- Max 2 `browser.open` attempts per URL: the initial fetch + 1 retry after a short wait (a few minutes) if the first attempt errored or returned empty.
- A retry is only for a transient failure (error, empty, timeout). A paywall, login gate, or bot block is NOT retried — it is final on the first sight of it.
- After the budget is spent, the verdict stands. Never retry endlessly, never hammer the site.

## Return contract

Return exactly this, nothing else:

- **url:** verbatim.
- **attempts:** how many fetches were made, and what each returned (one line each).
- **verdict:** FETCHED / PARTIAL / BLOCKED (paywall | access | unreadable) / NOT FOUND / WRONG PAGE / INVALID URL.
- **evidence:** the exact text that proves the verdict (for BLOCKED: the paywall/block notice as returned, quoted briefly; for FETCHED: word count of the raw text).
- **raw_text:** the full fetched text (for FETCHED/PARTIAL), or "none" for blocked/not-found.
- **fetched_at:** date and time of the successful (or last) attempt.
- **next:** "clean" with the raw text, or "stop — report the block to the user" with the verdict and evidence.
