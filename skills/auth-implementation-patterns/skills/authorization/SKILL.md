---
name: authorization
description: "Use when implementing authorization: RBAC roles, fine-grained permissions, resource ownership, multi-tenant scoping, middleware order, and deny-by-default routing."
---

# Authorization (Auth Implementation, Phase 4)

Your job: decide what an authenticated user may do — and enforce it on the server, on every route, on every query. Authentication without this phase is a locked front door with open windows.

## What you receive

The phase-1 plan (roles, tenants, resources) and the phase-2/3 outputs (how identity arrives: session user, JWT claims, Supabase Auth user).

## Steps

### 1. Model the roles and permissions

- **RBAC first:** define the role set and hierarchy explicitly (e.g. ShopExample: `customer < rider < shop_owner < admin`). A role hierarchy is a table, not a feeling — write it down.
- **Permissions where roles are too coarse:** `read:orders`, `write:orders`, `read:users`, `manage:shop`. Map roles → permissions in one table; a permission check is `hasPermission(role, permission)`, never a string comparison scattered through handlers.
- **Ownership where roles are not enough:** a rider may read only their own orders; a shop owner only their own shop. Ownership is a check against the resource's owner id, not against a role.
- **Deny by default:** no role, no permission, no ownership match → 403. A missing rule denies; it never allows.

### 2. Enforce server-side, in the right order

Middleware order on every protected route: **authenticate → authorize → load resource → check ownership → handler**. Never load-then-check; never check-then-authenticate.

- 401 = not authenticated (no/invalid credentials). 403 = authenticated but not allowed. Never return 404 to hide a 403 unless the threat model (phase 1) explicitly requires it — and then do it consistently, not per route.
- Client-side role checks are UX only (hide a button). The server re-checks everything.

### 3. Multi-tenant scoping (mandatory for ShopExample)

- Every query that touches tenant data carries the tenant filter (`shop_id`, `rider_id`) derived from the **authenticated identity**, never from the request body, query string, or a client-supplied header.
- On Supabase: enforce with RLS policies (`auth.uid()`-based), and verify the policy with a test that tries cross-tenant access (phase 5 runs it).
- On a hand-rolled API: the tenant filter is added in the data-access layer, not in each handler — one place, no forgotten route.

### 4. Apply the checks where they belong

- **Routes:** `requireRole` / `requirePermission` middleware (see `references/patterns.md` §4).
- **Resources:** `requireOwnership` middleware that loads the resource and compares `resource.ownerId` to the authenticated user id; admins are the only bypass, and that bypass is explicit in code.
- **Fields:** a user may update their own profile but not their own role — role changes go through an admin-only endpoint. Mass-assignment (accepting `role` from a request body) is a bug, not a feature: whitelist updatable fields.
- **Reference:** `references/patterns.md` §4 (RBAC, permissions, ownership — corrected: server-side re-check, tenant scoping, field whitelist).

## Return contract

Return exactly this, nothing else:

- **role_model:** roles, hierarchy, and the role → permission table.
- **middleware:** the middleware chain and its order, file paths and line ranges.
- **ownership_rules:** which resources have ownership checks and how the owner id is derived.
- **tenant_scoping:** how tenant isolation is enforced (RLS policies / data-layer filter), and where.
- **field_rules:** which fields are user-updatable vs admin-only.
- **endpoints:** a table of every protected route with its required role/permission/ownership — or the statement "no route left without an explicit rule" with the audit command used to prove it.
- **not_done:** anything from the plan this phase did not cover, with the reason.

## Rules

- A route with no authorization rule is a bug: list it as such, do not silently leave it open.
- Never trust a role or tenant id from the client. Identity comes from the verified session/token only.
- Never widen a rule to make a test pass — if the test fails, the rule or the test is wrong; say which.
- Budget: at most 2 implementation passes, then report.
