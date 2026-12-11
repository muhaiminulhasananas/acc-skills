---
name: google-workspace-drafting
description: "Use when the task is a new long Google document or deck, or a whole-file rewrite of a Google Doc or Slides deck; when the user wants to draft section by section with feedback; and when a document or deck must be built as an artifact first and then put into Google. Do NOT use for targeted fixes to an existing file (use the docs or slides sub-skill instead)."
---

# Whole-file drafting — artifact first, then upload

## 1. Gather context before drafting

For a substantial new document or deck, ask first: what type of document is it, who reads it, what should it achieve, is there a template or an existing file to follow, any constraints. Let the user dump context freely — do not make them organise it. If they point at an existing Google file, the Drive sub-skill finds it and the app sub-skill reads it first.

## 2. Draft section by section

- Agree the structure first (3–5 sections for a doc; one outline for a deck), starting with the section with the most unknowns. Leave summaries for last.
- For each section: ask 2–3 clarifying questions, brainstorm the points to include, let the user keep/remove/combine them, then draft that section.
- Surgical edits only — never reprint the whole draft to change one section. If the user edits the artifact directly, note what they changed; it shows their preferences.

## 3. Build the artifact first

- Never compose a whole document or deck through API inserts — inserted plain text arrives unformatted.
- Build the finished document as a document artifact (Word guide for `.docx`) or the finished deck as a presentation artifact (`.pptx`). The artifact stays the working copy and renders under `~/workspace/your_files/<artifact-slug>/`.

## 4. Put it into Google

- Create the empty destination (Docs: `documents create`; Slides: `presentations create`), then fill it from the built file: `drive files update --params '{"fileId":"<id>"}' --upload "$JARVIS_HOME/workspace/your_files/<artifact-slug>/<name>.docx"` (or `.pptx`). The upload path must be absolute and inside the home directory.
- A successful upload proves only that Drive converted the file, not that it reads correctly — hand off to the verification sub-skill.

## 5. Revise

- To revise, edit the artifact and upload again to the same ID. The upload replaces the whole body/slides and discards any edits made in Google since, including the user's — so read the live copy first; if it changed, say so and wait for a yes.

## Return contract

Return the artifact path, the destination `fileId`, and the upload result. Never report the document or deck ready before Verification reads the live file back.
