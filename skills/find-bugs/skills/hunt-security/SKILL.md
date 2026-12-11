---
name: find-bugs-hunt-security
description: Phase 3 of find-bugs — adversarial hunt for security defects in the pinned diff: input validation, injection, secrets in code, auth and authorisation gaps, and data exposure, with file-plus-line evidence for every candidate finding and secret values always redacted.
---

# Security Hunt (Find Bugs, Phase 3)

Hunt the pinned diff for security defects. Assume an attacker controls every input the changed code touches — every request body, every intent extra, every deep link, every form field — and trace each one to where it is used. Do not invoke find-bugs again or spawn additional agents: perform this hunt directly.

## Inputs

- The pinned diff from the scoping phase: the diff command or PR number, the commit list, the file list with languages, the effort tier, the attack-surface map, and the full-read file list when the tier is large.
- The stack notes: ExampleApp Kotlin/Android and ShopExample web (Vercel + Supabase) carry their own defect patterns — see the list below.

## Steps

1. **Read the diff in full.** Read every changed hunk. For a large tier, read the 10 full-read files in full first, then sample the rest in the order scoping listed them, and record which files were sampled.
2. **Trace every untrusted input to its sink.** Start from the scoping phase's attack-surface map: list each input the changed code accepts (user input, request bodies, intent extras, deep links, web form fields, query parameters, headers), then follow each one to where it is stored, queried, rendered, or used to make a decision. An input with no trace is an unexamined input — record it as such. Also work through the map's other rows: every database query, session/state operation, external call, and cryptographic operation gets checked against the categories below.
3. **Check every category against every changed line.** The nine categories are fixed — check all of them, and say for each one whether it produced findings or none:
   1. **Input validation** — unvalidated input from users, intents, deep links, web forms, and API callers reaching storage, queries, navigation, or pricing. A price, distance, discount, or tier sent from the client and trusted by the server is a finding.
   2. **Injection** — SQL/NoSQL injection, command injection, template injection, header injection, XSS in web views and rendered HTML (every output escaped), intent redirection, unsafe deserialisation. Check every place an input is concatenated into a query, a command, markup, or a header.
   3. **Secrets in code** — API keys, tokens, passwords, private keys, and service credentials committed in source, in env files, or in config. Report the file, line, and secret type only — never reproduce the secret value, in a quote or anywhere else.
   4. **Auth and authorisation** — missing auth checks, authorisation checked on the client and never on the server, IDOR (access control verified per object, not per session alone), Firestore security rules that admit writes the app never intends, Supabase row-level security that is missing or over-broad, partner-approval flows the client can bypass. The client check is never the boundary — the server rule is.
   5. **Data exposure** — sensitive data in logs, error messages, analytics, crash reports, or URLs; over-broad permissions; cleartext network traffic; timing attacks that leak whether a value exists. A PIN, token, partner email, or password in a log line is a finding.
   6. **CSRF** — state-changing operations (writes, payments, settings changes, approval actions) without an anti-CSRF token or equivalent origin check.
   7. **Session** — session fixation, missing or over-long expiration, cookies or tokens without secure / HttpOnly / SameSite flags where the platform provides them.
   8. **Cryptography** — insecure randomness, weak or home-grown algorithms, hard-coded keys or IVs, secrets written to logs.
   9. **DoS and resource exhaustion** — unbounded loops, pagination, uploads, or queries; missing rate limits on expensive endpoints; operations an unauthenticated caller can repeat to exhaust memory, CPU, or quota.
4. **Read the full file behind every candidate finding.** A diff hunk alone never proves a finding — the validation, the rule, or the guard may sit outside the hunk. Use `muse.read` on the full file, and read the matching rules file too when the candidate touches authorisation (Firestore rules, Supabase policies). If the full file or the rules file disproves the candidate, drop it here and note it as dropped, with the reason.
5. **Trace the trigger.** For each surviving candidate, name the concrete input, request, or sequence an attacker uses to make it happen. A candidate with no traceable trigger is a suspicion, not a finding — drop it and note it as dropped.
6. **Write each surviving candidate in the finding schema** (severity left blank — verification assigns it):

```text
<title>
file: <path>:<line>
code: <exact quoted lines, secret values redacted as <redacted>>
why: <what goes wrong, in one or two sentences>
trigger: <the concrete input, request, or sequence that makes it happen>
fix: <the concrete change — a named check, rule, or guard>
refs: <OWASP, RFC, or other standard the finding violates, when one applies — optional>
```

## Rules

- Every candidate cites the exact code: file, line, quoted lines. No citation, no candidate.
- **Secret values are redacted in every quote, always.** A finding that reproduces a secret value is itself a defect — redact it as `<redacted>` and report file, line, and secret type only.
- Never claim a defect from a hunk alone. Read the full file first — and the rules file for authorisation candidates.
- Never assign severity — that is the verification phase's job, from the evidence.
- Never touch the correctness categories (null paths, races, off-by-one, logic, error handling, leaks, API misuse) — the parallel correctness hunt owns them. If a candidate sits on the boundary, report it and label it `boundary: correctness`, so verification can route it.
- Never read a credential file's contents beyond what the diff already shows. Record its path and type only.
- Do not fix the code. This phase hunts and reports only.

## Return

Return to the coordinator:

- `candidates:` the list of findings in the schema above, grouped by category.
- `categories_checked:` all nine categories, each marked `findings: N` or `none`.
- `inputs_traced:` each untrusted input and its sink, plus any input that could not be traced.
- `dropped:` candidates dropped in this phase, each with the reason it died.
- `coverage:` files read in full, files sampled, files not reached (large tier only).
