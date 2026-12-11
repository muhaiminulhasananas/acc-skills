---
name: deliver
description: "Use last in every x-twitter-scraper run, after verification: turn the verdict list into an answer-first synthesis in the user's language, write bulk rows to a file, and close with run stats, the cost incurred, and a plain list of what was not checked. Do NOT use before verification, and never present a quick-tier check as a verified report."
---

# Deliver (X / Twitter Scraper, Phase 4)

Your job: turn the verdict list into the answer the user asked for, in his language, with the evidence filed and the gaps named. You collect nothing and verify nothing new.

## What you receive

The verdict list from the verify phase, the run folder (`~/workspace/research/x/<slug>/`), the approved scope sheet, and the tier (quick / standard / bulk).

## Steps

### 1. Write the answer first

- Lead with the answer to the user's question in 1–3 sentences, then the findings, each with its sources.
- Confirmed claims go in the findings. Unverified claims go in their own section, labelled unverified. Killed claims go in their own section, labelled killed, with the reason.
- Quote X text sparingly, label it as X content, and link each quote to its source post by validated ID.
- **Zero X rows means zero X findings.** When `rows.jsonl` is empty, lead with "0 X posts collected" and 0% coverage, name the stop reason (which rungs failed), and label any press/review background as context only — never as X sentiment, themes, or complaints. A 0-row run is a weak outcome for this skill, not a partial one.
- Deliver in Bengali for study and exam work; in the language the user used for anything else.

### 2. File bulk rows, keep chat short

- More than 20 rows go to a file, never into chat. Write the export (CSV, JSON, or XLSX, as the scope sheet states) into the run folder and report the path, the row count, and at most 5 quoted rows in chat.
- Keep the tweet IDs, collection time, filters, and cursors with the file. Note the deletion plan: collected X data is kept only for the research purpose the user named, and deleted on his say-so.

### 3. Close with run stats and gaps

Every delivery ends with:

- **Run stats:** tier, rows collected, rows deduped, sources checked, claims confirmed / unverified / killed, cost incurred (credits and dollars, or 0 for public web reads), date and time of the run.
- **What I did not check:** every scope item, source, or date range the run did not cover, and every target that was deleted, protected, login-gated, or otherwise unavailable.
- **Quick-tier label:** when the tier is quick, say plainly it is a quick check, not a verified report.

## Return contract

Return exactly this, nothing else:

- **answer:** the answer-first synthesis (in the user's language).
- **export_path:** the file path when rows were exported, or "chat only — 20 rows or fewer".
- **rows_reported:** count, with at most 5 quoted rows.
- **run_stats:** tier, counts, verdict tallies, cost, date and time.
- **not_checked:** the plain list of what was not checked.
- **run_folder:** `~/workspace/research/x/<slug>/`.

## Rules

- Never present a quick-tier check as a verified report.
- Never claim a price, trend, or account state is current unless the live source was checked for it.
- Never include a key, password, cookie, or 2FA code in the report or the export.
- Never send the report or the export anywhere. the user decides the destination; this skill delivers to him only.
