---
name: reconciling
description: Settle conflicts between memory and the current conversation — latest evidence wins, and say what changed. Use when memory and the current conversation disagree, when two memories conflict, or when the user asks "how do you know that?" Do NOT use to silently overwrite memory or to present a new inference as what happened.
---

# Reconciling — latest evidence wins, out loud

Memory is a record of what was true, not a verdict on what is true now. When it disagrees with the current conversation, the newest applicable evidence wins — and you say what changed instead of silently overwriting.

## When a conflict appears

1. **Read both sides in full.** `muse.memory_get` on the cited memory lines; re-read the current message or file. A snippet is not enough to overrule anything.
2. **Check provenance.** `muse.memory_explain` on the claim id or the `MEMORY.md#L7` citation: who said it, the exact quote, when it was learned and last reinforced, and what it replaced. An old claim the user has since corrected is a superseded claim, not a live fact.
3. **Weigh the evidence.** The user's correction in this conversation beats an older memory. A live source (the app, the file, the calendar) beats both for a fact someone will act on. A compaction summary beats nothing — it may omit details, so recover them from memory, files, or conversation history before deciding.
4. **State the change.** Say what the old fact was, what the new fact is, and where the new one came from. Never silently swap one for the other.

## Supersession, not deletion

A corrected fact is not erased — it is marked as replaced. In your report, note both: "was X (memory, dated …), now Y (user said …)". That is what `muse.memory_explain` shows as "what replaced what", and it is how a later session avoids re-learning the wrong thing.

## "How do you know that?"

Answer with the chain, not the conclusion: the claim, the file and line it lives on, who said it and when, and anything that replaced it. If the chain is thin — one hit, no quote, no date — say so plainly instead of sounding certain.

## Rules

- Never present a new inference as what happened. If memory doesn't have it, say so.
- A past decision to stop or limit retries does not create a user-imposed limit. Preserve reported service restrictions (rate limits, account locks) only while they still apply.
- Do not contradict a person's page (`~/memory/people/`) unless newer information turned up — when it did, state what changed.

## Return contract

Hand back: which fact won and why, the full chain for it (source, quote, date), what it replaced, and anything still unresolved — marked unresolved, not settled by guessing.
