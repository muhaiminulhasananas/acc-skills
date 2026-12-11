---
name: web-listening
description: Gather news, web coverage and real-money/reality signals about a scoped topic — press, blogs, Polymarket odds, GitHub activity and arXiv papers where relevant. Use in the last30days listening phase, in parallel with social-listening. Returns evidence with quotes, dates and sources; never synthesizes or judges.
---

# Web Listening (last30days)

News, the wider web, and signals backed by money or shipped work. This phase gathers evidence only — no synthesis, no verdict.

## Sources and tools

- `browser.search` — the wider web and news; set the `news` vertical when the question is news-driven. `browser.open` on the top articles and pages to read the full text.
- A search snippet is not a fact — open the page before citing it as evidence.

## Keyless angles — only where relevant to the topic

- **Polymarket:** prediction-market odds on the story — give the odds and their movement. Odds are real-money signal, not opinion. Never give dollar volume.
- **GitHub:** for a person — PR velocity, top repos by stars, release notes. For a topic — issues and discussions.
- **arXiv:** the papers behind the hype — only if the topic is research-driven.
- **Reviews:** Trustpilot-style pages or app-store reviews — only when the topic is a product and reviews are the question.

## Evidence rules

- Same as social listening: verbatim quote, who said it, source URL verbatim (never guess or reconstruct one), date, inside the window only.
- For each source, record exactly one outcome: `ok`, `no-results`, `rate-limited`, `unreachable`, `timeout`, `not-checked`, or `skipped-unconfigured`. Never silently skip a source.

## Output contract

Return: the findings list (quote, author, URL, date) + per-source outcomes. No synthesis, no sentiment, no verdict.
