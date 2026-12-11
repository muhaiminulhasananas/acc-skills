---
name: firecrawl-research-index-scope
description: "Scope a research-index run — define the corpus, the questions the index must answer, the key gate, fixed budgets, and effort tier before any crawling starts. Use as phase 1 of firecrawl-research-index."
---

# Scope — Phase 1 of firecrawl-research-index

Decide what gets indexed and what the index must answer, before any page
is fetched. A run with no scope crawls the wrong corpus and burns budget.

## Inputs (from the orchestrator brief)

- The user's question or index request, verbatim.
- Today's date (Asia/Dhaka).
- Any corpus the user named: docs site, repo, paper topic, or list of URLs.

## Steps

1. **Memory first.** Run `muse.memory_search` (2–3 phrasings) for what the
   user already knows about this topic and whether an index for it already
   exists under `~/workspace/research-index/`. Reuse beats re-crawl.
2. **Name the corpus precisely.** A docs section (`docs.supabase.com/auth`),
   a repo's docs, a paper topic, or an explicit URL list. "The internet" is
   not a corpus — if the user did not name one, ask one short clarifying
   question and stop; do not guess a corpus.
3. **List the questions the index must answer (1–10).** Each question gets
   an owner: answerable from the corpus, or out of scope. Questions outside
   the corpus go in the gaps list, not into the crawl.
4. **Apply the key gate.** Check whether `$FIRECRAWL_API_KEY` is set in the
   environment (test with `muse.exec`: `test -n "$FIRECRAWL_API_KEY" &&
   echo set || echo unset` — never print the value). Record the path:
   - Key set → `firecrawl` path allowed. Still check the credit balance
     before any expensive job (`GET /v2/team/credit-usage`).
   - Key unset → `keyless-browser` path. Say so in the handoff. Never
     obtain, buy, or ask the user to paste a key.
5. **Set the budgets.** Defaults from the main skill (20 pages, 50 credits,
   5 questions); tighten for a narrow question, never loosen past the hard
   caps (50 pages, 100 credits, 10 questions) without the user's explicit
   approval.
6. **Pick the effort tier.**

   | Tier | When | Pages | Verification |
   |---|---|---|---|
   | quick | One narrow question, fast sourced answer | ≤5 | None — label it a quick check |
   | standard | Default: a real index to be asked repeatedly | ≤20 | 2+ sources per decisive claim |
   | deep | Strategic / contested / high-stakes corpus | ≤50 | Full check + critic read of the draft |

7. **Write the scope file** to `~/workspace/research-index/<slug>/scope.md`:
   corpus, questions, path (`firecrawl` or `keyless-browser`), budgets,
   tier, date. The slug is lowercase, hyphenated, from the corpus or topic.

## Return schema (to the orchestrator)

```json
{
  "slug": "<index slug>",
  "corpus": "<docs site / repo / topic / URL list>",
  "questions": ["<q1>", "<q2>"],
  "out_of_scope": ["<question the corpus cannot answer>"],
  "path": "firecrawl | keyless-browser",
  "key_set": true | false,
  "budgets": {"pages": 20, "credits": 50, "questions": 5},
  "tier": "quick | standard | deep",
  "existing_index": "<path or null>",
  "scope_file": "~/workspace/research-index/<slug>/scope.md"
}
```

## Rules that never bend

- Never invent a corpus. An unnamed corpus is a question back to the user,
  not a guess.
- Never claim the Firecrawl path when the key is unset. The path in the
  return schema is a fact, checked, not assumed.
- Never set a budget past the hard cap without explicit user approval.
- A question the corpus cannot answer is recorded as out of scope, never
  silently dropped.
