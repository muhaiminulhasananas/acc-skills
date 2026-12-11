---
name: connections-optimizer
description: Rebalance a professional social graph (X, LinkedIn) with review-first pruning, add/follow suggestions tied to current priorities, and warm outreach drafts in the user's own voice. Use when cleaning up following lists or reshaping a network around higher-signal relationships.
---

# Connections Optimizer

A following list is a attention budget. This skill audits who the user follows/connects with against what they care about *now*, proposes prunes and additions for review, and drafts outreach only where a genuine warm path exists. Nothing is unfollowed, disconnected, or sent without explicit approval of the specific list.

## Inputs to gather first

1. **Current priorities** — topics, industries, communities, or goals the network should serve (e.g. "AI tooling founders, less crypto"). Without this, scoring is guesswork; ask.
2. **Access level** — can you read the following/connection lists via a connected tool or export, or must the user paste them? Work with what's available; never ask for passwords or scrape against platform terms.
3. **Appetite** — light pass (obvious dead weight only), standard rebalance, or aggressive rebuild. Default to standard; aggressive needs the user to say so.
4. **Voice samples** for outreach drafts — a few of the user's real messages/posts. Drafts without samples sound like templates, which defeats the purpose.

## Scoring

Judge each account on signal, not fame:

- **Relevance** to stated priorities (high / medium / none).
- **Activity** — dormant for a year+, or posting daily noise?
- **Reciprocity/relationship** — mutual, prior conversation, real-world tie? These are keepers almost regardless of topic.
- **Signal density** — original insight vs. repost spam, engagement bait, outrage farming.
- **Redundancy** — five accounts posting identical takes; keep the best one or two.

Sort into four buckets: **Keep** (clearly earning attention), **Prune candidates** (irrelevant, dormant, or noisy), **Watch** (borderline — revisit next pass), **Add candidates** (people filling a gap in the priorities, ideally reachable via existing connections).

## Workflow

1. Pull or receive the list; note its size and any data limits (e.g. only names visible, no activity data — say what you couldn't check).
2. Score and bucket. For large lists, sample-check borderline accounts rather than deep-diving everyone.
3. Present a **review pack** (format below). Stop and wait for approval — this is the whole point of review-first.
4. Apply only approved changes, in the approved order, respecting platform rate limits. Report what was actually done vs. skipped (deleted accounts, errors).
5. Draft outreach separately, only for approved targets with a real warm path: a mutual connection, shared community, prior interaction, or genuine response to their recent work.

## Review pack format

```
Network: X following (n=412) · Priorities: AI tooling, indie SaaS
Keep: 268 · Prune candidates: 96 · Watch: 48
Add candidates: 14 (listed with reason + warm path)

Prune candidates (top reasons):
- Dormant 12mo+: 31 accounts [list]
- Off-priority (crypto/gaming): 44 [list]
- Noise/bait: 21 [list]

Approve all / approve by group / edit list?
```

Group prunes by reason so the user can approve a category without reading 96 names — but always make the full list available before acting.

## Outreach rules

- Draft in the user's voice from their samples: sentence length, formality, sign-off habits. If it could be sent by anyone, rewrite it.
- One specific, true hook per message (their post, a shared connection, a real question). No flattery openers, no fake familiarity.
- Channel-appropriate length: X DM short, LinkedIn slightly fuller, email fullest. Never send the same text across channels.
- Drafts are drafts. Sending requires the user to approve each message or an explicitly approved batch.

## Platform notes

- **X:** following list is public and cheap to change; prune freely once approved. Follower count optics are not a reason to keep noise.
- **LinkedIn:** connections carry professional signaling and are harder to rebuild; bias toward Watch over Prune, and never disconnect people the user plausibly knows offline without flagging them individually.

## Pitfalls

- **Pruning by follower count or vibes** instead of the stated priorities.
- **Bulk action before review.** One wrong unfollow of a real relationship costs more than a hundred noisy follows.
- **Growth-hacker additions** — suggesting accounts to farm engagement rather than to learn from or genuinely connect with.
- **Template outreach.** If there's no warm path and nothing specific to say, the right recommendation is "don't reach out yet."
- **Ignoring reciprocity.** Unfollowing mutuals who engage with the user has social cost; surface those cases explicitly.
