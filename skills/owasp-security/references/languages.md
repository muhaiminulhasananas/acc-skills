# Language-Specific Security Quirks

> The examples below are starting points, not an exhaustive list. When
> reviewing code, think like a senior security researcher: consider the
> language's memory model, type system, standard library pitfalls,
> ecosystem-specific attack vectors, and historical CVE patterns. Go deeper
> for the specific language under review.

the user's stacks come first — TypeScript/JavaScript (ShopExample web on Vercel +
Supabase), Kotlin (ExampleApp Android), Python, and SQL. The remaining
languages are covered in a compact table at the end.

---

## JavaScript / TypeScript — ShopExample web

**Main risks:** prototype pollution, XSS, eval injection.

```javascript
// UNSAFE: prototype pollution — the vector is RECURSIVE merge, not a shallow copy.
// Payload {"__proto__": {"isAdmin": true}} reaches Object.prototype for every object.
deepMerge(config, JSON.parse(body))  // hand-rolled recursive merges; also lodash.merge / _.set
                                     // on old Lodash (CVE-2018-3721, CVE-2018-16487, CVE-2020-8203).
                                     // Current 4.17.x+ filters __proto__ and constructor.prototype:
// SAFE: skip the dangerous keys at every depth (stripping only the top level
// misses {"a": {"__proto__": ...}}), or validate against a schema before merging
const BLOCKED = new Set(["__proto__", "constructor", "prototype"]);
function safeMerge(target, src) {
  for (const k of Object.keys(src)) {
    if (BLOCKED.has(k)) continue;
    const v = src[k];
    if (v && typeof v === "object" && !Array.isArray(v)) {
      const cur = Object.hasOwn(target, k) ? target[k] : undefined;
      if (!cur || typeof cur !== "object" || Array.isArray(cur)) target[k] = {};
      safeMerge(target[k], v);
    } else {
      target[k] = v;
    }
  }
  return target;
}

// UNSAFE: eval injection (and its aliases)
eval(userCode); new Function(userCode); setTimeout(userCode, 0);
// SAFE: never build executable code from user input
```

**Watch for:** `eval()`, `new Function()`, string arguments to
`setTimeout`/`setInterval`, `innerHTML`, `outerHTML`,
`insertAdjacentHTML`, `document.write()`, `dangerouslySetInnerHTML`,
`location`/`href` assignment from user input, `__proto__` and
`constructor.prototype`, `postMessage` handlers without an `origin` check.

**Next.js / Supabase notes for ShopExample:**
- Supabase Row Level Security must be ON for every table that holds user
  data — a missing RLS policy means any authenticated user can read the
  table through the client library. Verify each policy against the current
  user's id (`auth.uid() = owner_id`), not only "is authenticated".
- Never put the Supabase service-role key in client-side code or in a
  Vercel public env var. It bypasses RLS entirely. Keep it server-side only.
- Next.js API routes need their own auth check — a route without one is
  public. Check `middleware.ts` / `proxy.ts` first; enforcement is often
  centralized there.
- Stripe webhooks must verify the signature (`stripe.webhooks.constructEvent`
  with the raw body and the webhook secret). A handler that parses the JSON
  body first and never checks the signature accepts forged payment events.
- Prices, quantities, and roles are decided server-side, never taken from
  the client request.

---

## Kotlin — ExampleApp Android

**Main risks:** null safety bypass through Java interop, reflection,
serialization, insecure storage.

```kotlin
// UNSAFE: platform type from Java — NPE when null
val len = javaString.length
// SAFE: explicit null check
val len = javaString?.length ?: 0

// UNSAFE: reflection on user input
clazz.getDeclaredMethod(userInput)
// SAFE: allowlist methods
```

**Watch for:** Java interop nulls (`!` operator), reflection, serialization,
platform types.

**Android notes for ExampleApp:**
- Never store a PIN, token, or secret in `SharedPreferences` in plaintext.
  Use EncryptedSharedPreferences or the Android Keystore.
- The partner PIN must never be readable by the user it is meant to
  restrain: the partner sets it through an approval form, and the app must
  not store it on the device in plaintext or show it in any screen, log,
  or backup.
- Firestore rules must check ownership (`request.auth.uid == userId`), not
  only `request.auth != null` — the second form lets any signed-in user
  read any other user's data.
- Exported components (`android:exported="true"`) are reachable by other
  apps. Keep every component unexported unless another app genuinely needs it.
- WebView: disable JavaScript unless the page needs it, never enable
  `setAllowFileAccess` or `setAllowUniversalAccessFromFileURLs` on a WebView
  that loads untrusted content, and never expose a JavaScript interface to
  untrusted pages.
- Deep links and intent extras are attacker-controlled input: validate them
  the same way as a request parameter.

---

## Python

**Main risks:** pickle deserialization, format string injection, SQL/shell injection.

```python
# UNSAFE: pickle RCE
pickle.loads(user_data)
# SAFE: JSON or a validated source
json.loads(user_data)

# UNSAFE: SQL injection via string interpolation
query = "SELECT * FROM users WHERE name = '%s'" % user_input
# SAFE: parameterized
cursor.execute("SELECT * FROM users WHERE name = %s", (user_input,))

# UNSAFE: format string injection — user controls the TEMPLATE, not the argument.
# "{u.__class__.__init__.__globals__[SECRET]}" walks attributes and leaks module globals.
user_template.format(u=user)
# SAFE: template is a literal, user data is an argument
"Hello {name}".format(name=user_input)
```

**Watch for:** `pickle`, `yaml.load` without `SafeLoader`, `eval()`,
`exec()`, `os.system()`, `subprocess` with `shell=True`, user-controlled
format templates, `jinja2.Template(user_input)` (SSTI), `__import__`.

---

## SQL (all dialects)

**Main risks:** injection, privilege escalation, data exfiltration.

```sql
-- UNSAFE: string concatenation
"SELECT * FROM users WHERE id = " + userId

-- SAFE: parameterized query (language-specific)
-- Use prepared statements in every case
```

**Watch for:** dynamic SQL, `EXECUTE IMMEDIATE`, stored procedures with
dynamic queries, privilege grants. In Supabase/Postgres, prefer RLS
policies plus parameterized queries over building SQL strings in
application code.

---

## Other languages — compact watch list

| Language | Main risks | Watch for |
|---|---|---|
| Java | Deserialization RCE, XXE, JNDI injection | `ObjectInputStream`, `Runtime.exec()`, XML parsers without XXE protection, JNDI lookups |
| C# | Deserialization, SQL injection, path traversal | `BinaryFormatter`, `JavaScriptSerializer`, `TypeNameHandling.All`, raw SQL strings |
| PHP | Type juggling, file inclusion, object injection | `==` vs `===`, `include`/`require` with user input, `unserialize()`, `preg_replace` with `/e`, `extract()` |
| Go | Race conditions, template injection, slice bounds | Goroutine data races, `template.HTML()`, `text/template` rendering HTML, `unsafe` package, unchecked slice access |
| Ruby | Mass assignment, YAML deserialization, regex DoS | `YAML.unsafe_load`, `YAML.load` on Psych < 4 (Ruby < 3.1), `Marshal.load`, `eval`, `send` with user input |
| Rust | Unsafe blocks, FFI boundary issues, integer overflow in release | `unsafe` blocks, FFI calls, integer overflow in release builds, `.unwrap()` on untrusted input |
| Swift | Force unwrapping crashes, Objective-C interop | Force unwrap (`!`), `try!`, ObjC bridging, `NSSecureCoding` misuse |
| C / C++ | Buffer overflow, use-after-free, format string | `strcpy`, `strncpy` (no null terminator when src >= n), `sprintf`, `gets`, `alloca` with user size, integer overflow in size calculations before `malloc` |
| Scala | XML external entities, serialization | `XML.loadString` on user input, `Serializable`, Java interop issues |
| R | Code injection, file path manipulation | `eval()`, `parse()`, `source()`, `system()`, file path manipulation |
| Perl | Regex injection, open() injection, taint mode bypass | Two-arg `open()`, regex from user input, backticks, `eval`, disabled taint mode |
| Shell (Bash) | Command injection, word splitting, globbing | Unquoted variables, `eval`, backticks, `$(...)` with user input, missing `set -euo pipefail` |
| Lua | Sandbox escape, loadstring injection | `loadstring`, `loadfile`, `dofile`, `os.execute`, `io` library, debug library |
| Elixir | Atom exhaustion, code injection, ETS access | `String.to_atom` on user input, `Code.eval_string`, `:erlang.binary_to_term`, ETS public tables |
| Dart / Flutter | Platform channel injection, insecure storage | Storing secrets in SharedPreferences (use `flutter_secure_storage`), platform channel data, `dart:mirrors` |
| PowerShell | Command injection, execution policy bypass | `Invoke-Expression` with user data, `& $userVar`, `Start-Process` with user args, `-ExecutionPolicy Bypass` |
