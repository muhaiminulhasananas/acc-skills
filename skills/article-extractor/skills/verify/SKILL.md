---
name: verify
description: "Use after cleaning in an article-extractor run: run the quality gates on the cleaned article — completeness, leftover boilerplate, source citation and the copyright quote limit — and return a pass, fix, or fail verdict."
---

# Verify (Article Extractor, Phase 3)

Your job: prove the cleaned article is fit to deliver, or say exactly why it is not. You do no fetching, no cleaning, no saving. You return a verdict the deliver phase must obey.

## What you receive

The clean phase's return: cleaned text, word count, title/author/published, removed list, gaps, plus the fetch verdict and evidence.

## Gates — all must pass for a PASS

### Gate 1 — Completeness

- The cleaned body is at least 200 words, OR the source is genuinely a short note (flag it as short, do not fail it for being short).
- The article has a beginning and an ending: it does not start mid-sentence and does not end mid-sentence, unless the fetch verdict was PARTIAL — in which case the partial state must be declared in the delivery, not hidden.
- Title present. If the title came from page metadata rather than the article headline, that is flagged, not failed.
- FAIL if: body is empty, or the text is only boilerplate (nav/footer/ads with no article body).

### Gate 2 — No boilerplate left

- Scan the cleaned text for leftover clutter: "Subscribe", "Sign up for our newsletter", "Related articles", "Cookie policy", "Share this", menu items, ad labels.
- One leftover line = FIX (send back to clean with the exact lines to remove). A second clean that still leaves boilerplate = FAIL with the lines listed.
- PASS only when no boilerplate remains, or the only leftovers are part of the article itself (e.g. the article is about newsletters — then note it, don't strip it).

### Gate 3 — Source citation present

- The source header carries: URL verbatim, title, author or "not shown", published date or "not shown", fetched date/time.
- FAIL if the URL is missing or altered. A citation the user cannot click back to is not a citation.

### Gate 4 — Copyright and honesty

- The delivery plan must not reprint long passages in chat: at most 50 words of any one copyrighted work quoted in chat, total, across the whole run. The saved file holds the full extracted text for the user's own reading; chat replies summarise in the agent's own words.
- The cleaned text must be the article's words, labelled as the article's — never presented as the agent's own writing.
- Any claim in the summary that the article does not support is a FAIL — the summary is rewritten from the cleaned text, not from memory or guesswork.
- FAIL if the cleaned text contains invented content (headings, paragraphs, or conclusions not in the fetched text). If you cannot tell whether a line came from the fetch, treat it as invented and fail it.

### Gate 5 — Gaps declared

- Every gap from the clean phase (partial fetch, dropped table, excluded comments, missing author/date) is listed for delivery. An undeclared gap is a FAIL.

## Verdicts

- **PASS** — all gates pass. Deliver as-is.
- **FIX** — one gate failed on a fixable point (leftover boilerplate, missing citation field). Return the exact fix to the clean phase, once. A second FIX on the same point becomes FAIL.
- **FAIL** — body empty/boilerplate-only, invented content, missing URL, or an undeclared gap. Do not deliver. Report the exact gate and evidence so the user gets an honest failure, not a dressed-up one.

## Return contract

Return exactly this, nothing else:

- **verdict:** PASS / FIX / FAIL.
- **gate_results:** one line per gate (1–5): pass/fail + the evidence (quote the offending line for a failure).
- **fix:** if FIX, the exact lines to remove/add and where — or "none".
- **gaps_to_declare:** the full list the deliver phase must state to the user.
- **word_count:** confirmed body word count.
- **next:** "deliver" (PASS), "clean again" (FIX, once), or "stop — report failure" (FAIL).
