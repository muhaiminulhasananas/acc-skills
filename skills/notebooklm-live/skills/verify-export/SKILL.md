---
name: notebooklm-live-verify-export
description: "Phase 5 of notebooklm-live — verify every live NotebookLM answer before delivery, kill unverified claims, export the run as JSON and Markdown, and report run stats plus what was not checked. Use at the end of every notebooklm-live run, after live-query and dataframe-sql. Nothing is delivered to the user until this phase passes it."
---

# Verify + Export (NotebookLM Live, Phase 5)

The gate at the end of every run. An answer that fails verification never reaches the user as a finding — it goes in the killed/unverified list with the reason.

## Inputs

- The run's answer records from the live-query phase (`answers.jsonl` rows in the run directory).
- The run's SQL results from the dataframe-sql phase, when SQL ran.
- The run directory: `~/workspace/notebooklm-live/runs/<YYYY-MM-DD>/run-<HHMMSS>/`.

## Verification checks — every answer must pass all five

1. **Complete.** The answer text is present, non-empty, and holds no placeholder wording ("analyzing your sources", "thinking", "loading", "just a moment", "working on it"). A truncated answer — one that ends mid-sentence — fails this check.
2. **Cited.** At least one citation chip was captured with the answer. An answer with zero citations fails and is listed as unverified, not delivered as a sourced finding.
3. **On-question.** The answer addresses the question asked. An answer that restates the question, answers a different question, or is a generic refusal fails.
4. **Labelled.** The record names the notebook id, the notebook URL, the timestamp, and `source: live` or `source: pasted-export`. A record missing any of these fails.
5. **SQL agrees.** When SQL ran over the run, the exported rows match the answer records: same run id, same question text, same citation list. A mismatch fails the export, not the answer — the answer is re-exported and the mismatch is reported.

A rate-limit or login-wall failure is not a failed answer: it is a failed run, reported as such, with no answer delivered for that question.

## Killed / unverified list

Every failed answer is listed with: the question (verbatim), the notebook id, the check it failed, and the reason in one line. Killed claims never appear in the findings section of the delivery. The list is part of the export, not hidden.

## Export files — written to the run directory

- `result.json` — the full structured result: mode, notebook(s), questions, answers with citations, statuses, attempts, timestamps, SQL statement and rows when SQL ran, and the killed/unverified list.
- `notes.md` — the Markdown export: title with run id and date, one section per question with its answer and citation list, a comparison table when the run compared notebooks, and the killed/unverified list at the end.
- `verification.md` — the verification report: checks passed per answer, the killed/unverified list with reasons, run stats, and the "what was not checked" section.

## Run stats — every report ends with these

- `questions_asked`, `answers_ok`, `answers_failed`, `citations_total`, `notebooks_queried`, `sql_rows_returned` (0 when no SQL ran), `retries_used`.
- **What was not checked:** the notebooks not queried, the questions not asked, any live source list not refreshed in this run, and any gap the verification found but could not close.

## Delivery language

- Bengali for HSC Chemistry study work, including `notes.md` and the chat delivery.
- English or Bengali for ShopExample and ExampleApp work, matching the language the user used for the task.
- The delivery states, in one line, which notebook(s) were asked, when, and whether each answer is live or a pasted export.

## Return contract

Return to the coordinator:

- `status:` `success` or `error`.
- `run_id:` and `run_dir:` the run directory path.
- `export_files:` `result.json`, `notes.md`, `verification.md` with their full paths.
- `answers_ok:` / `answers_failed:` counts.
- `killed:` the killed/unverified list (empty when every answer passed).
- `stats:` the run stats object.
- `not_checked:` the list of things this run did not check.
- `error:` the exact message when verification itself could not run.

## Rules that never bend

- Never deliver an unverified answer as a finding. It goes in the killed/unverified list.
- Never invent a citation, a quote, or a run stat. Stats come from counting the records.
- Never hide a failure. A failed question, a rate limit, and a login wall are all reported with the exact message.
- Never present a pasted-export answer as live. The export file and the delivery both carry the `source` label.
- Never store a password, token, cookie, or session in any export.
