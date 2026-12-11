# GitHub Research — Security Skills (2026-11-18)

the user authorized GitHub research for this build. Five repositories were cloned to `/tmp/sec-research` (research only), their skill files read in full, safety-scanned, and deleted after reading. Nothing from these repos was copied into this skill — `secure-code-loop` is an own Muse-native build.

## Safety scan result

Clean. The scan found no real credential, token, or key — only test fixtures, `<redacted>` placeholders, and documentation examples (PEM markers in OWASP MASTG docs, example API keys in test files). No exfiltration or destructive command was found in any repo.

## The question the user asked

Is there an existing skill that already does: write code → find bugs → rewrite → withhold ALL output until every security check passes?

**Answer: no.** No skill found does the full loop with an output embargo.

| Repo (stars, Nov 2026) | What it does | What it lacks |
|---|---|---|
| OWASP `secure-agent-playbook` — `securability-engineering` | Generates securable code with FIASSE v1.0.4 SSEM constraints, ASVS mapping, anti-pattern table, Securability Notes block | Default mode outputs code at once with a self-check checklist. The full loop (PRD → generate → review → enhance → report) is opt-in only, and its play file is a stub: "Real content is deferred to a follow-up PR", "TODO — formalize the loop", bounded retries default 1 pass |
| mondoohq `secure-stack` — `secure-pipeline` + `fix-findings` | Strongest gate found: scan (SAST/SCA/secrets) → triage → fix, CI merge gate (exit non-zero on findings), verify/apply harness, "never report a finding fixed without a clean re-scan" | A CI gate on code that already exists. It does not withhold the agent's own output, and it depends on their xgrep tool |
| avivgerz-hue `vibe-shield` (50 stars) | Six-phase protocol with a Phase 5 verification gate (`--fail-on high`) and human sign-off before deployment | Reports honestly rather than withholding; states "never equate a clean score with a complete security assessment" |
| utkusen `sast-skills` (~1,335 stars) | Multi-agent SAST: analysis → 13 parallel per-class detectors → consolidated report, two-phase detection (recon, then verify exploitability) | Scan-only. No code writing, no fixing, no gate |
| anthropics `claude-code-security-review` (~6,361 stars) | Official Anthropic GitHub Action: semantic review of PR diffs, findings posted as PR comments | Review-only and advisory. It never writes code, never fixes, never blocks |
| Trail of Bits Skills (~7,502 stars), getsentry `security-review`, openai `security-best-practices` | Review workflows, PR review, secure-coding guidance | Review or guidance only. No write → fix → gate loop |

## What was adopted into secure-code-loop

- **OWASP securability-engineering (FIASSE v1.0.4):** boundary control (hard shell at trust boundaries, flexible interior); canonicalize → sanitize → validate; derived integrity (never trust client-supplied values for server-owned state); request surface minimization (extract only expected named values); anti-pattern table; Securability Notes block; dependency stewardship (latest stable, low CVE exposure, pinned versions). OWASP Top 10:2025 replaces the 2021 list in the security spine.
- **mondoohq fix-findings:** fix contract per finding (unsafe region, fix approach, acceptance criteria); verify-before-apply; rejection reasons (`finding-not-cleared`, `new-finding-introduced`, `no-change`, `parse-error`); residual worklist so nothing is silently dropped; "never report a finding fixed without a clean re-scan"; plan before mutating.
- **mondoohq secure-pipeline:** gate semantics (exit non-zero on findings); "never work around the guard"; a flagged secret is treated as exposed (rotate it).
- **vibe-shield:** `--fail-on high` semantics (the gate fails on any open HIGH or CRITICAL finding); "never equate a clean score with a complete security assessment"; human sign-off before deployment; fail-closed rate limiter.
- **sast-skills:** two-phase detection in the hunt (recon candidates, then verify exploitability by tracing to the sink).
- **The hard-gate embargo itself** (no code, no file, no "done" until the gate passes) is new — no researched skill enforces it. That is what makes this skill different from every repo above.
