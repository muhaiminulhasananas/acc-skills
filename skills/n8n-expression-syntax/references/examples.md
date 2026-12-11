# Examples — n8n Expression Syntax

Ten worked examples adapted from the GitHub original's `EXAMPLES.md`. Where the original used generic names, the example is re-grounded in the user's world — a ShopExample order webhook, a Stripe payment lookup — so the expressions match data shapes he actually works with. All values are placeholders; no real keys, emails, or customer data.

## Example 1: ShopExample order webhook → Slack

**Workflow:** Webhook → Slack. A customer places a ShopExample order; the shop's form POSTs to the webhook.

**Webhook POST body:**
```json
{
  "order_id": "FAST-1042",
  "customer_name": "Rahim Uddin",
  "phone": "+880 1XXX-XXXXXX",
  "items": ["Panjabi", "Sneakers"],
  "total": 2450,
  "area": "example-city"
}
```

**Webhook node output** (note the `.body` wrapper):
```json
{
  "headers": {"content-type": "application/json"},
  "params": {},
  "query": {},
  "body": {
    "order_id": "FAST-1042",
    "customer_name": "Rahim Uddin",
    "phone": "+880 1XXX-XXXXXX",
    "items": ["Panjabi", "Sneakers"],
    "total": 2450,
    "area": "example-city"
  }
}
```

**In the Slack node (text field):**
```
New ShopExample order! 🛵

Order: {{$json.body.order_id}}
Customer: {{$json.body.customer_name}}
Items: {{$json.body.items.join(', ')}}
Total: ৳{{$json.body.total}}
Area: {{$json.body.area}}
```

**Output:**
```
New ShopExample order! 🛵

Order: FAST-1042
Customer: Rahim Uddin
Items: Panjabi, Sneakers
Total: ৳2450
Area: example-city
```

## Example 2: HTTP API → database (Stripe payment lookup)

**Workflow:** Schedule → HTTP Request → Postgres. Fetch a Stripe payment and record it.

**HTTP Request returns:**
```json
{
  "data": {
    "payments": [
      {"id": "pi_XXXX", "amount": 2450, "currency": "bdt", "status": "succeeded"}
    ]
  }
}
```

**In the Postgres node** — prefer the node's parameterised query fields over string-building SQL; if the node only takes raw SQL, quote string values and never interpolate untrusted input:
```sql
INSERT INTO payments (payment_id, amount, currency, status, synced_at)
VALUES (
  '{{$json.data.payments[0].id}}',
  {{$json.data.payments[0].amount}},
  '{{$json.data.payments[0].currency}}',
  '{{$json.data.payments[0].status}}',
  '{{$now.toFormat('yyyy-MM-dd HH:mm:ss')}}'
)
```

## Example 3: Multi-node data flow (order → lookup → email)

**Workflow:** Webhook → HTTP Request → Email.

**1. Webhook receives:** `{ "body": { "order_id": "FAST-1042" } }`

**2. HTTP Request — URL field:**
```
https://api.example.com/orders/{{$json.body.order_id}}
```
**Returns:**
```json
{ "order": { "id": "FAST-1042", "customer": "Rahim Uddin", "total": 2450, "items": ["Panjabi", "Sneakers"] } }
```

**3. Email — subject:**
```
Order {{$node["Webhook"].json.body.order_id}} Confirmed
```
**Body:**
```
Dear {{$node["HTTP Request"].json.order.customer}},

Your order {{$node["Webhook"].json.body.order_id}} has been confirmed!

Total: ৳{{$node["HTTP Request"].json.order.total}}
Items: {{$node["HTTP Request"].json.order.items.join(', ')}}

Thank you for shopping with ShopExample!
```

## Example 4: Date formatting

Current time: 2025-10-20 14:30:45.

| Expression | Output |
|---|---|
| `{{$now.toISO()}}` | `2025-10-20T14:30:45.000Z` |
| `{{$now.toFormat('yyyy-MM-dd')}}` | `2025-10-20` |
| `{{$now.toFormat('HH:mm:ss')}}` | `14:30:45` |
| `{{$now.toFormat('MMMM dd, yyyy')}}` | `October 20, 2025` |
| `{{$now.plus({days: 7}).toFormat('yyyy-MM-dd')}}` | `2025-10-27` |
| `{{$now.minus({hours: 24}).toFormat('yyyy-MM-dd HH:mm')}}` | `2025-10-19 14:30` |

## Example 5: Array operations

**Data:**
```json
{ "users": [
  {"name": "Alice", "email": "alice@example.com"},
  {"name": "Bob", "email": "bob@example.com"},
  {"name": "Charlie", "email": "charlie@example.com"}
]}
```

| Expression | Output |
|---|---|
| `{{$json.users[0].name}}` | `Alice` |
| `{{$json.users[$json.users.length - 1].name}}` | `Charlie` |
| `{{$json.users.map(u => u.email).join(', ')}}` | `alice@example.com, bob@example.com, charlie@example.com` |
| `{{$json.users.length}}` | `3` |

## Example 6: Conditional logic

**Data:** `{ "order": { "status": "completed", "total": 150 } }`

| Expression | Output |
|---|---|
| `{{$json.order.status === 'completed' ? 'Order Complete ✓' : 'Pending...'}}` | `Order Complete ✓` |
| `{{$json.order.notes \|\| 'No notes provided'}}` | `No notes provided` |
| `{{$json.order.total > 100 ? 'Premium Customer' : 'Standard Customer'}}` | `Premium Customer` |

## Example 7: String manipulation

**Data:** `{ "user": { "email": "JOHN@EXAMPLE.COM", "message": "  Hello World  " } }`

| Expression | Output |
|---|---|
| `{{$json.user.email.toLowerCase()}}` | `john@example.com` |
| `{{$json.user.message.toUpperCase()}}` | `  HELLO WORLD  ` |
| `{{$json.user.message.trim()}}` | `Hello World` |
| `{{$json.user.email.substring(0, 4)}}` | `JOHN` |
| `{{$json.user.message.replace('World', 'n8n')}}` | `  Hello n8n  ` |

## Example 8: Fields with spaces

**Data:**
```json
{ "user data": { "first name": "Jane", "last name": "Doe", "phone number": "+1234567890" } }
```

| Expression | Output |
|---|---|
| `{{$json['user data']['first name']}}` | `Jane` |
| `{{$json['user data']['first name']}} {{$json['user data']['last name']}}` | `Jane Doe` |
| `Contact: {{$json['user data']['phone number']}}` | `Contact: +1234567890` |

## Example 9: Code node (direct access)

Same transform as an expression, shown in Code-node form. In a real workflow this is one Edit Fields field — `{{ $json.body.items.map(item => item.toUpperCase()) }}` — no Code node needed.

**Input (from Webhook node):** `{ "body": { "items": ["apple", "banana", "cherry"] } }`

**Code (JavaScript — no `{{ }}`):**
```javascript
// ✅ Direct access (no {{ }})
const items = $json.body.items;
const uppercased = items.map(item => item.toUpperCase());

return [{
  json: {
    original: items,
    transformed: uppercased,
    count: items.length
  }
}];
```

**Output:** `{ "original": ["apple", "banana", "cherry"], "transformed": ["APPLE", "BANANA", "CHERRY"], "count": 3 }`

## Example 10: Environment variables

Setup: environment variable `API_KEY` set on the n8n instance (placeholder value here — never a real key).

**In an HTTP Request header:**
```
Authorization: Bearer {{$env.API_KEY}}
```
**In a URL:**
```
https://api.example.com/data?key={{$env.API_KEY}}
```

If `$env` errors, the instance likely has `N8N_BLOCK_ENV_ACCESS_IN_NODE` enabled — use the n8n credential system instead of expressions for secrets.

## Summary

1. Webhook data is under `.body`.
2. Use `{{ }}` for expressions (except Code nodes).
3. Reference other nodes with `$node["Node Name"].json` — or `$('Node Name').item.json` after branches.
4. Use brackets for field names with spaces.
5. Node names are case-sensitive.
