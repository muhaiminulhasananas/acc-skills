# Triage Catalog (security-bounty-hunter reference)

Pattern-level detail behind the SKILL.md workflow. CWE IDs help map findings
to program taxonomies; they do not make a finding valid — reachability does.

## High-value patterns

| Pattern | CWE | Where to look | Proof that convinces |
| --- | --- | --- | --- |
| SSRF via user URL | 918 | import-from-URL, webhooks, PDF/image fetchers, link unfurlers | server connects to your listener; redirect followed to second listener |
| Auth bypass | 287 | middleware order, route guards, token verification, password reset | protected resource with no/invalid/expired credential, negative case fails |
| Broken object authorization | 862/863 | every handler taking an object ID | account B reads/writes account A's object; IDs enumerable or leaked |
| SQL injection | 89 | raw queries, sort/filter params, search | boolean/time differential on your own data; no dumping tables |
| Command injection | 78 | shell calls with filenames, hostnames, options | harmless marker command output (id/whoami class), no persistence |
| Path traversal | 22 | file download/serve, archive extraction (zip slip) | read a canary file you planted outside the root |
| Unsafe deserialization | 502 | pickle/YAML/Java/PHP unserialize of remote data | gadget-free proof: controlled object instantiation marker |
| Upload to code execution | 434 | avatar/document upload, extension/MIME checks | uploaded file executed/served as code in a test tenant |
| Stored XSS | 79 | profiles, comments, admin views of user content | payload fires in a second test account's session |
| Race condition | 362 | coupon/balance/inventory endpoints | parallel requests on your account exceed the intended limit |
| XXE / template injection | 611 / 1336 | XML import, user templates, email rendering | external entity to your listener; template expression evaluated |

## Usually-rejected patterns (skip unless program says otherwise)
- Local-only `pickle.loads` / `torch.load` with no remote path to the bytes.
- `eval`/`exec` in CLI-only tooling run by the operator on their own input.
- `shell=True` with fully hardcoded command strings.
- Missing security headers alone; cookie flags alone on non-sensitive cookies.
- Generic rate-limit absence without a demonstrated abuse (credential
  stuffing needs evidence the endpoint is actually unthrottled).
- Self-XSS (victim must paste code), clickjacking on non-sensitive pages.
- CI/CD injection outside program scope; demo/example/test-only code.
- Version disclosure, stack traces without sensitive data, open redirects
  alone (some programs accept with phishing chain — check rules).

## Static triage commands
```bash
# Broad first pass, machine-readable
semgrep --config=auto --severity=ERROR --severity=WARNING --json > semgrep.json
# Dependency advisories
npm audit --json; pip-audit -f json; cargo audit --json  # as applicable
# Dangerous-sink greps to seed manual reading (adapt per language)
grep -rnE "eval\(|exec\(|pickle\.loads|yaml\.load\(|shell=True" --include='*.py' .
grep -rnE "child_process|exec\(|spawn\(" --include='*.ts' --include='*.js' src/
```
Then filter manually: drop tests/demos/fixtures/vendored code, drop
non-reachable paths, keep only findings with a network or user-controlled
route. Record why each dropped lead was dropped; that log prevents
re-triaging the same noise next session.

## Reachability worksheet (one per candidate)
```text
Candidate: <pattern> at <file:line>
Entry point: <route/job/parser>  Auth required: none/user/admin
Attacker control: <which bytes, how much freedom>
Controls on path: <validation, authz, encoding — and their gaps>
Sink: <query/shell/fs/url/template/deserializer>
Impact if successful: <boundary crossed, who else affected>
Scope check: asset + class in program rules? exclusions?
Duplicate check: advisories/disclosed reports searched on <date>
Verdict: report / drop (reason) / needs proof (what proof)
```

## Severity calibration
Programs pay for impact and exploitability, not CWE prestige. An
authenticated stored XSS firing in admin sessions can outrank an
unauthenticated but sandboxed SSRF with no internal reach. State prerequisites
honestly (account type, user interaction, feature flags); inflated severity
claims damage credibility more than modest ones help.

## Disclosure hygiene
- Submit through the program channel only; no public posts, no contacting
  customers, no testing other tenants "to confirm scope".
- Keep PoC artifacts (accounts, canary files, listeners) inventoried so they
  can be cleaned up when the program asks.
- Respect embargo timelines even after a fix ships; coordinate publication.
