---
name: secure-code-loop-secure-test
description: "Use when code is written and must be proven (phase 3: secure test) — prove function and security with tests: red-green per slice, one security test per threat (injection payload, auth bypass attempt, tampered input, secrets leak), and watch each test fail before it passes. Do NOT use to write production code, to skip a failing security test, or to pass a test by weakening the assertion."
---

# Secure Test (Secure Code Loop, Phase 3)

Prove the code works and prove the controls hold — with tests that fail first. A test that never failed proves nothing.

## Inputs

- The code from phase 2 and the threat list from phase 1.
- The test runner and existing test patterns of the project.

## Steps

1. **Write one failing test per slice (red).** Test behaviour through the public interface, with expected values from an independent source of truth — a known literal, a worked example, the spec. Never recompute the expected value the way the code does. Run it and watch it fail for the right reason: the behaviour is missing, not a typo in the test. A test that passes on the first run is rewritten.
2. **Write one security test per threat.** Each CRITICAL and HIGH threat gets its own test, named after the threat id:
   - Injection: send a payload (`' OR '1'='1`, a path traversal, a script tag) and assert it is rejected or neutralised, never executed.
   - Auth bypass: call the protected action without a session, with another user's id, and with a tampered token — assert denial in all three cases.
   - Enumeration: request a bad user and a bad password and assert the two responses are identical.
   - Timing: assert the compare runs in constant time (the code path is the constant-time function, not a plain equality check).
   - Brute force: send failed attempts past the limit and assert the lockout engages.
   - Secrets leak: assert no password, token, or key appears in the response, the error message, or the log output of the test run.
   - Tampered input: send a negative number, an oversized value, and a wrong type, and assert rejection at the boundary.
3. **Watch every security test fail before the fix exists.** Run the security tests against the code without the control. Each one must fail. A security test that passes without the control tests nothing.
4. **Go green with the smallest change.** Implement the control, run the single test, watch it pass. Then run the full suite — every test, every time — and read the full output.
5. **Record the evidence.** Test file, test name, command run, and the pass output for each test. A result quoted from memory is not evidence.

## Return contract

Return to the coordinator:

- `tests:` file and test name per slice and per threat id.
- `results:` the command run and the pass output for the full suite.
- `unproven:` any threat with no passing test, with the reason — an unproven threat goes to the hunt as an open item, it never disappears quietly.

## Rules

- One test per cycle. A second test belongs to the next cycle, after this one is green.
- Never write production code in this phase. Not a line.
- Never weaken an assertion to make a test pass. A test that fails against correct code is a wrong test — fix the test, and say so in the return.
- Never mock the control being tested. A mocked rate limiter proves nothing about the real rate limiter.
- Demo data only in tests. No real credential, token, or personal record.

## Example

Threat T-1 (brute force) test: six wrong passwords in a row for one account, then assert the sixth attempt returns a lockout response and a seventh attempt with the right password still fails until the lockout expires. Threat T-2 (enumeration) test: assert the response body for an unknown user is byte-identical to the response body for a known user with a wrong password.
