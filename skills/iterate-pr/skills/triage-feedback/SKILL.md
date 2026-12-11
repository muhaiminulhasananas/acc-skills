---
name: triage-feedback
description: "Use every iterate-pr round, before checking CI, to fetch review comments, bucket them high/medium/low/bot/resolved, and detect conflicting feedback — returns what must be fixed and what must stop the run."
---

# Triage Feedback (Iterate PR, Phase 2)

Your job: fetch every review comment on the PR since the last round, sort it into buckets, and spot the feedback that must stop the run. You fix nothing. You return a triage table the fix phase works from.

## What you receive

PR identity (owner, repo, number, head SHA) from phase 1, the previous round's triage (which items were already fixed, so you can mark them resolved instead of re-fixing them), the round number, and the low-priority answer if the user already gave one.

## Steps

### 1. Fetch the feedback

- Use the GitHub connector's reviewed read tools (`get_pull_request`, and the pulls-comments surface the connector exposes) to fetch review comments, inline review threads, and general PR comments for this PR. Fetch only comments on or after the current head SHA's push — older comments belong to earlier rounds and were already triaged.
- If a read tool does not expose a comment thread, say so plainly and fetch the PR page text — never invent comment contents, authors, or file/line references.
- Record for each comment: author, file + line (when inline), exact quoted text, timestamp, resolved/outdated state when the tool exposes it.

### 2. Bucket every comment

| Bucket | Meaning | Action |
|---|---|---|
| `high` | A real defect, a requested change, a blocking concern | Fix (phase 4) |
| `medium` | A real improvement that should be made, not blocking | Fix (phase 4) |
| `low` | Nit, style, naming, optional suggestion | Ask the user once per run, batched (see step 4) |
| `bot` | Automated reviewer / informational bot comment | Fix the real issue if one exists; if it is a false positive, record the explanation — do not silently reply |
| `resolved` | Already addressed, outdated, or fixed in a previous round | Skip — record why, never re-fix |
| `conflicting` | Two reviewers demand opposite changes, or a reviewer contradicts an earlier instruction | STOP the run (see step 3) |
| `unclear` | Cannot be mapped to code, or the ask is ambiguous | STOP that item — report it as needing a human decision, keep fixing the rest |

Bot comments that are purely informational (Codecov, Dependabot, coverage notices) are not feedback at all: drop them from the table and note the count. Never treat them as `low`.

Severity is judged by what the comment says, not who said it: a bot reporting a real null-pointer is `high`; a human suggesting a rename is `low`. When unsure between `medium` and `low`, pick `medium` and say why — under-triaging a real issue is worse than over-triaging a nit.

### 3. Detect conflicting feedback — a stop condition

Conflict means any of these, quoted from both sides:

- Two reviewers demand opposite changes to the same code.
- A reviewer contradicts their own earlier instruction, or the PR author's stated decision, without acknowledging it.
- A reviewer demands a change that would re-break a CI check fixed in an earlier round.

When a conflict exists: mark the item `conflicting`, quote both sides with authors and timestamps, and return a STOP verdict for the run. Never pick a side silently, never "split the difference". The user decides; the loop resumes only after they do.

### 4. Low-priority feedback — ask once, batched, never block

- The first round that finds `low` items presents them all in one message, in this format:

```text
Found 3 low-priority suggestions:
1. [l] "Consider renaming this variable" - @reviewer in api.py:42
2. [nit] "Could use a list comprehension" - @reviewer in utils.py:18
3. [style] "Add a docstring" - @reviewer in models.py:55

Which should I address? ("1,3", "all", or "none")
```

- If the user does not answer, proceed with high/medium only and record the lows as deferred in the round file. Never block the loop waiting for an answer.
- In later rounds, only newly arrived `low` items are added to the same question — and only if the user has not already answered "none".

### 5. Persist the round evidence

Append to `~/workspace/pr-runs/<owner>-<repo>-pr<NUMBER>/round-<N>.md`: the fetched comments (quoted), the bucket table, the conflict check result, and the low-priority question + answer (or "unanswered — deferred").

## Return contract

Return exactly this, nothing else:

- **Buckets:** one row per comment — author, file:line, quoted text, bucket, and (for `resolved`) why it was skipped.
- **Fix list:** the `high` + `medium` items, in priority order, each with the file:line and the quoted ask.
- **Conflicts:** each `conflicting` item with both sides quoted, or "none".
- **Unclear items:** each `unclear` item and what a human must decide.
- **Low-priority:** the batched question (if asked this round), the user's answer (if any), and the deferred list.
- **Verdict:** GO (fix list non-empty or empty with nothing to fix), or STOP (conflict found — name it).
- **Evidence:** the tool calls you ran, what was fetched, and the time read.

## Rules

- Never invent a comment, an author, or a file:line. Quote from the tool output or say the fetch failed.
- Never re-fix an item a previous round already fixed — check the previous round file first.
- Never treat Codecov, Dependabot, or informational bot noise as feedback.
- A bot false positive is recorded with its explanation in the round file; replying to the thread is a write action needing the user's approval — default to recording, not replying.
- Never silently resolve a conflict. Quote both sides and stop.
