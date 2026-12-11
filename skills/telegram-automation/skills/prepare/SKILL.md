---
name: prepare
description: "Use after Setup in a telegram-automation run, before anything is sent: resolve the exact destination chat, draft the exact message or media, format and chunk it within Telegram limits, and build the approval card the user must accept."
---

# Prepare (Telegram Automation, Phase 2)

Your job: resolve the exact destination, draft the exact content, and build the approval card. You send nothing, edit nothing, delete nothing. A wrong destination or an unapproved draft is the failure this phase exists to prevent.

## What you receive

The Setup return (route, verified bot identity) plus the user's task and draft content.

## Steps

### 1. Resolve the destination — exact chat ID, no guessing

- **Public channel/group:** `@username` is acceptable as `chat_id`, but verify it first with `getChat` — it must return the expected title. A username that resolves to a different chat is a wrong send.
- **Private chat / group:** a numeric `chat_id` is required. Resolve it from `getUpdates` (extract `chat.id` from a message the user already sent to the bot) or from a previous run log. Never guess a numeric ID.
- **If the destination cannot be resolved:** stop and ask the user for the exact channel username, group name, or a forwarded message from that chat. Do not proceed with an approximate destination.
- Record: destination type (private / group / supergroup / channel), title, `chat_id`, and how it was resolved.

### 2. Check the bot can act there

- Bot must be a member of the group, or an admin of the channel (to post), or have delete permission (to delete).
- If the check fails, stop and tell the user exactly what to do (add the bot, make it admin) — do not send and hope.

### 3. Draft the exact content

- Write the full text, exactly as it will be sent. No placeholders, no "[insert offer here]".
- **Formatting:** prefer plain text (omit `parse_mode`) or HTML (`<b>`, `<i>`, `<code>`, `<pre>`, `<a href="">` only). MarkdownV2 only if the user asked for it — and escape every one of `_*[]()~`>#+-=|{}.!`. One unescaped character fails the send.
- **Bengali:** sends fine in all modes; prefer plain text or HTML for Bengali — MarkdownV2 escaping inside Bengali is error-prone.
- **Limits:** text 4096 characters max — split longer text into numbered parts (`1/3`, `2/3`, `3/3`), each under the limit, and list the parts in the approval card. Captions 1024 max. Files 50 MB max via Bot API. Photos are compressed by Telegram — use sendDocument for an uncompressed image.
- **Media:** record the file path or URL, the type (photo / document), and the caption. Confirm the file exists and is under the size limit before the approval card is built.

### 4. Build the approval card

Present exactly this, and wait for the user's explicit yes to this exact send:

```markdown
## Approval — Telegram send
- Route: <B / C> via <Zapier / Bot API>
- From: @<bot username>
- To: <chat title> (<chat_id>, <type>)
- Content: <the full exact text, or for media: file + full caption>
- Parts: <1 of 1 / 1 of 3 …>
- Send now? Reply yes to send exactly this, or edit first.
```

For read-only work (get chat info, member count, read updates) there is no approval card — state the destination and the exact read instead, and stop after the read.

## Return schema

Return exactly this, nothing more:

```markdown
## Prepare return — <slug>
- Destination: <title> (<chat_id>, <type>) — resolved via <method>, bot access: <confirmed / NOT confirmed>
- Content: <full exact text, or file + caption>
- Parts: <n> — <chunking note or "single message">
- Format: <plain / HTML / MarkdownV2>
- Approval: <card shown, awaiting reply / read-only, no approval needed>
- Blocker: <none / exact blocker>
```

## Rules that never bend

- Never present a draft with placeholders as ready to send.
- Never resolve a destination by guessing. An unresolved destination is a stop, not a prompt to try a similar-looking chat.
- The approval card shows the exact content. If the user edits anything, the card is rebuilt and re-approved — an approval for version 1 is not approval for version 2.
- A standing instruction ("post my updates") is never approval for a specific send.
