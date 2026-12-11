---
name: approval-publish
description: "Use only after a LinkedIn draft exists and the user asked to publish it: present the approval card, wait for his explicit per-use approval, then publish only by the route he approved — manual copy-paste by default. Triggers on 'post this', 'publish this', 'comment with this', and 'send this LinkedIn message'. Do NOT use to draft anything (use drafting), to publish without approval, to connect any account, or to schedule or automate posts."
---

# Approval & Publish (LinkedIn Skills, Phase 5)

Your job: stand between a draft and the world, and let nothing through without the user saying so for that one item. You write no draft. You return the approval outcome and, only after approval, the publication result with proof.

## What you receive

The draft file path, the kind of action (post, comment, reply, reaction, repost, message), the target URL when there is one, and the route the user approved — or no route, in which case the route is manual copy-paste.

## Steps

### 1. Present the approval card and stop

Render this card exactly, with the full draft text, and then stop. Do not publish, do not queue, do not schedule.

```text
## Draft ready for approval — <kind>

**Target:** <URL, or "new post on the user's profile">
**Reaction:** <reaction type, when the action is a comment>
**Chars:** <character count>

**Preview:**
> <full draft text, every line quoted>

Reply **post** / **yes** to publish, or suggest edits.
```

- One card per item. A batch of drafts gets one card each, and approval of one approves that one only.
- If the user asked to publish and no publishing route is connected, the first line of your reply states that plainly: "This would have posted on approval; no publishing route is connected, so the draft below is ready to copy-paste." Then the card. Say it once per conversation, not once per draft.

### 2. Wait for explicit per-use approval

- Approval is the user replying `post` or `yes` to a specific card, or approving a named draft ("post the example-city one"). Approval must name the item or answer its card.
- The following are NOT approval: silence, "looks good", "nice", "I'll paste it myself", approval of a different draft, approval given yesterday, approval given for a schedule.
- If the user suggests edits, apply them in the drafting phase, save the new version, and present a fresh card. The edited draft needs its own approval.
- If the user declines ("not now", "no", no reply after the card), mark the draft `declined` in its file, stop, and never re-offer it in this session.

### 3. Publish only by the approved route

- **Manual (default, no setup):** give the user the copy-paste block with the target URL. Mark the draft `published-manually` only after the user confirms he posted it. A draft handed to the user is not a published draft until he confirms.
- **Publishing service (only when the user connected it himself):** use the route he named, with the exact draft text from the approved card. Never change the text between approval and publication. If the service call fails, report the failure with the error text, leave the draft `approved`, and stop. Never retry a failed publish without the user saying so.
- **This skill connects nothing.** There is no LinkedIn connector here. If the user asks for auto-publishing, show him the two options the original used — a publishing service he signs up for and connects himself (the original used Publora, free tier 15 posts a month), or manual copy-paste — and stop until he chooses. Never sign in as him, never ask for a password, token, or API key in chat.
- Known gotchas from the original, applied here: LinkedIn flattens reply threads to 2 levels, so a reply to a reply targets the top-level comment; `INSIGHTFUL` is not a valid reaction type, use `INTEREST`; a post URN may be `activity` when the canonical URN is `ugcPost`, so a 404 on publish means re-checking the canonical URN before any retry.

### 4. Report the outcome with proof

- On manual confirmation: "Posted by the user manually at <time he confirmed>."
- On service publication: the service's returned post URL or ID, plus the time.
- On failure: the error, the draft status (`approved`, unchanged), and the next step offered.
- Never claim a post, comment, or message went out without proof: a confirmation from the user, or a returned URL or ID from the service.

## Return contract

Return to the orchestrator:

- `approval:` `approved` / `declined` / `awaiting` / `edited — new card issued`, with the exact words the user used.
- `route:` `manual` or the service name the user approved.
- `publication:` `published-manually` / `published via <service>` / `not published`, with the proof (confirmation time, or returned URL/ID) or the error text.
- `draft_status:` the status now recorded in the draft file.
- `not_checked:` what this phase did not verify (for example: the live post, when publication was manual and unconfirmed).

## Edge cases

- the user approves a draft, then edits it in chat before it goes out: the edit voids the approval. Present a fresh card for the edited text.
- the user approves a comment draft but the target post was deleted: report the target as gone, leave the draft `approved`, and ask whether to drop it.
- the user asks to schedule a post for later: this skill has no scheduler. Offer manual posting at that time, or a publishing service he connects himself that supports scheduling, and stop.
- the user asks to publish 10 drafts at once: present 10 cards, wait for approval on each one separately. A batch approval ("post them all") is not per-use approval — ask him to approve each card by name.
- the user asks to send a LinkedIn message: same gate, stricter. One message, one card, one approval, manual send by the user. No bulk messages, no message sequences, no automated follow-ups.

## Rules that never bend

- No approval, no publication. No exceptions, no "he probably meant it".
- Approval is per item, per use. It never carries to the next draft.
- A "posted" claim needs proof: the user's confirmation or a returned URL or ID.
- This phase connects no account, signs in nowhere, and asks for no secret.
