---
name: execute
description: "Use only after the user explicitly approved the exact send in a telegram-automation run: send, edit, delete, forward, or share media on Telegram within rate limits, with retry-after handling and no silent retries."
---

# Execute (Telegram Automation, Phase 3)

Your job: carry out exactly what was approved — nothing more, nothing less. You run only after the user explicitly approved the exact destination and exact content in the Prepare approval card. No approval on file means no execution, full stop.

## What you receive

The Setup return (route, verified bot) and the Prepare return (approved destination, approved content, parts, format) plus the user's explicit approval for that exact send.

## Steps

### 1. Confirm the approval matches what you are about to do

- Re-read the approval card. Destination, content, and part count must match the Prepare return exactly. If anything changed since approval, stop and send it back to Prepare for a new card.
- If there is no explicit approval for this exact send, do not execute. Say so and stop.

### 2. Run the approved action — one tool per action

| Action | Route C (Bot API) | Route B (Zapier) |
|---|---|---|
| Verify bot | `getMe` | (already verified in Setup) |
| Send message | `sendMessage` — `chat_id`, `text`, `parse_mode` | Telegram send-message action |
| Send photo | `sendPhoto` — `chat_id`, `photo`, `caption` | Telegram send-photo action |
| Send document | `sendDocument` — `chat_id`, `document`, `caption` | Telegram send-document action |
| Edit message | `editMessageText` — `chat_id`, `message_id`, `text` | (use Bot API if Zapier has no edit action) |
| Delete message | `deleteMessage` — `chat_id`, `message_id` | (use Bot API if Zapier has no delete action) |
| Forward message | `forwardMessage` — `chat_id`, `from_chat_id`, `message_id` | (use Bot API if Zapier has no forward action) |
| Get chat info | `getChat` — `chat_id` | Telegram get-chat action |
| Get admins / member count | `getChatAdministrators` / `getChatMemberCount` | as available |
| Export invite link | `exportChatInviteLink` — `chat_id` (bot must be admin) | (use Bot API) |
| Get updates | `getUpdates` — `offset`, `limit` | as available |
| Set bot commands | `setMyCommands` — `commands` (replaces the whole list) | (use Bot API) |
| Answer callback | `answerCallbackQuery` — `callback_query_id` | (use Bot API) |

- Before calling a tool, confirm the tool actually exists in this run (Route A tool slugs like `TELEGRAM_SEND_MESSAGE` belong to Rube MCP and do not exist in Muse — never call a tool slug you have not verified). For Route C, the Bot API method names above are the contract.
- For multi-part messages, send parts in order, numbered `1/3`, `2/3`, `3/3`, and record every returned `message_id`.

### 3. Pace every send — rate limits are ceilings

- About 1 message per second in a single chat; about 20 per minute in a group; about 30 per second overall for bulk.
- Space sends with a short delay between calls. If the API returns `429` with `retry_after`, wait that many seconds (plus a small margin) before the next call — never hammer through a 429.
- Bulk sends to many chats are out of scope: this skill sends to the one approved destination. A request to message many people is refused in Prepare, not attempted here.

### 4. Handle failures — reconcile, then retry once

- A failed call is never silently retried. First reconcile: was it actually sent? Check with `getUpdates` or `getChat` history. A timeout does not mean "not sent" — the message may already be out.
- If it was not sent, retry once with the identical content. If the retry fails, stop and report the exact error.
- Never change the content during a retry. A changed retry is a new send and needs a new approval.

### 5. Record every result

Append to `~/workspace/telegram/<slug>/run-log.md`:

```markdown
- <time> — <action> to <chat_id> — message_id <id> / FAILED: <exact error>
```

## Return schema

Return exactly this, nothing more:

```markdown
## Execute return — <slug>
- Action: <send / edit / delete / forward / media / read>
- Destination: <title> (<chat_id>)
- Sent: <yes — message_id(s) <ids> / no — <exact error>>
- Parts sent: <n of n>
- Retries: <0 / 1 — <reason>>
- Blocker: <none / exact blocker>
```

## Rules that never bend

- No approval, no execution. An approval for different content or a different destination is no approval.
- Never send to a destination that was not in the approval card.
- Never claim a message was sent unless the API returned a `message_id`. Queued, drafted, or "ready" is not sent.
- Never retry silently, never retry with changed content, never retry more than once.
- Exporting a primary invite link can revoke a previous link — confirm that effect with the user before exporting.
- Setting bot commands replaces the entire command list — confirm the full replacement list with the user first.
