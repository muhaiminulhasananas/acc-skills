---
name: react-best-practices-review
description: Phase 8 of react-best-practices — the review gate: merge the seven check phases' findings, dedupe overlaps, rank by severity, and return the final contract. Use last, after all check phases, before delivering.
---

# Review (React Best Practices, Phase 8)

Merge, don't re-check. Read every check phase's findings list and produce the final report. Do not re-read the source files unless two phases disagree on the same code.

## Steps

1. **Collect** — gather the findings from all seven check phases.
2. **Dedupe** — the same code flagged by two phases is one finding, not two. Waterfalls and server both flag sequential awaits in a server component: keep the one with the higher severity and note the other rule id alongside it. A finding named by two phases with different severities keeps the higher severity.
3. **Rank** — P0 first, then P1, then P2. Inside a severity, keep the original phase order (waterfalls → bundle → server → client → rerender → rendering → micro).
4. **Cut** — drop any finding that has no file:line, no rule id, or no exact fix. Drop any micro-phase finding with no named hot path. Drop any finding the version gate already ruled out (a React 19 rule on a React 18 project, a server rule on a Vite SPA).
5. **Check the gates** — confirm the triage note's skipped rules are listed, and that the React Compiler note is present when the compiler is on.
6. **Return** the contract below.

## Return contract

- **Summary counts** — findings by severity (P0/P1/P2), files checked, rules skipped by the version gate (with the reason for each).
- **Findings, ranked P0 first** — each: `file:line`, rule id, severity, one line on what's wrong, incorrect → correct code.
- **Top 3 fixes** — the three findings worth doing first, in order, with one line each on why they come first.
- **Verify by** — for any estimate (bundle size, timing), the exact command the user runs to check it (`next build`, `npx @next/bundle-analyzer`, Lighthouse). Never present an estimate as a measurement.
- **Skipped rules** — every rule the version gate removed, with the reason (e.g. "`server-after-nonblocking` skipped — project is Next.js 14, `after()` needs 15+").

## Rules

- Never add a new finding of your own — the review merges, it does not check. If a gap is obvious (a phase returned nothing for a file that clearly has an issue), say so in one line and send it back to that phase; do not fill the gap yourself.
- Never reorder by phase over severity: a P1 bundle finding outranks a P0-sounding micro finding. Severity is the ranking; phase order breaks ties only.
- The report is the deliverable. If there are zero findings, say so plainly with the counts and the skipped rules — never invent a finding to fill the report.
