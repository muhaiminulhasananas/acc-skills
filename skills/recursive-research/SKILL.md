---
name: recursive-research
description: "Use when a question needs research that recurses — follow-up research into the gaps each round finds, until the question is answered or a stop condition hits. Seed a topic, decompose it into threads, and loop: research the least-covered thread, tier every source, spawn follow-up threads only from named gaps, verify claims against 2+ independent sources, and close with a measured verdict. Use for going deep on a topic, mapping a field and its gaps, or preparing a decision, paper or proposal. Do NOT use for a single quick fact (answer with a web search directly), a live price, stock or availability check (check the live source directly), or a question deep-research already covers in one pass with no follow-up gaps."
---

# Recursive Research (Muse)

One question, researched in loops — each loop finds gaps, and each gap spawns
follow-up research, until the question is answered or a stop condition hits.
The spine is Anjos2's `recursive-research` (v2.2.0, read in full from
`Anjos2/recursive-research`, 2026-11-16): seed threads chosen by WDM
(Weighted Decision Matrix) + Munger inversion, transparent source tiering,
a measurable close condition, and a disk checkpoint every cycle so a run
survives context compaction. This version keeps that spine and fixes what
it lacks: it is Muse-native, English (with Bengali delivery for study work),
memory-first instead of interrogating the user, bounded instead of infinite,
and verified instead of self-declared.

No performance number is claimed for this skill. It is built to be stronger
by method — tighter budgets, corroboration, explicit recursion limits, fewer
ways to be wrong — not by a measured multiple. It never declares "PhD level":
it reports a measured closure verdict, reached or not, with reasons.

## When to use

- The user wants to go deep on a topic and the first round of answers will
  clearly raise new questions worth chasing (a field, a competitor landscape,
  a technology, a decision with hidden unknowns).
- The user asks to map what is known *and* what is not known about something.
- The user is preparing a technical document, paper, proposal or submission
  and needs the gaps identified alongside the findings.
- The user says "keep digging", "what are we missing", "go deeper", or names
  a follow-up question that came out of earlier research.

## When NOT to use

- A single quick fact — answer with `browser.search` directly.
- A live price, stock, availability, booking or account check — check the live
  source directly. Search snippets never establish those.
- A one-pass deep dive with no expected follow-up gaps — use `deep-research`
  instead; it already runs angles, gap-analysis and verification in one pass.
- A how-to or opinion question with no research burden — answer directly.

## Effort tiers — scale to the question

Read `references/run-contract.md` for the full contract. The tiers:

| Tier | When | Threads | Max cycles | Verification |
|---|---|---|---|---|
| quick | One narrow question, user wants a fast sourced answer | 1 thread | 1 | None — answer directly with sources, labelled a quick check, not a verified report |
| standard | The default: a real question where answers will raise follow-ups | 3–5 threads | 8 | Full check on the top 25 claims (2+ independent sources each) |
| deep | Strategic, contested, or high-stakes; user asked for exhaustive coverage | 5–6 threads | 12 | Full check + a critic read of the draft synthesis |

Never run a deep tier on a quick question. Never present a quick tier as a
verified report. The cycle cap is a hard stop, not a target: most standard
runs close in 3–5 cycles when saturation hits.

## Phases — one subagent per phase

Every phase reads `references/run-contract.md` and follows it exactly. Every
agent brief carries WHO, WHY, WHAT (with boundaries), TODAY's date, and HOW.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scoping | `skills/scoping/SKILL.md` | Memory check first, at most 2–3 clarifying questions only if truly ambiguous, MECE decomposition into 3–6 threads with explicit boundaries, WDM + Munger on thread selection, effort tier, budgets and stop conditions set up front |
| 2. Cycle research | `skills/cycle-research/SKILL.md` | One cycle: pick the least-covered thread, WDM source pick, search and read sources in full, extract falsifiable claims, tier every source, write the cycle checkpoint to disk |
| 3. Gap analysis | `skills/gap-analysis/SKILL.md` | The recursion engine: coverage check, contradictions, named gaps — spawns follow-up threads (max 2 per cycle, max depth 3) only from named gaps, computes saturation |
| 4. Verification | `skills/verification/SKILL.md` | Consolidate and dedupe (normalised URLs), 2+ independent sources per decisive claim, adversarial check with default-to-refute, citation upgrade to primary sources, conflict adjudication |
| 5. Synthesis | `skills/synthesis/SKILL.md` | Checkpoint + synthesis, measured closure verdict against the fitness function, gaps and actions, resume/list modes, persist the run |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents don't inherit context). Sequential phases wait
for the previous handoff. Phase 2 runs once per cycle; after each cycle,
gap-analysis decides: spawn follow-up threads (recursion, bounded) and loop
back to phase 2, or hand over to verification when a stop condition hits.
Do not poll for results — results arrive as handoffs; acknowledge the work
and wait. A subagent's "success" report is never evidence on its own —
verify the files and claims on disk before the next phase starts.

## Stop conditions — checked after every cycle

The run closes when ANY of these hits (first one wins):

1. **Saturation:** new findings ≤5% of accumulated findings for 2 consecutive
   cycles (the original required 3; 2 is enough once verification runs, and
   it saves tokens).
2. **Coverage + corroboration:** every thread ≥80% covered AND ≥3 Tier-1
   sources per thread (or Tier 1+2 combined where a field has few Tier-1
   sources) AND every decisive claim has 2+ independent sources.
3. **Budget:** cycle cap reached (quick 1, standard 8, deep 12) or the
   per-cycle search budget is exhausted.
4. **User decision:** the user says stop, or picks "close here" at a
   checkpoint. Research is never infinite — it closes by decision, not by
   exhaustion.

When a stop condition hits, synthesis writes the closure verdict:
**reached** (all of 1–2 met) or **not reached** (budget or user stop first),
with the exact reasons and the open gaps. Never declare expertise the
fitness function did not measure.

## Worked examples

**Example 1 — standard tier.** User: "Is Foodi entering example-region a threat to
ShopExample?" Scoping (memory first: example-region was dropped from ShopExample's rollout
because Foodi is entering) decomposes into 4 threads — Foodi's example-region plans,
Foodi's current coverage and speed, ShopExample's example-region exposure, and
alternatives ShopExample could use instead. Cycle 1 researches Foodi's plans;
gap-analysis finds a named gap ("no date for the example-region launch, only a
hiring post") and spawns one follow-up thread on Foodi hiring/expansion
signals. Cycle 2 fills it; saturation hits in cycle 3. Verification kills
the claim "Foodi launches in example-region in November" (single blog source, no
primary) and confirms the entry from Foodi's own announcements. Synthesis
delivers a Bengali report: answer first, findings with confidence, the
killed claim in its own section, run stats, and "what I did not check".

**Example 2 — quick tier.** User: "What is the current SME grant loan interest
rate?" Scoping picks the quick tier: 1 thread, 1 cycle, no verification
round, no recursion. The answer comes back with the rate, the source, and
the date it was checked — labelled plainly as a quick check, not a verified
report.

**Example 3 — resume.** User: "Continue the ShopExample competitor research."
Synthesis (resume mode) reads `~/workspace/research/shop-example-competitors/estado.md`,
rebuilds the metrics, and restarts the loop from phase 2 at the next cycle
— no re-research of what is already on disk.

## Rules that never bend

- Public sources only. Never use credentials, private accounts, or paid
  access the user did not approve. Never contact anyone on the user's behalf
  as part of research. Never post, message, or reach out without the user's
  explicit per-use approval.
- A search snippet is not a fact. A single source is not proof. A claim with
  one supporting source is UNVERIFIED, not a finding. A claim that fails
  verification stays out of the findings — it goes in the killed/unverified list.
- Every decisive claim needs 2+ independent sources. Sources that copy each
  other count as one.
- Recursion is bounded: follow-up threads come only from named gaps, max 2
  per cycle, max depth 3 (seed → follow-up → follow-up-of-follow-up). A gap
  with no concrete next search is not a thread — it goes in `gaps.md`.
- Never present a price, availability, schedule or account state as current
  unless the live source was checked for it. Say when each live fact was checked.
- Estimates are estimates: label them, with the basis.
- Read sources in full — don't skim. Replace blog, aggregator and
  encyclopedia citations with the primary source behind them. If sources
  conflict, report both sides with evidence and say which is more credible
  and why; never paper over uncertainty with confident-sounding prose.
- Evidence lives on disk (`~/workspace/research/<slug>/`), not in chat alone.
  Synthesis reads from the persisted evidence, never from memory alone.
- A failed step never discards the run — follow the salvage rules in the run
  contract.
- Say what was not checked. Every report ends with run stats and a "what I
  did not check" section.
- Study and exam work is delivered in Bengali, including any files, because
  the user's HSC exams are in Bengali. Other work is delivered in the user's
  language for that conversation.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; one cycle agent per cycle; up to 2
  follow-up thread agents per cycle from gap-analysis.
- `browser.search` — discovery; set the matching vertical when one applies
  (`news`, `sports`, `weather`, `finance`, `datetime`). Broad-first: short
  2–4 word queries, then narrow.
- `browser.open` — fetch page text; copy URLs verbatim from tool results,
  never guess them.
- `social.search` — public discourse angle when the question needs what people
  are saying (not a substitute for primary sources).
- `muse.memory_search` — check what is already known about the topic from the
  user's own context before searching the web; the user's own records outrank
  a web guess.
- `muse.read` / `muse.write` / `muse.exec` — checkpoints and run state on disk.
- Artifact tools — write the report as a document when the user asked for a file.
