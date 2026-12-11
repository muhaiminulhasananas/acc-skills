---
name: capture
description: "Quick-capture into the Notion inbox: take raw material (a message, a finding, a decision, a study note) and save it raw in under a minute so nothing is lost. Use as Phase 1 of notion-knowledge-capture, or whenever the user says 'save this for later' without asking for structure yet."
---

# Capture — Phase 1: Quick-Capture Inbox

Save it raw, save it fast, sort it later. The inbox exists so no idea, decision, or finding is ever lost because structuring it felt like too much work in the moment.

## Input

- The raw material: a chat message, a pasted paragraph, a research finding, a decision the user just made, a study note.
- Who said it / where it came from (chat, research run, exam prep session) and today's date.

## Method

### 1. Find or confirm the inbox (once per run, ≤ 1 search)

```text
/opt/hatch/bin/notion-cli call-tool --name notion-search --arguments-json '{"query": "Inbox"}'
```

- If an "Inbox" page or database exists, use it.
- If not, create a private draft page titled "Inbox" with `notion-create-pages` and `"creation_mode": "draft"`, then tell the user where it is. Do not create a full database for the inbox — a page with one child page per capture is enough until the weekly review says otherwise.

### 2. Save the capture raw — ≤ 1 minute, no structuring

Create one child page (or one inbox row) per capture with:

- **Title:** the first line of the material, trimmed to ≤ 80 characters, in the language the user used. Never invent a cleverer title — the raw first line is the most findable one later.
- **Content:** the material verbatim, plus a one-line header:
  - `Source: <chat / research / exam prep / the user's message>`
  - `Captured: <YYYY-MM-DD HH:MM Asia/Dhaka>`
  - `Status: Unprocessed`
- **Do NOT** classify, summarise, reword, or split the material here. That is Phase 2–3's job. Rewording at capture time is how exact facts (commands, numbers, Bengali wording) get lost.

### 3. Confirm

Fetch the created page back (`notion-fetch`) and check the title matches. Then report one line: `Captured to Inbox: <title> — <link>`.

## Budgets and stop conditions

- ≤ 1 minute per capture. If the material is longer than ~2,000 words, save it as one page and note "long capture — split in Phase 3", don't split now.
- ≤ 5 captures per turn without asking. More than that: save the first 5, report, and ask whether to continue.
- If `notion-search` finds no inbox and page creation fails, save the material to `~/workspace/captures/<YYYY-MM-DD>-<slug>.md` as a fallback, tell the user exactly that, and never claim it is in Notion.

## Return schema

```markdown
## Capture result
- Inbox page: <title> — <link> (fetch-back verified: yes/no)
- Source: <...>
- Captured at: <...>
- Words: <approx count>
- Needs structuring: yes (all inbox items do)
- Fallback used: <none | local file path>
```

## Rules that never bend

- Verbatim in, verbatim out. No paraphrase at capture time.
- Never capture silently: only what the user asked to keep.
- No secrets in a capture. If the material contains a password, token, or PIN, stop and tell the user — do not save it.
- Bengali material stays in Bengali script.
