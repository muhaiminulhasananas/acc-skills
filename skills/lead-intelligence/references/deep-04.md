# lead-intelligence — detailed reference 4

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Follow-Up Sequence

_Source area: `agents/outreach-drafter.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Follow-Up Sequence**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Writing Rules

_Source area: `agents/outreach-drafter.md`._

**Writing Rules** is where this skill earns its keep: relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules.

## Personalization Sources (from enrichment data)

_Source area: `agents/outreach-drafter.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Applied to **Personalization Sources (from enrichment data)**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Signal Scorer Agent

_Source area: `agents/signal-scorer.md`._

**Signal Scorer Agent** is where this skill earns its keep: derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

## Scoring Rubric

_Source area: `agents/signal-scorer.md`._

Relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules. Applied to **Scoring Rubric**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Search Strategy

_Source area: `agents/signal-scorer.md`._

Relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. For **Search Strategy**, write the expected behaviour down first, then implement to that note. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules.
