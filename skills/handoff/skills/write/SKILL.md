---
name: handoff-write
description: "Use when the material is distilled and the file must be written — write the tight handoff document to the workspace handoffs directory, with suggested skills and the exact next action. Do NOT use to collect, judge, or verify — that is collect, distill, and verify."
---

# Write (Handoff Phase 3)

Write the document. One file, one purpose, nothing extra.

## Steps

1. Choose the file path: `~/workspace/handoffs/<slug>-<YYYY-MM-DD>.md`. The slug is the work, in kebab-case (e.g. `skill-builds-batch-3`, `shop-example-sme-grant-form`). If a handoff for the same work already exists today, append `-2`, `-3`, and note that it supersedes the earlier file — never overwrite a handoff the next session may already hold.
2. Write the document with this structure, in this order:
   - **Purpose** — one sentence: what the next session is for.
   - **Decided** — each decision, one line, with its evidence (where it was decided).
   - **Done** — each finished item, one line, with its proof (file path, validation output, link).
   - **Open** — each unfinished item, one line each, with its state and its **exact next action** (a verb, an object, and where it happens).
   - **Blocked** — each blocker, one line, with what unblocks it and who can unblock it.
   - **Paths that matter** — the files the next session must open first, as a plain list.
   - **Suggested skills** — the skills the next agent should reach for, by name, with one line each on what for. Name only skills that exist here (check `~/.claude/skills/` and `~/.claude/skills/`); never suggest a skill from memory.
   - **Open questions** — questions the next session must answer, if any.
3. Write in the user's language where the user reads it, and in the language the work needs where the work is technical. Keep sentences short. No preamble, no apology, no "as an AI" framing.
4. Reference, never copy. Every spec, plan, decision record, commit, and file is a path or URL. The only text that goes in full is the decision, the status, and the next action.
5. End the file with a one-line **Next action** restated on its own — the single thing the next session does first.
6. Return the file path, verbatim, plus the one-line next action. The path is the delivery.

## Rules that never bend

- Never write a secret into the file. Passwords, tokens, PINs, OTPs, codes, card details, government IDs, and personal identifiers stay out. A step that used one is recorded as "step happened", never with the value.
- Never paste the document into chat or into a shell command. The file IS the delivery; a shell mangles backticks and `$(...)` and silently truncates.
- Never invent a next action. If the next action is genuinely unknown, write "Next action: ask the user what comes next" — an honest unknown beats a fabricated plan.
- Never claim a skill exists without checking. A suggested skill that does not exist wastes the next session's first move.
