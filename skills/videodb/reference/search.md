# VideoDB Search and Indexing Guide

## Prerequisite: index before search

Videos must be indexed before searching — spoken-word index for speech, scene index for visuals. Indexing once per video per type; reuse existing indexes (spoken: force flag exists; scenes: reuse ID from error/existing). Searching unindexed/in-progress media yields errors or empty results that look like "not present" — verify index status first.

## Spoken-word search

Semantic queries ("where do they discuss pricing?") and keyword queries (exact terms, names, numbers). Semantic finds paraphrases; keyword finds exact mentions. Combine: semantic for discovery, keyword for verification (names/figures must match exactly). Results are shots: start/end timestamps, transcript text, relevance score, playable stream of matched moments.

```python
results = video.search("quarterly revenue guidance")
for shot in results.get_shots():
    print(f"{shot.start:.1f}-{shot.end:.1f}s  {shot.text}")
print(results.play())
```

No-results raises InvalidRequestError — wrap and treat as empty. Tune with known-answer queries: pick moments you know exist, confirm search finds them at expected timestamps before trusting absence results.

## Scene search

Visual queries: "whiteboard with diagram", "person holding product", "aerial shot of coastline". Scene index required. Score threshold filters noise — start 0.3, raise for precision, lower for recall; calibrate per collection with labeled examples. Scene shots may lack transcript text; evidence is the playable segment.

## Collection search

Search across all videos in a collection for archive/meeting-library use cases. Results must retain source video identity + timestamps for citation. Rank across videos carefully — scores comparable within index type; deduplicate near-identical moments (same meeting uploaded twice).

## Query craft

Specific beats generic: "CEO announces layoffs" > "announcement". Include names/terms likely spoken. For highlights: multiple targeted queries (key topics, decisions, Q&A) then merge/dedupe shots by timestamp overlap. For compliance review: keyword lists (profanity, claims, competitor names) + semantic sweeps.

## Evidence discipline

Every search-derived claim cites video ID + start/end + transcript snippet, and spot-checks by playing the segment. Search is retrieval, not truth: ASR errors (names, numbers, accents) and scene mislabels happen; verify load-bearing quotes against audio.

## Pitfalls

Searching before indexing completes · treating no-results exception as crash · threshold 0 noise floods · semantic search for exact figures · citing search results without playing them · indexing everything "just in case" (cost).

## Advanced retrieval patterns

Hybrid: semantic recall + keyword precision filter; scene + spoken intersection (moments where X shown AND Y said — timestamp overlap join in app code). Temporal queries: first/last mention, mentions after timestamp, frequency over time (counts per chapter). Speaker-filtered search where diarization available. Multilingual content: index language awareness, query in content language, translate results for display with original snippet retained.

## Evaluation

Labeled query set with expected moments; measure recall@k and timestamp accuracy after indexing changes, threshold tuning, or SDK upgrades. Regression set from real user queries (privacy-reviewed). Search quality is a product metric, not a demo impression.

## Caching and performance

Cache frequent query results + stream URLs within validity; precompute chapter/topic indexes for archive UIs; paginate collection results; timeout + partial results for large collections rather than hanging UI.
