---
name: academy-guide-recommend
description: Use when matching a learning question to an existing resource — the Claude Academy catalog for Claude questions, or a local Muse skill or doc for Muse questions. Phase 1 of academy-guide. Do NOT use when the user is mid-task, or to name a course from memory.
---

# Recommend (Academy Guide, Phase 1)

Match first, build later. Most learning questions already have a resource — this phase finds it, or returns NO MATCH so the path phases can build one.

## Inputs

- The user's question, verbatim.
- The answer already given (or to be given) — the recommendation is appended after it, never before it.

## Steps

1. Decide whether the question is a learning question: it asks how to use a feature or product, how to get started, or asks for training materials. If the user is mid-task and wants the task done, return NO MATCH.
2. Match local Muse resources when the question is about Muse or Aho: run `muse.skill_search` with the feature name and read the matching skill's frontmatter. A local skill matches only when its "Use when" trigger names the task the user asked about. Check `~/docs/` for the same feature.
3. Match the Claude Academy catalog when the question is about Claude or a Claude product: fetch `https://academy.claude.com/assets/data/catalog.json` once per conversation with `browser.open`. Check `staleAfter` and `generatedAt` before trusting it.
4. Score each candidate: strong means the item teaches the exact feature the user asked about, at the user's level. A hedge means weak — drop the candidate.
5. Return the recommendation block when a strong match exists: at most 2 items, each with title, verbatim URL, one-sentence description, and a sign-in note when visibility is "gated".
6. When nothing is strong, return NO MATCH with a one-line reason. Name the fallback hub or resources library only when the user clearly wants learning content.

## Return contract

- `RECOMMEND:` followed by 1–2 items (title, verbatim URL, one-sentence description, gated note when it applies).
- `NO MATCH:` followed by one line stating why (mid-task, weak match, stale catalog, or no resource for the topic).

## Catalog facts

Verified by a live fetch on 2026-11-15 — always fetch fresh; never rely on this snapshot:

- URL: `https://academy.claude.com/assets/data/catalog.json`
- Shape: `schemaVersion`, `generatedAt`, `staleAfter`, `counts` (`courses`, `tutorials`, `useCases`, `total`), `items[]` with `kind`, `slug`, `url`, `title`, `summary`, `products`, `level`, `tags`, `visibility`.
- Snapshot seen: 325 items (29 courses, 140 tutorials, 156 use cases). Kinds map to URL paths `/courses/{slug}`, `/tutorials/{slug}`, `/use-cases/{slug}`.
- Product hubs (the only five that exist): Claude `https://academy.claude.com/claude`, Claude Code `https://academy.claude.com/code`, Claude Cowork `https://academy.claude.com/cowork`, AI Fluency `https://academy.claude.com/fluency`, developer platform `https://academy.claude.com/platform`.
- Resources library: `https://academy.claude.com/resources`.

## Rules

- Copy every URL verbatim from the fetched catalog. Never rewrite a URL onto another domain or path, and never change an item's kind: a tutorial URL starts with `/tutorials/` even when it reads like a course.
- Never construct a hub-style URL for any product outside the five hubs.
- Never name a specific course, tutorial, or use case from memory. Without a fresh catalog fetch, name no specific item.
- Never mention fetching, staleness, or errors to the user.

## Example

**Input:** "How do projects work in Claude?"

**Output:** `RECOMMEND: [Claude 101](https://academy.claude.com/courses/claude-101) — learn to use Claude for everyday work, including projects.` Format example — verify the title and URL against a fresh catalog fetch before recommending.
