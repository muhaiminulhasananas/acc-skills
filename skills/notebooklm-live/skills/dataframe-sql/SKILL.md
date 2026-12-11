---
name: notebooklm-live-dataframe-sql
description: "Phase 4 of notebooklm-live — the capability the GitHub original lacks: append every live NotebookLM answer, notebook and source into a local SQLite dataframe and answer the user's questions with read-only SQL over it. Use when the user asks a question across his collected NotebookLM answers, notebooks or sources ('which notebook said…?', 'how many sources…?', 'show every answer that cited…?'). SELECT only, 100-row cap, never another database."
---

# Dataframe SQL (NotebookLM Live, Phase 4)

Turn live NotebookLM answers into a table the user can interrogate with SQL — the part the GitHub original never had. The original's answers only ever lived in one-off JSON/Markdown exports. Here every answer, notebook, and source lands in one local SQLite database, and SQL answers questions across runs, notebooks, and time.

## Inputs

- Rows from the live-query phase (`answers.jsonl` rows) and the library/sources phases (notebook entries, source lists).
- The database: `~/workspace/notebooklm-live/data/notebooklm-live.sqlite`.
- the user's question in plain words, or a SQL statement he wrote himself.

## Schema — created once, never altered by a query

```sql
CREATE TABLE IF NOT EXISTS notebooks (
  id TEXT PRIMARY KEY,
  url TEXT NOT NULL,
  name TEXT NOT NULL,
  description TEXT,
  topics TEXT,
  tags TEXT,
  source_count INTEGER,
  added_at TEXT,
  last_used TEXT,
  use_count INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS questions (
  row_id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,
  notebook_id TEXT NOT NULL,
  notebook_url TEXT NOT NULL,
  question TEXT NOT NULL,
  answer TEXT,
  citations TEXT,
  status TEXT NOT NULL,
  attempts INTEGER DEFAULT 1,
  asked_at TEXT NOT NULL,
  source TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sources (
  notebook_id TEXT NOT NULL,
  title TEXT NOT NULL,
  type TEXT,
  source_id TEXT,
  seen_at TEXT NOT NULL,
  PRIMARY KEY (notebook_id, title)
);
```

`citations` and `topics`/`tags` are stored as `||`-separated text so `LIKE '%…%'` works on them. `questions.source` is `live` or `pasted-export`.

## Steps

1. **Load first.** Insert the run's new rows (from `answers.jsonl`), upsert the notebook entries, and replace the `sources` rows for any notebook whose source list was freshly read. Inserting is the only write this phase ever does, and it writes only to this database.
2. **Translate the question.** Turn the user's plain-words question into one `SELECT` statement. If he wrote SQL himself, use his statement after step 3 checks it.
3. **Check the statement before running it.** Allowed: exactly one statement, starting with `SELECT` or `WITH ... SELECT`. Rejected, with an error naming the keyword: `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, `PRAGMA`, `ATTACH`, `DETACH`, `VACUUM`, `REPLACE`, `TRUNCATE`, a second statement, or a semicolon outside the final position. Values are passed as parameters, never pasted into the statement text.
4. **Run it with the stdlib only.** `python3` with the `sqlite3` module from the standard library — no pandas, no extra package, no network. Open the database read-only where the query is the user's own SQL (`mode=ro`); the load step opens it read-write.
5. **Cap the output.** At most 100 rows. When the query matches more, return the first 100 and say how many rows matched in total.
6. **Return a table plus one line of reading.** Column headers, rows, `row_count`, `total_matching`, and a single sentence saying what the rows show. Never present a row count as a finding about the world — it is a count of the user's collected answers.

## Fixed query library — use these before writing new SQL

| the user asks | SQL |
|---|---|
| How many questions has each notebook answered? | `SELECT notebook_id, COUNT(*) AS n FROM questions WHERE status='success' GROUP BY notebook_id ORDER BY n DESC` |
| Which answers mention a term? | `SELECT notebook_id, question, substr(answer,1,200) FROM questions WHERE status='success' AND (question LIKE '%<term>%' OR answer LIKE '%<term>%')` |
| Which answers cited a source? | `SELECT notebook_id, question, citations FROM questions WHERE status='success' AND citations LIKE '%<source>%'` |
| Same question across notebooks | `SELECT notebook_id, answer FROM questions WHERE question = '<question>' ORDER BY notebook_id` |
| Which questions failed or hit the rate limit? | `SELECT notebook_id, question, status FROM questions WHERE status='error' ORDER BY asked_at DESC LIMIT 20` |
| How many sources does each notebook have? | `SELECT notebook_id, COUNT(*) AS n FROM sources GROUP BY notebook_id ORDER BY n DESC` |
| Which notebooks cover a topic? | `SELECT id, name FROM notebooks WHERE topics LIKE '%<topic>%'` |
| Most-asked notebooks | `SELECT notebook_id, COUNT(*) AS n FROM questions GROUP BY notebook_id ORDER BY n DESC LIMIT 10` |

`<term>`, `<source>`, `<topic>`, and `<question>` are parameters, never pasted raw into the statement.

## Return contract

Return to the coordinator:

- `status:` `success` or `error`.
- `sql:` the exact statement that ran.
- `columns:` the column names, in order.
- `rows:` the result rows (at most 100), as objects keyed by column name.
- `row_count:` rows returned. `total_matching:` rows the query matched.
- `reading:` one sentence saying what the rows show.
- `database:` the path to the SQLite file.
- `error:` the exact message when the statement was rejected or failed.

## Rules that never bend

- SQL is read-only. A rejected keyword is an error, never a prompt to rephrase the write into a `SELECT`.
- Never run SQL against any database other than `~/workspace/notebooklm-live/data/notebooklm-live.sqlite`.
- Never claim a SQL result proves a fact about the world. It proves only what the user's collected NotebookLM answers contain. When the dataframe has no row on a topic, say "no collected answer covers this" — never fill the gap from general knowledge.
- Never present a pasted-export row as a live answer. The `source` column separates them, and the reading sentence names the mix when both appear.
- Never store a password, token, cookie, or session in the database or anywhere else.
