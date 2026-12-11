# Authenticated Request Templates (ffuf)

How to build a `req.txt` for authenticated fuzzing on the user's **own** app.
the user captures the request himself; the skill never fills in a live token,
and tokens are always shown as `<redacted>` in plans and reports.

## Capture the request (the user does this)

1. **Browser DevTools:** F12 → Network → do the logged-in action →
   right-click the request → Copy → Copy as cURL → convert to raw HTTP.
2. **Burp Suite:** intercept the request → right-click → Copy to file.
3. Save as `<run-folder>/req.txt`, replacing the value to fuzz with the
   literal `FUZZ` keyword.

## Template 1 — Bearer token API request

```http
GET /api/v1/users/FUZZ HTTP/1.1
Host: api.example.com
User-Agent: Mozilla/5.0
Authorization: Bearer <redacted>
Accept: application/json
```

```bash
ffuf --request req.txt -w wordlist.txt -ac -mc 200,201 -o results.json
```

## Template 2 — Session cookie + CSRF token (form POST)

```http
POST /api/account/update HTTP/1.1
Host: app.example.com
User-Agent: Mozilla/5.0
Cookie: session=<redacted>
X-CSRF-Token: <redacted>
Content-Type: application/x-www-form-urlencoded
Content-Length: 25

field=FUZZ&action=update
```

```bash
ffuf --request req.txt -w payloads.txt -ac -fc 403 -o results.json
```

## Template 3 — API key header

```http
GET /v2/data/FUZZ HTTP/1.1
Host: api.example.com
User-Agent: Custom-Client/1.0
X-API-Key: <redacted>
Accept: application/json
```

```bash
ffuf --request req.txt -w endpoints.txt -ac -mc 200 -o results.json
```

## Template 4 — Multiple FUZZ points (custom keywords)

```http
GET /api/v1/users/USER_ID/documents/DOC_ID HTTP/1.1
Host: api.example.com
User-Agent: Mozilla/5.0
Authorization: Bearer <redacted>
Accept: application/json
```

```bash
ffuf --request req.txt -w user_ids.txt:USER_ID -w doc_ids.txt:DOC_ID \
  -mode pitchfork -ac -mc 200 -o idor_results.json
```

## Template 5 — GraphQL query

```http
POST /graphql HTTP/1.1
Host: api.example.com
User-Agent: Mozilla/5.0
Authorization: Bearer <redacted>
Content-Type: application/json

{"query":"query { user(id: \"FUZZ\") { id username email role } }","variables":{}}
```

```bash
ffuf --request req.txt -w user-ids.txt -ac -mc 200 -mr '"email"' -o results.json
```

## Rules

- `Content-Length` is adjusted by ffuf automatically — do not hand-tune it.
- Test every `req.txt` with a 1-entry wordlist first (Phase 3 dry run).
- Tokens expire: if the dry run suddenly returns 401s, the token expired —
  the user re-captures it; the skill never refreshes credentials itself.
- HTTPS is the default (`-request-proto https`); use `-request-proto http`
  only for a plain-HTTP local target.
- Never commit `req.txt` to git and never paste its contents in chat.
