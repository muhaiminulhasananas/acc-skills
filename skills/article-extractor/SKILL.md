---
name: article-extractor
description: "Extract the full text of an article or web page cleanly — strip navigation, ads and clutter, keep the real content, cite the source — and save it as a readable file. Use when the user gives a URL and asks to extract, download, save or read an article, blog post, tutorial or news page without the clutter."
---

# Article Extractor (Muse)

Turn one URL into clean, readable, properly cited article text — one phase at a time, one dedicated agent per phase, with fixed budgets and verification gates. Built from michalparkola/tapestry-skills-for-claude-code `article-extractor` (read in full 2026-11-16; a single flat SKILL.md, no scripts), rebuilt Muse-native: the original's Claude Code tools (`Bash`, `Write`, `allowed-tools`), its `npm`/`pip` installs of reader/trafilatura, and its `curl` + hand-rolled HTML-parser fallback do not exist or do not belong in Muse. This version grounds extraction in Muse's real tool, `browser.open`, adds a block/paywall detector, a quality gate, a copyright rule, and a structured return — so a failed extraction is reported as a failure, never dressed up as content.

## When to use

- The user gives an article/blog/tutorial/news URL and wants the text content.
- The user asks to "download this article", "extract the content from [URL]", or "save this blog post as text".
- The user wants clean article text without ads, navigation, or clutter — to read, study, summarise, or keep.

## When NOT to use

- A single quick fact from a page — answer with `browser.search` / `browser.open` directly, no file, no phases.
- A live price, stock, availability, booking or account check — check the live source directly; extraction never establishes those.
- A video, PDF, or audio transcript — that is a different job (video-transcript-downloader / documents), not this skill.
- The user asked only for a summary — summarise from a `browser.open` read directly; do not run the full extraction pipeline.

## Effort tiers — scale to the request

| Tier | When | Phases | Output |
|---|---|---|---|
| quick | One short article, user wants to read it in chat | fetch → clean → verify (light: gates 1, 3 and 4 only — completeness, citation, copyright; gate 2 boilerplate gets a skim, not a line-by-line scan) | Text in chat + source line, no file unless asked |
| standard | The default: save the article for later use | All 4 phases | Saved file + preview + summary |
| study | Study/exam material (e.g. HSC Chemistry in Bengali) | All 4 phases + Bengali summary in deliver | Saved file + Bengali summary of the key points |

Never run the standard tier on a quick read. Never present a quick tier as a saved, verified extraction.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; each phase's handoff is the next phase's input. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Fetch | `skills/fetch/SKILL.md` | Validate the URL, fetch the page text with `browser.open`, detect blocks/paywalls/JS-only pages, retry within a fixed budget |
| 2. Clean | `skills/clean/SKILL.md` | Strip navigation, ads, signups, sidebars, comments; keep title, author, date, headings, body, tables and lists that carry meaning |
| 3. Verify | `skills/verify/SKILL.md` | Quality gates: completeness, boilerplate left, source citation, copyright quote limit; pass / fix / fail verdict |
| 4. Deliver | `skills/deliver/SKILL.md` | Save the file under a clean filename, show a preview, give a short summary in the user's language, report what was not extracted |

## Budgets — fixed, never exceeded

- Fetch: max 2 `browser.open` attempts per URL (initial + 1 retry after a short wait). A third attempt is not tried — the result is BLOCKED, not content.
- Clean: one pass over the fetched text; if the fetched text is under 200 words and the page is not a short note, send it back to fetch once, then fail honestly.
- Total: max 1 re-fetch loop. Never retry endlessly, never hammer a site.
- Quotes in chat: at most 50 words of any one copyrighted work, total, across the whole run. Summarise the rest in the agent's own words.

## Rules that never bend

- **Never fake content.** A paywalled, login-gated, bot-blocked, or JS-only page is reported as BLOCKED with the exact evidence (what the fetch returned, what was tried). Never invent, paraphrase-as-if-read, or reconstruct article text that was not fetched. A BLOCKED delivery says, in one line each: the URL, the verdict (paywall / access / unreadable), the exact notice the fetch returned, and what was tried (attempts). It offers one next step only — "give me another source for this article?" — and does not offer to bypass the block.
- **Extracted text is quoted or summarised, never passed off as the agent's own writing.** The saved file and any chat text carry the source URL, title, author and fetch date at the top. The agent's own words are labelled as summary; the article's words are labelled as the article's.
- **Copyright rule:** quote at most 50 words of any one copyrighted work in chat. The saved file holds the full extracted text for the user's own reading — that is the extraction the user asked for — but chat replies summarise, they do not reprint long passages.
- **No installs, no shell scraping.** Never `npm install`, `pip install`, `curl`, or hand-roll an HTML parser. `browser.open` is the only fetch tool. Never copy the original's install steps.
- **No bypassing.** Never try to defeat a paywall, login, or bot check. A block is a result, not a problem to work around.
- **Approval before any outward action.** Extraction only reads a public page and writes a file in the workspace. It never posts, messages, emails, or shares the article anywhere; if the user asks for that, that is a separate task with its own approval.
- **No passwords/tokens, ever.** Not in chat, not in skill files, not in the saved article.
- **User context:** exam/study material is delivered in Bengali (Bengali script), including the summary. For ShopExample research or other work, deliver in the language the user asked in.
- **Say what was not extracted.** Every delivery ends with what is missing (e.g. paywalled sections, images, tables dropped, comments excluded) and when the page was fetched.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, in order; fetch → clean → verify → deliver.
- `browser.open` — the only fetch tool; copy URLs verbatim from the user or a tool result, never guess them. A failed or incomplete text fetch does not prove the page is gone — it proves the fetch failed; say so.
- `browser.search` — only to find the article when the user gives a title/topic instead of a URL, or to find an accessible mirror the user names. Never substitute a different article for the one asked for.
- `muse.read` / `muse.write` — read the fetched evidence, write the saved file under `~/workspace/` (see deliver phase for the path rule).
- `muse.exec` — only for safe local file work (filename cleaning, word counts). Never for fetching, installing, or scraping.

## Return contract (standard tier)

- **source:** URL verbatim, title, author (if shown), published/updated date (if shown), fetched date/time.
- **file:** full workspace path of the saved file, word count, file size.
- **preview:** opening lines of the cleaned text, kept within the 50-word quote budget (the saved file holds the full text).
- **summary:** 3–8 sentences in the user's language (Bengali for study material), in the agent's own words.
- **not_extracted:** what was left out or could not be fetched, and why.
- **status:** EXTRACTED or BLOCKED (with the exact block evidence).

## Worked example

User: "Extract https://example.com/why-startups-fail and save it." Fetch validates the URL and fetches the text with `browser.open` (1 attempt, succeeds). Clean strips the nav, ads, newsletter box and related-articles sidebar, keeps the title, author, date, headings and body. Verify passes: 1,240 words, no boilerplate left, source cited, no long quote in chat. Deliver saves `~/workspace/articles/why-startups-fail.txt`, shows the opening lines (within the 50-word quote budget), gives a 5-sentence summary, and notes the comment section was excluded. Status: EXTRACTED.
