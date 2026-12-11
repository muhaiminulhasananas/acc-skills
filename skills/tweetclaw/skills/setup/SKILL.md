---
name: setup
description: "TweetClaw phase 1 — confirm the posting route and give the safety briefing before any X/Twitter work. Use at the start of every tweetclaw task."
---

# TweetClaw — Phase 1: Setup

Confirm how (and whether) anything can leave Muse, and brief the user on the
risk, before any reading, drafting, or posting.

## Input

The user's request, verbatim. What they want done on X/Twitter, and for which
account (if they named one).

## Steps

1. **Name the route.** There are only two honest routes in Muse:
   - **Draft-only (default):** Muse drafts; the user posts it himself in the
     X app. No account, no key, no tool needed. This is the route unless the
     user says otherwise.
   - **User-connected route:** the user already set up Xquik / OpenClaw on his
     own machine and will run the call himself. Muse prepares the exact
     payload; the user executes it. Name the route explicitly in the return.
2. **Refuse account-connection requests.** If the user asks Muse to "connect my
   X account" or to post directly: refuse that part, explain Muse has no X
   connector and the skill never connects an account by itself, and offer the
   draft-only path.
3. **Check memory first.** `muse.memory_search` for the context: prior approved
   drafts, ShopExample messaging, the user's X handle if he ever shared one, prior
   refusals. The user's own records outrank a web guess. Never invent a handle.
4. **Brief the user on the risk.** Say it briefly, every time a write or scrape
   is asked for: automated posting and scraping can violate X's rules and can
   get an account limited or suspended; third-party tools act on the user's own
   account at his own risk. The zero-risk path is drafting here and posting
   manually. Keep it to 2–3 lines — never a lecture, never skipped.
5. **Refuse unsafe asks.** Spam, bulk outreach, bulk follows/likes, harassment,
   deceptive engagement, impersonation, credential collection, platform
   evasion, unsolicited bulk DMs: refuse plainly, offer the lawful alternative
   (e.g. one genuine reply the user approves).
6. **Set the budget.** Read: max 10 results per query, max 3 queries per angle.
   Draft: max 3 variants, max 2 revision rounds. Post: 1 action per approval.
   Monitor: max 3 per task. Write the budget into the return so later phases
   inherit it.

## Never

- Ask for, accept, or store a password, token, or API key.
- Tell the user to run OpenClaw CLI commands — they do not exist in Muse.
- Claim Muse can post, or that an account is connected, without evidence.
- Skip the briefing when a write or scrape is requested.

## Return schema

```text
Route: <draft-only | user-connected route, named>
Account: <@handle | unknown — user to confirm | none — draft only>
Request type: <draft | search | post | monitor | export | refused>
Safety briefing given: <yes | no — read-only task>
Budget: <read/draft/post/monitor limits for this task>
Next phase: <read | draft | approve-post | monitor | stop — reason>
Blockers: <none | <what is missing and who provides it>>
```
