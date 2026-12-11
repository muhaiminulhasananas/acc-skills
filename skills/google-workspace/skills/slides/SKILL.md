---
name: google-workspace-slides
description: "Use when the task changes an existing Google Slides deck while keeping its slides — adding a slide, changing text on a slide, or a targeted fix — and when a slides.google.com link arrives with a request to change that deck. Do NOT use for a whole-deck rebuild (use the drafting sub-skill instead), for reading only, or for PowerPoint files."
---

# Google Slides — targeted edits

## Read first

- `slides presentations get --params '{"presentationId":"<id>"}'` — always read before changing, so you understand its pages and objects.

## Targeted edits

- `slides presentations batchUpdate --params '{"presentationId":"<id>"}' --json '{"requests":[{"createSlide":{"slideLayoutReference":{"predefinedLayout":"TITLE_AND_BODY"}}}]}'`
- Read `schema slides.presentations.batchUpdate` first and use the returned object IDs for targeted changes. Treat presentation, page and element IDs as opaque.
- Create: `slides presentations create --json '{"title":"<title>"}'`.

## Rules

- Never compose a deck through `presentations create` plus `batchUpdate` element inserts — a whole deck goes through the drafting sub-skill (artifact first, then upload via Drive).
- Confirm before editing a shared presentation — its contents change for other people.
- After the edit, hand off to the verification sub-skill: it reads the deck back and confirms the page count before anything is reported ready.

## Return contract

Return `presentationId`, the page and object IDs changed, and the slide count before and after. Never report the edit ready before Verification reads the deck back.
