---
name: harness-engineering-govern
description: "Phase 5 of harness-engineering — govern the run's ending: explicit approval boundaries, PR and delivery preparation without merge or send authority, read-only monitoring, and a handover the next agent can act on."
---

# Govern (Harness Engineering, Phase 5)

Governance is the boundary between preparing work and authorizing it. An agent may draft, check, and summarize; a human decides what merges, deploys, sends, or changes policy. A harness that blurs that line will cross it at the worst moment.

## Inputs

- The run contract's human-controlled surface list.
- The guarded, kept candidates from the guard phase.
- The thread log and results log.

## Steps

1. **Read the human-controlled list from the contract and enforce it literally.** Merge, production deploy, credentials, destructive operations, and any outward send (email, message, post, purchase, GitHub write) need explicit approval for that specific action. "Prepare a PR" is not "merge a PR". "Draft a message" is not "send a message". If the user has granted a specific action in advance, quote the grant — action, scope, and date — in the log; a vague earlier permission does not count.
2. **Prepare deliverables without exercising authority.** For a PR: branch content, PR body, test plan, and unresolved risks — and the explicit statement that merge requires human approval. For a message or email: the full draft with recipients and subject, waiting for approval. For a deploy: the deployment plan and the verification steps, waiting for approval. Never push, merge, send, or deploy while preparing.
3. **Verify every claim in the delivery against the logs.** Each cited source was retrieved (check the retrieval log). Each score comes from the guard phase's per-dimension record. Each kept candidate has a ledger entry. A delivery that cites an unretrieved source or an unlogged result is sent back to the guard phase, not shipped.
4. **Run the monitoring read for long runs.** A monitoring read is read-only: it reports the best current candidate, active jobs or drafts, last upstream refresh, failed or stale loops, disagreements between logs and claimed state, and the next action with its blocker. A monitor never edits, never retries, and never promotes — unless explicitly tasked otherwise, in which case the tasking is logged. Every monitoring claim cites the file or log behind it.
5. **Write the handover.** Before the run closes, update the thread log with: what was delivered and where, what was held back and why, open risks, unresolved items with their PENDING status, and the exact next action for the next agent. Close the run with one of four outcomes — `accepted`, `rejected`, `reference-only`, or `abandoned` — plus the rationale.
6. **Confirm the user-facing report is honest.** The final report states what was done, what was not done, what was not checked, and the budget spent. It never claims a result that was not run or seen, never presents a degraded run as a full run, and never hides a PENDING item inside a success summary.

## Return contract

Return to the orchestrator:

- `approval_check:` each human-controlled action encountered → approved (with the quoted grant) / prepared-only / blocked.
- `deliverables:` paths of prepared PRs, drafts, plans, and reports — with the authority each one still needs.
- `verification:` claim-by-claim check against the logs, with any failure routed back to guard.
- `monitoring:` the read-only status read, with cited log paths.
- `handover:` the thread-log entry path and the run's closing outcome (`accepted` / `rejected` / `reference-only` / `abandoned`) with rationale.
- `unresolved:` PENDING items, open risks, and the next action.

## Rules

- Never merge, deploy, send, post, purchase, or write to GitHub without explicit approval for that specific action.
- Never treat preparation as approval. A ready PR body is not a merged PR.
- Never let a monitoring agent edit state. Monitoring reports; it does not act.
- Never close a run without a handover entry. A run with no handover is an abandoned run, and it is labeled as one.
- Never report a PENDING item as complete. PENDING is a status, not a failure to mention.
- No passwords, tokens, or credentials in any handover, report, or log — ever.
