---
name: notebooklm-live-live-query
description: "Phase 2 of notebooklm-live — ask a live NotebookLM notebook a question, run a batch of up to 10 questions, or ask the same question across up to 3 live notebooks and compare, capturing each answer verbatim with its citations in the user's own signed-in browser session. Use when the user says 'ask my notebook' or shares a live notebook question. Never uses Playwright, a stored session, or a password."
---

# Live Query (NotebookLM Live, Phase 2)

Ask the live notebook and capture exactly what it answers. The live work happens in the user's own browser session; this phase's job is to ask precisely, wait correctly, and record completely.

## Inputs

- The task context: one question, or a batch (`||`-separated, comma-separated, or one per line in a questions file), or one question plus 2–3 notebook ids/URLs for comparison.
- The resolved notebook(s) from the library phase: id + validated URL. No URL, no query — return `{"error": "No notebook specified and no active notebook configured."}`.
- The run directory: `~/workspace/notebooklm-live/runs/<YYYY-MM-DD>/run-<HHMMSS>/`.

## How a live question is asked

Live NotebookLM is reached only through the main agent's browser task in the user's own live browser session, where he is already signed in to Google. This subagent does not drive the browser itself: it hands the main agent a precise ask-plan (below) and receives the captured answer back, then records it. If the browser task reports a login wall, a sign-out, or NotebookLM failing to load, the run stops with `{"error": "Live NotebookLM is not reachable in your browser session."}` — never work around it, never guess the answer.

**Ask-plan handed to the main agent, per question:**

1. Open the notebook URL in the live browser session.
2. Wait for the chat input to appear (up to 30 seconds). If it never appears, report "chat input not found" and stop — the notebook may still be loading or the session may be signed out.
3. Record the answers already visible on the page, so the new answer can be told apart from old ones.
4. Type the question exactly as written and submit it.
5. Wait for the answer. Ignore placeholder text ("analyzing your sources", "thinking", "loading", "just a moment", "working on it"). The answer counts as complete only when its text stays unchanged across 3 checks, 1 second apart.
6. Capture the full answer text verbatim, plus every citation chip shown with it (chip text, in order), plus the timestamp.
7. If the page shows rate-limit wording ("rate limit", "limit exceeded", "quota exhausted", "daily limit", "too many requests"), stop the whole run at once and report it. No retry, no second notebook.

## Modes

- **Single.** Exactly one question, one notebook. Returns one answer record.
- **Batch.** 2–10 questions, one notebook, asked in order in the same browser session. Each question gets its own answer record. A failed question records its error and the batch continues, unless `fail_fast` was set — then the batch stops at the first failure.
- **Compare.** Exactly one question, 2–3 notebooks. One live-query agent per notebook, dispatched in the same turn. Each notebook gets its own answer record with its notebook id. A failure in one notebook never blocks the others.

## Budgets

| Limit | Value |
|---|---|
| Questions per batch | 10 |
| Notebooks per comparison | 3 |
| Wait for one answer | 120 seconds |
| Wait for the chat input | 30 seconds |
| Retries on a transient failure | 2, sleeping at most 5 seconds between attempts |
| Retries on a rate-limit message | 0 |

## Recording — every answer becomes a row

Append one JSON object per question to `~/workspace/notebooklm-live/data/answers.jsonl`, and insert the same row into the `questions` table (the dataframe-sql phase owns the table; this phase writes the JSONL and hands the rows over). One row:

```json
{
  "run_id": "2026-11-16-063000",
  "notebook_id": "hsc-chemistry",
  "notebook_url": "https://notebooklm.google.com/notebook/<uuid>",
  "question": "What are the exceptions to the periodic trend in ionisation energy?",
  "answer": "<verbatim answer text, without any added follow-up reminder>",
  "citations": ["Periodic Properties — Ch. 3", "Chemical Bonding notes"],
  "status": "success",
  "attempts": 1,
  "asked_at": "2026-11-16T06:30:00Z",
  "source": "live"
}
```

A pasted export uses `"source": "pasted-export"` and is never labelled live. A failed question records `"status": "error"` and `"error": "<exact message>"` with an empty answer — never a paraphrase of a missing answer.

## Return contract

Return to the coordinator:

- `status:` `success`, `partial_success` (batch/compare with at least one error), or `error`.
- `mode:` `single`, `batch`, or `compare`.
- `notebook_url:` / `notebook_id:` (single/batch), or `responses:` one record per notebook (compare).
- `question:` / `questions:` as asked, verbatim.
- `answer:` / `results:` the verbatim answer(s) with `citations:` per answer.
- `count:` / `success_count:` / `error_count:` for batch and compare.
- `run_id:` and `answers_file:` the path to the run's JSONL rows.
- `error:` the exact message when the run failed, including rate-limit and login-wall cases.

## Rules that never bend

- Never present placeholder text ("thinking", "analyzing your sources") as an answer.
- Never add a follow-up reminder into the recorded answer text. The GitHub original appends one to every answer; this version records the answer exactly as NotebookLM gave it.
- Never invent a citation. A citation is a chip the live notebook showed, or the list is empty and the verify phase flags it.
- Never retry after a rate-limit message. Report it and stop.
- Never ask a question the user did not write or approve. Batch questions come from his list, verbatim.
- Never store a session, cookie, password, or token to make the live query work.
