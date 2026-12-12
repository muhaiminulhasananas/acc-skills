---
name: scientific-db-uspto-database
description: Look up official United States patent and trademark records through USPTO systems — PatentSearch queries, trademark/TSDR status checks, assignment data, and prosecution history — with reproducible IP research logs. Use when a task needs authoritative USPTO records rather than third-party summaries.
---

# USPTO Database

## Choose the authoritative source
- **PatentSearch API** (`search.patentsview.org`) for structured patent search (assignee, inventor, dates, classification).
- **USPTO Open Data Portal / APIs catalog** (`data.uspto.gov`, `developer.uspto.gov`) for official datasets and file-wrapper/prosecution data.
- **TSDR** for trademark status and documents by serial/registration number.
Third-party patent sites are for discovery; conclusions cite the official record. Endpoints, fields, and auth requirements change — read the current API reference/Swagger before writing queries, and record which version you used.

## Authentication and secrets
Some USPTO APIs require a free API key. Keep keys in environment variables, never in code, logs, or shared queries; rotate if exposed. Respect published rate limits and bulk-download options instead of scraping result pages.

## Patent workflow
1. Translate the question into fields: assignee/inventor names (normalize variants — subsidiaries and name changes hide records), date ranges (filing vs grant — say which), CPC classes, keywords in title/abstract/claims.
2. Run a broad count first, then narrow; record query body, date, and result count.
3. For key patents, pull the official record: status, continuity, assignments, and prosecution history where the question needs it (e.g. who owns it now, is it in force, what was disclaimed).
4. Distinguish patent families and continuations from distinct inventions when counting.

## Trademark workflow
Search by mark text, owner, and goods/services class; check live/dead status, filing basis, and TSDR documents for office actions or abandonment reasons. A dead mark and a live confusingly similar mark are different answers — report status explicitly. This is research, not legal advice; clearance decisions belong to a trademark attorney.

## Assignments
Ownership questions require assignment records, not just the assignee printed on the patent. Check the assignment database for transfers, name changes, and security interests, and date-order them.

## Reproducible output
Log table per search: date, source/endpoint, exact query, result count, notes on data currency (PatentSearch data lags grant publication). Quote patent/trademark numbers exactly as in the record; link to official pages.

## Pitfalls
- Counting family members as separate inventions; missing records under assignee name variants.
- Treating a patent's existence as freedom to operate, or a trademark search as clearance.
- Stale third-party data presented as current legal status.
- Inventing field names from memory instead of checking the current reference.

## Verification gate
- Key records opened in the official system; numbers, dates, and status match the citation.
- Query log reproduces counts; data-currency caveat stated.
- Legal conclusions are framed as research findings with attorney review recommended where decisions depend on them.

## Deep-dive reference

See [`references/query-patterns-and-logging.md`](references/query-patterns-and-logging.md) for source routing, auth/secret handling, PatentSearch/TSDR/file-wrapper/assignment workflows, reproducible log format.
