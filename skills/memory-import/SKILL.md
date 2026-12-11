---
name: memory-import
description: "Import context from another AI assistant into this assistant's memory — safely. Use when the user pastes a summary or export from Claude, ChatGPT, Gemini, or another assistant, asks to move what another assistant knows about them here, wants a prompt to get a portable memory summary from another assistant, or wants to import a chat export (ZIP). Verifies every claim, dedupes against what is already saved, flags stale or contradicted points, and saves only what is true and useful. Do NOT use for recalling what is already saved (use claude-mem), for a live fact that changes (check the live source), or for anything the user did not paste or upload."
---

# Memory Import (Muse)

Take what another assistant knows about the user and put it into this memory — without importing its mistakes. The other assistant's summary is a **claim to check**, never a fact to trust. Every bullet that lands in `~/MEMORY.md` has been verified, deduped, and confirmed by the user.

This skill sits **on top of claude-mem**, it does not replace it. claude-mem is the memory system itself (recall, capture, reconcile, people, prune). This skill governs one job only: **importing**. When the import is done, claude-mem owns the result.

## The loop

1. **Collect** — get the import in. Give the user the portable-summary prompt for the other assistant, or take a pasted summary / uploaded export. Decide the scope first: one project, or everything.
2. **Verify** — check every claim against memory, files, connectors, and conversation history. Verdict per claim: confirmed, plausible-but-unverified, contradicted, stale, or unverifiable.
3. **Dedupe** — compare against what is already saved. Merge into existing sections and wording; never save the same fact twice. Stale or superseded points are flagged, not saved as current.
4. **Save** — show the user the staged candidates (save / skip / needs confirmation), apply only after confirmation, write with provenance, and report what was saved, skipped, and flagged.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + the full task context (subagents don't inherit context). Phases run in order — verify needs collect's claims, dedupe needs verify's verdicts, save needs dedupe's lists. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Collect | `skills/collect/SKILL.md` | Portable prompt, pasted summary or export file, scope (one project vs everything) |
| 2. Verify | `skills/verify/SKILL.md` | Claim-by-claim check against memory, files, connectors, history; contradictions investigated, never overwritten blindly |
| 3. Dedupe | `skills/dedupe/SKILL.md` | Compare with existing memory, merge wording, flag stale/superseded, return save / skip / confirm lists |
| 4. Save | `skills/save/SKILL.md` | Show staged candidates to the user, apply after confirmation, write with provenance, report the outcome |

## Rules that never bend

- **Never trust the import blindly.** The other assistant can be wrong, out of date, or describing a different user. Every claim is checked before it is saved. An unverified claim is never written as fact.
- **Never import secrets.** No passwords, tokens, PINs, OTPs, verification codes, API keys, or any secret — strip them on sight, never write them down, never repeat them. If the import contains one, say so in one line ("the import contained a credential, it was dropped") and move on.
- **Never import other people's private data.** Names, emails, or numbers of people the user did not name themselves stay out unless the user confirms they belong in memory.
- **Never silently overwrite existing memory.** If the import contradicts what is already saved, investigate first (provenance, dates, the live source) and ask the user — the newer claim does not automatically win.
- **Stale is flagged, not saved.** A point the import presents as current but that newer evidence contradicts goes on the flagged list with the reason — it never lands in `~/MEMORY.md` as a current fact.
- **MEMORY.md candidates are always review-required.** Nothing is written to `~/MEMORY.md` before the user has seen the staged list. Daily-log notes from an import follow the same rule.
- **Memory is personal to the user.** Nothing imported goes into a search query, a form field, a file, or a message to anyone else. The import itself is never forwarded.
- **Match the existing style.** New bullets follow `~/MEMORY.md` as it already reads: short, dated, with provenance in parentheses — `(told 2026-11-11)`, `(found 2026-11-11)`, `(imported from Claude, 2026-11-16)`.
- **Local memory wins on style.** If `~/MEMORY.md` or the daily logs already state how memory is written, follow that. This skill's guidance is fallback only.

## What this skill is not

- It does not recall what is already saved — that is claude-mem's recall.
- It does not capture new facts from the current conversation — that is claude-mem's capturing.
- It does not decide what to forget — that is the forget skill.
- It does not copy app settings or restore the original conversations as chats — an import saves facts, not conversations.
- It does not write helper scripts or parsers into the skill — transformation is done by the model, with `muse.exec` + Python only for mechanical work (unzipping, pulling the conversation JSONs out of a large export).

## Communicating with the user

Explain in plain language, in the user's language. When the import arrives, say what was checked and what the verdicts are — saved, skipped, flagged, needs confirmation — with one line per item. Never narrate the verification queries or the dedupe mechanics. The user sees the result, not the plumbing.
