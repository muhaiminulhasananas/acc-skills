# Run Contract — Recursive Research

The deterministic contract every phase follows. If a phase and this contract
disagree, the contract wins.

## Run directory

`~/workspace/research/<slug>/` where `<slug>` is kebab-case, max 40 chars,
derived from the seed question.

```
research/<slug>/
├── estado.md              ← progress, metrics, metadata
├── hilos.md               ← thread tree (seed + follow-up threads, with depth + state)
├── fuentes-tier-1.md      ← most trusted sources consulted
├── fuentes-tier-2.md      ← high-confidence sources
├── fuentes-tier-3.md      ← sources used with caution
├── fuentes-rechazadas.md  ← sources evaluated and rejected (with reason)
├── hallazgos.md           ← consolidated findings
├── ciclo-01.md            ← checkpoint for cycle 1
├── ciclo-02.md
├── ciclo-N.md
├── sintesis.md            ← executive synthesis (on closing)
├── acciones.md            ← prioritised actionable checklist (on closing)
└── gaps.md                ← what is NOT known, contradictions, biases (on closing)
```

## Budgets (hard stops, not targets)

| Budget | quick | standard | deep |
|---|---|---|---|
| Threads (seed) | 1 | 3–5 | 5–6 |
| Max cycles | 1 | 8 | 12 |
| Follow-up threads per cycle | 0 | max 2 | max 2 |
| Max recursion depth | 0 | 3 | 3 |
| Searches per cycle | 6 | 10 | 12 |
| Pages read in full per cycle | 4 | 8 | 10 |
| Claims verified | — | top 25 | top 25 + critic read |

Token discipline: a cycle that finds nothing new twice in a row is a signal
to close, not to search harder. Never pad a run to use the budget. Never
retry a failed fetch more than twice; record it as unchecked instead.

## Source tiering

| Tier | Qualifies | WDM weight |
|---|---|---|
| **1** | Peer-reviewed papers in indexed journals (Scopus, Web of Science, PubMed, ACM, IEEE); books from academic publishers (MIT Press, Oxford UP, Cambridge UP, Springer); official standards documentation (W3C, IETF/RFC, ISO, IEEE, WHO, FDA); verifiable primary archives (national museums, university libraries, state archives); raw data from official statistical institutions | 5 |
| **2** | Official repositories of active, recognised projects; blogs/publications by citable authors (researchers, professionals with verifiable track record); talks at recognised conferences (with video and paper); Wikipedia *with* references to Tier 1/2 (treat as a reference aggregator, never as the finding itself); think-tank/consultancy reports with published methodology (Pew, Gartner, McKinsey Institute) | 3 |
| **3** | Blogs with internal citations to Tier 1/2; Stack Overflow / forum answers with high votes + citations; recorded interviews with identifiable experts; industry publications with clear authorship | 2 |
| **Reject** | No identifiable author; marketing without empirical data; SEO-spam aggregators; tutorials that cite no sources; social media without verifiable context; AI-generated content without documented human supervision | 0 |

Every source consulted is logged in its tier file with: title, URL, author,
date, tier assigned, justification. A Tier-3 source never supports a
decisive claim on its own.

## WDM (Weighted Decision Matrix)

Used for every non-trivial autonomous decision: thread selection, source
selection per cycle, and the close decision.

1. Enumerate 3+ viable alternatives.
2. Score each 1–5 on each criterion, multiply by the criterion weight, sum.
3. Pick the highest total — then run Munger inversion on the winner before
   committing.

### Thread-selection criteria

| Criterion | Weight | What it evaluates |
|---|---|---|
| Conceptual coverage | 4 | Does it cover a distinct dimension of the topic? |
| Diversity of perspectives | 3 | Does it bring different voices / schools? |
| Source accessibility | 3 | Do Tier 1/2 sources exist for this thread? |
| Relevance to the user | 4 | Does it align with the goal that motivated the research? |

### Source-selection criteria (per cycle)

| Criterion | Weight | Scale |
|---|---|---|
| Authority (Tier) | 5 | Tier 1 = 5 · Tier 2 = 3 · Tier 3 = 2 · Reject = 0 |
| Relevance to the current thread | 5 | 1–5 by semantic match |
| Accessibility | 3 | 5 = open full text · 3 = abstract + paywall · 1 = blocked |
| Recency appropriate to the field | 2 | Code: recent beats old · Classical philosophy: old stays relevant |
| Absence of conflict of interest | 3 | 5 = independent · 1 = funded by an interested party |

## Munger inversion

After every WDM pick, ask the inverted question before committing:

- What important thread / source am I ignoring?
- What absent perspective would make this research partial?
- What dissenting school or voice does not appear?
- What bias do all the selected sources share (only Anglophone, only one
  era, only one school)?
- What contrary opinion is documented? → Add at least 1 contradicting
  source per cycle if one exists.

If inversion reveals a critical missing thread, add it and re-run WDM.
If it reveals a shared bias, record it in `gaps.md` — do not hide it.

## Fitness function — closure verdict

The run closes with **reached** only when ALL of these hold:

1. **Coverage ≥80%** on every seed thread.
2. **≥3 Tier-1 sources per thread** (or Tier 1+2 combined where the field
   has few Tier-1 sources).
3. **Saturation ≤5%** for 2 consecutive cycles
   (`saturation = new findings this cycle / accumulated findings`).
4. **Munger inversion applied** to the consolidated knowledge: documented
   what is not known, what sources contradict, what biases were detected.
5. **Cross-thread synthesis:** ≥3 explicit connections between different
   threads recorded.
6. **Corroboration:** every decisive claim has 2+ independent sources.

If the cycle cap, a budget limit, or the user stops the run first, the
verdict is **not reached**, with the exact unmet criteria listed. Never
declare expertise the fitness function did not measure. Never call the
result "PhD level".

## Cycle checkpoint schema (`ciclo-NN.md`)

- Thread worked (label + depth)
- Sources consulted (with tier each)
- New findings (each: claim, source URLs, tier of strongest source)
- Connections to previous threads
- Open questions for next cycles (each phrased as a concrete next search —
  a vague question is not a gap, it is noise)
- Cycle stats: searches run, pages read, new findings count, saturation

## Salvage rules

- A failed step never discards the run. A failed search or unreadable page
  is recorded as unchecked, not retried endlessly (max 2 retries).
- If a cycle returns nothing new, that is data (saturation rising), not
  failure — record it and let the stop conditions decide.
- If the run must pause (user asks, session ends), write the checkpoint
  first, then stop. Resume reads `estado.md` + the last `ciclo-NN.md` +
  `hilos.md` and continues from the next cycle — never re-researches what
  is on disk.
- If sources conflict and the conflict cannot be resolved, both sides go in
  the synthesis with evidence and a credibility call — never silently drop
  the losing side.

## Anti-patterns — reject actively

1. **Flat search** — repeating queries with synonyms without deepening into
   real results.
2. **Ignoring Munger** — selecting sources only for comfort; inversion is
   mandatory.
3. **Missing checkpoint** — advancing cycles without dumping to disk.
4. **Tier 3 without references** — accepting a blog that does not cite
   Tier 1/2 explicitly.
5. **Self-declared expertise** — declaring a level (PhD or otherwise)
   without the fitness function measured; if one criterion fails, do not close
   as reached.
6. **Ignoring gaps** — closing without documenting what is not known; gaps
   are part of the deliverable.
7. **Intellectual condescension** — hiding controversies or contradictions
   "to keep the synthesis clean"; intellectual honesty IS the result.
8. **Blind trust in internal knowledge** — the agent's knowledge may be
   outdated; always verify against a source.
9. **Unbounded recursion** — spawning follow-up threads from curiosity
   instead of named gaps, or past depth 3.
10. **Single-source fact** — presenting a claim with one source as a finding.
