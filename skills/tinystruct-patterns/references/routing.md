# tinystruct @Action Routing

## Defining actions

```java
public class UserService extends Application {
    @Override public void init() { setTemplateRequired(false); }

    @Action("users/list")
    public Builders list() { /* ... */ }

    @Action("users/get")
    public Builder get(String id) { /* ... */ }

    @Action(value = "users/create", method = "POST")  // restrict HTTP method for mutations
    public Builder create(String name, String email) { /* ... */ }
}
```

Verify annotation attributes against your tinystruct version. Path naming: lowercase, slash-separated, stable — paths are API surface for both CLI (`bin/dispatcher users/list`) and HTTP (`GET /users/list`). Renaming a path breaks both transports and any scripts/bookmarks; treat like an API change.

## Parameter binding

Method parameters bind from CLI flags/positional args and HTTP query/form parameters by name/type. Supported conversions (strings, numbers, booleans) happen in the framework; complex input arrives as JSON parsed into `Builder`. Validate everything: binding success ≠ validity (ranges, formats, authorization). Missing required parameters and type mismatches should produce clear errors (CLI: message + non-zero exit; HTTP: 400 with JSON error), not stack traces.

## Context access

Actions needing more than parameters (headers, session, CLI flags, request metadata) take/access `Context`. CLI flags appear as `"--flag"` keys. Transport detection: inspect context/request type explicitly when behavior differs:

```java
@Action("login")
public Builder login(String user, String pass) {
    Builder result = authenticate(user, pass);
    if (isHttpRequest()) { /* set session cookie via context */ }
    return result;  // CLI prints token JSON
}
```

One action, explicit branch, shared core logic. Duplicating login into `login-cli`/`login-web` guarantees drift.

## HTTP method discipline

Reads via GET, mutations via POST/PUT/DELETE with method restriction on the annotation. State-changing GET actions get triggered by crawlers, prefetchers, and link scanners. Return status codes deliberately: 200/201 success, 400 validation, 401/403 auth, 404 missing, 409 conflict, 500 unexpected (logged, generic body).

## Return values

String (text/HTML), `Builder`/`Builders` (JSON), template views, or framework response types for redirects/downloads/streaming. Consistent error shape for APIs: `{ "error": "...", "code": "..." }` with matching HTTP status; CLI prints the same JSON and exits non-zero on failure so scripts can branch.

## Registration and discovery

Classes imported via `--import` (one per flag) or `default.import.applications`. `bin/dispatcher --help`/listing shows registered actions — first debugging step when an action 404s. Registration conflicts (two actions same path): last-registered wins or error, depending on version — avoid by naming discipline; check listing after adding applications.

## Auth and cross-cutting concerns

No magic filter chain assumed: implement auth checks in a shared base application/helper invoked at action start, or framework hooks if your version provides them. Session lookup, role checks, rate limiting, audit logging belong in that shared layer, not copy-pasted per action. Public actions (health, login) explicitly allowlisted.

## Testing routes

Invoke actions through the registry in tests (see testing.md); test both transports' binding for dual-mode actions; assert error shapes/status for invalid input; verify method restriction (GET on POST-only action rejected).

## Pitfalls

Unstable/renamed paths · mutation via GET · trusting bound parameters without validation · implicit transport branching · duplicate path registration · stack traces as error responses · auth checks forgotten on new actions (shared layer + allowlist prevents).
