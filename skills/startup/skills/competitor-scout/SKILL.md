---
name: startup-competitor-scout
description: Phase 1 of startup — find competitors' weak points in their own reviews: read up to 500 recent reviews per rival, sort the 1-2 star ones into themes, and name each rival's weak point with evidence ("106 of 341 recent 1-2 star reviews mention fees"). Writes reviews/ and competitors.json for the plan and the deck.
---

# Competitor Scout (Startup, Phase 1)

Find the gap you can win in. People who already pay a rival say exactly what is wrong with it, in public, every day. This phase reads those reviews in bulk, counts what the unhappy ones complain about, and turns that into one plain sentence per rival that a business plan and a pitch deck can stand on. It reports what reviewers wrote and how often — never a complaint made up, never a rival called bad in general.

## Inputs

- The startup idea in a few words, the way a customer would search for it.
- The data folder path (`<task-folder>/startup/`).

## Steps

1. Ask for the idea in a few words. Find the rival apps: use the public iTunes Search API (free, no key — `https://itunes.apple.com/search?term=...&media=software&entity=software`), fetched with `muse.exec` + curl or `browser.open`. Pick the two to four real rivals (most ratings, the same job). Confirm the list with the founder.
2. Read up to the 500 most recent reviews of each rival from the public customer-reviews RSS feed (`.../rss/customerreviews/page=N/id=APP_ID/sortby=mostrecent/json`, 50 a page, 10 pages max). One request at a time, a one-second pause between pages, a 20-second timeout, a User-Agent naming the project. Never log in anywhere. Write them to `reviews/<app_id>.json` (date, stars, title, text, version; no reviewer names).
3. Sort the 1- and 2-star reviews into themes: fees and pricing, cancellations and no-shows, support, bugs, trust and safety, payments and refunds, availability. A review can hit several themes. For another industry, write your own theme rules (`{"key": {"label", "patterns"}}`) and keep them in the data folder.
4. Name each rival's weak point: the theme that sets it apart — its share of low reviews minus the pooled share of the other apps. A theme needs at least 5% of the app's low reviews to count. With one app, or when asked for the most mentioned, use the most mentioned theme — and say which rule was used.
5. **Read the examples before quoting a theme.** Keyword rules miss sarcasm and catch the odd false hit. Open `reviews/<app_id>.json`, read the matching reviews and say what you saw.
6. **Read each rival's pricing page by hand.** Search for "<rival> fees" or "<rival> pricing", open the rival's own help or pricing page, and write down what it actually charges with its URL. A fee you cannot link to stays out of the plan.
7. Write `competitors.json`: one row per rival with rating, rating count, low-review themes, weak point, evidence line, examples and the pricing note with its link.
8. Tell the founder, per rival: the rating and rating count, the weak point, "N of M recent 1-2 star reviews mention it", and the pricing note with its link. Then the gap in one line: what the new product does about it.

## When rivals have no app

If the rivals are websites or offline services, use public web review pages instead (app-store pages, Google Maps, Trustpilot or equivalents the browser can open): read the recent low reviews, count themes the same way, and keep the same evidence format ("N of M recent 1-2 star reviews mention X", with the date read). Note in `competitors.json` which source each rival's reviews came from. Review fetching can be rate-limited — say so and use what was read, never fill the gap with guesses.

## Rules

- Quote counts as "N of M recent 1-2 star reviews mention X", with the date read. Never "everyone hates X".
- Reviews are what reviewers wrote, not facts about the company. Pricing claims come from the rival's own page, with its URL.
- Never copy a stranger's review into a deck or an email. Titles in the plan are fine as evidence; full texts stay in `reviews/`.
- Ratings round half up to one decimal; shares to one decimal; counts exact.

## Return contract

Return to the coordinator: each rival's weak point + evidence line, the pricing notes with links, the gap in one line, and the `competitors.json` path.
