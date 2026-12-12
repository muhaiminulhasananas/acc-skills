# Core depth: documentation governance that scales

## Roles before files

Governance starts by naming artifact roles — canonical reference,
tutorial, how-to, decision record, generated output, archive — and
assigning each document exactly one role. Most doc rot is role
confusion: a tutorial edited like a reference, generated output
hand-patched, an archive still linked as current. The role registry
plus a mapping file (path → role, owner, review cadence) makes the
contract machine-checkable; progressive adoption means mapping the
highest-traffic docs first, not boiling the ocean.

## Routing by intent

Route requests by intent before touching files: author new, update
existing, audit read-only, restructure, retire. Each intent has
different permissions — an audit must not edit, a restructure must
preserve URLs or redirect them, retirement must check inbound links.
State the intent and role of every file you will touch in the plan.

## Audit dimensions

1. **Links and anchors** — broken relative links, missing anchors,
   orphan pages nothing links to.
2. **Role coverage** — unmapped files, role/owner mismatches.
3. **Freshness** — docs whose subject changed since last review;
   tie review cadence to role (reference: on API change; tutorial:
   per release).
4. **Duplication** — same fact stated in two canonical places; one
   wins, the other links.
5. **Generated drift** — generated docs that no longer match their
   source; regenerate, never hand-edit.

## Boundaries

Audits are read-only and report with evidence (file, line, target).
Fixes are separate, scoped changes. Never silently delete docs:
retire with a redirect or a tombstone explaining where content went.
Owners approve role changes for their docs.

## Worked example

A repo has 300 pages, 40 broken links, 25 orphans. Governance pass:
map top 50 pages by traffic to roles/owners, fix broken links in
canonical references first, decide each orphan (link it, archive it,
delete with tombstone), add the link audit to CI so the count can only
fall. Report before/after numbers, not vibes.

## Verification

- [ ] Every mapped doc has one role, one owner, one review cadence.
- [ ] Link audit passes in CI; orphans are decided, not ignored.
- [ ] Generated docs regenerate cleanly from source.
- [ ] Retired URLs redirect or tombstone.
- [ ] Audit mode demonstrably edits nothing.
