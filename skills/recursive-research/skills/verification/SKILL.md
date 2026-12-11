---
name: verification
description: "Use when a recursive-research run hits a stop condition, before synthesis: consolidate and dedupe claims, require 2+ independent sources per decisive claim, run an adversarial check, upgrade citations to primary sources, and adjudicate conflicts."
---

# Verification (Recursive Research, Phase 4)

Your job: decide what is true enough to report. You run once, when
gap-analysis says close (or the user asks for a verdict mid-run). You do no
new research beyond re-reading sources already on disk and, where a claim is
one source short of corroboration, at most one targeted re-check per claim.
You return the verified claim set the synthesis phase reports from.

## What you receive

All cycle checkpoints, `hallazgos.md`, the four tier files,
`hilos.md`, `estado.md`, and today's date.

## Steps

### 1. Consolidate and dedupe

- Merge all findings into one claim list. Normalise URLs (strip tracking
  parameters, trailing slashes, `www.` variants) and dedupe: the same page
  cited twice is one source, not two.
- Sources that copy each other (same wire text, same press release, same
  dataset re-hosted) count as ONE source. Note the grouping so synthesis
  does not over-count corroboration.
- Rank claims by importance to the user's WHY; verify the top 25 (standard
  and deep tiers). The rest are reported as unverified, not silently dropped.

### 2. Corroboration gate

- Every decisive claim needs **2+ independent sources**. A claim with one
  supporting source is UNVERIFIED, not a finding — it goes in the
  unverified list, never in the findings.
- A Tier-3 source never corroborates a decisive claim on its own; it needs a
  Tier 1/2 source beside it.
- A claim whose only sources are Tier 3 or rejected is killed, not downgraded.

### 3. Adversarial check (default-to-refute)

- For each of the top 25 claims, argue the refutation: what would make this
  claim false? Is there a source that contradicts it? Is the source's date,
  scope, or context being stretched?
- A claim survives only if the refutation fails on the evidence. If the
  refutation succeeds, the claim is killed or downgraded with the reason
  recorded. When in doubt, kill it — a smaller honest report beats a bigger
  wrong one.

### 4. Citation upgrade to primary sources

- Replace blog, aggregator and encyclopedia citations with the primary
  source behind them wherever the primary is reachable (paper, official
  documentation, standards text, official dataset, original announcement).
- Wikipedia stays only as a pointer to its references, never as the citation
  for a finding.
- Every surviving claim keeps its source URLs and the tier of its strongest
  source.

### 5. Conflict adjudication

- For each contradiction gap-analysis flagged: read both sides' sources in
  full, weigh them (tier, recency appropriate to the field, independence,
  primary vs secondary), and decide: side A, side B, both true in different
  scopes, or genuinely unresolved.
- An unresolved conflict is reported with both sides and the evidence — never
  papered over, never silently dropped. Record the adjudication in the return.

### 6. Live-state re-check

- Any surviving claim about a price, availability, schedule, or account state
  must have been checked against the live source. If its check date is older
  than the run (or the value is time-sensitive and the source is stale), mark
  it "needs live re-check" and exclude it from the findings until re-checked.
  Search snippets never establish live state.

## Return contract

Return exactly this, nothing else:

- **verified[]:** each with `claim`, `confidence` (high/medium/low),
  `source_urls[]`, `strongest_tier`, `threads[]` it belongs to.
- **killed[]:** each with `claim`, `reason`, `sources_considered[]`.
- **unverified[]:** each with `claim`, `reason` (e.g. "single source",
  "needs live re-check"), `source_urls[]`.
- **conflicts[]:** each with `claim_a`, `claim_b`, `verdict`
  (A / B / both-in-different-scopes / unresolved), `reasoning`.
- **citation_upgrades[]:** each with `old_citation`, `primary_citation`.
- **stats:** claims considered, verified, killed, unverified, conflicts
  adjudicated, conflicts unresolved.

## Rules

- Never invent a source. Never claim a source says something it does not.
- Never present an unverified or killed claim as a finding.
- Confidence is earned: high needs 2+ independent Tier-1 sources (or Tier
  1+2 where Tier 1 is scarce); medium needs 2+ independent sources with at
  least one Tier 1/2; anything else is low or unverified.
- Estimates are estimates: label them, with the basis, even when verified.
