---
name: social-listening
description: Gather what the community is saying about a scoped topic from Reddit, X, Hacker News and YouTube — the community voice. Use in the last30days listening phase, in parallel with web-listening. Returns evidence with quotes, dates and engagement; never synthesizes or judges.
---

# Social Listening (last30days)

The community voice. This phase gathers evidence only — no synthesis, no verdict. That is the synthesis phase's job.

## Sources and tools

- `social.search` first — Reddit, X and Hacker News posts about the topic. This is the community voice; use it first.
- YouTube via `browser.search` / `browser.open`: search for recent videos and, where the page gives them, the top comments. Treat a video's title and view count as reach, not as endorsement.
- For person topics: the subject's OWN posts (`from:{handle}`) are primary signal — collect them separately. Do not let third-party coverage replace the subject's available voice.

## Evidence rules

- Keep only posts inside the window. A 2024 post is not "lately" — if it is older, drop it or label it as older, never count it as recent evidence.
- Every finding needs: an exact verbatim quote, who said it, the source URL (verbatim from the tool result — never guess or reconstruct one), the date, and engagement where shown (upvotes, likes, views, comments).
- Weigh engagement as signal, not proof: a highly upvoted complaint is a real signal; a single angry post is not a consensus. Note the difference.

## Source outcomes — record every one

For each source, record exactly one outcome: `ok`, `no-results` (checked, nothing matched), `rate-limited`, `unreachable`, `timeout`, `not-checked` (you did not try it), or `skipped-unconfigured` (needs a key/login the user did not approve). Never silently skip a source — a missing outcome is a hidden gap.

## Output contract

Return: the findings list (quote, author, URL, date, engagement) + per-source outcomes + counts. No synthesis, no sentiment, no verdict.
