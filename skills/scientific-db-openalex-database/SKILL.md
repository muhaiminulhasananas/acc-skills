---
name: scientific-db-openalex-database
description: Query OpenAlex for cross-disciplinary scholarly works — literature search with filters, DOI/PMID/OpenAlex-ID lookup, open-access locations, citation counts, authors, venues, and concepts — with reproducible search logs. Use when literature spans fields beyond biomedicine or an identifier must resolve to full metadata.
---

# OpenAlex Database

## Access
REST API at `https://api.openalex.org`; no key needed to start, an API key (from your OpenAlex settings) gives your own rate budget — send it per current docs, keep it in an environment variable, never in committed code. Identify your client politely (a contact email parameter where supported) and respect rate limits with backoff. Check current docs at `https://help.openalex.org` before assuming parameters; the API evolves.

## Core operations
- **Search works:** `GET /works?search=<terms>&filter=publication_year:2020-2026,open_access.is_oa:true&per_page=25`. Filters combine with commas (AND) and pipes (OR within a field); sort with `sort=cited_by_count:desc` or relevance (default for search).
- **Look up one work:** `/works/doi:10.xxxx/...`, `/works/pmid:<id>`, or `/works/W<id>` — prefer DOI when known; it is the most stable handle.
- **Related entities:** `/authors`, `/sources` (venues), `/institutions`, `/concepts`/`/topics` — resolve names to ids first, then filter works by id rather than by fuzzy name.
- **Pagination:** `per_page` up to 100; page with `page=2`, `page=3`, … and check current docs for cursor options on very large result sets.

## Reading results critically
- Abstracts arrive as an inverted index (`abstract_inverted_index`: word → positions); reconstruct by placing words at their positions, and note when no abstract exists rather than summarizing the title as if it were one.
- Citation counts are OpenAlex's count at query time — cite them with the access date, and expect disagreement with other databases.
- Open-access status and `best_oa_location` give a legal full-text link when present; prefer it over unofficial copies.
- Dedupe by DOI/OpenAlex id; preprint and published versions may both appear — link them, count once.

## Python sketch
```python
import os, requests
BASE = "https://api.openalex.org"
params = {"search": "kelp forest decline",
          "filter": "publication_year:2020-2026,open_access.is_oa:true",
          "per_page": 25}
r = requests.get(f"{BASE}/works", params=params, timeout=30)
r.raise_for_status()
works = r.json()["results"]
```

## Reproducibility log
Record for every search: date, exact query URL/parameters, filters, result count, and how results were screened. A literature claim that cannot be re-run is an anecdote.

## Pitfalls
- Treating search ranking as quality ranking; sort/filter deliberately.
- Filtering by author name strings instead of resolved author ids (name collisions are rampant).
- Quoting citation counts without date or source.
- Scraping pages when the API provides the data; use the API.

## Verification gate
- Identifiers resolve: spot-check DOIs/PMIDs return the work you cite.
- Search log reproduces the result set (same parameters, comparable count).
- Every cited work's metadata (authors, year, venue) matches the API record, not memory.

## Reference

Detailed patterns, worked examples, and edge cases: [references/api-workflows.md](references/api-workflows.md).
