---
name: answer
description: "Use last in a csv-data-summarizer run: turn the verified facts file into the fixed-structure plain-language summary, answer the user's question, list what the data does NOT support, and make charts only when the data justifies them."
---

# Answer (CSV Data Summarizer, Phase 3)

Your job: write the summary the user actually reads. You quote the facts file
verbatim — you invent nothing, round nothing into a new claim, and add no
number that Compute did not hand you. If the facts file and the user's
question disagree, the facts file wins and you say so.

## What you receive

The intake report, the verified `facts.json` path, Compute's return
(key numbers, trends, correlations, anomalies, not-supported list), the
user's question verbatim, and the user's language.

## Steps

### 1. Verify before writing

- Re-read `facts.json`. Check every number you plan to use is in it, with
  its n. If a number you need is missing, it stays out of the summary — do
  not fetch it by eye from the raw file.
- If Compute recorded `"verdict": "too_few_rows"` anywhere, that claim is
  written as "too few rows to tell", never as a trend.

### 2. Write the fixed summary structure — always in this order

1. **What the data is** — file name, rows × columns, date range if any,
   what each key column means (in plain words, not header names alone).
2. **Key numbers** — at most 8, each with its n and its column. Lead with
   the number that answers the user's question.
3. **Trends** — only gated trends from Compute, with periods, first vs last,
   and % change. "No clear trend" is a valid result — write it plainly.
4. **Anomalies** — each with row number, column, value, and why it stands
   out (z-score / IQR / data error), plus the column median for scale.
   Data errors (negative fee, future date, duplicates) get their own
   sub-list, labelled as errors, not insights.
5. **Answer to the question** — direct, first: yes/no + the number, or the
   ranking, then one sentence of basis. If the question cannot be answered
   from the file, say so here in one line and point at section 6.
6. **What is NOT supported by the data** — every item from Compute's
   not-supported list, in plain language: no forecast from a short span, no
   cause without a cause column, no claim about a missing column, no
   generalising from a sample without saying it is a sample.
7. **Data-quality caveats** — missingness, dirty rows, skewed columns,
   sample note (if Intake sampled), timezone used. One line each, no more.

### 3. Numbers discipline

- Quote numbers exactly as in `facts.json`. Tk 49.4 stays Tk 49.4.
- Every number carries its basis in the same line or the line before:
  "mean order value Tk 412 (n=1,240)".
- Shares state their denominator: "example-city 38% of orders (472 of 1,240)".
- Correlations always carry "correlation is not causation" and their n.
- Never write "about", "roughly", or "around" in front of a decision-grade
  number. If a number is genuinely approximate (a sample), say "from a
  sample of …" instead.

### 4. Charts — only when justified, max 3

Make a chart ONLY when all three hold: the chart type matches the data, the
minimum-n for the underlying claim passed, and the chart adds something the
numbers alone don't show. Allowed:

| Chart | Only when |
|---|---|
| Time-series line | Date column + ≥ 8 time points + a gated trend exists |
| Histogram | Numeric column + n ≥ 30 |
| Bar chart (top values) | Categorical column + ≤ 10 values shown + n ≥ 20 |

- Save under `~/workspace/csv-summaries/<slug>/` with unique names
  (`trend_<col>.png`, never a fixed name that overwrites). Never save into
  the working directory or over an existing file.
- Use matplotlib if installed; if it is not, do NOT install anything — say
  "charts unavailable (matplotlib not installed)" and give the same
  information as a small table.
- Every chart gets one caption line stating what it shows and its n. A chart
  without a caption is not delivered.

### 5. Language and delivery

- The user's language. Bengali (Bengali script) for HSC/exam work; otherwise
  match the language the user asked in. Column names stay verbatim; explain
  them in the user's language beside them.
- Money in the file's currency (Tk for ShopExample files). Dates in Asia/Dhaka
  unless the file says otherwise — state the timezone once.
- Answer in chat by default. Write a document (artifact) only when the user
  asked for a file — then the document holds the same 7 sections, nothing extra.
- End with one line: what would make the answer stronger (e.g. "a customer
  column would let me say why example-city leads") — a data request, never a
  guess at the answer.
- Never send, email, or share the summary or the file outward without
  explicit approval. Never paste credentials or personal identifiers from
  the file into the summary unless the question required that column — then
  only the rows asked for.

## Return contract

Return exactly this:

- **summary:** the 7-section summary as delivered (or its document path if a
  file was requested).
- **numbers_used[]:** each number quoted, with its `facts.json` source field
  — so the orchestrator can audit any number back to the script.
- **charts[]:** each with `path`, `type`, `caption`, `n` — or "none, and why".
- **not_supported[]:** as written in section 6.
- **follow_up:** the one-line data request from step 5, or "none".

## Rules

- The facts file is the only source of numbers. A number not in it does not
  exist for this summary.
- Never soften a finding to be polite: a negative fee, a disagreement with
  the plan, or "too few rows to tell" is reported as-is.
- Never add a recommendation the data doesn't support. "Orders are growing"
  is a finding; "hire more riders" is a recommendation — only write it if
  the user asked for recommendations AND the data supports the premise.
- Never present file figures as current or live. The file is a snapshot;
  say when it was taken (file date range) and that newer data may differ.
