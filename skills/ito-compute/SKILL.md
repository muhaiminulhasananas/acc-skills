---
name: ito-compute
description: Find live GPU capacity (e.g. H100/H200) and manage Itô compute procurement through its canonical CLI/MCP — inventory queries, authenticated fixed-rate RFQs, status checks, quote acceptance, credential revocation, and gated node qualification. Use when renting GPU compute via Itô or checking an existing request.
---

# Itô Compute

Use the provider's canonical CLI or MCP server; do not reimplement its
protocol, scrape dashboards, or invent endpoints. If the tool is not
installed, give the official install path and stop — installing software and
authenticating are user decisions.

## Classify the request first
- **Read-only**: inventory/capacity, RFQ or procurement status, pricing
  already quoted. Safe to run once authenticated.
- **State-changing**: submitting an RFQ, accepting a quote, revoking device
  credentials, node qualification that touches machines. Each needs explicit
  confirmation naming the exact parameters (GPU model, count, region,
  duration, price ceiling) immediately before execution.
- **Unsupported**: anything the canonical tool does not expose (custom
  contracts, off-platform payment, credential sharing). Say so plainly.

## Workflow
1. Confirm tool presence and version; confirm which account/device credential
   is active without printing secrets.
2. Query live inventory for the requested GPU/region/window. Report
   availability as observed-at time — capacity is perishable.
3. For an RFQ: restate the full spec and cost exposure, get explicit go-ahead,
   submit once, record the returned RFQ id. Never resubmit on timeout without
   checking status first (duplicate procurement risk).
4. Poll status at reasonable intervals; report state transitions verbatim
   (pending/quoted/accepted/expired) with timestamps.
5. Quote acceptance is a purchase commitment: show total cost, term,
   cancellation terms as returned by the tool, and require unambiguous
   confirmation. Silence or earlier enthusiasm is not acceptance.
6. Revocation: confirm which device credential, warn what will break, then
   revoke and verify by a failing read.
7. Node qualification: only on nodes the user controls or has booked, only
   the checks the tool defines, and report pass/fail per check — do not run
   arbitrary benchmarks or load tests on shared infrastructure.

## Example confirmation prompt
"Submit RFQ: 8× H100, EU region, 14 days, ceiling $X/hr/node? This requests a
binding quote; acceptance is a separate step. Reply 'submit' to proceed."

## Pitfalls
- Treating a quote as a reservation, or inventory as guaranteed.
- Leaking device tokens into logs, shell history, or chat.
- Retrying submissions blindly; assuming rent vs purchase semantics — read
  what the tool actually offers and name it accurately.
- Mixing compute credentials with unrelated market/data APIs.

## Verification gate
Every state change preceded by parameter-exact confirmation; RFQ/quote ids
recorded from tool output (never invented); costs quoted only from tool
responses with as-of times; secrets never echoed; unsupported requests
refused with the supported alternative named.

## Reference

See [references/cli-and-mcp-guide.md](references/cli-and-mcp-guide.md) — canonical build, credential flow, RFQ constraints and topology invariant, quote semantics, gated evals, MCP surface, failure playbook. Read it before running this skill on anything non-trivial; the checklist there is part of the procedure, not optional background.
