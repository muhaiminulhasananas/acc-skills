# tinystruct System Usage: Context, Sessions, SSE, Uploads, Networking

## Context and CLI arguments

`Context` carries request-scoped state: CLI flags (`--key value` → stored under `"--key"`), HTTP parameters, headers, session, and attributes shared between actions/helpers during one request. Access patterns per version (passed parameter or framework accessor). Rules: context is per-request — never store it in static/singleton fields (thread-safety + cross-request leakage); clear sensitive values after use; CLI and HTTP populate it differently, so code reading context must handle both shapes.

```java
String verbose = context.get("--verbose");   // CLI flag form
String id = context.get("id");               // HTTP/query parameter form
```

## Sessions

HTTP sessions via framework session support; in-memory default for single node. Clustered: Redis session repository (`default.session.repository=org.tinystruct.http.RedisSessionRepository`, `redis.host`, `redis.port`) so any node serves any session. Session hygiene: regenerate ID on login (fixation), expire idle sessions, cookie flags (HttpOnly, Secure behind TLS, SameSite), store minimal data (user id + roles, not whole object graphs). CLI actions have no session — auth there is flags/env credentials or local trust, decided explicitly.

## Server-Sent Events (SSE)

For one-way server push (progress, notifications, live logs): action opens event stream, writes events as they occur.

```java
@Action("jobs/progress")
public void progress(Context ctx) {
    // set text/event-stream headers via context/response
    // loop: write "data: {json}\n\n", flush; heartbeat comments periodically
    // stop on completion or client disconnect (write failure)
}
```

Discipline: heartbeat to keep proxies from killing idle streams; handle disconnects (broken pipe = cleanup, deregister listeners); bound stream lifetime; auth checked before streaming starts; event payloads are Builders serialized to JSON. Prefer SSE over polling for one-way; WebSockets only when client must push too.

## File uploads

Multipart upload handling via framework: access uploaded file parts (name, content type, stream/bytes, size). Validation server-side: size limit, extension + content-type allowlist (verify magic bytes for sensitive types), virus scanning where required. Storage: generated filenames outside static root, metadata (original name, owner, size) in DB; download via action with authorization check, never direct static path guessing. Cleanup orphaned uploads. CLI equivalent: file path argument — validate existence/readability, same processing pipeline after intake.

## Outbound HTTP networking

Framework HTTP client helpers for calling other services: GET/POST, headers, JSON bodies (Builder), timeouts. Always set connect/read timeouts — a hung downstream hangs your action/thread. Retry only idempotent calls with backoff; circuit-break repeated failures in long-lived services. TLS verification on; credentials via headers from secret config, never logged. Response handling: status checks, parse Builder, error mapping to your API error shape.

## Static files

Served only from `server.static.dirs` (default `static`; comma/semicolon-separated list). Real public directories, no symlinked root components, never working directory or ancestors. Cache headers for fingerprinted assets; HTML no-cache. Anything not meant public (uploads, config, templates source) lives outside static dirs.

## Scheduling and background work

Cron-style jobs: CLI actions invoked by system cron/systemd timers (simple, observable) or in-process scheduling if version supports. Idempotent job design (safe re-run), locking to prevent overlap, logging start/finish/outcome. Long work from HTTP actions: enqueue + return job id + SSE/poll progress, don't hold request threads.

## Pitfalls

Context in static fields · session fixation / missing cookie flags · SSE without heartbeat/disconnect cleanup · uploads trusted by filename/content-type · no outbound timeouts · static dir exposing project root · non-idempotent cron jobs overlapping.

## Templates, static assets, and downloads in depth

Template rendering: model data as Builder/maps, escape by default, layouts/partials for shared chrome, no business logic in templates beyond presentation conditionals. Static assets fingerprinted or cache-busted on deploy; long cache headers only for fingerprinted files. Downloads: streaming responses, content-disposition sanitized, range requests for media, authorization per download.

## WebSocket and realtime choices

SSE for server→client; polling for simple/low-frequency; WebSocket (framework or external) only for bidirectional low-latency. Each realtime channel needs auth, heartbeat, reconnect/backoff on client, and load awareness (open connections per node, Redis pub/sub fan-out when clustered).

## CLI design discipline

Actions as commands: `--help` discoverable, consistent flag naming, exit codes meaningful (0 success, non-zero classes for usage/validation/runtime), machine-readable output option (`--json`) for scripting, human output default, no interactive prompts in automation paths (flags for confirmation `--yes` with care on destructive ops). Admin CLI actions audited like web admin.

## Error pages and API consistency

HTML error pages for browsers, JSON errors for API/CLI, same underlying error codes. 404 handling for unknown actions/paths without leaking registered action list to unauthenticated users in production. Maintenance mode action/flag for deploys.

## Dependency and version management

Framework, JDBC driver, Redis client, logging, test libraries pinned in build file; upgrades in dedicated PRs with dual-mode test suite run; changelog review for property/annotation changes. Java LTS version pinned; dispatcher scripts check/report Java version mismatch clearly.
