---
name: memory-import-verify
description: Phase 2 of memory-import — check every imported claim before anything is saved: confirm it against memory, files, connectors, and conversation history; investigate contradictions before overwriting; never trust the import blindly.
---

# Verify (Memory Import, Phase 2)

The import is a list of claims, not facts. Check each one before it goes anywhere near memory. A claim that cannot be checked is not saved as fact — it is either dropped or flagged, never smuggled in.

## Inputs

- Collect's handoff: the pasted summary or export contents, source assistant, scope, provenance line.
- Access to `muse.memory_search`, `muse.memory_get`, `muse.memory_explain`, `muse.read`, and the connectors named in the claims.

## Steps

1. **Split the import into claims.** One claim per bullet — a fact, a preference, a decision, a deadline, a project state. Keep the import's own wording next to each claim so the verdict can be traced back. Do not merge or rephrase claims here; that is dedupe's job.
2. **Check each claim, in this order.**
   - **Memory first:** `muse.memory_search` with 2–3 phrasings per claim. If memory already says it, note whether it agrees, disagrees, or says nothing.
   - **Files second:** if the claim is about a file, a form, a plan, or a document, read the file (`muse.read`) — the file wins over both the import and memory.
   - **Connectors third:** if the claim is about a live state (an account, a calendar event, an email, a repo), check the live connector. A live fact beats a remembered one.
   - **Conversation history last:** if memory and files are silent, check the conversation the claim came from — only if it is in front of you. Never claim a check you did not do.
3. **Give each claim a verdict — one of five, no other:**
   - `confirmed` — memory, a file, or a live source agrees.
   - `plausible-unverified` — nothing contradicts it, but nothing confirms it either. It may be saved only with the provenance line and the word "unverified" next to it, and only if the user confirms it.
   - `contradicted` — memory, a file, or a live source says otherwise. Do not overwrite. Go to step 4.
   - `stale` — it was true once, but newer evidence says it is no longer true (a changed plan, a finished project, a replaced email). It goes to the flagged list, never to MEMORY.md as current.
   - `unverifiable` — the claim is too vague to check ("I like good design") or rests on nothing at all. Drop it, and say so in one line.
4. **Investigate contradictions before touching anything.** A contradicted claim is a question, not a correction. Use `muse.memory_explain` on the existing memory line to see where it came from and what it rests on. Compare dates: which claim is newer, and which source is more reliable (a file or live check beats a remembered summary; the user's own words beat both). Write down both sides and hand the contradiction to dedupe marked `needs confirmation` — never resolve it yourself by overwriting.
5. **Drop what must never be saved.** Credentials, tokens, PINs, OTPs, codes, API keys — strip on sight, one line saying it was dropped, never the value. Other people's private data the user did not name — drop, unless the user explicitly confirms it belongs in memory.

## Return contract

Return to the coordinator, in a few lines per claim group:

- `confirmed:` the claims that passed, with what confirmed each (memory line, file, or live source).
- `plausible-unverified:` the claims nothing confirms and nothing contradicts.
- `contradicted:` each contradiction with both sides quoted — the import's claim and the existing memory/file/live fact — plus what `muse.memory_explain` showed.
- `stale:` each stale point with the newer evidence that superseded it.
- `dropped:` what was dropped and why (vague, secret, other people's private data).

## Rules

- One claim, one verdict. A claim that is half-confirmed is not confirmed — split it, and verdict each half.
- A single memory hit is not proof. Read the cited source (`muse.memory_get`) before calling a claim confirmed.
- Never present a new inference as what happened. If the import says it and nothing confirms it, that is `plausible-unverified`, not a fact.
- Never let the import's confidence become yours. "The other assistant was sure" is not evidence.
- Never overwrite existing memory in this phase. Verification only reads and judges; only the save phase writes, after the user confirms.
