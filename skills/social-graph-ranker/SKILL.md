---
name: social-graph-ranker
description: Rank a person's existing connections by warm-introduction value toward a target set, using weighted bridge scoring with hop decay and responsiveness adjustment, and identify where no warm path exists. Use when deciding who to ask for intros, mapping a network against target people or companies, or explaining the ranking math — not for cold outreach campaigns.
---

# Social Graph Ranker

Given people you already know and people you want to reach, who is best
placed to bridge the gap? This skill answers with transparent arithmetic over
the user's own network — and is explicit about where the graph has no path,
so effort goes to introductions that can actually happen.

## Consent and data boundaries

- Work only with network data the user provides or exports from their own
  accounts through sanctioned means. No scraping against platform terms, no
  buying contact data, no inferring private attributes (health, politics,
  religion, finances) to weight people.
- Rankings are decision support for the user, never messages sent on their
  behalf. An introduction ask still needs the connector's willing consent —
  a high score is not permission, and the ask should make declining easy.
- Keep the data local and minimal: names, roles, connection edges, and the
  user's own interaction history are enough. Delete exports when done if the
  user asks.

## Inputs

- **Targets** with weights: people, companies, or an ideal-profile definition,
  weighted by fit (role, industry, geography, timing, likelihood to respond).
- **Mutuals:** the user's direct connections, with edges to targets where known.
- **Relationship strength** per mutual: recency and warmth of interaction,
  normalized to 0–1. A dormant connection from a decade ago is not a bridge.
- **Parameters:** hop decay and second-order discount (below), stated in the
  output so the user can challenge them.

## The model

For mutual `m` and target set `T` with weights `w(t)` and shortest-path
distance `d(m,t)` in hops:

```text
base(m)     = Σ_t w(t) · λ^(d(m,t) − 1)        λ ≈ 0.5
extended(m) = base(m) + α · Σ over people m knows that you don't,
              of their discounted target reach   α ≈ 0.3
rank(m)     = extended(m) · (1 + β · strength(m))  β ≈ 0.2
```

A direct connection to a target contributes its full weight; each extra hop
halves it. Second-order reach counts, but discounted twice — once by α and
once by the extra hop — because an intro through a stranger to your mutual
rarely happens. Strength adjusts the final order; it should break ties and
surface warm paths, not let a close friend with no relevant edges outrank a
well-placed acquaintance. If it does, β is too large.

### Worked example

Targets: A (weight 10), B (weight 6), C (weight 4).
Mutual Maya knows A directly and B through one intermediary; strength 0.8.
Mutual Jon knows B and C directly; strength 0.3.

```text
base(Maya) = 10·1 + 6·0.5 = 13.0   rank = 13.0 · 1.16 = 15.1
base(Jon)  = 6·1 + 4·1   = 10.0   rank = 10.0 · 1.06 = 10.6
```

Maya first — she reaches the heaviest target directly. But if A matters less
than B and C combined for this quarter, re-weight the targets and re-rank;
the model's job is to make that tradeoff visible, not to hide it.

## Workflow

1. Build and weight the target set with the user; challenge weights that
   reflect fame rather than fit.
2. Assemble the graph from provided data; mark edges as confirmed or assumed.
   Assumed edges (same company, same event) get flagged, not silently trusted.
3. Compute base, extended, and rank scores; sort into tiers: **ask now**
   (high rank, direct path), **conditional** (one extra hop or weak strength —
   warm the relationship first), **no warm path** (targets nobody reaches).
4. For each top mutual, name their best targets and the concrete path, plus a
   suggested ask the user can edit — specific, low-pressure, easy to decline.
5. For no-path targets, recommend honestly: build a genuine connection first,
   approach directly with a relevant reason, or drop the target. Never dress
   up cold outreach as a warm intro.

## Sensitivity checks

Re-run with λ at 0.3 and 0.7. If the top tier changes completely, the ranking
is parameter-driven, not graph-driven — say so and show both orderings.
Likewise, remove the single heaviest target and confirm the list still makes
sense; a ranking hostage to one weight is a weighting discussion, not a result.

## Pitfalls

- **Treating the graph as complete.** Platform exports miss offline
  relationships; ask who the user knows that the data does not show.
- **Optimizing for reach over relevance.** A mutual connected to everyone is
  often willing to introduce no one; strength and past intro behavior matter.
- **Asking the same bridge repeatedly.** Track asks; burning a connector for
  low-weight targets destroys future high-value paths.
- **Presenting scores as precision.** Two decimal places on guessed weights
  is theater. Round, tier, and show the reasoning.

## Verification gate

- [ ] Data came from the user or sanctioned export; no scraped or bought data
- [ ] Target weights, λ/α/β, and assumed edges stated in the output
- [ ] Every top recommendation names the path and the best target
- [ ] No-path targets reported plainly with honest next options
- [ ] Sensitivity check run; parameter-driven rankings flagged
- [ ] Nothing sent to anyone; asks drafted for the user's own review

## Reference

Detailed material: `references/scoring-details.md` — read it when implementing or reviewing in depth.
