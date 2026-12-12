---
name: security-bounty-hunter
description: Hunt reportable, remotely reachable vulnerabilities in a repository or deployed target you are authorized to test, triaging scanner noise down to provable impact and drafting a responsible-disclosure or bug-bounty report. Use when the question is whether a flaw is real, in scope, and worth submitting — not for a general best-practices review.
---

# Security Bounty Hunter

Find the few flaws a program will actually accept. A finding earns a report only
when four things line up: it is **in scope**, **reachable** by an attacker who
does not already control the machine, **exploitable** with input that attacker
controls, and **impactful** beyond the attacker's own account or session.

## Authorization first — non-negotiable

- Test only targets covered by a bounty program's written scope, a signed
  engagement, or a repository you own / were invited to review.
- Record the scope card before touching anything: program URL, in-scope assets
  and versions, excluded vulnerability classes, rate limits, test-account rules,
  and the disclosure channel. If scope is ambiguous, ask; do not probe to find out.
- Use your own test accounts and data. Never access, modify, or exfiltrate real
  user data to "prove" impact; a canary record you created proves the same point.
- Stop at the minimum proof. No persistence, no lateral movement, no denial of
  service, no social engineering unless the program explicitly allows it.

## Workflow

### 1. Map the attack surface before scanning

List entry points where untrusted data enters: HTTP routes, GraphQL resolvers,
webhooks, file uploads, archive/import parsers, background jobs fed by user
input, OAuth/SAML callbacks, and admin surfaces reachable by lower roles.
Note the trust boundary each one crosses (anonymous to user, user to admin,
tenant A to tenant B, app to internal network).

### 2. Generate candidates, then distrust them

Static tools (Semgrep, CodeQL, language linters) and dependency audits produce
leads, not findings. For every hit, answer in writing:

1. Where does attacker-controlled data enter?
2. What transformations, validation, or authorization checks sit on the path?
3. What dangerous sink does it reach (query, shell, filesystem, URL fetch,
   template, deserializer, redirect, HTML response)?
4. What does success give the attacker that they did not already have?

If any answer is "unknown", read the code until it is known or drop the lead.

### 3. Prioritize by reachability and impact

Highest value, roughly in order: authentication/authorization bypass and
broken object-level authorization (IDOR), SQL/NoSQL injection, command
injection, SSRF into internal services or cloud metadata, path traversal in
file serving, unsafe deserialization or upload-to-code-execution, stored XSS
that fires in another user's (especially an admin's) session, and race
conditions with financial effect.

Usually **not** reportable on their own — skip unless the program says
otherwise: missing security headers, self-XSS, `eval`/`pickle` reachable only
from a local CLI or a file the victim must supply themselves, `shell=True` on a
hardcoded command, generic "no rate limiting", and anything in tests, demos,
fixtures, or vendored code that never ships.

### 4. Prove it with the smallest safe PoC

- Reproduce on the exact version/commit in scope; note it in the report.
- Prefer a single request/response pair or a short script against your own
  test account. Redact tokens and cookies; never paste a real user's data.
- Show the boundary crossed, e.g. "account B (no shared workspace) reads
  account A's invoice by changing one path segment", not just "returns 200".
- Check the negative case too: the same request without the flaw's ingredient
  should fail. That rules out "it was public anyway".

### 5. Deduplicate and check exclusions

Search the program's disclosed reports, the repo's advisories/CVEs, and open
issues for the same root cause. A variant of a known issue is a duplicate
unless it bypasses the shipped fix — then say exactly which fix and how.

## Worked triage example

Scanner flags `requests.get(user_url)` in an image-import endpoint.
Reachability: authenticated users only, but any free account qualifies.
Controls: the code checks the scheme is `https` but not the host, and follows
redirects. Sink: server-side fetch, so an SSRF candidate. Proof: point it at a
listener you control, confirm the server connects and follows a redirect to a
second listener; do **not** aim it at cloud metadata or internal hosts unless
the program explicitly permits that proof — the external-listener result plus
code reading already establishes the class. Impact statement: an attacker can
make the server issue requests from inside its network position. That is a
report. The same call in an offline migration script run by an operator is not.

## Report shape

```markdown
Title: <class> in <component> allows <attacker> to <impact>
Scope/version: program asset, version or commit tested, test accounts used
Summary: two or three sentences — flaw, boundary crossed, impact
Steps: numbered, minimal, with redacted request/response excerpts
Code reference: file and line range, and why existing checks do not stop it
Impact: what the attacker gains; who else is affected
Suggested fix: the smallest correct change (allowlist, ownership check,
parameterization), not a rewrite
```

## Pitfalls

- **Scanner-count reporting.** Ten weak leads submitted fast burn reputation;
  one proven chain builds it.
- **Confusing presence with reachability.** A dangerous function behind an
  admin-only, feature-flagged, or dead code path is usually informative at best.
- **Over-proving.** Reading a real user's records or hitting metadata endpoints
  can turn a valid report into a scope violation.
- **Chaining without labeling.** If impact needs two flaws, present the chain
  explicitly; programs may only pay for the weakest required link.
- **Testing production load.** Fuzzing, brute force, and race-condition loops
  need explicit permission and tight rate limits.

## Verification gate — before submitting

- [ ] Target, version, and vulnerability class are inside written scope
- [ ] Entry point, attacker control, sink, and impact are each demonstrated
- [ ] PoC is minimal, uses only my accounts/data, and includes a negative case
- [ ] Duplicate/advisory search done; fix-bypass claims name the fix
- [ ] Secrets and third-party data redacted; disclosure stays private until
      the program's timeline allows publication

## Reference

Detailed material: `references/triage-catalog.md` — read it when implementing or reviewing in depth.
