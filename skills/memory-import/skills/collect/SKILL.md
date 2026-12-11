---
name: memory-import-collect
description: Phase 1 of memory-import — get the import in: give the user the portable-summary prompt for the other assistant, or take a pasted summary or uploaded export file, and fix the scope (one project vs everything) before anything is checked.
---

# Collect (Memory Import, Phase 1)

Get the import in, and fix the scope before a single claim is checked. There are two ways in: a **pasted summary** (the other assistant's own words) or an **export file** (a ZIP or JSON the user uploads). A summary is the normal path — it is small, readable, and the user has already seen it. An export is the heavy path, used only when the summary is missing something the user needs.

## Inputs

- The user's words: which assistant the context comes from (Claude, ChatGPT, Gemini, Meta AI, other), and what it is about.
- Either nothing yet (the user has not fetched the summary) or a pasted summary / uploaded file.

## Steps

1. **Fix the scope first — ask once.** Is this import about **one project** (name it — e.g. ShopExample only) or **everything** the other assistant knows? A scoped import is smaller, faster to verify, and far less likely to pull in stale facts. If the user does not say, ask once, in one line. Never guess the scope.
2. **If the summary is not fetched yet — give the user the prompt.** Hand over the portable-summary prompt below **verbatim, in a fenced block**, so the user can copy it into the other assistant. Do not paraphrase it — the wording is what keeps secrets and one-off chatter out. If the scope is one project, use the project-scoped variant (replace `PROJECT` with the project name).
3. **If the user pasted a summary — take it as the import.** Keep it whole; do not trim it here. Note the source assistant and the date it was pasted. Pass it to verify untouched.
4. **If the user uploaded an export file — reduce before reading.** A chat-export ZIP can be up to 100 MB and mostly attachments. With `muse.exec`: unzip to `/tmp`, keep the conversation JSON files first (`conversations.json`, `conversations-*.json`, `group_chats.json` if useful), drop bulky attachments (images, audio, video, PDFs, Office files). If the reduced package is still too large to read, do not read it whole — ask for the pasted summary instead, or read only the conversations the user names. Never read an export from a path the user did not point at.
5. **Record provenance.** For the handoff to verify: source assistant, scope, date pasted/uploaded, and whether the input is a summary or an export (and which file, if an export).

## The portable-summary prompt (give verbatim)

Give the user this exact text in a fenced block:

```text
Please give me a portable summary of what you know about me, in Markdown, so I can move it to another assistant. Keep it to lasting facts only.

Include, each as short bullets with dates where you know them:
- Durable facts about me (name, birthday, family, where I live, what I study/work on)
- My preferences (how I like to work, language, tools, what to call me)
- Decisions we made together and commitments or deadlines I have
- Projects I am working on, their current state, and what is still open
- People who matter to me and what you know about them
- Anything I asked you to remember

Do NOT include:
- Passwords, tokens, PINs, codes, API keys, or any secret — not even in part
- One-off questions, small talk, or things from a single day that do not last
- Anything you are unsure about — leave it out rather than guessing
- Long stories or full conversation transcripts — bullets only

If something is about one project only, say which project. If a fact might be out of date, say so next to it.
```

Project-scoped variant — replace the first line with: `Please give me a portable summary of what you know about my PROJECT project, in Markdown, so I can move it to another assistant. Keep it to lasting facts about that project only.` and keep the rest unchanged.

## Return contract

Return to the coordinator, in a few lines:

- `source:` which assistant the import comes from, and the date it was collected.
- `scope:` one project (name it) or everything.
- `input:` pasted summary (paste it whole) or export file (path + which conversation files were kept).
- `provenance:` one line the save phase will reuse, e.g. `(imported from Claude, 2026-11-16)`.

## Rules

- Never invent the summary. If the user has not pasted or uploaded anything, the only output of this phase is the prompt.
- Never ask the user for their password or login to fetch an export from the other assistant — they export it themselves and upload it here.
- Never forward the import anywhere. It is the user's private context.
- If the pasted text contains a credential, token, PIN, or code, strip it immediately, say so in one line, and pass on the rest. Do not repeat the value.

