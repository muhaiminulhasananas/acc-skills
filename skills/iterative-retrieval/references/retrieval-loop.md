# Iterative Retrieval — Loop Mechanics, Scoring, and Handoffs

Depth reference for progressively refining context instead of guessing it in
one shot. Applies to subagent dispatch, fresh-session orientation, and
RAG-style code exploration alike.

## 1. Why one-shot retrieval fails

A subagent (or a fresh session) starts not knowing which files matter, what
patterns the codebase uses, or even its vocabulary. The three naive strategies
all fail: send everything (blows the context budget and buries signal), send
nothing (agent flails or hallucinates), guess what's needed (usually wrong in
exactly the place that matters). The fix is a short feedback loop: retrieve,
judge, learn the vocabulary, retrieve again — capped, so it cannot spin.

## 2. The four phases

### Phase 1 — Dispatch (broad on purpose)
Start from intent, not precision: candidate path patterns, seed keywords from
the task wording, and excludes for known noise (tests, fixtures, generated
code — unless the task is about them).

```js
const query = {
  patterns: ['src/**/*.ts', 'lib/**/*.ts'],
  keywords: ['authentication', 'user', 'session'],
  excludes: ['*.test.ts', '*.spec.ts'],
};
const candidates = await retrieveFiles(query);
```

Over-specifying the first query is the classic mistake: you encode your wrong
guess about terminology into the search and confirm it.

### Phase 2 — Evaluate (score, explain, name gaps)
For each candidate record path, a 0–1 relevance score, a one-line reason, and
what context is still missing. Scoring bands:

| Band | Meaning | Action |
|---|---|---|
| 0.8–1.0 | Directly implements the target behaviour | Keep; mine it for new terms |
| 0.5–0.7 | Related patterns, types, callers | Keep as supporting context |
| 0.2–0.4 | Tangential | Note and drop unless gaps remain |
| 0–0.2 | Noise | Exclude explicitly so it is never re-fetched |

Judge by file role, recency, and authority: source code outranks docs, docs
outrank comments, comments outrank chat. A stale design doc describing
behaviour the code no longer has is negative context.

### Phase 3 — Refine (learn from the hits)
Build the next query from evidence: add path patterns discovered in
high-relevance files, add the codebase's own terminology (the single biggest
win — see Example 2), exclude confirmed-irrelevant paths, and list focus
areas from the named gaps, deduplicated.

```js
function refine(evaluation, prev) {
  return {
    patterns: [...prev.patterns, ...extractPatterns(evaluation)],
    keywords: [...prev.keywords, ...extractKeywords(evaluation)],
    excludes: [...prev.excludes,
      ...evaluation.filter(e => e.relevance < 0.2).map(e => e.path)],
    focusAreas: [...new Set(evaluation.flatMap(e => e.missingContext))],
  };
}
```

### Phase 4 — Loop with a hard cap
Repeat for at most **3 cycles**, then proceed with the best context found.
Stop early when you hold at least ~3 high-relevance (≥0.7) sources and no
critical gaps remain, or when a cycle adds under ~10% new relevant material —
diminishing returns mean the framing question is as answered as retrieval can
make it. Merge context across cycles; never discard a 0.9 because cycle 2
found different files.

```js
async function iterativeRetrieve(task, maxCycles = 3) {
  let query = initialQuery(task), best = [];
  for (let cycle = 0; cycle < maxCycles; cycle++) {
    const evaluation = evaluate(await retrieveFiles(query), task);
    const high = evaluation.filter(e => e.relevance >= 0.7);
    best = mergeContext(best, high);
    if (high.length >= 3 && !hasCriticalGaps(evaluation)) return best;
    query = refine(evaluation, query);
  }
  return best; // proceed; report gaps rather than looping forever
}
```

## 3. Worked examples

**Bug fix — "auth token expiry".** Cycle 1: search token/auth/expiry under
`src/**` → `auth.ts` (0.9), `tokens.ts` (0.8), `user.ts` (0.3, excluded).
Refine adds "refresh" and "jwt" learned from the hits. Cycle 2 finds
`session-manager.ts` (0.95) and `jwt-utils.ts` (0.85). Two-plus high-relevance
files, no critical gap → stop. Final context: four files, each cited.

**Feature — "add rate limiting".** Cycle 1: search rate/limit/api in routes →
nothing; the codebase says "throttle". That zero result is information, not
failure: refine with throttle/middleware. Cycle 2: `throttle.ts` (0.9),
middleware index (0.7); gap = router wiring. Cycle 3: router setup (0.8).
Stop at cap with sufficient context. Lesson: cycle 1's real job is vocabulary
discovery.

**Export timeout (noisy start).** Cycle 1: grep `export` → 400 hits. Evaluate:
the job class and its timeout config are central, the rest is noise — discard
explicitly. Cycle 2: search the job name, the config key, and recent commits
touching both → a chunk-size change last week. Cycle 3: that PR's discussion
reveals the intended batch limit. Brief cites job, config, PR; unknown:
production chunk-size value.

## 4. Embedding the loop in an agent prompt

```markdown
Retrieving context for this task:
1. Start with a broad keyword/pattern search.
2. Score each hit 0–1 with a one-line reason; drop <0.2 permanently.
3. Name what is still missing; extract new identifiers from good hits.
4. Refine and repeat, max 3 cycles; stop early at ≥3 hits scoring ≥0.7
   with no critical gaps.
5. Return the brief (below), not raw file dumps.
```

## 5. Handoff format (what the receiving agent actually needs)

- Answer-shaped summary, 5–10 lines, framed against the original question.
- Key sources with paths/links and one-line relevance each; every claim cited.
- Decisions and constraints already made, so they are not re-litigated.
- Known unknowns and dead ends already searched (prevents re-running them).
- Budget note: how much context this brief consumes.

Paste 30 relevant lines, not whole files. Provenance is part of the product:
an uncited claim in the brief is indistinguishable from a hallucination.

## 6. Edge cases

- **Zero hits cycle 1**: broaden patterns, drop excludes, try synonyms and
  the domain's other vocabulary before concluding the thing doesn't exist.
- **Everything scores high**: your query is matching a ubiquitous term
  (e.g. `config`); add a discriminating keyword from the task's verb.
- **Contradictory sources**: prefer code over docs, newer over older, and
  surface the contradiction in the brief instead of silently picking one.
- **Context budget tiny**: keep only ≥0.8 sources plus gap list; a precise
  gap list is more useful than mediocre filler.
- **Retrieval over history/chat**: same loop; authority ranking matters even
  more, and dates must be checked before treating a decision as current.
- **Stuck at cap**: report known / missing / best next query. Never fabricate
  the missing context to make the brief look complete.

## 7. Best practices, condensed

Start broad, narrow progressively · first cycle teaches terminology — budget
for it · track gaps explicitly; they drive refinement · "good enough" (3
strong sources) beats exhaustive (10 mediocre) · exclude confidently and
permanently · cap the loop · cite everything.

Related: continuous-learning style skills (patterns that improve retrieval
over time); search-first (same loop pointed at external solutions).
