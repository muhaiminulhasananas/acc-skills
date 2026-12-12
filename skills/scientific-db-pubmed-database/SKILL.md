---
name: scientific-db-pubmed-database
description: Search biomedical literature directly in PubMed via NCBI E-utilities — MeSH-aware query construction, filters, PMID lookup, citation retrieval, and reproducible, API-backed literature monitoring. Use when the task needs biomedical evidence from PubMed rather than general web search.
---

# PubMed Database

## Why PubMed directly
For biomedical questions, PubMed's indexing (MeSH terms, publication types, structured filters) beats general web search for precision and reproducibility. Use NCBI E-utilities (`https://eutils.ncbi.nlm.nih.gov/entrez/eutils`) so searches are scriptable and loggable; check current NCBI documentation for parameters and rate limits, and use an API key (environment variable, never committed) for higher limits.

## Query construction
- Combine **MeSH terms** (controlled vocabulary, e.g. `"Diabetes Mellitus, Type 2"[Mesh]`) with **free-text synonyms** (`[tiab]`) using AND/OR/NOT and parentheses; MeSH alone misses recent unindexed articles, free text alone misses vocabulary variants.
- Use field tags deliberately: `[tiab]`, `[au]`, `[dp]` (date), `[pt]` (publication type, e.g. `randomized controlled trial[pt]`, `meta-analysis[pt]`, `systematic review[pt]`).
- Explode MeSH by default; use `[Mesh:NoExp]` only when narrower terms would pollute results.
- Build queries in blocks (population, intervention/exposure, outcome) so each block can be debugged by its result count.

## E-utilities workflow
1. `esearch.fcgi?db=pubmed&term=<query>&retmode=json&retmax=...` → PMIDs + total count. Use `usehistory=y` (WebEnv/query_key) for large sets.
2. `esummary.fcgi` for citation metadata of a PMID list; `efetch.fcgi` for abstracts/full records (XML) when screening.
3. `elink.fcgi` for related articles and cited-by links where available.
Respect rate limits (requests/second per NCBI policy, higher with a key), identify your tool/email parameters as NCBI requests, and cache results instead of re-querying.

## Screening discipline
Define inclusion/exclusion criteria before screening; screen title/abstract, then full text for survivors; record counts at each stage (found → deduped → screened → included) so the flow can be reported PRISMA-style. Note publication type and study design for each included item — a case report and an RCT are not equal evidence.

## Monitoring
Save the exact query string; re-run with a date filter (`[dp]` range or `reldate`) on a schedule, diff PMIDs against the previous run, and report only new items with their citations.

## Pitfalls
- Keyword-only searching that misses MeSH-indexed synonyms.
- Ignoring retractions/corrections flagged in the record; check before citing.
- Citing an abstract's conclusion without noting study design and sample size.
- Hammering E-utilities without delays or a key and getting throttled mid-review.

## Verification gate
- Query string, date run, and counts logged; re-running reproduces the set (modulo new indexing, which is noted).
- Every cited PMID resolves to the paper claimed; retraction status checked.
- Evidence statements match study designs actually retrieved.


## Field-tag and filter reference

| Tag | Matches | Use it when |
|---|---|---|
| `[ti]` / `[ab]` / `[tiab]` | title / abstract / either | free-text concepts, new terminology |
| `[au]` | author (surname + initials, e.g. `smith ja[au]`) | known-author lookup; disambiguate with topic/date |
| `[ta]` | journal title abbreviation | restricting to a venue |
| `[mh]` / `[majr]` | MeSH term / major-topic MeSH | controlled concept; `[majr]` only when centrality is required, accepting recall loss |
| `[nm]` | substance name | drugs/chemicals, e.g. `(metformin[nm] OR insulin[nm])` |
| `[pt]` | publication type | `clinical trial`, `meta-analysis`, `randomized controlled trial`, `review`, `systematic review`, `guideline` (each suffixed `[pt]`) |
| `[dp]` | publication date | `2026[dp]`, ranges `2020:2026[dp]`, exact `2026/03/15[dp]` |
| `[la]` | language | e.g. `english[la]` |
| `[sb]` / `[text]` | subset / text-word availability | `free full text[sb]`, `hasabstract[text]` |

Subheadings attach to the MeSH term *before* the tag:
`diabetes mellitus, type 2/drug therapy[mh]`,
`cardiovascular diseases/prevention & control[mh]`. Putting the qualifier
after the bracket silently changes the meaning.

Worked examples, and what each clause is doing:

```text
diabetes mellitus[mh] AND treatment[tiab] AND systematic review[pt] AND 2023:2026[dp]
(metformin[nm] OR insulin[nm]) AND diabetes mellitus, type 2[mh]
  AND randomized controlled trial[pt]
smith ja[au] AND cancer[tiab] AND 2026[dp] AND english[la]
```

Decision rule: stable, long-indexed concept → MeSH leads, free text adds
synonyms; emerging topic or new drug/device name → free text leads because
indexing lags, and MeSH-only searching will under-retrieve. Always sanity-
check each concept block alone: a block returning zero usually means a
misspelled MeSH term or an invalid tag, not an empty literature.

## E-utilities in practice

Endpoints, in pipeline order: `esearch.fcgi` (query → PMIDs + count),
`esummary.fcgi` (lightweight metadata for a PMID list), `efetch.fcgi`
(abstracts/full records as XML, MEDLINE, or text), `elink.fcgi` (related
articles and linked resources). A minimal, polite client:

```python
import os, time, requests
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

def search_pmids(term, retmax=20):
    params = {"db": "pubmed", "term": term, "retmode": "json",
              "retmax": retmax, "tool": "my-literature-tool",
              "email": os.environ.get("NCBI_EMAIL", "")}
    key = os.environ.get("NCBI_API_KEY")   # env only, never committed/logged
    if key:
        params["api_key"] = key
    r = requests.get(f"{BASE}/esearch.fcgi", params=params, timeout=30)
    r.raise_for_status()                    # never parse an error body as data
    time.sleep(0.35)                        # stay inside the rate budget
    return r.json()["esearchresult"]["idlist"]

ids = search_pmids("hypertension[mh] AND randomized controlled trial[pt] AND 2024:2026[dp]")
```

For large result sets, page through the history server (`usehistory=y`,
then reuse the returned `WebEnv`/`query_key`) instead of stuffing thousands
of PMIDs into URLs. Edge cases: `retmax=0` returns just the count (useful
for block debugging); very broad queries hit result caps, so narrow by date
slices; a query that works in the web UI may need URL-encoding of brackets
and slashes in hand-built URLs — let the HTTP library encode parameters.

## Search log (reproducibility record)

Record per pass: exact string, database, date searched, filters, result
count, export format, manual exclusions. Example row:

| Database | Date | Query | Filters | Results |
|---|---|---|---|---:|
| PubMed | 2026-05-11 | `sickle cell disease[mh] AND CRISPR[tiab]` | 2020:2026[dp], English | 42 |

Review checklist before reporting: tags are valid PubMed tags; MeSH paired
with free-text synonyms for newer topics; date range explicit; log detailed
enough to reproduce; keys from environment; non-200 responses handled before
parsing; rate limits respected. Primary references: PubMed Help
(pubmed.ncbi.nlm.nih.gov/help), NCBI E-utilities documentation
(ncbi.nlm.nih.gov/books/NBK25501), NCBI API-key guidance, and the E-utilities
support address eutilities@ncbi.nlm.nih.gov.
