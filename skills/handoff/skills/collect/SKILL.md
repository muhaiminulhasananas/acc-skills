---
name: handoff-collect
description: "Use when starting a handoff, after the session's work is known — gather the raw material for the handoff document: decisions, completed work, open work, blockers, the exact next step, file paths, and the stated purpose of the next session. Do NOT use to judge what matters or to write the document — that is distill and write."
---

# Collect (Handoff Phase 1)

Gather everything the document might need, before judging what survives. Collection is generous; distillation is ruthless. A fact collected and then cut costs nothing. A fact never collected is lost when the session ends.

## Steps

1. State the next session's purpose in one sentence. If the user stated it, use their words. If nobody stated it, write the most likely purpose and mark it `[ASSUMED PURPOSE]` — never leave it blank, because the purpose decides what survives distillation.
2. List every decision made in this session, each with its evidence: what was decided, when, and where the evidence lives (a message, a file path, a tool result). A decision with no evidence is collected as a claim, not a decision.
3. List completed work: each finished item with its result and its proof (file written, validation output, message sent, link returned). A step that was started or queued is NOT completed — collect it under open work.
4. List open work: each unfinished item with its current state (running, waiting, blocked, not started) and, where it exists, the agent ID, job ID, or process that owns it.
5. List blockers: each thing stopping progress, with what would unblock it and who can unblock it (the user, an approval, a result arriving, a connection).
6. List the file paths that matter: files written, files read, files the next session must open first. Copy each path character-for-character from the source. Never write a path from memory.
7. List open questions the next session must answer, and any instruction the user gave about what happens next.
8. Return the collected material as a structured list (decisions / done / open / blockers / paths / questions / purpose). Do not summarize it away — distillation needs the raw material.

## Rules that never bend

- Collect from sources, not from recollection. Re-read the messages, the tool results, and the files. A single memory hit is not proof.
- A result that says work was started, queued, or is running is not a result that says it finished.
- Never collect a secret's value. If a step involved a password, token, PIN, OTP, or code, collect only that the step happened.
- If the session contains contradictory statements, collect both, with their sources. Distillation decides how to present the conflict; collection does not hide it.
