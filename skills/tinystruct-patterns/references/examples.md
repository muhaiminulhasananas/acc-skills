# tinystruct Worked Examples

## Login with HTTP/CLI disambiguation

```java
@Action(value = "login", method = "POST")
public Builder login(String user, String password, Context ctx) {
    User u = authenticate(user, password);       // throws AuthException on failure
    Builder out = new Builder();
    out.put("user", u.getName());
    if (ctx.isHttp()) {                            // exact API per version
        Session s = ctx.getSession(true);
        s.setAttribute("userId", u.getId());
        out.put("session", "established");
    } else {
        out.put("token", issueCliToken(u));        // CLI prints token for scripts
    }
    return out;
}
```

Shared authentication, explicit transport branch, session cookie flags handled by server config, CLI token scoped/expiring.

## SSE progress endpoint

```java
@Action("import/progress")
public void progress(Context ctx) throws Exception {
    ctx.setContentType("text/event-stream");
    ctx.setHeader("Cache-Control", "no-cache");
    try (var out = ctx.getWriter()) {
        for (int pct = 0; pct <= 100; pct += 10) {
            Builder e = new Builder(); e.put("percent", pct);
            out.write("data: " + e + "\n\n"); out.flush();
            Thread.sleep(500); // real code: driven by job state, heartbeat on idle
        }
        out.write("event: done\ndata: {}\n\n"); out.flush();
    } catch (IOException disconnected) {
        // client went away: deregister listener, stop work if sole consumer
    }
}
```

## File upload action

```java
@Action(value = "files/upload", method = "POST")
public Builder upload(Context ctx) {
    UploadedFile f = ctx.getUploadedFile("file");       // API per version
    validate(f, maxBytes = 10_000_000, allowed = Set.of("pdf","png","jpg"));
    String stored = storage.save(f.getStream(), generatedName(f));
    Builder out = new Builder();
    out.put("id", stored); out.put("originalName", f.getOriginalName());
    return out;
}
```

Validation: size, extension + magic bytes, generated storage name outside static root, metadata persisted, download via authorized action.

## Database CRUD with pagination

```java
@Action("users/list")
public Builder list(int page, int pageSize) {
    pageSize = Math.min(Math.max(pageSize, 1), 100);
    Builders items = new Builders();
    for (User u : User.page(page, pageSize)) items.add(u.toBuilder());
    Builder out = new Builder();
    out.put("items", items); out.put("total", User.count());
    out.put("page", page); out.put("pageSize", pageSize);
    return out;
}
```

## Outbound HTTP call

```java
Builder payload = new Builder(); payload.put("event", "order.created"); payload.put("id", orderId);
Builder resp = http.postJson(webhookUrl, payload)
                   .header("Authorization", "Bearer " + secretFromEnv)
                   .timeout(5000)
                   .execute();   // check status, map errors, retry only if idempotent
```

## MCP tool exposure

```java
@Action("tools/search-notes")   // exposed as MCP tool with description/schema per version
public Builders searchNotes(String query) { /* validate query, return matches */ }
```

Distinct names, no overloads, descriptions state when to use, same validation as web input.

## Health and readiness

```java
@Action("health") public Builder health() {
    Builder b = new Builder(); b.put("status", "ok"); return b;
}
@Action("ready") public Builder ready() {
    Builder b = new Builder();
    b.put("db", databasePing() ? "ok" : "down");
    return b;  // map down -> 503 in error/status handling
}
```

## Error handling pattern

Central mapping: validation → 400 `{error, code:"validation"}`, auth → 401/403, not found → 404, conflict → 409, unexpected → 500 generic + server log with stack. CLI: same JSON to stderr/stdout convention + non-zero exit. Never stack traces to clients.

## Configuration per environment

`application.properties` base + env overrides for port, DB URL, static dirs, session repository; secrets from environment. Dev: autocreate on, console logging, in-memory sessions. Prod: autocreate off, file logging rotation, Redis sessions if clustered, reverse proxy TLS, static cache headers.
