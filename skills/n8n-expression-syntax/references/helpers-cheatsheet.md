# Helpers Cheatsheet — n8n Expression Syntax

n8n adds methods to values inside `{{ }}`. **They exist only in expressions, not in Code nodes** — inside Code use plain JavaScript (and `toFormat()` instead of `format()`). They see only the current item's values: jobs across items (dedupe items, group and total, join two lists) belong in a node.

## Helper functions

| Need | Expression | Note |
|---|---|---|
| One field from every object | `{{ $json.items.pluck('name') }}` | several names → one array per object |
| Sum / average / min / max | `{{ $json.prices.sum() }}` | throws on non-numbers, numeric strings included — map with `Number` first: `{{ $json.items.pluck('price').map(Number).sum() }}` |
| Dedupe an array | `{{ $json.rows.unique('email') }}` | each argument is one field name; none → compares whole values (`removeDuplicates` is an alias) |
| Default for an empty value | `{{ $ifEmpty($json.name, 'there') }}` | empty = undefined, null, `''`, `[]`, `{}`; exactly two arguments |
| Email or domain in text | `{{ $json.text.extractEmail() }}`, `.extractDomain()` | `undefined` when nothing matches |
| Hash a string | `{{ $json.email.hash('sha256') }}` | md5 by default; HMAC needs the Crypto node |
| Days between dates | `{{ $now.diffTo($json.created_at, 'days') }}` | receiver minus argument: positive when the argument is earlier |
| String to date | `{{ $json.created_at.toDateTime().format('yyyy-MM-dd') }}` | then `.diffTo()`, `.plus(7, 'days')`, `.extract('month')` |
| Split an array into batches | `{{ $json.ids.chunk(100) }}` | for bulk API bodies |
| Drop empty values | `{{ $json.tags.compact() }}`, `{{ $json.compact() }}` | arrays and objects |

## Guard rules

- A helper called on `null` or `undefined` throws: guard with `?.` (`{{ $json.email?.extractDomain() }}`) or `$ifEmpty()`.
- A helper that throws (bad unit, wrong argument count, a missing value) fails the node; a plain JavaScript error inside `{{ }}` returns `null` silently. Test with real items either way.
- `diffTo` takes a DateTime, a JS Date or an ISO string, and an optional unit (default `days`) or a list of units (then it returns an object). `$json.created_at.toDateTime().diffToNow('days')` is **negative** for past dates.

## Plain methods available inside `{{ }}`

**String:** `.toLowerCase()`, `.toUpperCase()`, `.trim()`, `.replace()`, `.substring()`, `.split()`, `.includes()`

**Array:** `.length`, `.map()`, `.filter()`, `.find()`, `.join()`, `.slice()`

**DateTime (Luxon):** `.toFormat()`, `.toISO()`, `.toLocal()`, `.plus()`, `.minus()`, `.set()`

**Number:** `.toFixed()`, `.toString()`, math `+`, `-`, `*`, `/`, `%`

**JSON query:** `$jmespath(object, "query")` — see the main SKILL.md for the quoting rules.

## JMESPath quick reference

| Piece | Example |
|---|---|
| Filter | customers[?country=='PL' && revenue > `100000`].name |
| Length / sum | `length(items)`, `sum(prices)` |
| Max / sort | `max_by(arr, &field)`, `sort_by(arr, &field)` |
| Reverse / contains / starts with | `reverse(arr)`, `contains(arr, 'x')`, `starts_with(name, 'A')` |
| Keys / convert | `keys(obj)`, `to_number(str)` |
| Projection / flatten / pipe | `[*]`, `[]`, `\| [0]` |
| Reshape | `{name: name, email: contact.email}` |
| Results | missing path → `null`; no match → `[]`; `sum()` over empty → `0` |
