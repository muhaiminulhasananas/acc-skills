---
name: setup
description: "Use when starting a telegram-automation run, before anything is drafted or sent: pick the route (Composio, Zapier, or Bot API), check the connection and bot identity, and stop cleanly if the required key is missing."
---

# Setup (Telegram Automation, Phase 1)

Your job: pick the one route this run will use, prove the connection works, and prove the bot's identity — or stop cleanly with the exact blocker. You draft nothing and send nothing.

## What you receive

The user's task, as asked, plus any context the orchestrator has (which Telegram destination, what kind of action).

## Steps

### 1. Pick the route — in this order

Check in order; take the first route that is actually usable. Never claim a route works until its check below passes.

| Route | Needs | Check |
|---|---|---|
| **A — Composio / Rube MCP** | Composio API key + Rube MCP connection | the user does **not** have a Composio API key. This route is **blocked by default**. Do not test it, do not sign up, do not obtain a key. Record it as blocked and move on. Only if the user himself says he now has a key (through the secure connection flow, never pasted in chat) may this route be attempted — then verify with `RUBE_SEARCH_TOOLS` responding and `RUBE_MANAGE_CONNECTIONS` showing toolkit `telegram` ACTIVE. |
| **B — Zapier (connected)** | Connected Zapier account with a Telegram action | Check the Zapier connector doc and confirm a Telegram action (send message / send photo) is available. This is the route that works today with no new key. Prefer it for simple sends. |
| **C — Telegram Bot API directly** | Bot token from @BotFather | The token must come through the secure flow only — never in chat, never in a file, never in a command literal. Verify with `getMe`: `curl -s https://api.telegram.org/bot<TOKEN>/getMe` must return `"ok":true` and the bot's username. A failed `getMe` means stop: the token is wrong or the route is unusable. |

If no route is usable, stop here. Do not fall through to drafting — a draft built on a route that cannot send is wasted work and risks a false promise.

### 2. Verify bot identity

- Record the bot's username and ID from `getMe` (Route C) or the connected account (Routes A/B). Every later phase checks sends against this identity.
- If the bot username is not the one the user expects, stop and ask — a wrong bot sends from the wrong identity.

### 3. Record the route decision

Write the run log header to `~/workspace/telegram/<slug>/run-log.md`:

```markdown
# Telegram run — <slug> — <YYYY-MM-DD>
- Task: <one line, user's words>
- Route: A (Composio) / B (Zapier) / C (Bot API)
- Bot: @<username> (id <id>) — verified <time>
- Blocker (if any): <exact blocker, e.g. "Composio API key not held — Route A unavailable">
```

## Return schema

Return exactly this, nothing more:

```markdown
## Setup return — <slug>
- Route: <A / B / C> — <why this one>
- Bot: @<username> (id <id>) — verified / NOT verified
- Connection: ACTIVE / BLOCKED — <evidence in one line>
- Blocker: <none / exact blocker>
- Next: <proceed to Prepare / STOP — <reason>>
```

## Rules that never bend

- Never obtain a Composio API key. Never ask the user to paste a key or token in chat. If a key is needed, say which one, why, and that it goes through the secure connection flow.
- Never write a token or key to any file, log, or command history. The run log records the bot username and the route — never the token.
- A connection check from an earlier run is not evidence. Verify in this run, or say it was not verified.
- If the route is blocked, the return says STOP, and the orchestrator does not start Prepare.
