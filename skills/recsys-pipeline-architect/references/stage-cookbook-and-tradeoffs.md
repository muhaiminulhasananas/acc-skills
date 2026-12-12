# Stage cookbook and trade-off decisions

Companion to the main skill: a spec-and-scaffold method for any system that
picks the top K items for a (user, context) — feeds, CMS ranking, RAG
rerankers, task prioritizers, notification triage, search reranking, ad
ranking. The six-stage pattern (Source → Hydrator → Filter → Scorer →
Selector → SideEffect) was popularized by xAI's open-sourced For You
algorithm (`github.com/xai-org/x-algorithm`, Apache 2.0); this is an
independent reimplementation of the pattern, no code copied. Upstream skill
repo: `github.com/mturac/recsys-pipeline-architect` (MIT), installable via
`npx skills add mturac/recsys-pipeline-architect`.

Out of scope: model architecture (transformer design, two-tower retrieval,
embedding training), pure ML training pipelines (the scoring function is the
user's responsibility), and operating a deployed pipeline (monitoring,
autoscaling). This skill is plumbing around the model.

## The six stages and why this order

| # | Stage | Job | Parallelism |
|---|---|---|---|
| 1 | Source | Fetch candidates from one or more origins | Sources run in parallel |
| 2 | Hydrator | Enrich candidates with metadata filtering/scoring needs | Independent hydrators in parallel |
| 3 | Filter | Drop what must never show: blocked, expired, duplicate, ineligible | Sequential; each sees fewer items |
| 4 | Scorer | Assign one or more scores per survivor | Sequential; later scorers see earlier scores |
| 5 | Selector | Sort by final score, return top K | Single operation |
| 6 | SideEffect | Cache served IDs, log impressions, emit events, update counters | Async; never blocks the response |

Ordering rationale: know candidates exist before paying to enrich them;
hydrate before filtering because filters need metadata sources did not
provide; filter before scoring because scoring is the expensive stage;
a scorer *chain* (ML + diversity reranking + business rules) beats one
scorer; selection after scoring keeps scoring deterministic and cacheable;
side effects last and asynchronous so they never block the user.

## Eight-step design workflow

1. Clarify the use case in one round, three questions: items ranked? input
   context? language/runtime?
2. Identify candidate sources — usually in-network (followed/owned/
   subscribed) plus out-of-network (ML retrieval, trending, similar-to-liked).
3. List required hydrations: for each filter and scorer, what data does it
   need that the source did not provide?
4. List filters: duplicate, self, age, block/mute, previously-served,
   eligibility. Order matters — cheap before expensive, universal before
   user-specific.
5. Design the scorer chain: primary (ML) → combiner (multi-action weights) →
   diversity → business rules.
6. Selector: sort descending by final score, take top K, or a stratified mix
   of in-network/out-of-network.
7. SideEffects: cache served IDs, impression events, counters, analytics —
   all fire-and-forget (goroutines, un-awaited promises, asyncio tasks).
8. Generate the scaffold in the user's stack (TypeScript/Go/Python). It must
   actually run; pseudocode passing as code is an anti-pattern.

## Filter cookbook (patterns to compose)

Dedupe by canonical ID (keep highest-priority source copy); drop self-authored
items where the product requires it; age/expiry cutoff; block/mute lists;
previously-served suppression using the SideEffect cache; eligibility
(language, region, entitlement, safety status); author-level caps deferred to
diversity scoring rather than hard filters when soft limits suffice. Each
filter should be a pure predicate over (candidate, context) so it is testable
alone; log drop counts per filter during development — a filter silently
dropping 90% of candidates is usually a hydration bug upstream.

## Scorer cookbook

- **Weighted sum combiner:** final = Σ wᵢ·P(actionᵢ), weights tunable at
  serving time, negative weights for skip/report/hide.
- **MMR (maximal marginal relevance):** greedily pick items balancing score
  against similarity to already-picked items.
- **Diversity penalty:** decay score by author/topic repetition count.
- **Position debiasing:** correct training/serving skew from display position
  so the model does not learn "whatever was first gets clicked".
- **Business rules last:** boosts/caps (freshness floor, sponsored slots)
  applied after ML scoring so their effect is auditable, never baked into
  model features invisibly.

## Three trade-offs to surface, never default silently

### Single score vs multi-action prediction
Single: one relevance model; changing behaviour means retraining.
Multi-action: predict P(action) for read/like/share/skip/report and combine
with weights at serving time; changing behaviour means changing weights. The
X For You system uses multi-action with positive and negative weights.
Recommend multi-action when the product expects frequent tuning — and when
objectives conflict (engagement vs safety vs diversity vs ads), where a
single relevance score is an anti-pattern.

### Candidate isolation vs joint scoring
Isolated: each candidate scored independently — deterministic, cacheable,
composes with reranking. Joint: candidates attend to each other (e.g.
transformer over the batch) — more expressive, non-deterministic across
batches, harder to cache. Default to isolation; joint only for a specific
reason such as explicit batch-aware diversity.

### Online vs offline
Request-time online: fresh, latency budget roughly 100–300 ms, the default.
Offline batch precompute: lower latency, lower freshness. Hybrid: retrieval
offline, ranking online. State which freshness the product actually needs
before choosing; notification triage and task prioritizers often tolerate
batch, feeds rarely do.

## Hard rules

1. Never invent benchmark numbers; "how much faster" → "depends on workload,
   run it yourself."
2. Attribution: "popularized by xAI's open-sourced For You algorithm",
   Apache 2.0.
3. No trademark use: do not name the artifact "X-like" or use "For You"
   branding. Say candidate/feed/ranking/recsys pipeline.
4. Surface the three trade-offs explicitly.
5. The scaffold must run, with tests green.
6. Filter order: cheap before expensive, universal before user-specific.
7. Side effects never block the response.

Anti-patterns: scoring before filtering; synchronous side effects; one
relevance score for multi-objective products; joint scoring by default;
illustrative pseudocode.

## Worked miniature: notification triage

Sources: unread notifications, digest candidates. Hydrators: sender
relationship, thread activity, user quiet-hours. Filters: muted senders,
expired invites, already-delivered. Scorers: P(open) model, urgency combiner
(negative weight for P(dismiss)), diversity cap per sender. Selector: top 5
for push, rest to digest. SideEffects: mark served, log impressions async.
Trade-off call: multi-action because product tunes urgency weekly; isolated
scoring; hybrid — retrieval on write, ranking at send time.

## Upstream contents (for load-on-demand reference)

The upstream repo ships the full workflow, five reference docs (interfaces in
TypeScript/Go/Python/Rust, multi-action scoring, candidate isolation, a
12-pattern filter cookbook, scorer cookbook with weighted sum/MMR/diversity/
position debiasing), and three runnable scaffolds with green tests: Strapi v5
plugin (TypeScript/Jest, 3/3), Zentra-compatible pipeline (Go generics, 3/3),
PMAI task prioritizer (Python/FastAPI/pytest, 3/3); v0.1.0 tagged, MIT.

## Verification gate

- [ ] Each stage testable alone; filters pure, scorers deterministic under isolation
- [ ] Drop-count and score-distribution logging available per stage
- [ ] Side effects fire-and-forget; response path has no awaited cache/event writes
- [ ] Trade-offs recorded with the user's choice, not silently defaulted
- [ ] Scaffold runs; no invented benchmarks; attribution present, no trademark naming
