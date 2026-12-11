---
name: google-workspace-docs
description: "Use when the task is a targeted Google Docs change that keeps the existing body — a fix, an addition, or a rewrite of one section — and when a docs.google.com link arrives with a request to change that document. Do NOT use for a whole-document rewrite (use the drafting sub-skill instead), for reading only, or for Word or PDF files."
---

# Google Docs — targeted edits

## Read first

- `docs documents get --params '{"documentId":"<id>"}'` — always read before changing. Never change a document you have not read in this task.
- The file ID comes from Drive search or from the user. Treat IDs as opaque — never invent or rewrite one.

## Targeted edits

- `docs documents batchUpdate --params '{"documentId":"<id>"}' --json '{"requests":[{"insertText":{"location":{"index":1},"text":"..."}}]}'`
- `docs +write --document <id> --text '...'` appends plain text only.
- Creating a document: `docs documents create --json '{"title":"<title>"}'`.
- Check an unfamiliar method first: `schema docs.documents.batchUpdate`.

## Rules

- Surgical edits only — never reprint or rebuild the whole body through API inserts. Inserted plain text arrives unformatted; a whole-document rewrite goes through the drafting sub-skill (artifact first, then upload).
- Confirm before editing a shared document — other people can see the change.
- After the edit, hand off to the verification sub-skill: it reads the document back and confirms the change landed before anything is reported ready.
- Never ask for credentials, never write credential files, never run raw `gws auth`.

## Return contract

Return `documentId`, the indexes changed, and the text inserted or replaced. Never report the edit ready before Verification reads the document back.
