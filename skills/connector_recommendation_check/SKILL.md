---
name: connector_recommendation_check
description: "Recommend only connectors verified as genuinely needed, connectable and within the user budget, when asked what to connect."
---

# Connector Recommendation Check

## Establish the need first

- Start from a named task or recurring job the user already has, and state what the connector would let Muse do that current connected apps cannot.

- Check what is already connected before suggesting anything new, using `muse.connector_search` and the connector doc for each candidate.

- Respect every exclusion and budget limit the user has stated, including a free only limit, and treat a trial that later charges as paid unless the user says otherwise.

- Drop any candidate whose only value is that it exists or might be useful someday.

## Verify before naming it

- Read the candidate connector doc and confirm the exact capability you plan to claim, especially whether it can read existing data or only act as a channel to talk to Muse.

- Verify the pricing from the connector doc or the provider pricing page, and name a connector as free only when a usable free tier is confirmed.

- Verify that the connector can actually be connected in this session, and say plainly when connectability is untested rather than presenting it as ready.

- Stop and tell the user when connecting asks for payment or a card, and never present a paid or card gated option as a free recommendation.

## Present the smallest useful set

- Recommend the one connector that covers the named need, and add another only when it covers a distinct need the first cannot.

- Give each recommendation one line covering what it adds, its confirmed cost, and what the user must do to connect it.

- Let the user connect accounts himself, and do the unblocked work first instead of waiting on a connection.

- Say what you checked and what remains unverified, so the user can see the checking rather than redo it.

## Recover when a recommendation fails

- When a suggested connector will not connect or turns out to cost money, withdraw it plainly and do not replace it with an unchecked alternative.

- Re-run the verification above before naming any replacement, and keep the replacement list shorter than the list that failed.

- Record the user's correction about cost, capability or exclusion so the same suggestion is not made again.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](~/.claude/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use an already connected app in a new way before adding a connector, when it can cover the same need.

- Ask which single job matters most when several needs compete, then recommend for that job alone.
