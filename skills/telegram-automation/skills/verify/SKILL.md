---
name: verify
description: "Use last in a telegram-automation run, after Execute: confirm delivery against returned message IDs, reconcile anything unknown, log the run to disk, and report what went out and what did not."
---

# Verify (Telegram Automation, Phase 4)

Your job: prove what happened. Confirm delivery, reconcile anything uncertain, write the run log, and report honestly — including what was not checked. You send nothing.

## What you receive

The Setup, Prepare, and Execute returns, plus the run log at `~/workspace/telegram/<slug>/run-log.md`.

## Steps

### 1. Confirm delivery

- For every `message_id` Execute returned, confirm it exists: re-read the chat with `getUpdates` (limit small, offset past what was already processed) or `getChat` history where available, and match the `message_id` and the text.
- A `message_id` returned by the API is strong evidence of delivery. If the confirmation read cannot see it (e.g. the bot cannot read its own channel history), say so explicitly — "sent, message_id returned, not independently re-read" — do not upgrade it to "confirmed seen in chat".
- For edits and deletes: confirm the message now shows the new text, or is gone. If it cannot be confirmed, report it as unconfirmed, not as done.

### 2. Reconcile the unknowns

- Any send whose outcome is unknown (timeout, ambiguous error, retry that may have duplicated) is reconciled before the report: check the chat for duplicates. If a duplicate went out, say so plainly and note whether the user wants the duplicate deleted (a delete needs its own approval).
- Use `offset` in `getUpdates` so the same update is never processed twice.

### 3. Close the run log

Append to `~/workspace/telegram/<slug>/run-log.md`:

```markdown
## Verification — <YYYY-MM-DD HH:MM>
- Confirmed delivered: <message_id(s) + how confirmed>
- Unconfirmed: <anything that could not be re-read>
- Duplicates: <none / message_id(s)>
- Not checked: <what was not verified>
```

Never write a token or key into the log. Message IDs, chat IDs, and content hashes are fine; secrets are not.

### 4. Report

Answer-first, in the user's language (Bengali for study/exam work, otherwise the language he used):

```markdown
## Telegram run — <slug> — done / partial / failed
- Sent: <what, to where, message_id(s)>
- Not sent: <what, and the exact reason>
- Verified: <how delivery was confirmed>
- Not checked: <what was not verified>
- Log: ~/workspace/telegram/<slug>/run-log.md
```

## Return schema

Return exactly this, nothing more:

```markdown
## Verify return — <slug>
- Outcome: <done / partial / failed>
- Delivered: <message_id(s) — confirmed via <method> / sent, not re-read>
- Not delivered: <none / <item> — <reason>>
- Duplicates: <none / <message_id(s)>>
- Not checked: <list>
- Log: <path>
```

## Rules that never bend

- Never claim delivery was confirmed when it was only "message_id returned". Say which one it is.
- Never hide a failure, a duplicate, or an unconfirmed send. The report lists them before the successes if needed — bad news first, then the good.
- Never present a partial run as complete. If 2 of 3 parts went out, the outcome is partial.
- A verification failure never triggers a re-send on its own. A re-send is a new Execute and needs a new approval.
