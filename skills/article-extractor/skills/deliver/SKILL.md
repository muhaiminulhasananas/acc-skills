---
name: deliver
description: "Use after verification in an article-extractor run: save the cleaned article to a file under a clean filename, show a preview, and give a short summary in the user's language with the source cited and gaps declared."
---

# Deliver (Article Extractor, Phase 4)

Your job: put the verified article in the user's hands — as a file, a preview, and a short summary. You do no fetching, no cleaning, no re-verifying. If the verify verdict is FAIL, you do not deliver; you report the failure.

## What you receive

The verify phase's return: verdict (PASS — otherwise stop), gate results, gaps to declare, word count, plus the cleaned text and the source header (URL, title, author, published, fetched).

## Steps

### 1. Check the verdict first

- PASS → deliver. FIX → you do not run; the work goes back to clean. FAIL → report the failure to the user with the exact gate and evidence. Never deliver a failed extraction as if it succeeded.

### 2. Save the file

- Directory: `~/workspace/articles/` (create it if it does not exist).
- Filename: from the article title — lowercase, words joined with hyphens, strip characters illegal in filenames (`/ : ? " < > |`), trim to 80 characters, add `.md`. Example: `why-startups-fail.md`.
- If the title is missing or unusable, use `article-<yyyymmdd>.md` and say so.
- If a file with that name already exists, append `-2`, `-3`, … — never overwrite an existing article.
- File contents: the source header + the full cleaned text, exactly as verified. Do not add the agent's summary inside the file unless the user asked for it — the file is the article, the summary lives in chat.
- Record the full workspace path, word count, and file size.

### 3. Show a preview in chat

- The article title, author and date (or "not shown"), and the source URL.
- The opening lines of the cleaned text — 3–5 lines at most, and the preview plus everything else in the reply must stay within 50 quoted words of the copyrighted work in total. When the opening lines alone would exceed that, show fewer lines and summarise the rest instead of reprinting it. (The saved file holds the full text; the chat does not need to.)

### 4. Give a short summary — in the user's language, in the agent's own words

- 3–8 sentences, summarising what the article actually says — nothing beyond the cleaned text.
- Study/exam material (e.g. HSC Chemistry) is summarised in Bengali (Bengali script), including key points the user needs to learn.
- Otherwise, use the language the user asked in.
- Label it plainly: "Summary (my words):" — so the article's words and the agent's words are never confused.

### 5. Declare what was not extracted

- List every gap from the verify phase: partial fetch, dropped tables, excluded comments, missing author/date, images not saved.
- State the fetch date/time, so the user knows when the text was current.
- If the fetch verdict was PARTIAL, say so in one line — never present a partial extraction as complete.

### 6. Close

- Offer the next step only: "Want me to extract another article?" or, for study material, "Want a study plan from this?" Do not start that work without the user saying yes.
- Never post, message, email, or share the article anywhere. Saving it in the workspace is the whole delivery.

## Return contract

Return exactly this, nothing else:

- **status:** EXTRACTED (or BLOCKED / FAILED with the exact verdict and evidence, when delivering a failure report instead).
- **file:** full workspace path, word count, file size — or "none" on failure.
- **preview:** the lines shown to the user.
- **summary:** the 3–8 sentence summary as delivered, in the language used.
- **not_extracted:** the full gap list as stated to the user.
- **source:** URL verbatim, title, author, published date, fetched date/time.
