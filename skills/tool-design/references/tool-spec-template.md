# Tool Spec Template (Tool Design)

Every phase of a tool-design run uses this template. A spec that does not match it is not a spec — it is a draft.

## JSON spec template

```json
{
  "name": "shop-example_order_get",
  "description": "Retrieve one ShopExample order by ID. Use when the user asks about a specific order's status, items, or delivery time, or when another step needs order details before acting. Takes order_id in ORD-###### format and an optional format flag. Returns the order object with id, status, items, and total. Errors: ORDER_NOT_FOUND, INVALID_FORMAT.",
  "triggers": [
    "user asks about a specific order's status",
    "another step needs order details before acting"
  ],
  "parameters": [
    {
      "name": "order_id",
      "type": "string",
      "description": "Order identifier assigned at checkout",
      "required": true,
      "pattern": "ORD-######",
      "example": "ORD-000123"
    },
    {
      "name": "format",
      "type": "string",
      "description": "concise returns key fields only; detailed returns the complete record",
      "required": false,
      "default": "concise",
      "enum": ["concise", "detailed"],
      "example": "concise"
    }
  ],
  "returns": {
    "type": "object",
    "description": "Order object with id, status, items, and total",
    "properties": {
      "id": "string",
      "status": "string",
      "items": "array",
      "total": "number"
    },
    "concise_mode": true,
    "file_reference_mode": false
  },
  "errors": [
    {
      "code": "ORDER_NOT_FOUND",
      "category": "not_found",
      "message": "No order with ID 'ORD-999999' exists",
      "expected": "An existing order ID in ORD-###### format",
      "example": "ORD-000123",
      "resolution": "Verify the order ID, or list recent orders to find the right one",
      "retryable": false
    },
    {
      "code": "INVALID_FORMAT",
      "category": "validation",
      "message": "Order ID '123' does not match required format",
      "expected": "Order ID must match pattern ORD-######",
      "example": "ORD-000123",
      "resolution": "Provide an order ID matching pattern ORD-######",
      "retryable": false
    }
  ],
  "safety": {
    "destructive": false,
    "idempotent": false,
    "dry_run_default": false
  }
}
```

For a destructive or money-moving tool, `safety` becomes:

```json
"safety": {"destructive": true, "idempotent": true, "dry_run_default": true}
```

and `parameters` must include:

```json
{
  "name": "idempotency_key",
  "type": "string",
  "description": "Client-generated key; repeating a call with the same key returns the original result and never repeats the effect",
  "required": true,
  "example": "refund-2026-11-16-0001"
},
{
  "name": "dry_run",
  "type": "boolean",
  "description": "true validates the call and reports what would happen without executing; false executes",
  "required": false,
  "default": true,
  "example": true
}
```

## Description template

The routing description answers four questions, in this order, in ≤ 150 words:

1. **What** — one sentence, no "helps with" / "can be used for".
2. **When** — direct triggers ("user asks about…") and indirect signals ("another step needs… before acting").
3. **Inputs** — each parameter's format, with a concrete example.
4. **Returns** — success shape, plus the error codes it can raise (codes written in full so the Errors phase can check them against its list).

## Error taxonomy

| Category | Meaning | Retryable? | Example code |
|---|---|---|---|
| `validation` | The call itself is wrong (format, type, range, missing field) | No — fix the call | `INVALID_FORMAT` |
| `not_found` | The referenced thing does not exist | No — verify the reference | `ORDER_NOT_FOUND` |
| `conflict` | The action already happened or contradicts current state | No — return the original result | `REFUND_ALREADY_PROCESSED` |
| `rate_limited` | Too many calls; wait the stated time | Yes — after `retry_after_seconds` | `RATE_LIMITED` |
| `auth` | Credentials missing, expired, or insufficient | No — re-authentication is a human step | `AUTH_EXPIRED` |
| `system` | Downstream unavailable, timeout, 5xx | Yes — once, after a short wait | `UPSTREAM_UNAVAILABLE` |

## Audit checklist (enforced by `scripts/tool_audit.py`)

| # | Check | Severity |
|---|---|---|
| 1 | Name is verb-noun | P1 |
| 2 | Name is lower `snake_case` | P1 |
| 3 | Description answers what / when / inputs / returns | P0 |
| 4 | No vague terms ("helps with", "can be used for", "stuff", "etc.") | P1 |
| 5 | Routing description ≤ 150 words | P2 |
| 6 | Triggers present, non-empty strings | P1 |
| 7 | Every parameter has type + description | P0 |
| 8 | ≤ 10 parameters | P1 |
| 9 | ≤ 5 required parameters | P2 |
| 10 | Every optional parameter has a default | P1 |
| 11 | `format` enum is `concise` \| `detailed`; no camelCase names | P2 |
| 12 | Returns documented with description + properties | P0 |
| 13 | Concise mode or file-reference mode declared | P1 |
| 14 | Every error has code, category, message, resolution, retryable | P0 |
| 15 | Error codes are `UPPER_SNAKE` and appear in the description | P1 |
| 16 | Destructive tools have `idempotency_key` + `dry_run_default=true` | P0 |

**Ship gate: score ≥ 0.80 and zero P0 failures.** A P0 failure is never waived.

## Decision rules (Consolidate)

- **Merge** when two tools are sequential steps of one workflow, or their activation scenarios are the same.
- **Keep separate** when behaviours differ fundamentally, contexts differ, or independent calls are required.
- **Split** when a tool exceeds 10 parameters / 5 required parameters, or serves different use cases behind one name.
- **Remove** when a primitive (`muse.exec` + Unix tools, or an existing connector CLI) does the job over well-documented data — unless safety must constrain the action, the data is messy, or the domain needs knowledge the model lacks. Record which reason saved a kept tool.
