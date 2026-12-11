---
name: secure-code-loop
description: "Use when the user asks for code written, tested, bug-hunted and fixed in one loop with security as the top priority — 'write this securely', 'find the bugs and fix them', 'harden this code', 'loop until the tests and security checks pass', or 'make this safe from attackers'. Runs a six-phase loop (threat model, secure write, secure test, adversarial hunt, root-cause fix, final verification gate) with fixed budgets and hard stop conditions, reusing the methods of tdd, systematic-debugging, find-bugs, security-audit, owasp-security and static-analysis. Do NOT use for live penetration testing of a deployed service, for scanning code the user does not own, for a single quick code question (answer directly), or to claim code is unhackable — security here is layered risk reduction, never an absolute guarantee."
---

# Secure Code Loop (Muse)

Write code, test it, hunt for bugs and holes, fix them, re-check — and repeat until the gate is green. Security leads every phase: a functional test that passes while a security hole stays open is a failed round.

## Honesty rule — read this first, it never bends

This skill NEVER promises "unhackable", "no hacker can ever attack this", or "perfect code". No such promise exists. Security is layered risk reduction: each phase removes a layer of risk and the gate lists, in writing, every risk that remains. If a phase cannot verify a claim, the claim is reported as unverified, never as safe.

## Hard-gate rule — no output leaves this skill before the gate passes

No code, no file, no summary, and no "done" leaves this skill until the verify-gate returns PASS. While any round is still running, the coordinator holds every deliverable. If the round budget is spent and the gate still fails, the only output is the failure report: what is open, the evidence for each open item, and the next step. Unfinished code is never shown as a preview, never attached, and never described as finished. A clean test run is not a pass — only the gate's PASS verdict releases output. (GitHub research, 2026-11-18, found no existing skill that enforces this embargo — see `references/github-research-2026-11-18.md`.)

## When to use it

- the user asks for a feature, fix, or review where security matters and the work must loop until tests and security checks pass.
- New code that handles authentication, passwords, sessions, payments, personal data, file uploads, or network input.
- A bug fix where the bug could also be a security hole.
- A pre-ship pass on the user's own code.

## When NOT to use it — route to the sibling skill instead

| Ask | Use instead |
|---|---|
| A full end-to-end audit of a whole codebase, no code changes | security-audit |
| A checklist review against OWASP Top 10 / ASVS only, no loop | owasp-security |
| A tool-backed SAST scan (Semgrep / CodeQL) only | static-analysis |
| A single quick code question | answer directly, no skill |
| One bug with a proven cause and a one-line fix | systematic-debugging, directly |
| Live probing or pen-testing of a deployed service | never do this — not a skill gap, a refusal |
| Code the user does not own | refuse the scan |

## The loop — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + the full task context (subagents do not inherit context). Phases run in order; a phase's "success" report is never evidence on its own — read the files it changed and the test output before the next phase starts. The coordinator owns the loop state (round count, open findings, gate verdict).

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Threat model | `skills/threat-model/SKILL.md` | List what can be attacked before any code is written |
| 2. Secure write | `skills/secure-write/SKILL.md` | Write the code with the security controls the threat list demands |
| 3. Secure test | `skills/secure-test/SKILL.md` | Prove function and security with tests, red first, then green |
| 4. Hunt | `skills/hunt/SKILL.md` | Adversarial pass over the diff: bugs, holes, secrets, dependencies |
| 5. Fix | `skills/fix/SKILL.md` | Root-cause fix, one finding at a time, re-test after each fix |
| 6. Verify gate | `skills/verify-gate/SKILL.md` | Final gate: all tests, scans, and checks green — or loop back |

Normal flow: 1 → 2 → 3 → 4 → 5 → 6. The gate sends work back to phase 5 (fix) with the exact failing item, then phases 3–4 re-run on the changed code, then the gate runs again. The gate never edits code itself.

## Budgets and stop conditions — the loop never runs forever

- Max 6 rounds (one round = fix pass + re-test + hunt + gate).
- Max 2 fix attempts per finding. A finding that survives 2 attempts is reported as open, with the attempts and their test output quoted.
- The gate closes the loop only when every CRITICAL and HIGH finding is closed with passing re-test evidence.
- Stop at once and report to the user when: the task is ambiguous, the fix needs a decision the user has not made, the code touches a system outside the task, or the round budget is spent. The report lists what is done, what is open, and the exact evidence for each.
- A finding is never marked "accepted risk" by the skill itself. Only the user accepts a risk, in his own words, and the acceptance is written into the gate report.

## Security spine — the checks every phase carries

OWASP Top 10:2025: broken access control, security misconfiguration, software supply chain failures, cryptographic failures, injection, insecure design, authentication failures, software and data integrity failures, security logging and alerting failures, mishandling of exceptional conditions. FIASSE v1.0.4 principles (adopted from the OWASP secure-agent-playbook research, 2026-11-18): hard control at every trust boundary with a flexible interior; canonicalize, then sanitize, then validate at each boundary; never trust client-supplied values for server-owned state (derived integrity); extract only the expected named values from any request (request surface minimization). Plus: no secret, token, password, or key in code, logs, tests, or comments; input validated at the trust boundary; output encoded for its sink; errors that reveal nothing about internals; dependencies checked against known-vulnerable versions and pinned; least privilege for every credential and permission.

## Examples

**Example 1 — input:** "Add a login endpoint for the ShopExample rider app, and make it safe."
**Output:** threat list (brute force, credential stuffing, user enumeration, timing attack, weak password storage); login code with salted slow hash, constant-time compare, one generic error message, rate limit; tests proving a wrong password fails, the 6th guess in a minute locks the account, and two users with the same password get different stored hashes; hunt findings (none open); gate PASS with the remaining risk written down (no MFA yet).

**Example 2 — input:** "This delivery-fee function crashes on some orders — find the bug and fix it, securely."
**Output:** reproduction test from the report; root cause (a negative distance value reaches the fee formula, and the fee is computed from unvalidated rider input); fix with input validation at the boundary; re-test green; hunt pass over the diff; gate PASS.

## What this skill is not

- Not a penetration test, not a scan of other people's code, not a promise of unhackable code.
- Not a replacement for the sibling skills — it routes to their methods and names them in each phase.
- Not a loop without end — budgets and stop conditions end every run with a written verdict.
- Not a preview service. Unfinished code is never shown before the gate passes.

## Return contract

Nothing in this contract is delivered before the verify-gate returns PASS — see the hard-gate rule above. When the gate passes, the coordinator returns to the user, in a few lines plus the gate report:

- `verdict:` PASS or FAIL, with the round count.
- `threats:` the threat list from phase 1.
- `fixed:` each finding, its fix, and the passing re-test that proves it.
- `open:` each finding still open after the budget, with the attempts and evidence.
- `remaining risks:` risks the loop could not remove, in writing — never hidden, never called safe.
- `evidence:` test files, commands run, and their output.

## Rules that never bend

- Security leads every phase. A green functional test never overrides an open security finding.
- Evidence before claims. A fix without a passing re-test is an unproven fix.
- No secret in code, logs, tests, comments, or skill files. Demo data only.
- The loop ends with a written verdict. Silence is not a pass.
- Only the user's own code and projects. Never scan, probe, or test a target he does not own.
