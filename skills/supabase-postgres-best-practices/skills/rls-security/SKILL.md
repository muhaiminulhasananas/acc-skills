---
name: supabase-postgres-rls-security
description: Phase 3 of supabase-postgres-best-practices — Row-Level Security and least privilege: enabling RLS, writing policies that do not leak rows, RLS performance, and role grants. Use when adding RLS, writing or reviewing a policy, or when rows are visible to the wrong user.
---

# RLS & Security (Supabase Postgres, Phase 3)

RLS is the tenant boundary. Application filtering alone is not a boundary: one missed `where` clause exposes every row. RLS enforces the boundary inside the database, where a bug cannot bypass it.

## Inputs

- The table DDL and who may read, write, update, and delete each row (by role: customer, shop owner, rider, admin, anonymous).
- The identity source: Supabase Auth (`auth.uid()`) or an application-set value (`current_setting('app.current_user_id')`).
- The existing policies, if any, and the symptom when something leaks.

## Rules

### 1. Enable RLS on every user-facing table, before any row is written

```sql
alter table orders enable row level security;
```

A table with RLS enabled and no policy denies all access. That is the safe failure. The dangerous state is RLS disabled with application filtering only — one forgotten filter exposes the table.

Force RLS even for the table owner when the owner must not bypass policies:

```sql
alter table orders force row level security;
```

### 2. One policy per audience, named for its audience

```sql
-- Customers see their own orders
create policy orders_customer_policy on orders
  for all
  to authenticated
  using (user_id = (select auth.uid()));

-- Shop owners see orders placed at their shop
create policy orders_shop_policy on orders
  for select
  to authenticated
  using (shop_id = (select auth.uid())::uuid);
```

Keep policies narrow: `for select` when the audience must never write, `for all` only when the audience owns the row lifecycle. A policy that grants more than its audience needs is a leak waiting for a feature change.

### 3. Wrap every function call in a subquery

A bare function call in a policy runs once per row. Wrapped in `(select ...)`, it runs once and the result is cached.

Wrong (1M rows = 1M calls to `auth.uid()`):

```sql
create policy orders_policy on orders
  using (auth.uid() = user_id);
```

Right:

```sql
create policy orders_policy on orders
  using ((select auth.uid()) = user_id);
```

### 4. Complex checks go in a security definer function — with the identity check inside

`SECURITY DEFINER` functions run with the creator's privileges and bypass RLS on the tables they touch. That is what makes them useful for internal lookups and dangerous when misused. Rules: the function checks the calling user's identity itself, lives in a non-exposed schema, and no public role may execute it directly.

```sql
create or replace function private.is_team_member(team_id bigint)
returns boolean
language sql
security definer
set search_path = ''
as $$
  select exists (
    select 1 from public.team_members
    where team_id = $1 and user_id = (select auth.uid())
  );
$$;

revoke execute on function private.is_team_member(bigint) from PUBLIC, anon, authenticated, service_role;

create policy team_orders_policy on orders
  using ((select private.is_team_member(team_id)));
```

### 5. Index every column a policy filters on

A policy that filters on `user_id` without an index on `user_id` scans the table for every query. Add the index in the indexing phase, or state it here as a required companion change.

```sql
create index concurrently orders_user_id_idx on orders (user_id);
```

### 6. Least privilege for roles

Never run application queries as superuser. Grant only what the role needs, on the tables it needs.

```sql
create role app_readonly nologin;
grant usage on schema public to app_readonly;
grant select on public.products, public.categories to app_readonly;

create role app_writer nologin;
grant usage on schema public to app_writer;
grant select, insert, update on public.orders to app_writer;
grant usage on sequence orders_id_seq to app_writer;
-- No DELETE permission: deletion is a separate, deliberate grant.

create role app_user login;
-- Set the password in the Supabase dashboard (Authentication → Users), never in a pasted SQL block or in chat.
grant app_writer to app_user;
```

Revoke the public defaults on a fresh project:

```sql
revoke all on schema public from public;
revoke all on all tables in schema public from public;
```

### 7. The service_role key never reaches client code

The `service_role` key bypasses RLS. It belongs in server code or Edge Functions only. If a key appears in a client bundle, in a mobile app, or in a pasted code snippet, flag it CRITICAL and give the rotation steps (generate a new key in the dashboard, replace it server-side, revoke the old one).

## Test the policy before shipping it

Policies cannot be verified by reading alone. Hand the user this test pattern (run as different roles in the SQL Editor):

```sql
-- As the customer role: must return only that customer's rows
select count(*) from orders;  -- expect: only the caller's rows, never the full table

-- As anon: must return zero rows on a table that requires authentication
-- As a second customer: must return zero of the first customer's rows
```

If the user reports a count that includes another tenant's rows, the policy is broken — treat it as CRITICAL, not as a tuning note.

## Return contract

Return to the coordinator:

- `policies:` each `create policy` statement, with the audience and the access (`select` / `insert` / `update` / `delete` / `all`) stated next to it.
- `enablement:` the `alter table ... enable row level security` statements (one per table).
- `companion_indexes:` indexes the policies need, flagged for the indexing phase.
- `test_queries:` the exact statements that prove each policy holds, per role.
- `critical_flags:` any `service_role` key exposure, any table without RLS, any policy granting `all` to `anon` — each quoted with its location.
