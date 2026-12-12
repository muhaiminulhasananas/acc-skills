# tinystruct Data Handling (JSON)

## Builder and Builders

`org.tinystruct.data.component.Builder` = JSON object; `Builders` = JSON array. Zero-dependency, built for the framework's action return values and request parsing.

```java
Builder user = new Builder();
user.put("id", 42);
user.put("name", "Ana");
user.put("roles", new Builders().add("admin").add("editor"));
user.put("active", true);
String json = user.toString();
// {"id":42,"name":"Ana","roles":["admin","editor"],"active":true}

Builders users = new Builders();
users.add(user);
```

**Always `Builders`, never `List<Builder>`** — generic erasure makes `List<Builder>` misbehave at runtime (serialization/binding surprises that look like framework bugs). This is the single most repeated tinystruct data mistake.

## Reading and parsing

```java
Builder input = new Builder(requestBody);   // parse JSON text (verify ctor/factory in your version)
String name = input.get("name");            // typed getters where available
int age = input.getInt("age");              // check presence/type first for untrusted input
Builders roles = input.getBuilders("roles");
```

Defensive reading for untrusted input: check key presence, null, and type before casting; malformed JSON → 400-style error, not exception leak. Numbers: JSON numbers may arrive as Integer/Long/Double — convert explicitly, watch precision for large IDs (use strings for 64-bit+ identifiers in APIs). Nested structures: `getBuilder(key)` for objects, `getBuilders(key)` for arrays; iterate Builders with index/iterator per version API.

## Building responses

Consistent envelopes for APIs: success payload directly or `{data: ...}`; errors `{error, code}`. Pagination shape: `{items: Builders, total, page, pageSize}`. Dates as ISO-8601 strings. Omit nulls or include explicit nulls — pick one convention. Builder key order: don't depend on it for correctness; tests compare parsed structures, not raw strings.

## Conversion patterns

POJO → Builder: explicit mapping method per entity (control what's exposed — never serialize password hashes/internal fields by reflection accident). Builder → POJO: explicit parsing with validation. Database rows → Builders via data layer (see database.md). File/stream JSON: parse incrementally where payloads are large; don't load unbounded request bodies into memory — enforce size limits at server/action level.

## Validation

Validate after parsing, before business logic: required fields, types, ranges, string lengths, enum membership, nested structure. Collect all validation errors into one response where feasible (better API UX than first-error-only). Validation code shared between CLI and HTTP paths since actions are shared.

## Pitfalls

`List<Builder>` instead of `Builders` · unchecked casts on untrusted JSON · large IDs as JSON numbers losing precision · exposing internal fields via blanket serialization · depending on key order · unbounded payload parsing · inconsistent error shapes between actions.
