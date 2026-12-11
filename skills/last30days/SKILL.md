---
name: last30days
description: Research what people are actually saying about any topic in the last 30 days — opinions, reactions, complaints, praise and trends from Reddit, X, Hacker News, YouTube and the web. Use whenever the user asks what people think or say about something lately, what's new or trending, how a product, launch, event or idea is being received, or what the community consensus and the disagreements are — even when they don't say "last 30 days". Do NOT use for a single quick fact (use browser.search directly), a live price, stock or availability check (check the live source directly), a deep multi-source report (use deep-research), or historical research about the past (this skill is only about the recent window).
---

# Last 30 Days (Muse)

Find out what people are actually saying about a topic lately — not what official pages claim, but what users, reviewers and the community think. The original (`mvanhorn/last30days-skill`) is a heavy Python engine that needs a dozen API keys, a setup wizard, paid credits and a local database. This version does the same job with Muse's own tools, immediately, with no keys and no setup — and keeps the original's best ideas: engagement-scored evidence, a strict source-health report, and a nothing-solid floor.

## When to use

- The user asks what people think or say about something lately, what's new or trending, or how a product, launch, event or idea is being received.
- The question is about community opinion, reactions, complaints, praise, comparisons or sentiment — "is it any good?", "what are people complaining about?", "what's the buzz?".
- The window matters: the last 30 days by default. If the user names another window ("last week", "since the launch"), use theirs.
- Comparison ("A vs B") and trending/discovery questions also belong here.

## When NOT to use

- A single quick fact — answer with `browser.search` directly.
- A live price, stock, availability, booking or account check — check the live source directly.
- A deep, multi-source, fact-checked report — use the deep-research skill instead.
- History or background older than the window — this skill is only about recent opinion.

## The loop — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope | `skills/scoping/SKILL.md` | Pin topic, window, angles; resolve entities (person → handles, product → peers) |
| 2. Social listening | `skills/social-listening/SKILL.md` | Reddit, X, HN via `social.search`; YouTube via browser |
| 3. Web listening | `skills/web-listening/SKILL.md` | News/web via `browser.search`/`open`; Polymarket odds, GitHub, arXiv where relevant |
| 4. Verify | `skills/verification/SKILL.md` | Two-source rule; source-outcome taxonomy; nothing-solid floor |
| 5. Synthesize | `skills/synthesis/SKILL.md` | Consensus, disagreement, what's new; max 6 quotes; comparison & discovery modes; deliver |

Dispatch: scope first (sequential). Then spawn social-listening and web-listening in the same turn (parallel). Verification waits for both handoffs. Synthesis waits for verification. Brief = the sub-skill file path + full task context (subagents don't inherit context). A subagent's "success" report is never evidence on its own — verify the findings before the next phase starts.

## Rules that never bend

- Public sources only. Never use credentials, private accounts, or paid access the user did not approve. Never post, like, or contact anyone on any platform as part of research.
- A search snippet is not a fact. A single post is not proof.
- Dates decide recency: only items inside the window count as "lately".
- A failed source is not a quiet community — name it and its outcome.
- Never invent a quote, a post, a source, or a URL. Never guess or reconstruct a URL.
- Estimates and sentiment are labelled as such, with the basis.

## Tool map (Muse)

- `social.search` — Reddit, X and Hacker News posts (the community voice).
- `browser.search` — web and news discovery; set the `news` vertical when the question is news-driven.
- `browser.open` — fetch full page text; copy URLs verbatim from tool results, never guess them.
- `subagent.spawn` — one research agent per phase (parallel fan-out for the two listening phases).
- `deep-research` skill — only when the user explicitly asks for a deep dive or investigation.
- `muse.memory_search` — check what is already known about the topic from the user's own context before searching the web.
