---
name: notebooklm-live
description: "Use when the user asks to query a live Google NotebookLM notebook ('ask my notebook', a notebooklm.google.com URL, 'what does my notebook say'), list or manage notebooks and sources in a live NotebookLM account, run the same question across several live notebooks, or run SQL over the answers and sources collected from live notebooks. Delivers live NotebookLM answers with citations plus a queryable dataframe of every answer, notebook and source. Do NOT use for study work from the user's own files (summaries, flashcards, quizzes, mind maps from uploaded documents — use notebooklm instead), for general web research (use deep-research), or for a single quick fact (answer directly)."
---

# NotebookLM Live (Muse)

Ask live Google NotebookLM notebooks, manage their sources, and run SQL over everything the notebooks answer — without ever storing a Google session.

## The boundary — read this first

This skill is **live NotebookLM**. It is **distinct from the local `notebooklm` skill**:

| | `notebooklm` (study workflow) | `notebooklm-live` (this skill) |
|---|---|---|
| Input | Files the user uploads: PDFs, papers, notes | A live notebook at `notebooklm.google.com` |
| Output | Summaries, flashcards, quizzes, study guides, mind maps | Live answers with citations, source management, SQL over the answer dataframe |
| NotebookLM account | Never touched | Read and written through the user's own signed-in browser session |

**Route first.** If the user shares a document and wants a summary, flashcards, a quiz or a mind map from it, load `notebooklm`, not this skill. If the user names a live notebook, pastes a `notebooklm.google.com/notebook/...` URL, or says "ask my notebook", use this skill.

## Honest scope — what Muse can and cannot do

- Muse has **no NotebookLM connector** and **no access to the user's NotebookLM account** on its own.
- Live queries and live source changes run **only in the user's own live browser session**, where he is already signed in to Google. The main agent opens the notebook in that browser session, asks the question, and reads the answer back. the user approves each live run before it starts.
- **Never** Playwright, **never** a persistent Chrome profile, **never** saved Google cookies or a stored session, **never** a stealth flag, **never** a password or token. The GitHub original this skill replaces (`sanjay3290/ai-skills`, `notebooklm`) does all of that — a persistent profile at `~/.config/claude/notebooklm-skill/` holding live Google session cookies (`SID`, `HSID`, `SSID`, `APISID`, `SAPISID`, `__Secure-1PSID`, `__Secure-3PSID`) plus `--disable-blink-features=AutomationControlled` to hide automation from Google. This version does none of it, by design: a stored Google session is a credential, and the user's rule is that credentials are never stored, pasted, or shown.
- If the live browser session cannot reach the notebook (signed out, login wall, NotebookLM down), stop and say so plainly. Do not work around it with automation, and do not present a guessed answer as a live answer.
- Fallback when live access is unavailable: the user pastes or uploads the NotebookLM answer/export, and the skill still records it in the dataframe and answers SQL over it. A pasted answer is labelled `source: pasted-export`, never `source: live`.

## When to use

- the user asks a question of a live notebook ("ask my Chemistry notebook what periodic trends it covers").
- the user shares a NotebookLM notebook URL and wants it registered, listed, searched, or set as the active notebook.
- the user wants the same question answered by two or three live notebooks and compared.
- the user wants to see, add, delete, or sync the sources inside a live notebook.
- the user wants SQL over collected NotebookLM data ("which of my notebooks mention periodic trends?", "how many sources does each notebook have?", "show every answer that cited the SME grant form").

## When NOT to use

- Study work from the user's own files with no live notebook involved — use `notebooklm`.
- General web research with no NotebookLM notebook — use `deep-research`.
- SQL over any other data than the NotebookLM dataframe — use `sql-queries`.
- A single quick fact — answer it directly.
- Anything that needs the user's Google password, a token, or a stored login — refuse that part and offer the live-browser route instead.

## Fixed budgets — never exceed these

| Limit | Value |
|---|---|
| Questions per batch run | 10 |
| Notebooks per comparison run | 3 |
| Retries on a transient failure | 2, with backoff; 0 retries on a rate-limit message |
| Wait for one live answer | 120 seconds |
| Source deletions per run | 40 |
| SQL result rows returned | 100 |
| Live runs without the user's approval | 0 — every live run needs explicit approval first |

## Data layout

All state lives under `~/workspace/notebooklm-live/`:

- `library.json` — the notebook registry (id, url, name, description, topics, tags, `source_count`, `added_at`, `last_used`, `use_count`).
- `sources-state.json` — SHA-256 hash per source title per notebook, for dedupe and sync.
- `data/notebooklm-live.sqlite` — the dataframe: tables `notebooks`, `questions`, `sources` (schema in `skills/dataframe-sql/SKILL.md`).
- `data/answers.jsonl` — one JSON object per answered question, appended in run order.
- `runs/<YYYY-MM-DD>/run-<HHMMSS>/` — per-run JSON + Markdown export and verification report.

Nothing here ever holds a password, a token, a cookie, or a browser profile.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Library | `skills/library/SKILL.md` | Register, list, search, activate, remove notebooks; library stats |
| 2. Live query | `skills/live-query/SKILL.md` | Single, batch, and multi-notebook live Q&A in the user's browser session, with citations |
| 3. Sources | `skills/sources/SKILL.md` | List, add, delete, and sync sources in a live notebook; hash dedupe; dry-run first |
| 4. Dataframe SQL | `skills/dataframe-sql/SKILL.md` | Append every answer to the dataframe; read-only SQL over notebooks, questions, sources |
| 5. Verify + export | `skills/verify-export/SKILL.md` | Verify every answer, kill unverified claims, export JSON/Markdown, run stats |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. Batch questions over one notebook dispatch one live-query agent for the whole batch (the browser session stays open across the batch); a comparison dispatches one live-query agent per notebook, in the same turn, each with its own notebook. Dataframe SQL always runs after live-query has written the run's rows. Verify + export always runs last. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Worked examples

**Example 1 — single live question.** the user: "Ask my HSC Chemistry notebook: what are the exceptions to the periodic trend in ionisation energy?" Library resolves the notebook (or registers the URL the user pasted, with topics `chemistry,hsc`). Live-query asks it in his browser session, captures the answer verbatim with its citation chips, writes one row to `questions` and `answers.jsonl`. Verify + export checks the citations exist, then delivers the answer in Bengali with the cited source names and the run file path.

**Example 2 — comparison + SQL.** the user: "Ask my ShopExample competitor notebook and my SME grant notebook the same question — what delivery fee do competitors charge? — then show me which answer cited Foodi." Live-query asks both notebooks, verify + export checks both answers, dataframe-sql runs `SELECT notebook_id, answer FROM questions WHERE question LIKE '%delivery fee%' AND citations LIKE '%Foodi%'` and returns the matching rows as a table.

**Example 3 — source sync with dry-run.** the user: "Sync my ShopExample notebook's sources from `~/workspace/shop-example/research/`." Sources plans add/update/delete/unchanged from SHA-256 hashes, shows the plan, and waits for the user's approval before touching the live notebook. Delete-missing is off unless the user names it.

## Rules that never bend

- Never store a Google session, cookie, password, or token — in a file, in memory notes, or anywhere else. Never ask the user for one.
- Never automate NotebookLM with Playwright, a headless browser, or a stealth flag. Live work happens only in the user's own signed-in browser session, with his approval per run.
- Never present a pasted export as a live answer, and never present a live answer without saying which notebook and when it was asked.
- Never invent a citation, a quote, a source title, or a SQL result. A citation is a chip the live notebook showed, or it does not exist.
- A rate-limit message from NotebookLM ends the run at once. No retry, no second notebook, no workaround. Report the limit and stop.
- SQL is read-only: `SELECT` only, against the local SQLite dataframe. No `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, `PRAGMA`, `ATTACH`, or `VACUUM`, and no SQL against any other database.
- Destructive live actions (delete source, sync with delete-missing, remove notebook from the library) always show a dry-run plan first and wait for the user's explicit approval.
- the user's documents stay his. Never upload a file to NotebookLM, or anywhere else, without his explicit approval for that file.
- Bengali delivery for HSC Chemistry study work, including any file written for it.
- Approval before any outward action: a live query, a source change, or a notebook creation in the user's Google account is an outward action.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; one live-query agent per notebook in a comparison.
- Live browser task (main agent) — the only route to a live notebook, in the user's own signed-in session.
- `muse.exec` with `python3` stdlib `sqlite3` — the dataframe; `SELECT` only, 100-row cap.
- `muse.read` / `muse.write` — `library.json`, `sources-state.json`, `answers.jsonl`, run exports.
- `muse.exec` with `sha256sum` / `python3 -c hashlib` — source-file hashes for dedupe.
- `notebooklm` skill — the study workflow for the user's own files; route there when no live notebook is involved.
- `deep-research` skill — background web context when the live answers leave a gap, only when the user asks.
