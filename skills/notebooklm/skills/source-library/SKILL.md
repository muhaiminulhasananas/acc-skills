---
name: notebooklm-source-library
description: "Build and keep the user's source library for NotebookLM-style study: collect papers and documents, derive each one's name, description and topics from its own content (smart discovery — never guess), organise by topic, search the library, and pick the active set of sources for a question. Use when a new paper arrives, when the user asks what sources they have on a topic, or before any question that needs the right sources chosen."
---

# Source Library

The user's papers as a library — collected, described from their own content, searchable by topic — so the right sources are picked before any question is answered.

## Collect

- Use the files the user uploaded or pointed to. Ask for them if they are missing — never guess at a document's contents.
- Accept PDFs, papers, notes, workspace documents, Google Docs and Drive files.

## Smart discovery — derive metadata from the content, never guess

When a new source arrives with no description, read it first (source-reading agent) and derive from the content itself:

- **Name** — a descriptive name based on what the paper actually is.
- **Description** — one or two sentences on what it contains, from the paper itself.
- **Topics** — the subjects it covers, taken from its own headings and keywords.

Never guess a description. Never use generic filler ("a paper about science"). If the content cannot be read, ask the user for the details instead.

## Record

- Keep one entry per source in `~/workspace/notes/source-library.md`: name, what it contains, topics, file path, date added.
- Update the file whenever a source is added. Keep it tidy — one source, one entry.

## Search

- Match the user's topic against names, descriptions and topics in the library file.
- List matches with one line each: name + what it contains. Say plainly when nothing matches.

## Activate — pick the active set

- The active set is the sources a question will be answered from: by topic match, or the user picks.
- Say which sources are active before answering, so the user knows what the answer rests on.

## Remove

- Removing a source removes only its library record — never delete the file itself. Ask the user first.

## Return contract

Hand back the active set (file paths) and confirm the library file is updated. A source with no derived metadata is not ready — discover it or ask the user.
