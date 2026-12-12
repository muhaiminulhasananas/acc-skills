---
name: tinystruct-patterns
description: "Build with the tinystruct Java framework: Application classes with @Action routes serving CLI and HTTP from one codebase, the bin/dispatcher launcher, Builder/Builders JSON, AbstractData persistence, SSE, file uploads, sessions, and JUnit testing. Use for any tinystruct project or when generating its dispatcher scripts."
---

# tinystruct Patterns

tinystruct's central idea: one annotated method can be both a CLI command and an HTTP endpoint. Design around that duality instead of fighting it — business logic in the action, transport concerns at the edges.

## The dispatcher is your front door

Projects are driven through `bin/dispatcher` (and `bin/dispatcher.cmd` on Windows). If a project lacks them, generate them before anything else; without the launcher, neither you nor the user can run actions the intended way. Typical use:

```bash
bin/dispatcher --import com.example.MyService hello --name World   # run a CLI action
bin/dispatcher start                                              # start the HTTP server
bin/dispatcher --help                                             # discover actions
```

Notes that save debugging time: `--import` takes one class per flag — a comma-separated list fails with `ClassNotFoundException`. Classes can also be registered permanently via `default.import.applications` in `application.properties`. When an action "doesn't exist," the usual cause is that its class was never imported, not that the annotation is wrong.

## Applications and actions

An application extends the framework's `Application` base, registers itself in `init()`, and exposes methods annotated with `@Action`:

```java
public class Greeter extends Application {
    @Override public void init() { setTemplateRequired(false); }

    @Action("greet")
    public String greet(String name) {
        return "Hello, " + name;
    }
}
```

The same `greet` action answers on the CLI (`bin/dispatcher greet --name Ana`) and over HTTP (`GET /greet?name=Ana`) once the server is running. Parameter binding comes from CLI flags or request parameters; request-scoped state travels in `Context`, where CLI flags appear under their `--flag` names.

**Disambiguating HTTP-only behavior:** when an action must behave differently per transport (e.g. `login` sets a session cookie over HTTP but just prints a token on CLI), inspect the context/request type inside the action and branch explicitly. Don't create two actions with near-identical logic — one action, one explicit branch, shared core.

Restrict HTTP methods on the annotation where the action mutates state; a state-changing action reachable by GET will eventually be triggered by a crawler or a prefetcher.

## JSON: Builder and Builders

Use the built-in types instead of pulling in a JSON library: `Builder` for objects, `Builders` for arrays. Always type collections as `Builders`, never `List<Builder>` — generic erasure makes the latter misbehave at runtime in ways that look like framework bugs.

```java
Builder user = new Builder();
user.put("name", "Ana").put("roles", new Builders().add("admin"));
String json = user.toString();
```

Parse inbound JSON into `Builder` and read fields defensively: check presence and type before casting, because CLI/HTTP input is untrusted by definition.

## Persistence with AbstractData

Tables map to POJOs extending `AbstractData` with getters/setters and mapping annotations (or XML mapping files). The pattern per entity: POJO + table mapping + queries through the framework's data layer rather than hand-rolled JDBC. Configure the datasource in `application.properties`; `database.autocreate=true` can create missing tables from mappings in development — leave it off in production, where schema changes should be deliberate migrations.

Generate POJOs from existing tables with the framework's code generation instead of typing them; hand-typed mappings drift from the schema silently.

## Server features

- **Static files:** served only from directories listed in `server.static.dirs` (default `static`). Point it at real public directories; never expose the working directory or its ancestors, and avoid symlinked roots — that's how source and config leak.
- **Sessions:** in-memory by default; for clustered deployments configure the Redis session repository (`default.session.repository`, `redis.host`, `redis.port`) so sessions survive across nodes.
- **SSE:** for server-push (progress, notifications), open an event stream from the action and write events as they occur; handle client disconnects so dead streams don't accumulate. Prefer SSE over polling for one-way updates; reach for WebSockets only when the client must also push.
- **File uploads:** accept multipart uploads through the framework's upload handling, validate size and content type server-side, and store outside the static root with generated names — never trust the client-supplied filename as a path.
- **Outbound HTTP:** use the framework's networking helpers for calling other services; set timeouts explicitly, since a hung downstream otherwise hangs your action.

## MCP tools

Applications can also expose actions as MCP tools. Beware overloaded tool methods: two methods with the same name and similar parameters confuse tool dispatch — give each tool a distinct name and a description that says when to use it, not just what it does.

## Configuration and logging

Keep environment differences in `application.properties` (database, server port, static dirs, locale, session repository), not in code branches. Logging handlers are configured there too — console by default; add the rotating `FileHandler` for production and set its pattern/limit/count deliberately rather than accepting unbounded growth.

## Testing

`ActionRegistry` is a singleton, which shapes tests: instantiate the application, pass a `Settings` object (this triggers `init()`), then invoke actions through the registry or directly, asserting on return values and context state. Reset registry state between tests that register actions, or tests will pass/fail depending on execution order. Test both transports for dual-mode actions: the CLI argument path and the HTTP parameter path bind differently and break independently.

## Verification gate

- New actions run via `bin/dispatcher` on the CLI and, if web-facing, via the HTTP server — both actually executed, not assumed.
- JSON round-trips: build → serialize → parse → fields intact, arrays as `Builders`.
- Uploads reject oversized/wrong-type files; static serving cannot reach files outside the configured dirs (try `../`).
- Tests pass in isolation and in suite order (singleton state not leaking).

## Pitfalls

- Forgetting `--import`, then debugging a "missing" action that was never registered.
- `List<Builder>` instead of `Builders`.
- Exposing the project root as a static directory.
- `database.autocreate` left on in production.
- Branching on transport implicitly (null request = CLI) without a comment — the next reader will "fix" it.

## Reference files

- `references/architecture.md` — registry, dispatcher, configuration, deployment
- `references/routing.md` — @Action paths, binding, methods, auth layer
- `references/data-handling.md` — Builder/Builders JSON discipline
- `references/database.md` — AbstractData persistence, transactions, metadata
- `references/system-usage.md` — Context, sessions, SSE, uploads, networking, static files
- `references/testing.md` — JUnit patterns, singleton isolation, dual-mode tests

## Worked example: complete small service

```java
public class Notes extends Application {
    @Override public void init() { setTemplateRequired(false); }

    @Action("notes/list")
    public Builders list() {
        Builders out = new Builders();
        for (Note n : Note.all()) out.add(n.toBuilder());
        return out;
    }

    @Action(value = "notes/create", method = "POST")
    public Builder create(String title, String body) {
        if (title == null || title.isBlank())
            throw new IllegalArgumentException("title required"); // map to 400 in error handling
        Note n = new Note(); n.setTitle(title); n.setBody(body); n.append();
        return n.toBuilder();
    }

    @Action("notes/stream")   // SSE: push new notes as they arrive
    public void stream(Context ctx) { /* event-stream loop with heartbeat; see system-usage.md */ }
}
```

Run: `bin/dispatcher --import com.example.Notes notes/list` (CLI) and, with server started, `GET /notes/list`, `POST /notes/create`. Same code, both transports; validation shared.

## Generating dispatcher scripts

If `bin/dispatcher` / `bin/dispatcher.cmd` are missing, generate launcher scripts that: locate the project jar/classes + dependencies, invoke the framework dispatcher main class passing through all arguments, work from any cwd (resolve script dir), and exit with the dispatcher's exit code. Unix script executable bit set; .cmd mirrors behavior for Windows. Test both: `--help` listing, one CLI action, server start. Commit scripts with the project; document Java version requirement in README.

## Decision tables

| Need | tinystruct mechanism |
|---|---|
| CLI + HTTP same logic | @Action dual-mode |
| JSON in/out | Builder/Builders |
| Relational persistence | AbstractData POJOs |
| Live updates to browser | SSE |
| Clustered sessions | Redis session repository |
| AI tool exposure | MCP tool actions |
| Admin/cron tasks | CLI actions via dispatcher |
| Static assets | server.static.dirs (public dirs only) |

## Edge cases

Unicode/UTF-8 end-to-end (request decoding, JSON, DB charset, templates) — test with non-ASCII names. Large payloads: size limits + streaming where supported. Concurrent actions: registry singleton + stateless actions; shared mutable state needs synchronization. Graceful shutdown: server stop drains requests, DB pool closes. Version upgrades: read changelog, re-run dual-mode tests, check property key changes.

## More patterns

### Authentication and authorization layer

Shared base/helper: resolve session (HTTP) or token (CLI), load principal, check role per action, audit log. Allowlist public actions explicitly (health, login, static). Password storage: strong hash (bcrypt/argon2 via library), never plaintext/reversible; login rate limiting; session regeneration on privilege change. Authorization checks server-side per action — hiding UI links is not authorization.

### Validation and error mapping

Validate at action boundary: required, type, range, format, cross-field. Collect errors into Builder list. Central exception→response mapping (400/401/403/404/409/500) shared by transports; CLI exit codes mirror HTTP classes (non-zero on any failure). Log unexpected exceptions with stack + action + context id; client gets generic message + correlation id.

### Pagination, filtering, sorting conventions

List actions: `page`, `pageSize` (capped), `sort` allowlist (never raw column from input into SQL), `filter` fields allowlisted. Response envelope `{items,total,page,pageSize}`. Stable sort with tiebreaker (id) so pages don't overlap/skip.

### File download actions

Authorization check, content-type + disposition headers, stream file (don't load fully into memory), range support if large media. Path traversal defense: resolve canonical path inside storage root, reject escapes. Generated filenames; original name only in disposition header (sanitized).

### Background jobs from actions

Enqueue job (DB table/queue), return job id immediately, progress via SSE/polling action, worker as CLI action/cron or in-process executor with bounded threads. Idempotent job handlers, retry with backoff, dead-letter visibility in admin action.

### Observability

Structured logs (action, duration, status, correlation id), health/readiness actions, metrics counters for action latency/errors if monitoring exists. Audit log for security-relevant actions (login, permission change, data export) — append-only, no secrets.

### Internationalization

Locale from config/session/Accept-Language; message bundles per locale; date/number formatting locale-aware; UTF-8 everywhere. CLI locale from env. Test with non-ASCII + RTL strings where audience requires.
