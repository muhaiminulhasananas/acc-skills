# tinystruct Architecture and Configuration

## When to choose tinystruct

A lightweight Java framework treating CLI and HTTP as equal citizens: microservices, CLI utilities, and data-driven applications with a small footprint and zero-dependency JSON. Choose it when one codebase must serve terminal and web, startup/footprint matter, and you prefer explicit code over annotation-heavy magic. Reconsider when you need a large ecosystem of integrations (Spring-style) or a full ORM.

## Core architecture

- **ActionRegistry (singleton):** central registry mapping action paths to application methods. Applications register on `init()`; the dispatcher and HTTP server both dispatch through the registry. Singleton implications: registration is global, tests must manage state, classloading/import order matters.
- **Application:** base class; subclass per functional area, override `init()` to configure (template requirements, registration), annotate methods with `@Action`.
- **Context:** request-scoped state carrier — CLI flags (`--key value` stored under `"--key"`), HTTP parameters, session references, attributes passed between actions.
- **Dispatcher (`bin/dispatcher`, `bin/dispatcher.cmd`):** launcher that imports application classes (`--import`, one class per flag; or `default.import.applications` in properties), runs CLI actions, starts the HTTP server, and lists available actions. Generate these scripts if a project lacks them — they are the intended entry point, not `java -cp …` improvisation.
- **HTTP server:** built-in; serves actions over HTTP, static files from configured dirs, sessions, SSE, uploads.
- **Data layer:** `Builder`/`Builders` JSON; `AbstractData` POJO persistence.

## Request flow

CLI: dispatcher imports classes → registry resolves action path → arguments bound to method parameters + Context → return value printed. HTTP: server receives request → path matched to action → parameters/session bound → return value rendered (string/JSON/template) with status/headers from context. Same method, two transports; branch explicitly inside the action when behavior must differ (e.g. session cookie vs printed token).

## Configuration (`application.properties`)

```properties
# Applications imported by default
default.import.applications=com.example.MyService

# Database
database.url=jdbc:...
database.user=...
# database.autocreate=true        # dev only: create tables from mappings

# HTTP server
server.port=8080
server.static.dirs=static,public  # only these dirs are web-served; never project root

# Locale
# language=... / country=...      # per project convention

# Sessions (clustered)
# default.session.repository=org.tinystruct.http.RedisSessionRepository
# redis.host=127.0.0.1
# redis.port=6379

# Logging handlers
# handlers=java.util.logging.ConsoleHandler, java.util.logging.FileHandler
# java.util.logging.FileHandler.pattern=logs/app-%g.log
# java.util.logging.FileHandler.limit=10485760
# java.util.logging.FileHandler.count=5
```

Verify exact property names against the project's tinystruct version — keys evolve. Secrets (DB passwords, API keys) come from environment/secret files, not committed properties; properties hold references/defaults for non-secret config. Environment differences (dev/prod) via separate properties files or env overrides, never code branches.

## Logging

`java.util.logging` handlers configured in properties: console by default; add rotating `FileHandler` in production with deliberate pattern/limit/count. Log at action boundaries (action name, duration, outcome) without logging secrets or full payloads. Programmatic handler setup where properties aren't enough — keep it in one bootstrap place.

## Templates and views

Applications can require templates (server-rendered views) or run template-free (API/CLI JSON). `setTemplateRequired(false)` for API-style apps. Keep view logic out of actions: action prepares data (Builder/model), template renders. Escape output in templates — user content in HTML is XSS until escaped.

## MCP integration

Applications/actions can be exposed as MCP tools. Distinct tool names (avoid overload ambiguity), descriptions stating when to use each tool, input schemas matching action parameters. Tool-exposed actions inherit the same validation as CLI/HTTP — never trust tool-call arguments more than web input.

## Deployment shapes

Single jar + dispatcher scripts; HTTP server behind a reverse proxy (TLS termination, static caching) in production; CLI actions for admin/cron tasks against the same codebase and config. Clustered HTTP: Redis sessions + stateless actions; sticky sessions only as a fallback. Health action (`@Action("health")` returning status JSON) for load balancers — cheap, no DB dependency for liveness; readiness variant may check DB.

## Pitfalls

Missing `--import` (action "not found") · comma-separated `--import` list (ClassNotFound) · static dir = project root (source/config leak) · autocreate on in prod · secrets in properties in git · singleton registry state leaking between tests · transport branching implicit instead of explicit.

## Scaling and operations

Stateless actions scale horizontally behind load balancer; sessions in Redis; static assets via CDN/reverse proxy; DB connection budget per instance. Graceful shutdown: stop accepting, drain in-flight, close pool. Health vs readiness endpoints distinct. Config per environment via properties + env secrets; immutable artifacts (same jar dev→prod). Logging: structured, correlation IDs, rotation; metrics: action latency/error counters exported to monitoring. Backup/restore for DB + uploaded files; disaster recovery tested, not assumed.

## Security architecture

TLS at reverse proxy or server; security headers; CSRF protection for cookie-authenticated mutations; CORS allowlist for API consumers; rate limiting on auth/public actions; input validation + output escaping; SQL parameterization; upload validation; secrets in env/secret manager; dependency updates (framework + JDBC driver + libraries) on cadence with tests. Admin actions authenticated + authorized + audited, never merely unlinked.

## Project layout

```text
project/
  bin/dispatcher, bin/dispatcher.cmd
  src/main/java/com/example/   # Applications, entities, helpers
  src/test/java/               # JUnit tests
  static/                      # web-served assets only
  templates/                   # views if used
  application.properties
  db/migrations/               # numbered SQL
```

Build tool (Maven/Gradle) manages dependencies/classpath for dispatcher; Java version pinned and documented.
