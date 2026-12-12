# Scoring Details (social-graph-ranker reference)

## Data assembly
Sources the user controls: platform connection exports, address book,
CRM, past intro history. Normalize identities across platforms (same person
on X and LinkedIn is one node; merging wrongly invents paths). Record edge
provenance: confirmed (mutual connection, known relationship) vs assumed
(same employer/event/community). Assumed edges may inform exploration but
must be labeled in output and excluded from "ask now" tier paths.

## Target weighting rubric (example)
| Signal | Suggested weight contribution |
| --- | --- |
| Role/title fit for the goal | 0–4 |
| Company/industry fit | 0–3 |
| Timing (recent role change, funding, hiring) | 0–2 |
| Geographic/timezone practicality | 0–1 |
| Responsiveness likelihood | multiplier 0.5–1.0 |
Weights are the user's priorities made explicit; re-weighting and re-ranking
is a feature. Show the weight table in the report.

## Formulas and parameters
```text
base(m)     = Σ_t w(t) · λ^(d(m,t) − 1)              λ default 0.5
extended(m) = base(m) + α · Σ_{m' in N(m)\M} Σ_t w(t) · λ^(d(m',t))
                                                     α default 0.3
rank(m)     = extended(m) · (1 + β · strength(m))    β default 0.2
```
- d = shortest hop distance mutual→target; direct = 1, contribution full.
- N(m)\M = people the mutual knows that the user does not (second-order).
- strength in [0,1] from recency/frequency/warmth of user–mutual contact.
Parameter guidance: λ 0.3 = only direct paths matter; 0.7 = generous to
long chains (rarely realistic for intros). α above ~0.5 overvalues strangers.
β above ~0.3 lets friendship outrank position.

## Worked example with second order
Targets A=10, B=6, C=4. Maya: direct to A, one intermediary to B,
strength 0.8; also knows Priya (not user's mutual) who is direct to C.
Jon: direct to B and C, strength 0.3.
```text
base(Maya)     = 10 + 6·0.5 = 13.0
extended(Maya) = 13.0 + 0.3 · (4 · 0.5^1) = 13.6   [Priya→C, d=1 in sum]
rank(Maya)     = 13.6 · 1.16 = 15.8
base(Jon)      = 6 + 4 = 10.0;  rank = 10.0 · 1.06 = 10.6
```
Tiering: Maya ask-now (A), Jon ask-now (B/C) or conditional by strength,
any target with no path listed under no-warm-path with honest options.

## Output shape
```text
SOCIAL GRAPH RANKING
Priority set: ...  Platforms: ...  λ/α/β: 0.5/0.3/0.2
Top bridges: mutual, base/extended/rank, best targets, path, suggested ask
Conditional paths: mutual, reason, extra hop/weakness, warming step
No warm path: target, recommendation (build connection / direct / drop)
Assumed edges used: list, or none
```

## Graph gap analysis
Clusters of targets with no bridges reveal network holes worth filling
deliberately (join the community, attend the event, publish in the space) —
genuine presence, not connection farming. Track gap closure over time;
re-rank after major network changes rather than on a fixed schedule.

## Fairness and misuse guards
- Do not weight by inferred sensitive attributes; role/company/geography/
  responsiveness only, from data the user legitimately holds.
- Do not generate deceptive intro requests (false premises, impersonation,
  manufactured mutual context). Drafts are honest and easy to decline.
- Respect platform terms for data access; no scraping, no purchased graphs.
- Scores stay private to the user; publishing rankings of named people is
  a relationship-destroying act, not a deliverable.
