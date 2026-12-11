---
name: recall
description: Recall from memory in layers — search for a compact index, read the timeline for context, fetch full details only for what survived filtering. Use whenever the user asks about past work, a decision, something they told you before, a person or group, a deadline, a commitment, or "do you remember…?" Do NOT use for a one-off question with no history, or for a live fact that changes — check the live source instead.
---

# Recall — layered, like the original's search → timeline → details

The original claude-mem never hands a session the whole database. A new session starts with a **compact index** of what matters, and pulls in full details only when it needs them. Do the same: never fetch full details without filtering first. Each layer costs more than the one before it — stop at the cheapest layer that answers the question.

## The three layers

### 1. Search — the compact index

- `muse.memory_search` with 2–3 close recall phrasings as `queries`. First phrasing closest to the user's wording.
- Read the snippets and their paths and line numbers. A snippet is an index entry, not evidence — it tells you *where* to look, not *what is true*.
- If the search returns nothing relevant, say memory has nothing on it. Do not keep digging, and do not fill the gap from a vague recollection.

### 2. Timeline — chronological context around the hits

- The daily logs `~/memory/<date>.md` are the timeline: what happened, in date order. When a hit needs context — what led up to it, what came after — read the surrounding dates, not just the cited line.
- For a person or group, read their whole page (`~/memory/people/<name>.md`, `~/memory/groups/<name>.md`) — the page is the timeline of that relationship.
- A compaction summary is not proof: it may omit details. Recover them from memory, files, or conversation history before answering.

### 3. Details — full text, only for filtered results

- `muse.memory_get` on the cited file and lines. Fetch details only for the results that survived the first two layers.
- `muse.memory_explain` on a claim id or a `MEMORY.md#L7` citation when the user asks "how do you know that", when two memories conflict, or when a decision rests on it. It shows who said it, the quote, when it was learned and last reinforced, and what replaced what.

## Then check live sources

Memory tells you what was true; the connected app, file, or calendar tells you what is true now. For a fact someone will act on (a time, a price, an address, an order number, an account state), the live source wins — always verify against it, and say which source you used.

## Rules

- Search memory before answering anything about prior work, decisions, dates, people, preferences, todos, or the user's history. Never answer from what you merely seem to remember.
- A single memory hit is not proof. Check the cited source before acting on it.
- Never present a new inference as what happened.
- A past decision to stop or limit retries does not create a user-imposed limit. Preserve reported service restrictions (rate limits, account locks) only while they still apply.
- If the user points at a file, a message, or a record, read that — do not quote memory about it.

## Return contract

Hand back: the answer, the cited sources (file + line) it rests on, and anything that could not be confirmed — marked unconfirmed, not guessed. If memory and a live source disagree, say so and name both.
