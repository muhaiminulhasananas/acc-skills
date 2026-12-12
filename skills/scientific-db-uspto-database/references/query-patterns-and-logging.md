# USPTO query patterns, source routing, and research logs

Companion to the main skill. This is a data-gathering and record-verification
workflow, not legal advice: freedom-to-operate, clearance, validity, and
ownership conclusions belong to counsel. Your job is official records,
reproducible queries, and clearly labelled inference.

## Route the question to the authoritative surface first

| Question | First source | Notes |
|---|---|---|
| Granted patents / pre-grant publications, trends, assignee or inventor slices | PatentSearch API (PatentsView) | Broad search; data lags grant publication |
| Application status, bibliographic data, file wrapper, prosecution history | Open Data Portal (ODP) Patent File Wrapper | Exact identifiers preferred |
| Trademark status, documents, images, owner history, prosecution events | TSDR Data API | Status first, documents only if needed |
| Ownership transfers (patent or trademark) | Patent and Trademark Assignment Search | Recordation ≠ legal ownership conclusion |
| Patent Trial and Appeal Board proceedings | PTAB data in ODP | Check current proceeding status |
| Migrated datasets/APIs generally | ODP is the current home | Verify endpoint names live |
| Convenience cross-check | Google Patents, Lens.org, Semantic Scholar, company pages | Secondary only; label as such |

Use secondary sources as indexes to find candidates, then confirm anything
that matters against the official record. Stale third-party data presented as
current legal status is a recurring failure mode.

## Authentication and secret handling

Many flows need an API key. Keep keys in environment variables or a secret
manager — never in committed files, pasted transcripts, shell history, or
output logs. Conventional names: `USPTO_API_KEY`, `PATENTSVIEW_API_KEY`.
PatentSearch expects the key in the `X-Api-Key` header. For TSDR, follow the
current USPTO API Manager instructions and its rate limits, which are lower
for PDF, ZIP, and multi-case downloads. Before reusing any saved query,
re-verify endpoint names, field paths, parameters, and key availability in
the live docs (PatentSearch reference/Swagger UI, USPTO API catalog) —
inventing field names from memory produces silent empty results.

## PatentSearch workflow

Use for trends, inventors, assignees, classifications, dates, portfolio
slices. Steps: identify the endpoint from current docs; build a JSON query
with explicit filters; request only needed fields; sort and paginate
deterministically; record endpoint, query body, date, data-currency note, and
result count. Normalize assignee/inventor name variants first — subsidiaries
and name changes hide records — and decide filing vs grant dates explicitly.
Run a broad count, then narrow. Distinguish patent families and continuations
from distinct inventions when counting; family members are not separate
inventions.

Own-implementation request skeleton (adapt fields after checking docs):

```python
import os
import requests

key = os.environ["PATENTSVIEW_API_KEY"]
payload = {
    "q": {"_and": [
        {"patent_date": {"_gte": "2024-01-01"}},
        {"assignees.assignee_organization": {"_text_any": ["Google", "Alphabet"]}},
    ]},
    "f": ["patent_id", "patent_title", "patent_date"],
    "s": [{"patent_date": "desc"}],
    "o": {"per_page": 100, "page": 1},
}
resp = requests.post(
    "https://search.patentsview.org/api/v1/patent/",
    headers={"X-Api-Key": key, "Content-Type": "application/json"},
    json=payload, timeout=30,
)
resp.raise_for_status()
data = resp.json()
print(data.get("total_patent_count"), len(data.get("patents", [])))
```

Pagination discipline: fix sort order before paging, keep `per_page` stable,
and log page count; otherwise counts drift between runs and the log will not
reproduce. For key patents, pull the official record: status, continuity,
assignments, prosecution history where the question needs it (current owner,
in force?, what was disclaimed).

## Trademark / TSDR workflow

Normalize the serial or registration number first. Check current TSDR API
instructions and required key header. Fetch status before documents; respect
the stricter limits on document/bulk downloads; capture retrieval date and
identifier. Search by mark text, owner, and goods/services class; record
live/dead status, filing basis, and office actions or abandonment reasons from
TSDR documents. A dead mark and a live confusingly similar mark are different
answers — report status explicitly. For large pulls prefer documented
bulk-data flows over scraping public pages. A search is research, not
clearance.

## File wrapper and prosecution history

Start in ODP Patent File Wrapper search. Use exact identifiers when available:
application number, publication number, patent number, or party name. Record
what the record is — granted patent, pre-grant publication, or pending
application — and cross-check document dates and status against the record
detail page before citing them.

## Assignments

Ownership questions require assignment records, not just the assignee printed
on the patent. Search by patent/application/registration number, assignor,
assignee, or reel/frame. Record conveyance text, execution date, recordation
date, and parties; date-order transfers, name changes, and security interests.
Distinguish the assignment record from a current legal ownership conclusion;
if ownership is material, flag for attorney/subject-matter review.

## Reproducible output

Every pass gets a log table:

| Source | Date searched | Identifier/query | Filters | Results | Notes |
|---|---|---|---|---:|---|
| PatentSearch | 2026-05-11 | assignee=Alphabet AND date>=2024 | patent endpoint | 118 | API docs checked before run |
| TSDR | 2026-05-11 | serial=90000000 | status only | 1 | API-key flow, no bulk pull |

In the writeup separate four buckets: official record facts, inferred
analysis, secondary-source convenience matches, unresolved gaps or items
needing legal review. Quote patent/trademark numbers exactly as in the
record and link official pages. State data currency (PatentSearch lags grant
publication).

## Pitfalls and verification gate

Pitfalls: counting family members as inventions; missing assignee variants;
treating a patent's existence as freedom to operate or a trademark search as
clearance; stale secondary data as current status; remembered field names.

Gate: official source used first; endpoint/fields verified live; keys absent
from files/history/logs; log carries date + exact request shape; rate limits
respected; legal conclusions avoided or escalated; secondary sources labelled;
key records opened in the official system with numbers/dates/status matching
citations; query log reproduces counts.

Reference entry points: USPTO API catalog (developer.uspto.gov/api-catalog),
Open Data Portal (data.uspto.gov), PatentSearch API reference and updates
(search.patentsview.org/docs), TSDR bulk-download FAQ on developer.uspto.gov.
