---
name: unified-notifications-ops
description: "Design notifications as one operator workflow across GitHub, Linear, desktop alerts, hooks, and chat surfaces: severity model, ownership, routing, deduplication, and escalation. Use when the problem is alert fragmentation, inbox collapse, or missed signals rather than a missing ping."
---

# Unified Notifications Ops

Most notification pain isn't silence — it's five tools pinging about the same event in three channels while the one critical alert drowns. The fix is not another channel. It's a single pipeline where every event gets a severity, an owner, a route, and a follow-up action.

## Inventory first

List every current source (GitHub, Linear, CI, monitoring, hooks, desktop alerts, chat bots) and every destination (email, Slack/Discord, phone push, desktop). For each source ask: who acts on this, how fast must they act, and what happens if nobody does? Sources nobody acts on are noise to mute, not signals to route. This inventory usually reveals duplicates (CI failure → GitHub email + Slack bot + desktop alert) and orphans (alerts routed to someone who left).

## Severity model

Define few, sharp levels. A workable default:

| Severity | Meaning | Route | Response |
|---|---|---|---|
| Critical | Users affected / data at risk | Phone push + chat, escalate if unacked | Now |
| Action | Needs a human decision or fix | Chat/issue inbox, batched digest if frequent | Same day |
| Info | FYI, audit trail | Digest or log only, never interrupt | When convenient |

The test for Critical: would you wake someone for it? If not, it's Action. Teams that label everything critical train everyone to ignore everything.

## Pipeline design

1. **Normalize:** each event becomes a record — source, type, severity, owner, link, dedupe key (e.g. repo+PR+check name).
2. **Deduplicate/collapse:** same dedupe key within a window = one notification, updated in place where the surface allows (edit the message, increment a count) instead of five new pings. Flapping alerts (fail/pass/fail) collapse into one thread with state changes.
3. **Route by owner, not broadcast:** the person who can act gets it; channels get Criticals and digests. `@channel` for Action items is how channels become unread.
4. **Escalate on silence:** Critical unacknowledged after N minutes → next person/on-call. Acknowledgment must be one tap/click, or people won't do it.
5. **Close the loop:** when the underlying thing resolves (CI green, incident closed), the notification updates or a resolution note lands in the same thread. Open loops accumulate into learned helplessness.

## Workflow for a redesign

1. Inventory sources/destinations and current pain (missed alerts? noise? both?).
2. Classify each source into the severity model with the user — this is a policy decision, not a technical one; don't unilaterally mute things.
3. Collapse duplicates before adding any new channel or bot.
4. Implement routing in the surfaces already in use (GitHub notification settings, Linear inbox rules, hook scripts, chat workflows) before introducing new tooling.
5. Trial period: run the new routing, keep a log of what would have been sent under the old scheme, review after a week. Tune severities with evidence.

## Output shape

A design the user can implement or approve:

```text
SOURCES    each source → severity → owner → route
DEDUP      keys and collapse windows
ESCALATION ack timeouts and fallback chain
MUTED      what stops notifying, and why
DIGEST     what batches, when it sends
```

## Example

Pain: "I miss real CI failures." Inventory shows CI failures arriving as GitHub email (unread), a Slack bot in a noisy channel, and desktop alerts — three copies, zero ownership. Redesign: CI failure on main = Action, routed to the PR author in chat with the failing check name as dedupe key (re-runs update the same message); failure on a release branch = Critical to on-call with 15-minute escalation; passing-after-failure posts a resolution in-thread; GitHub email for CI muted. One signal, one owner, visible closure.

## Verification gate

- Every source in the inventory has a severity, owner, and route — or is explicitly muted with a reason.
- A test event per severity travels the pipeline and lands once, in the right place.
- Escalation tested with an unacknowledged Critical (in a drill, not production).
- Digest contains Info items and nothing that needed action sooner.

## Pitfalls

- Adding a unified inbox tool on top of un-unified policies: now six sources of noise in one place.
- Severity inflation to get attention; it works once.
- Routing to channels instead of owners for actionable items.
- No resolution messages — people stop trusting alerts that never say "fixed."
- Automating notifications about things no human should act on; delete those at the source.

## Deep reference

### Source inventory template

| Source | Events | Current route | Who acts | Act within | If ignored |
|---|---|---|---|---|---|
| GitHub | PR reviews, CI, mentions | email + Slack bot | PR author/reviewer | hours | PR stalls |
| Linear | assignments, status changes | inbox + email | assignee | day | work invisible |
| CI | failures on main/release | Slack channel | merger/on-call | minutes–hours | broken main |
| Monitoring | uptime, error rate | phone push | on-call | minutes | outage extends |
| Hooks/local | build done, agent finished | desktop alert | the user | when convenient | nothing |
| Chat | mentions, DMs | push | mentioned person | hours | thread stalls |

Fill from the user's actual setup; rows nobody acts on are mute candidates, rows with "if ignored: nothing" are Info at best.

### Severity decision rules

Critical requires all of: user/business impact happening now, a specific human can act, minutes matter. Action: needs a human, hours-to-a-day is fine. Info: awareness only. When torn between Critical and Action, choose Action with escalation — escalation converts silence into Critical with evidence, while starting at Critical burns the channel. Review severity assignments monthly against what actually got acted on; alerts consistently ignored get demoted or deleted, alerts consistently acted on late get promoted or re-routed.

### Deduplication keys by source

GitHub: repo+PR/issue+event-type (new comments collapse into one thread update). CI: repo+branch+check-name (re-runs update, pass-after-fail resolves). Monitoring: service+alert-name (flapping collapses with state history). Linear: issue+field-changed. Chat bots: entity+action. Collapse window: minutes for flapping, hours for comment streams. Implementation surfaces: edit-in-place messages (Slack/Discord), thread replies, inbox grouping, digest batching — pick what the destination supports; a dedupe design the surface can't render is fiction.

### Routing implementation per surface

- **GitHub:** notification settings (watching vs participating), CODEOWNERS for review routing, Actions → chat webhook only for main/release failures, email filters for the rest.
- **Linear:** inbox rules, SLA/triage views, Slack integration scoped to team channels with assignment mentions.
- **Chat (Slack/Discord):** dedicated alerts channel (Critical/Action only), digest channel or scheduled summary, user-group mentions for on-call rotation, workflow/webhook formatting with ack buttons where supported.
- **Desktop/hooks:** local alerts for agent/build completion; severity by sound/persistence; never for things already pushed to phone.
- **Phone push:** Critical only, with escalation chain; test that it pierces do-not-disturb settings as intended (and only for Critical).

### Escalation design

Ack = explicit action (button, reaction, reply) — read receipts don't count. Timers: Critical 10–15 min to secondary, 30 min to lead; Action same-day reminder, next-day escalation to owner/manager per team norm. Rotation awareness: route to current on-call, not a person; handoff includes unacked items. Escalation messages include original context + elapsed time, not just "still broken."

### Digest design

Info items batch into a scheduled digest (morning summary): grouped by source, counts + links, highlights (mentions, assignments) above the fold. Digest must never contain Action items that needed same-day handling before digest time — if it does, severity assignment is wrong. Keep digest skimmable in 60 seconds or it becomes another unread inbox.

### Metrics and tuning

Track: notifications/day by severity, ack time for Critical, % Action acted on same day, muted-source list growth, duplicate rate before/after dedupe. Trial design: one week shadow (log what new scheme would send), one week live, review with the humans receiving them. Tune severities/routes with that evidence; notification systems decay as teams/tools change — quarterly inventory refresh.

### Anti-patterns (expanded)

Broadcast @channel for Action items · severity inflation · new tool over un-fixed policy · alerts without owner or action · no resolution messages · duplicate routes kept "just in case" · escalation to a person instead of rotation · digest containing urgent items · muting without telling the source owner.
