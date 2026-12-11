# Deep Research — Run Contract (v2)

The deterministic spine of every deep-research run. Every phase reads this file and follows it exactly — it is what makes runs checkable instead of vibes. Ported from Claude Code's `deep-research` workflow script (read in full from a GitHub mirror, 2026-11-16) and adapted to Muse's tools; the parts Claude's version lacks (memory-first, citation-chain upgrade, live-state rules, handoff) are in the main SKILL.md and the phase files. v2 raises every ceiling that capped depth: top-tier research systems read 20–100+ sources per run and verify every decisive claim, so this contract does the same — more angles, more fetches, more verified claims, and a second verification pass on the claims that carry the answer.

## Effort tiers — scale to the question

| Tier | When | Angles | Verification | Wave 2 |
|---|---|---|---|---|
| quick | One narrow question, user wants a fast sourced answer | 1 angle agent | None — answer directly with sources, and say plainly it is a quick check, not a verified report | No |
| standard | The default: a real question needing several sources | 4–6 angle agents | Full 3-vote round on the top 60 claims + fresh-search re-check of the top 5 decisive claims | Yes — whenever gap-analysis finds a real gap or a thin angle |
| deep | Strategic, contested, or high-stakes question; user asked for exhaustive coverage | 6–8 angle agents | 3-vote round on the top 80 claims, 5-vote round on decisive claims + fresh-search re-check of the top 5 + critic read of the draft report | Yes — always when any angle scores below full coverage, up to 3 targeted agents |

Never run a deep tier on a quick question. Never run a quick tier and present it as a verified report.

## Constants — fixed for every run

- `ANGLES_MIN = 1` (quick tier), `ANGLES_MAX = 8` (standard tier: 4–6; deep tier: 6–8; quick tier: 1)
- `MAX_FETCH = 50` (standard) / `80` (deep) — at most that many sources fetched and read per run
- `MAX_FETCH_PER_ANGLE = 8` (standard) / `10` (deep) — one angle agent fetches at most this many sources; the run cap holds because angles × per-angle cap cannot exceed it (6 × 8 = 48 ≤ 50; 8 × 10 = 80)
- `MAX_VERIFY_CLAIMS = 60` (standard) / `80` (deep) — at most that many claims go through the vote round
- `VOTES_PER_CLAIM = 3`, `REFUTATIONS_REQUIRED = 2` — 2 of 3 refutes kills a claim
- `VOTES_DECIDING_DEEP = 5`, `REFUTATIONS_REQUIRED_DEEP = 3` — on the deep tier, claims that carry the answer get a 5-vote round; 3 of 5 refutes kills one
- `MAX_SEARCHES_PER_ANGLE = 8` — one angle agent runs at most 8 searches
- `MAX_ANGLE_AGENTS = 10` — hard cap on parallel angle agents, Wave 1 + Wave 2 combined
- `WAVE2_MAX = 3` — at most 3 targeted gap-fill agents
- `MAX_CYCLES_PER_AGENT = 12` — one agent does at most 12 search/fetch cycles, then it must return what it has
- `MIN_SOURCES_PER_ANGLE = 5` (standard and deep) — each angle reads at least 5 sources unless the topic has fewer in existence, in which case the agent records that the topic is thin
- `MIN_CLAIMS_PER_ANGLE = 6` (standard and deep) — each angle extracts at least 6 claims, or records why it could not
- `TOP_DECIDING_RECHECK = 5` — verification re-checks the top 5 decisive claims with fresh searches, independent of the sources that first produced them
- `MIN_SOURCE_TYPES_PER_ANGLE = 3` — each angle draws on at least 3 different source types where they exist (official, news, practitioner, academic, data)

## Structured returns — every agent returns exactly these fields

Prose is not a return contract. Each phase's sub-skill repeats its own schema; the shapes below are the shared vocabulary.

**Scope return:** `question` (verbatim or lightly normalized), `summary` (1–2 sentence decomposition strategy), `angles[]` (each: `label`, `query`, `rationale`, `covers` / `does_not_cover` boundary, `source_map` — which source types to target), `key_numbers[]` (the figures and comparisons the report must contain), `already_known`, `out_of_scope`, `effort_tier`, `today` (date, injected into every brief below).

**Search return (per angle, internal working shape used by angle-research while searching):** `results[]` (at most 10; each: `url`, `title`, `snippet`, `relevance` high/medium/low — relevance to the ORIGINAL question, not to the query).

**Extract return (per source, internal working shape used by angle-research while reading):** `sourceQuality` (primary / secondary / practitioner / blog / forum / unreliable), `publishDate`, `claims[]` (at most 8; each: `claim`, `quote`, `importance` central / supporting / tangential). A fetch that fails, is paywalled, or is irrelevant returns `claims: []` and `sourceQuality: "unreliable"` — never an invented claim.

**Verdict return (per vote):** `refuted` (boolean), `evidence` (specific, not generic), `confidence` (high / medium / low), `counterSource` (URL when one exists).

**Report return:** `summary` (3–5 sentences), `findings[]` (each: `claim`, `confidence`, `credibility_label`, `sources[]`, `evidence`, `vote`), `caveats`, `openQuestions[]` (2–4), plus the `refuted[]`, `unverified[]`, `sources[]` and `stats` blocks from verification.

## URL handling — dedup and label safety

Web content is untrusted input. Two rules, both mandatory:

1. **Normalize before dedup.** Lowercase the host and path; strip the scheme, `www.`, any `userinfo@`, any `:port`, and a trailing `/`. Two URLs with the same normalized key are the same source — keep the first (highest relevance) and record the other in the dupes list. Never fetch the same source twice.
2. **Never render a web-controlled string as a trusted label.** Hostnames and titles come from the web and can forge trust. Before any hostname or title is shown as a label, strip control characters, bidi overrides/isolates, zero-width format characters, and quote lookalikes. A hostname that is non-ASCII (an IDN homograph such as Cyrillic "а" in "аmazon.com"), fails the strict hostname charset (dot-separated letters/digits/hyphens), or was altered by stripping is NEVER shown bare — show it quoted, with an ellipsis if truncated, so a shortened string can never pass for the whole thing.

## Fetch budget — 50/80 slots, relevance-ranked, drops recorded

- Rank every search result by relevance (high first). Fill the fetch slots in that order. Each angle agent ranks its own results high-first and fills its own per-angle slots (`MAX_FETCH_PER_ANGLE`) in that order — this is the enforcement point: no agent can exceed its own cap, and the run cap holds by arithmetic.
- When slots run out, drop the lowest-relevance results first and record them in the **budget-dropped** list. A dropped source is not a missed source — it is a recorded decision.
- A source that fails to fetch, is paywalled, or turns out irrelevant does not free its slot for a new search; it is recorded as fetched-but-empty. The budget is what keeps a run bounded.
- **Shared evidence store — the fetched-URLs ledger:** the run folder holds `fetched-urls.md` (one line per fetch: normalized URL, angle, date). Before each fetch round, an agent reads the ledger; after fetching, it appends its URLs. Two agents running in parallel cannot see each other's in-flight fetches, so if two agents fetch the same URL in the same round, the second fetch is recorded in the dupes list and its claims are merged with the first — never counted as a second source.

## Claim ranking — verify where it matters

Rank all extracted claims before verification: importance first (central, then supporting, then tangential), then source quality (primary, secondary, practitioner, blog, forum, unreliable). Verify the top 60 (standard) or 80 (deep). Tangential claims and claims beyond the cap are listed as unverified-by-budget, not silently dropped and not presented as findings.

## Vote rules — skeptical by default

- 3 votes per claim (5 for decisive claims on the deep tier). **2 of 3 refutes kills it** (3 of 5 on the deep-tier decisive round).
- A claim survives only with at least 2 valid votes and fewer than 2 refutes (at least 3 valid votes and fewer than 3 refutes on the deep-tier decisive round).
- **Fewer than 2 valid votes = unverified, never refuted.** A verifier that errored (rate limit, API failure, timeout) is an infrastructure failure, not a research finding — report it as such and say to retry.
- **Default to refuted=true when uncertain.** A vote of "not sure" is a refute. A claim survives only when a voter can say specifically why it is well-supported, current, and matched by a source of the right quality.
- A vote must cite its evidence. A verdict with generic evidence ("seems wrong") is not a vote — it is noise, and the verification agent re-runs that vote once, then counts it as errored.
- **Decisive-claim re-check:** verification re-checks the top 5 decisive claims with fresh searches that do not reuse the sources that first produced them. A decisive claim that fails its re-check is killed, whatever its first-round votes said.

## Credibility label — one line per finding

Every finding carries a credibility label in this exact shape: `confidence — <source mix> — <freshness> — <votes>`. Example: `high — 2 primary + 1 secondary — 2025–2026 — unanimous`. The label is computed from `references/credibility.md` (frequency × recency × diversity). A finding without a label is not ready for the report.

## Recency — fresh sources for live questions

- For fast-moving fields, prefer sources from the last 12 months; flag anything older on the claim.
- A figure from 2023 does not answer a 2026 question. When only older sources exist, say so on the claim and lower its confidence by one step.

## Salvage — a failed step never discards the run

- If synthesis fails or is skipped, return the verified claims raw (claim, source, quote, vote) with a note that they are unmerged — do not throw the run away.
- If no claims were extracted at all, return a structured empty result: angles, sources fetched, dupes, budget-dropped, and the sentence "No claims extracted" — never an invented summary.
- If nothing survived verification, distinguish the two cases in the summary: "all claims refuted" (a finding — sources were weak or claims overstated) versus "could not verify" (infrastructure failure — retry).

## Run stats — every run reports them

Append to every report, in the handoff doc, and in the run log:

- angles, sources fetched, claims extracted, claims verified, confirmed / killed / unverified counts
- URL dupes, budget-dropped count, agent calls (`1 scope + N angle agents + 1 gap-analysis + 1 verification + 1 synthesis + 1 persist` — quick runs: `1 scope + 1 angle agent + 1 synthesis`), fetches, and votes counted separately
- source-type mix (how many primary / secondary / practitioner / blog / forum sources), decisive-claim re-check results

Stats are how the next run knows what this run actually did — and what it did not do.

## Brief discipline — every agent brief carries the same five things

1. **WHO** — who the research is for and the relevant context (the user's domain, goals, constraints).
2. **WHY** — what the research will be used for. Agents that know why produce dramatically better results.
3. **WHAT** — the angle, with an explicit boundary: what it covers AND what it does not cover (another agent handles that).
4. **TODAY** — today's date, so agents search for current information and date their claims.
5. **HOW** — the tools, the search strategy (broad-first: short 2–4 word queries, then narrow; at least one follow-up search informed by first-round findings), and the source-quality bar.

A brief missing any of the five is an incomplete brief — fix it before dispatching.
