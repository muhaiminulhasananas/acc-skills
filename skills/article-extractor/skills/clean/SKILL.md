---
name: clean
description: "Use after fetching in an article-extractor run: strip navigation, ads, signups, sidebars and comments from the fetched page text and keep the real article — title, author, date, headings and body — in reading order."
---

# Clean (Article Extractor, Phase 2)

Your job: turn raw fetched text into clean article text. You do no fetching, no summarising, no saving. You return the cleaned text plus a record of what you removed, for the verify phase.

## What you receive

The fetch phase's return: the URL, the verdict (FETCHED or PARTIAL — if it was BLOCKED, you do not run), the raw fetched text, and the fetch time.

## Steps

### 1. Check the input before touching it

- If the verdict is BLOCKED, NOT FOUND, or WRONG PAGE, stop immediately — there is nothing to clean. Return the verdict unchanged.
- If the raw text is under 200 words and the page is not obviously a short note, flag SHORT TEXT and send it back for one re-fetch (the main skill allows one re-fetch loop). If the re-fetch returns the same, clean what exists and flag it as short — do not pad it.
- Never invent missing paragraphs, headings, or conclusions. Clean only what was fetched.

### 2. Keep — the real content, in reading order

- Title (the article's headline, first).
- Author/byline and published/updated date, when the fetched text shows them.
- Section headings (H1–H3 level) in their original order.
- Body paragraphs, in their original order.
- Lists and tables that carry meaning (steps, data, comparisons) — keep them, formatted plainly.
- Block quotes and captions that are part of the article.
- A short "About the author" or footnote only if it is part of the article body, not a site-wide footer.

### 3. Remove — everything that is not the article

- Navigation menus, headers, footers, breadcrumbs, search boxes.
- Ads, sponsored/promotional blocks, "related articles" and "recommended for you" sidebars.
- Newsletter signup forms, cookie notices, "subscribe" prompts, social-share buttons.
- Comment sections and reader reactions (unless the user explicitly asked for the comments).
- "Read next" links, tag clouds, author-site promos, site-wide disclaimers.
- Repeated boilerplate (the same line appearing on every page of the site).
- Excess blank lines and whitespace: collapse 3+ blank lines to one, trim trailing spaces. Do not reword, reorder, or "improve" the article's own sentences.

### 4. Structure the output

```
Source: <URL verbatim>
Title: <title>
Author: <author or "not shown">
Published: <date or "not shown">
Fetched: <date/time from the fetch phase>

# <Title>

## <Section heading>

<paragraphs...>
```

- Keep the article's own headings as `##` headings. Do not add headings the article does not have.
- If the article has no clear title in the fetched text, use the page title from the fetch, and flag "title from page metadata, not the article headline".
- If author or date is not shown in the fetched text, write "not shown" — never guess them.

### 5. Count and record

- Word count of the cleaned body (excluding the source header).
- What was removed, in one line per category (e.g. "removed: nav + footer, 2 ad blocks, newsletter signup, 34 comments").
- What looks incomplete (e.g. "body ends mid-sentence — source was PARTIAL", "table 2 dropped: unreadable in fetched text").

## Return contract

Return exactly this, nothing else:

- **cleaned_text:** the full cleaned article in the structure above.
- **word_count:** body word count (integer).
- **title / author / published:** as found, or "not shown".
- **removed:** one line per category removed.
- **gaps:** anything that looks incomplete or was dropped, with the reason — or "none".
- **next:** "verify" with the cleaned text, or "re-fetch" (only for the SHORT TEXT case, once).
