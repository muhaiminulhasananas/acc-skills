---
name: telegram-automation
description: "Automate Telegram messaging, bots, and channel work — send messages and media, manage chats and groups, edit/forward/delete, and run bot commands. Use when the user asks to send, post, or manage anything on Telegram. Requires a Composio API key or a connected Zapier/Telegram route first, and explicit per-use approval before anything is sent."
---

# Telegram Automation (Muse)

Automate Telegram messaging, bots, and channel work — one phase at a time, one dedicated agent per phase, with an approval gate no send can bypass.

## The hard requirements — read before doing anything

1. **Muse has no Telegram connector and no Composio connector.** There are exactly three routes, and the skill must pick one before any work starts (see Phase 1):
   - **Route A — Composio / Rube MCP:** needs a **Composio API key**, which the user does **not** have. Build the plan only; state the key requirement clearly; **never obtain a key**, never ask the user to paste one in chat, never sign up for one on his behalf. If he later gets a key himself, it goes through the secure connection flow, never chat.
   - **Route B — Zapier (connected):** Zapier is connected and has Telegram actions. This is the route that works today, with no new key.
   - **Route C — Telegram Bot API directly:** `https://api.telegram.org/bot<TOKEN>/...` via `muse.exec` curl. Needs a bot token from @BotFather, supplied by the user through the secure flow only — never in chat, never in a file.
2. **Approval gate — absolute.** Never send, edit, delete, forward, invite, or change a bot command without **explicit per-use approval** from the user. A standing instruction ("post my updates") is not approval for a specific send. Every send is shown first: exact destination, exact text/media, exact time — and only goes out after he says yes to that exact send.
3. **No token or key in chat or in any file, ever.** Bot tokens and API keys are secrets. They are never pasted, quoted, logged, or written to disk.
4. **Bots cannot start conversations.** A bot can only message a chat where a user has already started it, or a group/channel it has been added to (admin for posting in a channel, admin for invite links and deletes).

## When to use

- the user asks to send a Telegram message, photo, document, or announcement (e.g. a ShopExample launch update to a channel, a study reminder to a group).
- He asks to manage a Telegram chat, group, or channel: member count, admins, invite link, chat info.
- He asks to edit, delete, or forward a message, read recent bot updates, or set a bot's command menu.
- He asks to build or run a Telegram bot workflow (e.g. auto-post ShopExample offers, forward order alerts).

## When NOT to use

- A question about Telegram itself (how bots work, Bot API limits) with no action — answer directly.
- Bulk messaging, spam, or messaging people who never asked to hear from him — refuse, and say why. Telegram bans bulk unsolicited messaging; a ban on his bot or account is the likely outcome.
- Anything that needs a Composio key he does not have — say so plainly, offer Route B (Zapier) or Route C (Bot API) instead, and do not pretend the Composio route works.
- Reading someone else's private chats. Bots only see what they are added to; this skill never reaches beyond that.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files and the returned data on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Setup | `skills/setup/SKILL.md` | Pick the route (Composio / Zapier / Bot API), check the connection and bot identity, stop cleanly if the required key is missing |
| 2. Prepare | `skills/prepare/SKILL.md` | Resolve the exact destination chat, draft the exact message/media, format and chunk it, build the approval card |
| 3. Execute | `skills/execute/SKILL.md` | After approval only: send/edit/delete/forward/media, within rate limits, with retry-after handling |
| 4. Verify | `skills/verify/SKILL.md` | Confirm delivery, reconcile message IDs, log the run to disk, report what went out and what did not |

Read-only work (get chat info, member count, read updates) runs Phases 1–2 only and stops before the approval card — nothing is sent, so no approval is needed, but the destination and the exact read are still stated first.

## Fixed budgets and limits

These are Telegram Bot API defaults — treat them as ceilings, not guarantees, and always honour a `retry_after` from the API over any number here.

| Limit | Value |
|---|---|
| Text message | 4096 characters max — longer text is split into numbered parts |
| Photo/document caption | 1024 characters max |
| File upload via Bot API | 50 MB max |
| Pace, one chat | About 1 message per second |
| Pace, one group | About 20 messages per minute |
| Bulk broadcast | About 30 messages per second overall, paid broadcasts separate |
| Inline keyboard | 8 buttons per row |
| Delete window | Bots can delete their own messages; group deletes need delete permission |
| Callback answers | Answer promptly; do not assume a fixed lifetime |

## Formatting rules

- **HTML (preferred):** `<b>`, `<i>`, `<code>`, `<pre>`, `<a href="">` only. Everything else is stripped or rejected.
- **MarkdownV2:** escape `_*[]()~`>#+-=|{}.!` — every one, every time. One unescaped character fails the whole send.
- **Plain text:** omit `parse_mode` entirely. Use this whenever the message has no formatting — it cannot fail on escaping.
- Bengali text sends fine in all three modes; prefer plain text or HTML for Bengali (MarkdownV2 escaping inside Bengali is error-prone).

## Worked examples

**Example 1 — ShopExample channel announcement (Route B, Zapier).** the user: "Post to my ShopExample channel that example-city launch is live." Setup picks Zapier (Composio key missing, stated). Prepare resolves the channel `@shop-example` via getChat, drafts the exact Bengali announcement, shows the approval card. the user approves. Execute sends it, Verify confirms the message ID and logs it.

**Example 2 — Read-only.** the user: "How many members in my study group?" Setup verifies the bot identity; Prepare resolves the group chat ID; no send happens, so no approval card — the count is reported with the date it was checked.

**Example 3 — Blocked.** the user: "Send this to 500 people on Telegram." Setup/Prepare refuse the bulk send: no approval gate can authorise spam, and the rate limits plus Telegram's anti-spam rules make it a ban risk. Offer instead: post once to his channel/group where people opted in.

## Rules that never bend

- No send without explicit per-use approval of the exact destination and exact content.
- No key or token obtained, pasted, quoted, or stored. Ever.
- Never claim a message was sent unless the API returned a message ID. A queued, drafted, or "ready" message is not sent.
- Never claim a route works until its connection check passed in this run.
- A failed send is never silently retried — reconcile first (was it sent? check getUpdates / the chat), then retry once with the same content, then stop and report.
- Every run writes a log to `~/workspace/telegram/<slug>/run-log.md` (destination, content hash — never the token, message IDs, outcome, time checked). Evidence lives on disk, not in chat alone.
- Say what was not checked. Every report ends with what was verified and what was not.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; phases run in sequence.
- `muse.exec` — Route C Bot API calls via curl (token passed only via the secure flow, never as a literal in the command or a file).
- Zapier connector — Route B actions, via the connected Zapier account.
- `muse.read` / `muse.write` — run logs under `~/workspace/telegram/<slug>/`.
- `browser.open` — Telegram Bot API docs (https://core.telegram.org/bots/api) and Bots FAQ (https://core.telegram.org/bots/faq) when a limit or behaviour is unclear; copy URLs verbatim, never guess them.
