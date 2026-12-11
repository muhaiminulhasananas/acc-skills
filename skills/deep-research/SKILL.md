---
name: deep-research
description: Use when the user asks for a deep dive, an investigation, a sourced analysis, or going deeper on a topic — researching across multiple sources, comparing options or alternatives, analyzing trends, history, markets or industries, or reviewing literature or studies — even when they don't say the words "deep research". Delivers a comprehensive cited report built by parallel research agents with adversarial verification. Do NOT use for a single quick fact (answer with a web search directly), a live price, stock or availability check (check the live source directly), or a simple how-to question.
---

# Deep Research (Muse)

Turn one question into a sourced, fact-checked report — one phase at a time, one dedicated agent per phase, with a deterministic run contract underneath. The spine is Claude Code's `deep-research` workflow script (read in full from a GitHub mirror, 2026-11-16): fixed budgets, structured return schemas, URL dedup, a 3-vote adversarial round, and salvage paths. This version keeps that spine and raises every ceiling that capped depth — top-tier research systems read 20–100+ sources per run and re-check their decisive claims with fresh searches, so this one does the same — and adds what Claude's lacks: memory-first scoping, citation-chain upgrades to primary sources, a gap-analysis second wave that actually runs, a credibility rubric (frequency × recency × diversity) with a one-line credibility label per finding, live-state rules for prices and availability, and a handoff that persists the run so later sessions reuse it instead of re-researching it.

No performance number is claimed for this skill. It is built to be stronger by method — more checks, tighter contracts, fewer ways to be wrong — not by a measured multiple.

## When to use

- The user asks for a deep dive, an investigation, a sourced analysis, or to go deeper on a topic.
- The question needs several independent sources, a comparison of options, trends or history, markets or industries, or a review of literature or studies.
- The output should be a comprehensive report, not a one-line answer.

## When NOT to use

- A single quick fact — answer with `browser.search` directly.
- A live price, stock, availability, booking or account check — check the live source directly. Search snippets never establish those.
- A how-to or opinion question with no research burden — answer it directly.
- The user asked for a quick web check, not a report.

## Effort tiers — scale to the question

Read `references/run-contract.md` for the full contract. The tiers:

| Tier | When | Angles | Verification | Wave 2 |
|---|---|---|---|---|
| quick | One narrow question, user wants a fast sourced answer | 1 angle agent | None — answer directly with sources, and say plainly it is a quick check, not a verified report | No |
| standard | The default: a real question needing several sources | 4–6 angle agents | Full 3-vote round on the top 60 claims + fresh-search re-check of the top 5 decisive claims | Yes — whenever gap-analysis finds a real gap or a thin angle |
| deep | Strategic, contested, or high-stakes; user asked for exhaustive coverage | 6–8 angle agents | Full 3-vote round on the top 80 claims, 5-vote round on decisive claims + fresh-search re-check of the top 5 + a critic read of the draft report | Yes — always when any angle scores below full coverage, up to 3 targeted agents |

Never run a deep tier on a quick question. Never present a quick tier as a verified report.

## Phases — one subagent per phase

Every phase reads `references/run-contract.md` and follows it exactly. Every agent brief carries WHO, WHY, WHAT (with boundaries), TODAY's date, and HOW.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scoping | `skills/scoping/SKILL.md` | Turn the question into a scoped plan: check memory first, then decompose into MECE angles with boundaries, source maps, key numbers, and an effort tier |
| 2. Angle research | `skills/angle-research/SKILL.md` | Research one angle per agent in parallel: search broad-first, read sources in full, and write sourced evidence to disk |
| 3. Gap analysis | `skills/gap-analysis/SKILL.md` | Review all angle returns in one batch, score coverage per angle, and dispatch Wave 2 only when a real gap exists |
| 4. Verification | `skills/verification/SKILL.md` | Decide what is true: dedupe and rank claims, verify them with an adversarial vote, and label each finding's credibility |
| 5. Synthesis | `skills/synthesis/SKILL.md` | Write the one cited report from the verdicts: answer-first, with a verdict box, tables, and a critic read on deep tier |
| 6. Persist | `skills/persist/SKILL.md` | Persist the run to disk and hand over only the durable verified findings |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. Phase 2 is the exception: spawn one angle agent per angle, all in the same turn, each briefed with the angle-research sub-skill file. Wave 2 is the other exception: gap-analysis returns the dispatch plan, and the orchestrator spawns those 1–3 agents in one turn, then re-runs gap-analysis on their returns before verification starts. Do not poll for results — results arrive as handoffs; acknowledge the work and wait. A subagent's "success" report is never evidence on its own — verify the files and claims on disk before the next phase starts.

**Quick-tier routing:** a quick run is scoping → angle-research (1 agent) → synthesis, and synthesis delivers directly from the angle evidence. Gap-analysis, verification, Wave 2, and persist are skipped on quick runs — the answer is labelled plainly as a quick check, not a verified report.

## Worked examples

**Example 1 — standard tier.** User: "Is Foodi entering example-region a threat to ShopExample?" Scoping (memory first: example-region was dropped from ShopExample's rollout because Foodi is entering) decomposes into 4 MECE angles — Foodi's example-region plans, Foodi's current coverage and speed, ShopExample's example-region exposure, and alternatives ShopExample could use instead — and names the key numbers (Foodi's example-region launch date, coverage areas, delivery times). 4 angle agents run in parallel, each reading 5+ sources; gap-analysis scores one angle thin and dispatches a Wave 2 agent for it. Verification checks the top 60 claims, re-checks the 5 decisive ones with fresh searches, and kills the claim "Foodi launches in example-region in November" (single blog source, no primary) while confirming the entry from Foodi's own announcements. Synthesis delivers a Bengali report: verdict box with the answer and key numbers, a comparison table (Foodi vs ShopExample in example-region), findings with credibility labels, the killed claim in its own section, run stats, and "what I did not check".

**Example 2 — quick tier.** User: "What is the current SME grant loan interest rate?" Scoping picks the quick tier: 1 angle agent, no verification round, no Wave 2. The answer comes back with the rate, the source, and the date it was checked — labelled plainly as a quick check, not a verified report.

## Rules that never bend

- Public sources only. Never use credentials, private accounts, or paid access the user did not approve. Never contact anyone on the user's behalf as part of research.
- A search snippet is not a fact. A single source is not proof. A claim with one supporting source is UNVERIFIED, not a finding. A claim that fails verification stays out of the findings — it goes in the killed/unverified list.
- Every decisive claim needs 2+ independent sources. Sources that copy each other count as one.
- Never present a price, availability, schedule or account state as current unless the live source was checked for it. Say when each live fact was checked.
- Estimates are estimates: label them, with the basis.
- Read sources in full — don't skim. Replace blog, aggregator and encyclopedia citations with the primary source behind them. If sources conflict, report both sides with evidence and say which is more credible and why; never paper over uncertainty with confident-sounding prose.
- Evidence lives on disk (`~/workspace/research/<slug>/`), not in chat alone. Synthesis reads from the persisted evidence, never from memory alone.
- A failed step never discards the run — follow the salvage rules in the run contract.
- Say what was not checked. Every report ends with run stats and a "what I did not check" section.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; one angle agent per angle in phase 2 (parallel fan-out); up to 3 Wave 2 agents from gap-analysis.
- `browser.search` — discovery; set the matching vertical when one applies (`news`, `sports`, `weather`, `finance`, `datetime`). Broad-first: short 2–4 word queries, then narrow.
- `browser.open` — fetch page text; copy URLs verbatim from tool results, never guess them.
- `social.search` — public discourse angle when the question needs what people are saying (not a substitute for primary sources).
- `muse.memory_search` — check what is already known about the topic from the user's own context before searching the web; the user's own records outrank a web guess.
- `muse.memory_search` + memory-curator — phase 6 hands decisive verified findings to durable memory.
- Artifact tools — write the report as a document when the user asked for a file.
