# Migration tool workflows: Prisma, Drizzle, Kysely, Django, golang-migrate

Universal rules regardless of tool: migrations are immutable once applied
anywhere shared (edit = new migration); every migration has a tested
rollback or an explicit "irreversible, restore path is …" note; generated
SQL is reviewed before commit (generators happily emit table rewrites and
drops); migrations run as a deploy step with lock timeouts, not lazily on
app boot from multiple replicas.

## Prisma (TypeScript/Node)

```bash
npx prisma migrate dev --name add_avatar_url   # create + apply locally
npx prisma migrate deploy                      # apply pending in prod/CI
npx prisma migrate reset                       # DEV ONLY: wipe + reapply + seed
npx prisma generate                            # regenerate client after schema change
npx prisma migrate dev --create-only --name concurrent_index  # hand-edit SQL
```

Schema example:

```prisma
model User {
  id         Int      @id @default(autoincrement())
  email      String   @unique
  avatarUrl  String?  @map("avatar_url")
  isActive   Boolean  @default(true) @map("is_active")
  @@map("users")
  @@index([isActive])
}
```

Custom SQL migration for concurrent index: create-only, then replace the
generated SQL with `CREATE INDEX CONCURRENTLY IF NOT EXISTS …` and remove
any transaction assumptions. `migrate deploy` never prompts and never
resets — it is the only command production should run. Drift detection:
`prisma migrate status`; shadow database needed for `migrate dev` in CI.

## Drizzle (TypeScript/Node)

```bash
npx drizzle-kit generate     # SQL migrations from schema diff
npx drizzle-kit migrate      # apply migrations
npx drizzle-kit push         # DEV ONLY: push schema directly, no file
npx drizzle-kit studio       # inspect data
```

```ts
export const users = pgTable("users", {
  id: serial("id").primaryKey(),
  email: text("email").notNull().unique(),
  avatarUrl: text("avatar_url"),
  isActive: boolean("is_active").notNull().default(true),
});
```

Review generated SQL in `drizzle/` before applying; hand-edit for
concurrent indexes / NOT VALID constraints. `push` against anything
shared destroys migration history coherence — local scratch only.

## Kysely (TypeScript/Node, kysely-ctl)

```bash
npx kysely init                       # kysely.config.ts
npx kysely migrate make add_avatar    # new migration file
npx kysely migrate latest             # apply all pending
npx kysely migrate down               # rollback last
npx kysely migrate list               # status
```

```ts
import { Kysely, sql } from "kysely";

export async function up(db: Kysely<any>): Promise<void> {
  await db.schema.alterTable("users")
    .addColumn("avatar_url", "text").execute();
  await sql`CREATE INDEX CONCURRENTLY idx_users_avatar
            ON users (avatar_url) WHERE avatar_url IS NOT NULL`.execute(db);
}

export async function down(db: Kysely<any>): Promise<void> {
  await sql`DROP INDEX CONCURRENTLY IF EXISTS idx_users_avatar`.execute(db);
  await db.schema.alterTable("users").dropColumn("avatar_url").execute();
}
```

Programmatic migrator (`new Migrator({db, provider})`) for embedding in
deploy scripts; `migrateToLatest()` returns results + error — check both,
a partial failure leaves the migration table describing reality only if
each migration is transactional (concurrent-index ones are not).

## Django (Python)

```bash
python manage.py makemigrations            # from model changes
python manage.py migrate                   # apply
python manage.py showmigrations            # status per app
python manage.py makemigrations --empty appname   # hand-written SQL/data
python manage.py sqlmigrate appname 0007   # inspect generated SQL first
```

Data migration with historical models (never import live models):

```python
from django.db import migrations

def backfill(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    batch = []
    for user in User.objects.filter(display_name__isnull=True).iterator():
        user.display_name = user.username
        batch.append(user)
        if len(batch) >= 1000:
            User.objects.bulk_update(batch, ["display_name"]); batch = []
    if batch:
        User.objects.bulk_update(batch, ["display_name"])

class Migration(migrations.Migration):
    dependencies = [("accounts", "0006_add_display_name")]
    operations = [migrations.RunPython(backfill, migrations.RunPython.noop)]
```

- `SeparateDatabaseAndState` when the database change and Django's model
  state must diverge temporarily (e.g. column renamed in DB by hand,
  state updated separately during expand/contract).
- `atomic = False` on the Migration class for `CREATE INDEX CONCURRENTLY`
  (`AddIndexConcurrently` operation exists for this).
- Squashing (`squashmigrations`) only after all environments pass the
  squashed point; keep `replaces` until then.

## golang-migrate (Go)

```bash
migrate create -ext sql -dir db/migrations -seq add_avatar_url
migrate -path db/migrations -database "$DATABASE_URL" up
migrate -path db/migrations -database "$DATABASE_URL" down 1
migrate -path db/migrations -database "$DATABASE_URL" version
migrate -path db/migrations -database "$DATABASE_URL" force <version>
```

```sql
-- 000007_add_avatar_url.up.sql
ALTER TABLE users ADD COLUMN avatar_url text;
-- separate migration (no transaction) for the concurrent index:
-- CREATE INDEX CONCURRENTLY idx_users_avatar ON users (avatar_url)
--   WHERE avatar_url IS NOT NULL;
-- 000007_add_avatar_url.down.sql
ALTER TABLE users DROP COLUMN IF EXISTS avatar_url;
```

A failed migration leaves the version table `dirty`; `force` resets the
recorded version after you manually reconcile the schema — it does not
fix the schema. Investigate first, force second. Down migrations are
written and tested, not generated by wishful thinking.

## Anti-patterns across tools

- Editing an applied migration; renaming migration files after deploy.
- One migration doing schema + giant backfill + index build.
- `DROP COLUMN`/`DROP TABLE` in the same deploy that stops using it.
- Adding NOT NULL / FK / UNIQUE without the NOT VALID + validate dance on
  large tables.
- Running migrations concurrently from every app replica on boot.
- No lock timeout: migration queues behind a long transaction and blocks
  all traffic behind it.
- Testing migrations only on an empty dev database — rehearse on a
  production-sized snapshot, measure duration and lock behaviour.
