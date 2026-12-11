---
name: csv-data-summarizer
description: "Read and analyze CSV or TSV files and answer questions about the data in plain language — key numbers, trends, anomalies with row evidence, and what the data does NOT support. Use whenever the user uploads or references a CSV/TSV file, asks to summarize or analyze tabular data, or asks a question answerable from a spreadsheet file. Do NOT use for Google Sheets (use google-workspace instead) or for live database queries."
---

# CSV Data Summarizer (Muse)

Turn a CSV or TSV file into a trustworthy plain-language summary — with every
number traced to the file, every trend checked against a minimum row count,
and every anomaly pinned to its row. No invented numbers, no trend claimed
from too few rows, no chart that the data does not justify.

This is a Muse-native rebuild of `coffeefuelbump/csv-data-summarizer-claude-skill`
(486 stars). The original is a single `analyze.py` that dumps `describe()` output
and charts; this version adds what it lacks: file-intake checks (delimiter,
encoding, headers, row counts), a deterministic facts script, minimum-n rules
for every claim, row evidence for anomalies, a "what is NOT supported" section,
and answers to the user's actual question instead of a stats dump.

## When to use

- The user uploads or references a `.csv` or `.tsv` file.
- The user asks to summarize, analyze, or visualize tabular data in a file.
- The user asks a question answerable from a file ("Which area had the most
  orders?", "Is revenue growing?", "What's wrong with this data?").
- ShopExample work: orders, costs, rider payouts, area/category exports.
- SME grant work: checking a figures export against the plan (never a substitute
  for recalculating §12 in Claude — flag mismatches, don't silently fix them).

## When NOT to use

- Google Sheets / Excel workbooks — use the google-workspace skill and the
  Sheets connector instead. (A `.csv` export of a sheet is fine here.)
- Live database queries — the skill reads files only; it cannot run SQL.
- A single quick fact from a tiny table the user pasted inline — answer
  directly, don't run the full pipeline.
- A live price, stock, or account check — a file is a snapshot, never current.

## Effort tiers — scale to the file and the question

| Tier | When | Phases | Charts |
|---|---|---|---|
| quick | ≤ 1,000 rows, one narrow question ("what's the average order value?") | Intake + Compute + Answer, one pass each | None — answer in text |
| standard | Default: any real summary or multi-part question | All 3 phases, full checks | Up to 2, only if justified |
| deep | Decision-grade: SME grant figures, investor numbers, or ≥ 2 files to reconcile | All 3 phases + a second Compute pass that cross-checks the files against each other | Up to 3, only if justified |

Never run a deep tier on a quick question. Never present a quick tier as a
verified, decision-grade report.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task
context (subagents don't inherit context). Phases run in order; each phase's
return is verified on disk before the next starts. A subagent's "success"
report is never evidence on its own — check the facts file.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Intake | `skills/intake/SKILL.md` | File checks: exists, size budget, delimiter, encoding, headers, row counts, column types, date detection by parsing values |
| 2. Compute | `skills/compute/SKILL.md` | Deterministic facts via `scripts/analyze.py`: stats, trends, correlations, anomalies with row evidence — all under minimum-n rules |
| 3. Answer | `skills/answer/SKILL.md` | Fixed summary structure, answers the user's question, "what is NOT supported", charts only if justified, in the user's language |

## Budgets and stop conditions

- **File budget:** default max 50 MB / 500,000 rows per file. Above that, take a
  deterministic sample (every k-th row, k chosen so the sample is ≤ 100,000
  rows) and say plainly the summary covers a sample, with the sampling rule.
- **Chart budget:** max 3 charts, saved under
  `~/workspace/csv-summaries/<slug>/` with unique names — never overwrite
  files in the working directory with fixed names.
- **Question budget:** answer the question asked plus at most 2 closely related
  follow-ups the data obviously supports. Don't pad with unrelated stats.
- **Stop and ask (the only questions allowed):** the file cannot be read
  (missing, corrupt, unknown delimiter after sniffing), the file has no usable
  header row, or the user's question cannot be answered from any column in
  the file. In each case report exactly what was tried and stop — do not guess
  a delimiter, invent a header, or answer from memory. One round of
  clarification, then stop if still blocked.

## Rules that never bend

- **Every number comes from `scripts/analyze.py` output.** If a number is not
  in the facts JSON, it does not appear in the summary. Never round a number
  into a different claim (Tk 49.4 stays Tk 49.4, not "about Tk 50" in a
  decision-grade summary).
- **Minimum-n rules (see Compute):** trend ≥ 8 time points and ≥ 30 rows;
  correlation ≥ 30 paired rows; a "top category" claim ≥ 20 rows; a
  distribution shape claim ≥ 30 values. Below the minimum, say "too few rows
  to tell" — never claim the trend anyway.
- **Anomalies need row evidence:** row number + column + value + why it stands
  out. An anomaly with no row is not reported.
- **Correlation is not causation.** Say so whenever a correlation is reported.
- **The file is a snapshot.** Never present file figures as current/live, and
  never mix them with remembered figures (e.g. ShopExample's Tk 49 contribution
  per order on Tk 71 income) without labelling which is which. If the file
  disagrees with a remembered figure, report the disagreement — don't
  silently overwrite either side.
- **Money:** amounts in the file's own currency. For ShopExample files, Tk.
  Never convert currency unless the user asks.
- **Dates:** Asia/Dhaka unless the file says otherwise; state the timezone
  used.
- **Language:** the user's language. Bengali (Bengali script) for HSC/exam
  work; otherwise match the language the user asked in.
- **No outward action:** never email, message, post, or share the summary or
  the file without explicit approval. The summary lives in the workspace
  unless the user asks for it elsewhere.
- **No secrets:** CSVs sometimes contain tokens, passwords, or personal data.
  Never paste credentials from a file into chat, and never include personal
  identifiers (phone, email, NID) in the summary unless the user's question
  requires that column — then show only the rows asked for.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.exec` — run `scripts/analyze.py` (stdlib only: no pandas, no
  matplotlib dependency for the facts step) and inspect files.
- `muse.read` — read the file's first rows during intake; read the facts JSON
  during answer.
- `muse.memory_search` — before answering, check what is already known about
  the topic (e.g. ShopExample's rollout, SME grant figures) so the summary can flag
  agreement or disagreement with the user's own records instead of guessing.
- Artifact tools — write the summary as a document only when the user asked
  for a file; otherwise answer in chat.
- Charts (optional, Answer phase only): `muse.exec` with matplotlib if
  installed; if it is not installed, say so and give the numbers as a table
  instead of installing anything silently.

## Worked example

**ShopExample orders export.** User: "Here's `shop-example_orders_nov.csv` — which
areas are doing best and is it growing?" Intake finds 1,240 rows, comma
delimiter, headers `order_date, area, category, order_value_tk,
delivery_fee_tk`, no missing dates, 3 rows missing `category`. Compute finds
mean order value Tk 412 (n=1,240), example-city 38% of orders, a rising daily
order count over 18 days (≥ 8 points, so the trend claim is allowed), and 2
anomalies: row 847, order_value_tk Tk 9,800 (z = 6.1); row 1,102, a negative
delivery fee. Answer delivers the fixed structure in the user's language:
what the data is, key numbers, the trend with its basis, both anomalies with
row numbers, the answer (example-city leads; yes, growing, +X orders/day), and
"not supported" (cannot say why example-city leads — no customer or marketing
columns; cannot project December from 18 days).

## Files

- `scripts/analyze.py` — deterministic stdlib-only facts extractor; writes a
  JSON facts file. No third-party dependencies, no network, no writes outside
  its output path.
- `skills/intake/SKILL.md`, `skills/compute/SKILL.md`,
  `skills/answer/SKILL.md` — phase sub-skills.
- `improvements.md` — what changed vs the GitHub original, audit scores.
