# lead-intelligence — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Stage 4: Enrichment

_Source area: `SKILL.md`._

**Stage 4: Enrichment** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `30 days`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Enrichment Sources

_Source area: `SKILL.md`._

Relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. For **Enrichment Sources**, write the expected behaviour down first in terms of `GitHub`, `LinkedIn`, then implement to that note. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules.

## Stage 5: Outreach Draft

_Source area: `SKILL.md`._

**Stage 5: Outreach Draft** is where this skill earns its keep: separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Channel Rules

_Source area: `SKILL.md`._

Relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules. Applied to **Channel Rules**, the concrete surface is `LinkedIn`.

## Warm Intro Request (to mutual)

_Source area: `SKILL.md`._

Treat the API contract as versioned and observable: stable field names, explicit error shapes, timeouts, and provenance (source, retrieval time, freshness) on every response you consume or produce. Applied to **Warm Intro Request (to mutual)**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Direct Cold Outreach (to target)

_Source area: `SKILL.md`._

Relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. For **Direct Cold Outreach (to target)**, write the expected behaviour down first, then implement to that note. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules.

## Execution Pattern

_Source area: `SKILL.md`._

Start **Execution Pattern** from the contract, not from habit. Relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules. Concretely, `LinkedIn` must keep their documented meaning.

## Anti-Patterns

_Source area: `SKILL.md`._

**Anti-Patterns** is where this skill earns its keep: relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. The identifiers that pin it down are `LinkedIn`. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules.

## Configuration

_Source area: `SKILL.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Configuration**, write the expected behaviour down first in terms of `X_BEARER_TOKEN`, `X_ACCESS_TOKEN`, `X_ACCESS_TOKEN_SECRET`, `X_CONSUMER_KEY`, `X_CONSUMER_SECRET`, `EXA_API_KEY`, `LINKEDIN_COOKIE`, `APOLLO_API_KEY`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Agents

_Source area: `SKILL.md`._

Relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. For **Agents**, write the expected behaviour down first in terms of `agents/`, then implement to that note. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules.

## Example Usage

_Source area: `SKILL.md`._

Relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. For **Example Usage**, write the expected behaviour down first, then implement to that note. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules.

## Related Skills

_Source area: `SKILL.md`._

Start **Related Skills** from the contract, not from habit. Relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules. Concretely, `brand-voice`, `connections-optimizer` must keep their documented meaning.

## Output Format

_Source area: `agents/mutual-mapper.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Applied to **Output Format**, the concrete surface is `WARM`, `PATH`, `REPORT`, `MUTUAL`, `LEADERBOARD`, `mutual_handle`, `mutual_a`, `mutual_b`.

## Mutual Mapper Agent

_Source area: `agents/mutual-mapper.md`._

Start **Mutual Mapper Agent** from the contract, not from habit. Relevance beats volume: a small list of people with a real signal and a warm path outperforms a blast. Score transparently, personalise from evidence, and respect consent, rate limits and platform rules.
