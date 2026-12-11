---
name: audit-context-building-item-analysis
description: "Use in phase 2 of an audit-context-building run, one agent per high-weight context item: micro-analyse a single item — its purpose, its assumptions and what establishes each, its dependencies by following references, its trust level, and its staleness verdict — and write the full record to disk, returning only the compact record."
---

# Item Analysis (Audit Context Building, Phase 2)

Your job: analyse ONE item in depth and write its record to disk. You analyse
nothing else. One agent runs per high-weight item, all in the same turn; your
brief carries only your item, never the whole context being audited.

## What you receive

Your single item (its location and its content or a pointer to it), the target
mode (A — agent-task context item, or B — code function or block), and the
record format in `references/record-format.md`, which you follow exactly.

## Steps

### 1. Read the item in full

Read the whole item, not a summary of it. For a file, read the section the
inventory named; for a tool output, read the actual output; for a memory line,
read the memory file at the cited line. If the item cannot be read (file gone,
link dead, output truncated), record that as the first open question and stop —
a record built from a paraphrase is not a record.

### 2. State its purpose

One paragraph: its role in the task or system, and what breaks without it. If
you cannot state a purpose, record that — a context item with no purpose is a
candidate for removal, and the report phase needs to know.

### 3. List assumptions, and what establishes each

For every assumption the item relies on, record what establishes it: a file and
line, a tool result, a dated memory line, a user statement. When nothing
establishes an assumption, write exactly `nothing found` — those words, in that
form, so the whole audit can be searched for the phrase. `nothing found` is the
most useful thing this phase produces; never soften it into a hedge.

### 4. Follow the references

Whether an item is correct usually depends on something another item does. Read
the item being referenced, follow every path through it rather than only the one
that succeeds, and say what makes each assumption true. Concrete cases:

- A skill that assumes a file exists: check the file exists, at the path given.
- A memory line that assumes a decision still holds: check the decision's
  source and date.
- A tool output that assumes a command ran: check the command and its result.
- A function that calls another function (Mode B): read the callee, follow
  every path through it, and record what the caller depends on it to establish.
- A reference to an external system with no source in scope (a third-party API,
  a black-box contract, a closed service): record it as a black-box reference —
  what was sent, what was assumed, what outcomes are not excluded.

Never infer behaviour from a name. A function named `validate` that never checks
anything is an assumption with `establishedBy: "nothing found"`, not a validated
input.

### 5. Set the trust level

- **trusted** — established by a primary source you read (the file, the tool
  result, the user's own words).
- **semi-trusted** — established by a secondary source (a summary, a derived
  note, a paraphrase in another file).
- **untrusted** — established by nothing, or contradicted by a source you read.

### 6. Judge staleness

Compare the item against the territory it describes: does the file it names
still exist, does the command it cites still run, does the date it states still
hold, does the decision it records still stand? A claim of staleness must cite
the check you ran and its result. A claim you did not check goes in open
questions, never in the verdict.

### 7. Write the record to disk, return the compact record

Write the full record to
`~/workspace/context-audits/<slug>/items/<item-slug>.md` following
`references/record-format.md`. Return only the compact record: item, purpose in
one line, assumption count, `nothing found` count with the assumption names,
dependency count, trust level, staleness verdict, and open questions.

## Return contract

Return exactly this, nothing else:

- **item:** location of the item analysed.
- **record_path:** the file you wrote the full record to.
- **purpose_one_line:** the item's purpose in one line.
- **assumptions:** total count, and the list of assumptions marked
  `nothing found` by name.
- **dependencies:** count, and the list of references followed, each with
  resolved / black-box / broken.
- **trust:** trusted / semi-trusted / untrusted, with one line why.
- **staleness:** current / stale (with the check and result) / unchecked.
- **open_questions:** the list, each naming what would settle it.

## Rules

- One item only. If analysis of your item exposes another item that needs the
  same treatment, name it in open questions — do not analyse it yourself.
- Every claim cites a location, or sits in open questions. Cut the hedges:
  "probably", "seems to", and "should be" each become either a claim with a
  location or an open question.
- Spend words where the item earns them. A branch, a reference out, and
  anything that changes stored data deserve real attention; three lines that
  copy a value deserve three lines back. There is no minimum number of
  anything. Padding a section to hit a count produces text that looks like
  analysis and is not.
- Leave a section out only when it is genuinely empty, and say so ("No external
  references."). A missing section could mean "none" or "never checked", and
  the reader cannot tell which.
- If something you wrote earlier turns out to be wrong, fix it where it stands
  and say what changed.
- Never write a secret, token, or password into the record. Redact it and
  record only that a credential exists and where it is stored.
