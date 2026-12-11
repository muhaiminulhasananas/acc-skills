# n8n Expressions Cheat Sheet (n8n Skills)

Expressions live inside `{{ }}` in node parameters. They are evaluated per item. This sheet covers what most workflows need; for anything else, look it up in the n8n docs in the run — never invent syntax.

## Current item

| Expression | Meaning |
|---|---|
| `{{ $json.order_id }}` | The `order_id` field of the current item |
| `{{ $json.customer.phone }}` | A nested field |
| `{{ $json.items[0].name }}` | First element of an array field |
| `{{ $json.items.length }}` | How many elements an array has |

## Other nodes' data

| Expression | Meaning |
|---|---|
| `{{ $('Webhook').item.json.order_id }}` | The `order_id` from the node named `Webhook`, same item index |
| `{{ $('Google Sheets').first().json.total_taka }}` | First item of the node named `Google Sheets` |
| `{{ $('Set').all().json }}` | All items of the node named `Set` |
| `{{ $node["Webhook"].json }}` | Older syntax — avoid it, use `$('...')` |

## Common values

| Expression | Meaning |
|---|---|
| `{{ $now }}` | Current date/time (use `.toISO()` / `.format('yyyy-MM-dd')` on it) |
| `{{ $today }}` | Today at midnight |
| `{{ $workflow.name }}` | Current workflow name |
| `{{ $execution.id }}` | Current execution id (useful in error logs) |
| `{{ $input.all().length }}` | How many items entered this node |

## String, number, and logic

```js
{{ $json.first_name + ' ' + $json.last_name }}
{{ ($json.total_taka * 0.1).toFixed(0) }}          // 10% fee, no decimals
{{ $json.status === 'delivered' ? 'Done' : 'Pending' }}
{{ $json.customer_phone || 'no phone' }}           // fallback for empty values
{{ $json.notes ? $json.notes.slice(0, 100) : '' }}
```

## Dates

```js
{{ $now.format('yyyy-MM-dd HH:mm') }}
{{ DateTime.fromISO($json.created_at).toRelative() }}   // "2 hours ago"
{{ $now.plus({ days: 1 }).toISO() }}
```

## Rules that prevent most expression errors

1. **Quote node names exactly.** `$('Google Sheets')` fails if the node is named `Google Sheets1` — copy the name from the workflow, never from memory.
2. **`.item` vs `.first()`:** `.item` pairs items by index (item 3 of this node reads item 3 of the other node); `.first()` always reads item 0. Mixing them up is the most common silent bug.
3. **Empty values break expressions.** `$json.phone.slice(0, 5)` throws when `phone` is empty — guard with `|| ''` first.
4. **Test with pinned data.** Pin real sample data on the previous node (n8n: right-click → Pin), then the expression editor shows live values. Never ship an expression that was never evaluated against real data.
5. **Keep expressions short.** Anything longer than one line belongs in a Code node, where it can be read and tested.
