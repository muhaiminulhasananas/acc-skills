---
name: n8n-workflow-patterns-select
description: "Phase 1 of n8n-workflow-patterns — decide the route (n8n instance vs Zapier), pick the pattern with a decision tree, set the effort tier, and record what is still unknown before any workflow JSON is authored."
---

# Select (n8n Workflow Patterns, Phase 1)

Decide the route and the pattern. No node is named, no JSON is written, until this phase returns.

## Inputs

- The user's automation goal in their words (what should happen, what triggers it, what it touches).
- Whether the user has a running n8n instance (self-hosted or n8n Cloud). If unknown, ask — one question, not a questionnaire. If the user does not know what n8n is, that is itself the answer: Route B.

## Budgets

- Max 3 clarifying questions, asked together in one message. If the user does not answer, pick the safest default (Route B when no instance is confirmed; quick tier when the job is small) and say so.
- This phase ends with a one-page selection record, not a design.

## Steps

1. **Decide the route — first, always.**
   - Route A: user confirms a running n8n instance. Record how they will import the JSON (n8n UI import) and whether they will supply the instance URL + API key for a push later (key for that run only, never stored).
   - Route B: no instance, or the user does not want one. Say plainly that there is no n8n connector in Muse, and the deliverable will be Zapier steps (Zapier is the connected automation app) or a workflow JSON they can use if they set up n8n later. Never pretend an n8n workflow ran.
   - Route B is also the right call for a one-off automation even when an instance exists — say so and let the user choose.
2. **Pick the pattern with the decision tree.** Walk it top to bottom; the first match wins.
   - Does an external system push an event at an unpredictable time? → Pattern 1 (webhook).
   - Does it run on a clock, whether or not anything happened? → Pattern 2 (scheduled).
   - Does it pull data from an API on demand? → Pattern 3 (HTTP API).
   - Does it move data between databases on a schedule? → Pattern 4 (database).
   - Does an AI need to decide and use tools? → Pattern 5 (AI agent).
   - Does it process more items than one API call or one run should hold? → Pattern 6 (batch).
   - Does one input split into independent parallel work that must rejoin? → Pattern 7 (fan-out/fan-in).
   - Can the action be undone — money, deletion, publishing, customer-facing change? If no, it is not undoable → Pattern 8 (human-in-the-loop) wraps the action, whatever the base pattern is.
   - More than one match? Name the primary pattern and the secondary (e.g. "Pattern 1 base, Pattern 8 gate on the refund step"). Never force one pattern onto a two-pattern job.
3. **Set the effort tier.** quick (one pattern, under 6 nodes, nothing money-moving), standard (default: 6–12 nodes or a side effect), deep (money, deletions, customer data, 11+ nodes — includes a dry-run review before activation).
4. **Record what is still unknown.** Trigger source, destination systems, credentials needed, expected volume, timezone, what "done" looks like. Unknowns that block design go to the user now; the rest are recorded as assumptions with the phase's confidence in each.
5. **Hand off the selection record** (see return contract). The design phase reads it, not the raw conversation.

## Return contract

```
Route: A / B + one-line why
Pattern: <number + name> (+ secondary pattern if any)
Tier: quick / standard / deep
Trigger: <what starts it>
Systems touched: <each system + what the workflow does to it>
Unknowns: <list, each marked blocking / assumed>
Assumptions: <list>
```
