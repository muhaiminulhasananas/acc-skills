---
name: context7-resolve
description: "Use when starting a Context7 docs lookup, before any docs are fetched: extract the library name and version from the user's question and the project files, search Context7 for its library ID, disambiguate lookalike results, and return exactly one pinned ID or a documented dead end. Do NOT use to fetch documentation, to write code, or to answer the user's question — that is a later phase's job."
---

# Resolve (Context7, Phase 1)

Your job: turn the user's question into exactly one Context7 library ID, pinned to a version. You fetch no documentation and write no code. You return an ID the fetch phase can use without guessing.

## What you receive

The user's question, as asked, plus any context the orchestrator has (the project files it already read, the user's stack: Vercel + Supabase, Stripe connected).

## Steps

### 1. Extract the library and the version

- Pull the library name from the question, from an import statement, or from a file path the user named.
- Find the pinned version in the project files, in this order: `package.json` / `package-lock.json`, `requirements.txt` / `pyproject.toml`, `go.mod`, `build.gradle` / `build.gradle.kts`, `pubspec.yaml`, `composer.json`, `Gemfile`. Read the file with `muse.read` — never guess a version from memory.
- Record `version_source`: the file and line that states the version, or "not stated" when no file states one.
- When the question names two or more libraries, list each one separately and resolve them one at a time — never merge two libraries into one lookup.

### 2. Search Context7 (at most 3 queries)

- Call `browser.open` on `https://context7.com/api/v2/search?query=<url-encoded library name>`. This endpoint is public and needs no API key (verified 2026-11-16).
- Query 1: the library name as the user wrote it. Query 2 (only when query 1 returns no clear match): the library name plus its ecosystem, for example `next.js app router` or `supabase auth`. Query 3 (only when still unclear): the vendor or org name, for example `vercel` or `prisma`.
- Record every query tried and the number of results each returned. Stop at 3 queries — a fourth query is guessing with extra steps.

### 3. Disambiguate — pick one ID

Score the top 5 results on these four signals, in this order:

1. **Official source first.** Prefer the vendor's own repo or docs site (`/vercel/next.js`, `/facebook/react`) over a community fork, a mirror, or a translated copy (`/websites/...`, `/llmstxt/...`).
2. **Verified flag.** Prefer `verified: true` over `verified: false`.
3. **Version match.** Prefer a result whose `versions` list contains the pinned version from step 1. When no result lists the pinned version, prefer the result with the most recent `lastUpdateDate`.
4. **Score and trust.** Use Context7's `score`, `trustScore`, and `benchmarkScore` only to break ties between results that pass signals 1–3 — never as the first signal, because a popular fork can outscore the official docs.

Reject a result when its description names a different product with a similar name (for example React the OCaml library versus React the JavaScript library, or `react-pdf` the renderer versus `react-pdf` the viewer). When two results are genuinely tied after all four signals, return both as candidates and name the tie — never silently pick one.

### 4. Pin the version

- When the project states a version and Context7 lists it in `versions`, pin that version: `library_id` plus `version`.
- When the project states a version and Context7 does not list it, pin the closest listed version at or below the stated one, and flag the mismatch in the return.
- When no version is stated, pin the latest version Context7 lists and record "latest, version not stated in project".

## Return contract

Return exactly this, nothing else:

- **library:** the library name as the user wrote it.
- **library_id:** the chosen Context7 ID, for example `/vercel/next.js` (or "not found" — see below).
- **version:** the pinned version, or "latest".
- **version_source:** the file and line, or "not stated".
- **topic:** the focused topic extracted from the question, for example `hooks`, `app router`, `auth row level security` (one short phrase, not a sentence).
- **mode:** `code` for API references and examples (default), `info` for a conceptual guide — pick from the question, and name why.
- **candidates_considered:** the top 5 search results with id, title, verified flag, trustScore, and one line on why each was picked or rejected.
- **queries_tried:** each search query and its result count.
- **dead_end:** when the library is not in Context7 — "not in Context7" plus the queries tried. Never invent an ID to fill this field.

## Rules

- No docs fetching, no code, no answer to the user's question — that is a later phase's job.
- Never return an ID you did not see in a search result. A guessed ID is a failed phase.
- When the library name is ambiguous and the question gives no disambiguating detail, return the ambiguity as the result and stop — do not pick a product at random.
- A return missing `library_id`, `version`, `topic`, or `queries_tried` is incomplete — fix it before dispatching.
