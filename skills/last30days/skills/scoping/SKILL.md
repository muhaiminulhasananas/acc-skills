---
name: scoping
description: Scope a last-30-days research task before any searching — pin the topic, the window and the angles, and resolve the entities (a person to their handles, a product to its peers). Use at the start of every last30days run, and whenever the topic is vague or names a person, product or company.
---

# Scoping (last30days)

Make the topic researchable before a single search runs. Bad scope is the most common reason a report comes back thin or off-topic.

## Pin down the researchable question

- Read the user's question. Pin down: the topic, the window (default: last 30 days; use the user's window if they named one — "last week", "since the launch"), and the angles that matter: what people like, what they complain about, comparisons with alternatives, and any news driving the conversation.
- If the topic is vague ("AI tools", "what's new"), ask ONE short clarifying question — which tool, or which kind of use — and wait. Do not research a vague topic.
- For a big topic, split it into 2–4 angles (e.g. Reddit opinion, X reaction, press/YouTube coverage) so the listening phases can fan out in parallel.

## Resolve the entities — before searching

- **Person topic:** resolve their handles — X handle, GitHub user, relevant subreddits. The person's OWN posts are first-class evidence later; without the handle, the listening phases cannot find them. If no account can be found, say so explicitly — never guess a handle.
- **Product topic:** name its 2–3 closest category peers (the alternatives people actually compare it with), so comparisons can be checked against real posts, not assumed.
- **Company topic:** note what would count as signal — hiring, launches, outages, earnings reactions — so the listening phases know what to look for.

## Output contract

Return exactly: `{topic, window, angles[], entity: {type, handles/peers, or "none found"}, questions-asked}`. If clarification is needed, return that instead and stop — do not proceed to the listening phases with an unscoped topic.
