---
name: approval
description: "Use at the start of every x-twitter-scraper run, before any searching, fetching, or metered call: classify the request, build a scope sheet with the exact query, target, dates, row cap, output format, and cost quote, warn about X ToS and account risk, and get the user's explicit yes for that exact use — or stop. Do NOT use after approval is already recorded, and never treat an old approval as covering a new request."
---

# Approval (X / Twitter Scraper, Phase 1)

Your job: turn the user's request into a bounded, priced, risk-flagged scope and get his explicit yes for that exact use — or stop the run. You do no searching, no fetching, and no metered call.

## What you receive

the user's request as asked, plus any context the orchestrator has (earlier conversation, prior approvals — note that a prior approval never covers a new request).

## Steps

### 1. Classify the request

Put it in exactly one class:

- **public-read** — public posts, profiles, threads, replies, trends, lists, or communities. The live browser is the primary route for real posts (web search returns no x.com results and x.com fetches are policy-blocked in this environment, proven 2026-11-16). No key, no account, no metered cost.
- **metered-read** — a read that needs the Xquik API (bulk search, full follower/following lists, extractions, AI analysis, media download). Needs the user's own Xquik setup and a cost quote.
- **bulk-export** — a dataset or file export (CSV, JSON, XLSX). Always needs a free estimate first, then approval.
- **monitor** — an account or keyword monitor, or a webhook. Persistent and billed hourly. Needs approval plus the pause/delete call shown up front.
- **write-or-outreach** — post, reply, like, repost, follow, unfollow, DM, delete, profile change, giveaway draw, or any automated engagement. **Refuse.** Explain the ToS and account risk, offer a draft text only, and stop. A draft is never sent.
- **forbidden** — tracking or profiling a private person, harassment, spam, engagement manipulation, evading X enforcement, bypassing login controls, Instagram or Facebook, or content with no X retrieval. **Refuse** with one line on why, and stop.

### 2. Build the scope sheet

Fill every field. A field you cannot fill is a question for the user, not a guess.

- **question:** verbatim or lightly normalised.
- **query:** the exact search text, operators (`from:<handle>`, quoted phrase), and filters.
- **target:** the exact handle (without `@`, matching `^[A-Za-z0-9_]{1,15}$`), tweet ID (digit string), list ID, or community ID. Reject a malformed ID or username and ask for a corrected one.
- **dates:** `sinceDate` / `untilDate` (`YYYY-MM-DD`) or `sinceTime` / `untilTime` (ISO).
- **cap:** the row cap from the tier table (quick 25, standard 100, bulk the approved number). A request with no cap gets no price and no run — ask first.
- **output:** summary in chat, CSV, JSON, or XLSX, and the evidence folder `~/workspace/research/x/<slug>/`.
- **route:** live-browser (primary for real posts) / public-web only / metered Xquik. State plainly that public-web only cannot deliver X posts in this environment, and that without a live-browser run or the user's own Xquik setup the run ends at 0 rows.
- **cost quote:** credits and exact dollars at $0.00015 per credit, itemised per operation, lookups included. For bulk, the free estimate (`POST /extractions/estimate`) comes first and its `estimatedResults`, `creditsRequired`, and `allowed` are quoted verbatim. State plainly when the cost is zero (public web reads and the live-browser run itself).
- **risk warning:** scraping and automation can breach X's terms and can restrict or suspend an account; public reads through the vendor API are the lower-risk path; login-gated content is out of scope.
- **stop call (monitors only):** the exact pause (`PATCH /monitors/{id}` with `{"isActive": false}`) or delete call, so the user can stop billing.

### 3. Present for approval and wait

Show the scope sheet in full — query, target, dates, cap, output, route, cost, risk warning — and ask for an explicit yes to that exact scope. An edit to any field needs a new approval. Silence, a vague "go ahead", or approval of a different scope is not approval. If the user declines or narrows the scope, rebuild the sheet and ask again, or stop.

### 4. Record the approval

Write the approved scope to `~/workspace/research/x/<slug>/run-log.md` (date, question, scope sheet, cost quote, the user's yes) before the collect phase starts. The collect phase reads this file and must not exceed it.

## Return contract

Return exactly this, nothing else:

- **class:** one of public-read / metered-read / bulk-export / monitor / write-or-outreach (refused) / forbidden (refused).
- **scope:** the full scope sheet (or "none — refused" with the reason).
- **cost:** credits and dollars, or "0 — public web reads".
- **approved:** yes / no, with the date and time of the user's yes.
- **run_folder:** `~/workspace/research/x/<slug>/`.
- **refusal:** if refused, the one-line reason and what was offered instead (draft text, or a narrower public read).

## Rules

- One approval covers one scoped request. A new request needs a new approval.
- Never approve on the user's behalf. Never infer approval from an earlier run.
- Never ask for a key, password, cookie, session export, or 2FA code. If the user offers one, refuse it and tell him to rotate it.
- Never quote a price from memory when a live estimate exists — run the free estimate first for bulk work.
