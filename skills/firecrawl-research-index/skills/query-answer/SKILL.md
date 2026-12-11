---
name: firecrawl-research-index-query-answer
description: "Answer questions from a built research index only — search the indexed pages, cite each claim to its page and fetched date, verify decisive claims against 2+ sources, and list gaps. Use as phase 3 of firecrawl-research-index."
---

# Query & Answer — Phase 3 of firecrawl-research-index

Answer from the index, and only from the index. An answer that cannot point
at an indexed page is not an answer — it is a gap.

## Inputs

- The phase-2 return: slug, provenance, manifest, index directory.
- The questions from phase 1 (max 5 per run by default, hard cap 10).

## Steps

1. **Read the manifest first.** Confirm the slug, provenance, and fetched
   dates. If the manifest is missing, stop — there is no index to answer
   from.
2. **Search the index, not the web.** Read `pages/*.md` and grep for the
   question's key terms (`muse.exec` with `grep -il` over the index dir).
   Rank pages by how directly they address the question. Do not go to the
   live web for the answer — if the index lacks it, that is a gap, and the
   fix is phase 2 (grow the index), not a silent web search.
3. **Extract falsifiable claims.** For each question, list the claims that
   answer it, each tied to one indexed page (file + source URL + fetched
   date).
4. **Verify.** A decisive claim needs 2+ independent indexed sources.
   Sources that copy each other count as one. A claim with one source is
   UNVERIFIED and is labelled as such, never presented as a finding. A claim
   that fails verification goes in the killed list with its reason.
5. **Draft the answer** in the user's language (Bengali script for
   study/exam work), answer-first, then findings with citations, then the
   killed/unverified list. Every citation carries its fetched date.
6. **Persist the answer** to `~/workspace/research-index/<slug>/answers/<slug>-<date>.md`
   so a later question reuses it instead of re-reading the corpus.
7. **Close with run stats and "what I did not check"** — always.

## Return schema (to the orchestrator)

```json
{
  "slug": "<index slug>",
  "provenance": "firecrawl | keyless-browser",
  "answers": [
    {
      "question": "<q>",
      "answer": "<short answer>",
      "citations": [{"page": "pages/03.md", "url": "<url>", "fetched": "2026-11-16"}],
      "status": "answered | partial | unanswered"
    }
  ],
  "killed_claims": [{"claim": "<c>", "reason": "<why it failed>"}],
  "unverified_claims": ["<claim with only one source>"],
  "gaps": ["<what the index could not answer>"],
  "answer_file": "~/workspace/research-index/<slug>/answers/<slug>-<date>.md"
}
```

## Rules that never bend

- **Index only.** No live web, no memory, no guessing. If it is not in the
  index, say so.
- **Provenance on every answer.** The answer states whether it was built
  from a Firecrawl index or a keyless-browser index. Never imply a Firecrawl
  call ran when it did not.
- **Never present index content as current.** Every citation carries its
  fetched date. Prices, availability, schedules, and account state are
  never answered from the index — that needs a live check, said plainly.
- **Estimates are estimates.** Label them, with the basis.
- **Say what was not checked.** Every answer ends with run stats and a
  "what I did not check" section.
