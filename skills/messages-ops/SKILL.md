---
name: messages-ops
description: Retrieve live messages with evidence — read texts or DMs, find a recent one-time code, inspect a thread before replying — naming the exact source, thread, and time window checked, and reporting blockers precisely. Use when the user asks to check messages, find a code, or prove what was actually inspected.
---

# Messages Ops

Live-message work fails by vagueness: "I checked your messages" without saying which surface, which thread, or what window. This skill makes retrieval evidence-first: resolve the source, read narrowly, report exactly what was seen.

**Privacy boundary:** only access message surfaces the user has connected/authorised for this task, only the threads the task needs, and never relay message contents to third parties. One-time codes are credentials: retrieve only when the user asks for their own code for a sign-in they initiated, hand it back through the approved channel, and never store, log, or reuse it. Codes from password-reset/recovery flows and sign-in links are more sensitive still — do not fetch or forward those unless the user explicitly requested that exact action.

## Workflow

### 1. Resolve the target before searching
Pin down four things:
- **Surface:** local texts (iMessage/SMS), a specific DM platform, or another connected messaging app. If the task is really mailbox work, say so and switch to email handling instead of blurring the two.
- **Counterpart/service:** sender, recipient, or the service that sent a code.
- **Time window:** "the code from five minutes ago" is a narrow search; "anything from Alex this week" is a different one.
- **Purpose:** pure retrieval, inspection before a reply, or code lookup. Purpose decides how much context to read — a code lookup does not need the thread history.

If the surface is ambiguous and guessing would mean searching private messages broadly, ask which surface. Broad fishing through someone's messages "to be helpful" is a privacy failure.

### 2. Read narrowly, newest first
- Code lookup: search the recent window, filter by service/sender, stop at the first match. Verify it is the *current* code (timestamps matter; an older code for the same service is a trap). If several candidates exist, report the ambiguity with times rather than guessing.
- Thread inspection: read the latest inbound and enough context to identify the open loop (unanswered question, promised follow-up, deadline). Summarise; quote sparingly and only what the user needs.
- Use the connected app's supported search/read path. Do not improvise raw database access when a checked helper exists.

### 3. Handle blockers as findings
Auth walls, MFA prompts, disconnected apps, and empty results are results — report the exact blocker and what would unblock it. Do not retry a blocked auth path repeatedly, and do not claim a thread was checked when only a login screen was seen. "Not connected — cannot check" is a different statement from "checked, nothing new"; never substitute one for the other.

### 4. Report with evidence
```text
SOURCE
- Surface: <app/service actually checked>
- Thread/sender: <who>
- Window: <time range searched>

RESULT
- <summary, or code-found with its timestamp>
- Open loop: <what awaits reply, if inspection>

STATUS
- read / code-found / blocked (<exact blocker>) / awaiting reply draft
```

## Verification gate

- [ ] Report names the surface, thread/sender, and window actually checked.
- [ ] Code (if any) is the most recent for that service, with timestamp shown.
- [ ] Nothing beyond the task's scope was read or relayed.
- [ ] Blocked/unconnected surfaces reported as such, not as "no new messages".
- [ ] Status is one explicit value, not implied.

## Pitfalls

- Searching every surface because the user said "messages" — resolve first.
- Returning a stale code from earlier in the thread.
- Drafting a reply before reading the latest inbound (the conversation may have moved).
- Treating a notification preview as the message; open the thread when content matters.
- Burning time on broad searches for what is a recent-code lookup.
