---
name: notebooklm
description: "Turn papers, notes and documents into source-grounded summaries, flashcards, quizzes, study guides and mind maps — the NotebookLM-style study workflow, using Muse's own tools. Use when the user shares a paper, PDF, notes or document and wants a summary, key points, flashcards, a quiz, a study guide or a mind map from it, or wants to ask questions answered only from their own documents. Do NOT use for questions about a live NotebookLM notebook or account (Muse has no NotebookLM connection and cannot open the user's NotebookLM), for general web research (use deep-research instead), or for a single quick fact (just answer it)."
---

# NotebookLM (Muse)

Give the user the NotebookLM outcome — answers grounded only in their own documents, plus summaries, flashcards, quizzes and mind maps — without NotebookLM itself. Muse has no NotebookLM connector and no access to the user's NotebookLM account, so this skill never opens notebooklm.google.com, never logs into Google, and never stores a browser session. It achieves the same result by reading the user's files directly and answering only from them.

## Honest scope

- This skill works on files the user gives you: an uploaded PDF or paper, notes, a document in the workspace, or a Google Doc/Sheet in Drive.
- It cannot open the user's NotebookLM notebooks, cannot see what they uploaded there, and cannot use NotebookLM's audio overviews. For an audio overview, the audio-briefing agent narrates a spoken summary with the generate_podcast skill instead.
- If the user asks about a NotebookLM notebook by URL, say plainly that Muse cannot open it and ask them to upload the source files (or share the Google Doc) instead.

## When to use

- The user shares a paper, PDF, notes or document and asks for a summary, key points, flashcards, a quiz, a study guide or a mind map.
- The user wants to ask questions about their own documents and get answers that come only from those documents, with citations.
- The user wants to study from several papers at once and see where they agree or disagree.

## When NOT to use

- A question about a live NotebookLM notebook or account — Muse cannot reach it (see Honest scope).
- General web research or a topic with no user documents — use deep-research.
- A single quick fact — just answer it.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Source library | `skills/source-library/SKILL.md` | Collect sources, derive name/topics from the content itself, organise and search by topic, pick the active set |
| 2. Source reading | `skills/source-reading/SKILL.md` | Read files with the right tool, chunk long docs, keep structure notes |
| 3. Answering | `skills/answering/SKILL.md` | Source-grounded Q&A with citations; say plainly when the sources don't contain the answer |
| 4. Follow-up | `skills/follow-up/SKILL.md` | Compare the answer to the question, find gaps, re-query the sources, repeat until complete, then synthesise |
| 5. Study outputs | `skills/study-outputs/SKILL.md` | Summaries, flashcards, quizzes, study guides as document artifacts |
| 6. Mind maps | `skills/mind-maps/SKILL.md` | Web artifact mind maps from the sources |
| 7. Audio briefing | `skills/audio-briefing/SKILL.md` | Narrated audio overview via the generate_podcast skill |
| 8. Multi-source | `skills/multi-source/SKILL.md` | Same question across several papers; where they agree, disagree, and what's still open |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. Independent outputs from the same read sources (flashcards + quiz + mind map) dispatch in the same turn. Follow-up always runs after answering; multi-source runs after per-source reading. Several questions over the same sources dispatch answering agents in parallel, one per question. A subagent's "success" report is never evidence on its own — verify the output against the sources before delivering.

## Rules that never bend

- Never invent a citation, a quote, a page number or a source. Never present general knowledge as if it came from the user's documents.
- Never open NotebookLM, never ask the user for Google credentials, and never store a browser session or cookies. The GitHub skill this replaces does all three (Patchright stealth browser automation with a saved Google session) — this version does none of them, by design.
- The user's documents are theirs. Do not upload them anywhere or share them with anyone.
- No rate limits, no 50-queries-a-day cap: the work is reading files, not querying a service.

## Tool map (Muse)

- `muse.read` — read PDFs, papers and notes (PDFs convert to Markdown).
- documents skill — `.docx` / `.xlsx` / `.pptx` files.
- google_docs / google_drive connectors — Google Docs and Drive files.
- artifact tools — summaries, flashcards, quizzes and study guides as documents; mind maps as web artifacts.
- generate_podcast skill — narrated audio overviews of the material.
- deep-research skill — background context from the web when the sources leave a gap (only when the user asks; answers about the papers still come from the papers).
