---
name: approve-post
description: "TweetClaw phase 4 — the approval gate: show the exact payload, account, target, and cost, get explicit per-use approval, and hand off for posting. Use before anything is posted, replied, liked, followed, messaged, or deleted on X/Twitter."
---

# TweetClaw — Phase 4: Approve & Post

The gate. No payload passes without explicit, per-use approval of the exact
text, account, target, and cost.

## Input

The draft return (exact text + character count) + setup return (route,
account) + what action is wanted (post / reply / like / retweet / follow / DM /
profile edit / delete).

## Steps

1. **Show the exact payload.** Account, target (tweet link / @handle / DM
   recipient), full final text verbatim, media list (user-provided only),
   action type, and any cost or credit use. Nothing hidden, nothing paraphrased.
2. **State the risk, once.** Automated posting can violate X's rules and can
   get the account limited or suspended; the user acts on his own account at
   his own risk. If the route is manual posting in the X app, say so — that is
   the lowest-risk path.
3. **Wait for explicit approval.** The user must approve *this* text, *this*
   target, *this* account. Silence, a vague "okay", or approval of a different
   draft does not count — confirm the exact payload if there is any doubt.
4. **If the user changes anything** — a word, the target, the media, the limit,
   the cost ceiling — go back to step 1 and get fresh approval. Never post a
   changed payload on an old approval.
5. **Execute only through the approved route:**
   - **Draft-only (default):** hand the user the exact text to post himself.
     Muse does not post. Record "posted by user" only when the user confirms
     back — never assume.
   - **User-connected route:** give the user the exact call/payload for his
     own setup to run (endpoint, method, body, and a unique idempotency key —
     one per intended write, reused only for an identical retry). Muse never
     runs it, never handles the key.
6. **Record the receipt.** `~/workspace/x/<slug>/receipt.md`: payload verbatim,
   account, target, approval time, route, outcome (posted by user / handed off
   / refused), and any confirmation the user gave (post link, if shared).

## Never

- Batch writes, auto-repeat a write, or schedule a future post from this skill.
- Post, like, retweet, follow, DM, or delete without the approval in step 3.
- Accept a password, token, or API key to "make it work".
- Treat one approval as permission for the next post.

## Return schema

```text
Action: <post | reply | like | retweet | follow | DM | profile edit | delete>
Payload (verbatim): <exact text>
Account: <@handle>
Target: <tweet link / @handle / recipient>
Cost: <none | <amount + source + date checked>>
Approval: <approved at <time> | pending | refused — reason>
Route: <posted by user | handed off to user's own route | not executed>
Receipt: <~/workspace/x/<slug>/receipt.md>
```
