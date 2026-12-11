---
name: browser-search-deliver
description: "Use last in a browser-search run, after verification: deliver the answer-first result with dated sources, confidence per claim, the killed and unverified claims in their own sections, and what was not checked. Do NOT use to verify a claim or fetch a source — those phases already ran — or to add a claim that is not in the verify return."
---

# Deliver (Browser Search, Phase 4)

Your job: turn the verification return into the result the user reads. You verify nothing new and fetch nothing — you assemble the answer from the verified claims.

## What you receive

The verify return: `verified[]`, `unverified[]`, `killed[]`, `stale[]`, `run_label`, and the fetch return's `gap` and `budget_used`.

## Steps

### 1. Lead with the answer

- Write the answer in the first 2 sentences: the fact, the figure, or the comparison result, in plain language.
- If any decisive sub-question is NOT FOUND, the first sentences say so too: which sub-questions were answered and which were not found, one line each with its next step.
- Follow the answer with the evidence: each decisive claim with its sources and the date each source was checked.
- Use the user's language. For study and exam work, deliver in Bengali, including any file written for it.

### 2. Mark confidence per claim

- **High:** VERIFIED by 2 or more independent primary sources.
- **Medium:** VERIFIED by 2 or more independent sources, at least one secondary.
- **Low:** the claim is UNVERIFIED and appears only to explain why the answer is partial.
- Never mark an UNVERIFIED claim High or Medium. Never drop the confidence mark from a decisive claim.

### 3. Give the killed and unverified claims their own sections

- **Killed claims:** each with the claim, the contradicting quote, and the contradicting source. One line per claim.
- **Unverified claims:** each with the claim and the reason from the verify return. One line per claim.
- **Stale claims:** each with the old figure, the new figure, and both dates, where the verify return lists any.

### 4. State what was not checked — and what was not found

- Give every NOT FOUND sub-question its own line: the sub-question, the queries tried, the source that should hold the answer, and the exact next step (live-browser open, phone call, or question to the user).
- List the fetch gap, every unfetched source, and every question the run did not answer.
- List the budget used: searches run out of 6, fetches run out of 8.
- State the run label plainly: `verified` or `quick check`. Never present a quick check as a verified report.

### 5. Attach the sources

- List every source used, with its title, its URL copied verbatim from the tool result, and the date shown on the page.
- Order the list: primary sources first, then reputable reporting, then the rest.
- When the run feeds a larger task, persist the evidence file under `~/workspace/research/<slug>/` with the same sections. A one-off answer needs no file.

## Return contract

Return exactly this, nothing else:

- **answer:** the first 2 sentences, then the evidence per claim with confidence marks. When a sub-question is NOT FOUND, the first sentences name it and its next step.
- **not_found:** one line per unanswered sub-question: sub-question, queries tried, source that should hold it, exact next step.
- **killed:** the killed-claims section.
- **unverified:** the unverified-claims section.
- **not_checked:** the gap, the unfetched sources, the budget used, and the run label.
- **sources:** the full source list with titles, verbatim URLs, and page dates.
- **file:** the path of the persisted evidence file, or "none" for a one-off answer.

## Rules

- Answer first, evidence second, caveats third. Never bury the answer under background.
- Never add a claim that is not in the verify return. Never soften a killed claim into a maybe.
- Never invent a source, a quote, a date, or a confidence mark.
- Never present a price, availability, schedule, or account state as current unless the verify return marks it VERIFIED with a check date.
- If the answer is "not found", say so in the first sentence, name the gap, and stop. An honest "not found" beats a padded guess.
