---
name: firecrawl-research-index
description: "Build and query a research index from Firecrawl-crawled content — crawl docs or code, index it on disk, and answer questions from the index with citations. Use when the user asks to index documentation, a codebase's docs, or academic papers and then ask questions against that index, or to search the developer index (error messages, library behaviour, API semantics) or the research index (papers, related work). Do NOT use for a single quick web search (use browser.search directly) or for a live price, stock, or availability check."
---

# Firecrawl Research Index (Muse)

Crawl a corpus once, index it on disk, answer from the index — with every
answer traceable to an indexed page and every Firecrawl call accounted for.

Built from two GitHub originals, read in full and safety-scanned 2026-11-16:
`vivu16/firecrawl-advanced-workflows` (8 stars — the Research Index section
and the credit-check script) and `korallis/omp-firecrawl` (1 star — the full
Firecrawl v2 endpoint table and the developer-index / research-index tool
map). Neither original is copied: both are written for other runtimes
(Claude Code / omp) with tools Muse does not have, and neither one builds a
persistent, queryable index on disk. This skill is the Muse-native version
that does.

## The key gate — read this first

**Firecrawl's developer index and research index need a paid
`FIRECRAWL_API_KEY`. The user does not have one.**

- This skill NEVER obtains a key, NEVER charges anything, and NEVER asks the
  user to paste a key or token in chat. If the user wants the Firecrawl path,
  they get a key themselves at firecrawl.dev/app/api-keys and set it in their
  own environment; the skill only ever reads it from the environment
  (`$FIRECRAWL_API_KEY`) at call time and never prints, logs, or stores it.
- **Default path is keyless.** Without a key, the index is built from Muse's
  own browser tools (`browser.search` / `browser.open`) and the local
  filesystem — no Firecrawl call is made at all.
- **Never claim a Firecrawl call ran when it did not.** Every index manifest
  and every answer states its provenance: `firecrawl` or
  `keyless-browser`. An answer built from the keyless path says so plainly.
- The keyless free tier the originals mention is heavily rate-limited; treat
  it as unavailable unless a live call proves otherwise. Do not retry a
  rate-limited keyless call more than twice, with a 2–4 minute backoff.

## When to use

- The user asks to "index" docs, a docs site, a repo's documentation, or a
  set of papers, and then ask questions against that index.
- The user asks a developer-index question: an error message, library
  behaviour, API semantics, upgrade breakage ("why does X throw Y?", "how
  does this library handle Z?").
- The user asks a research-index question: find academic papers, read a
  paper, find related work on a topic.
- The user wants the same corpus asked repeatedly (ShopExample competitor docs,
  HSC Chemistry references, ExampleApp library docs) without re-crawling
  every time.

## When NOT to use

- A single quick fact — answer with `browser.search` directly.
- A live price, stock, availability, booking, or account check — check the
  live source directly; an index is a snapshot, never live state.
- A one-off deep dive with no need to ask the corpus again — use
  `deep-research` instead; this skill earns its keep when the same corpus
  gets queried repeatedly.
- A how-to with no research burden — answer it directly.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents don't inherit context). Sequential phases wait
for the previous handoff. A subagent's "success" report is never evidence on
its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope | `skills/scope/SKILL.md` | Corpus, questions the index must answer, key gate, fixed budgets, effort tier |
| 2. Crawl & build | `skills/crawl-build/SKILL.md` | Map → crawl/batch-scrape (Firecrawl) or browser tools (keyless); persist the index to disk with a manifest |
| 3. Query & answer | `skills/query-answer/SKILL.md` | Answer from the index only, with citations, verification rules, and a gaps list |
| 4. Refresh & maintain | `skills/refresh-maintain/SKILL.md` | Freshness checks, re-crawl rules, dedupe, credit check, stale-index warnings |

## The index — where it lives

`~/workspace/research-index/<slug>/`

- `manifest.json` — the index record: slug, corpus, provenance
  (`firecrawl` or `keyless-browser`), created/updated dates, page count,
  budgets, credit spend if any. Schema: `references/index-schema.md`.
- `pages/<n>.md` — one file per indexed page: source URL, fetched date,
  title, cleaned markdown content.
- `answers/<slug>.md` — answers given from this index, so a later question
  reuses them instead of re-reading the corpus.

Nothing is ever answered from memory alone. If a page is not in the index,
the answer says so and either the index grows (phase 2) or the question is
marked unanswered.

## Firecrawl endpoints (from the originals — verify before first use)

The two originals disagree on the research-index URL shape, so verify
against the live docs at docs.firecrawl.dev before the first call of a run;
do not guess. The developer index agrees across both.

| Need | Endpoint |
|---|---|
| Developer index (errors, library behaviour, API semantics) | `POST https://api.firecrawl.dev/v2/search/developer` with `{"query": "..."}` |
| Research index — search papers | `POST /v2/research/search-papers` (vivu16) / `GET /search/research/papers` (korallis) — verify first |
| Research index — read a paper | `POST /v2/research/paper` with `{"paper_id": "..."}` / `GET /search/research/{id}` — verify first |
| Research index — related papers | `POST /v2/research/related-papers` / `GET /search/research/{id}/similar` — verify first |
| Research index — GitHub history | `POST /v2/research/github-search` with `{"query": "..."}` |
| Discover what URLs a site has (before a crawl) | `POST /v2/map` |
| Read a whole site or section | `POST /v2/crawl` (async — poll `GET /v2/crawl/{id}`) |
| Read many known URLs at once | `POST /v2/batch/scrape` (async — poll `GET /v2/batch/scrape/{id}`) |
| Credit balance | `GET /v2/team/credit-usage` — check BEFORE any expensive job |

All authenticated calls use `Authorization: Bearer $FIRECRAWL_API_KEY`.
All calls go through `muse.exec` + `curl` from the VM. Never put the key
in a file, a URL, a log, or chat.

## Fixed budgets (per run — set in phase 1, never exceeded silently)

| Budget | Default | Hard cap |
|---|---|---|
| Pages indexed per build | 20 | 50 |
| Firecrawl credits per build | 50 | 100 |
| Questions per query run | 5 | 10 |
| Poll attempts on an async job | 12 (every 10 s) | 20 |
| Keyless retries on rate limit | 2 (2–4 min backoff) | 2 |

If a budget would be exceeded, stop and ask the user — never burn credits
or context silently. A crawl with no `limit` is forbidden: always set one
(map first, then crawl only the paths that matter).

Approximate credit costs (from the original's credit-check script — verify
against the live pricing before a big job):

| Call | Approx. cost |
|---|---|
| Standard scrape / map | ~1 credit per page |
| Batch scrape | ~1 credit per URL |
| Research / papers search | ~2–5 credits per search |
| Parse (document) | ~2–5 credits per file |
| Monitoring check | ~1 credit per check |
| FIRE-1 Agent job | ~10–50+ credits (varies) |

## Rules that never bend

- **Provenance is mandatory.** Every manifest and every answer labels its
  source path: `firecrawl` or `keyless-browser`. A Firecrawl call that never
  ran is never claimed.
- **No key, no charge, no paste.** No API key is obtained, bought, pasted,
  printed, or stored by this skill. Ever.
- **Index first, answer second.** An answer cites indexed pages by file and
  URL. A claim with no indexed source is UNVERIFIED, not a finding.
- **A snippet is not a fact.** A decisive claim needs 2+ independent indexed
  sources. Sources that copy each other count as one.
- **Never present index content as current.** State the fetched date of every
  cited page. Prices, availability, schedules, and account state are never
  answered from the index — check the live source.
- **Public sources only.** Never use credentials, private accounts, or paid
  access the user did not approve. Never contact anyone on the user's behalf.
- **Approval before any outward action.** Indexing is read-only; anything
  that sends, posts, or publishes needs the user's explicit approval first.
- **Estimates are estimates.** Label them, with the basis.
- **Say what was not checked.** Every answer ends with run stats and a
  "what I did not check" section.
- **Bengali delivery for study/exam work.** HSC Chemistry answers and study
  material come back in Bengali script, including any files.

## Worked example

User: "Index the Supabase docs on auth, then tell me how email OTP login
works." Scoping picks the keyless path (no key on file), corpus
`docs.supabase.com/auth`, budget 20 pages. Crawl-build maps the auth section,
fetches the OTP pages with `browser.open`, and writes the index with
provenance `keyless-browser`. Query-answer answers from the indexed pages
only, citing each page and its fetched date, and says plainly that no
Firecrawl call ran. Refresh-maintain records the index as fresh for 30 days.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase.
- `browser.search` — keyless discovery; set the matching vertical when one
  applies (`news`, `sports`, `weather`, `finance`, `datetime`).
- `browser.open` — keyless page fetch; copy URLs verbatim from tool results,
  never guess them.
- `muse.exec` + `curl` — Firecrawl API calls only, only when
  `$FIRECRAWL_API_KEY` is set in the environment by the user.
- `muse.read` / `muse.write` — index files and manifests on disk.
- `muse.memory_search` — check what is already known about the topic from
  the user's own context before crawling; the user's own records outrank a
  web guess.
- Artifact tools — write the answer as a document when the user asked for a
  file.
