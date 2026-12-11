---
name: react-best-practices
description: "Use when reviewing, refactoring, or writing React and Next.js code for performance optimization — data-fetching waterfalls, bundle size, server components, client fetching, re-renders, rendering, and hot-path JavaScript. Triggers on a slow React or Next.js page, component, or route, a sequential data-fetching waterfall, a large bundle, a pull-request review, or a request for React or Next.js best practices. Applies Vercel's 70-rule set as a prioritized parallel code review with file:line findings and exact fixes. Do NOT use for visual design or layout (use frontend-design), for scaffolding a new app (use app-creation), for end-to-end testing of a built app in a browser (use agent-browser), for general code-review standards (use code-review), or for non-React code. Static review only — it never runs a build, measures a bundle, or invents performance numbers."
---

# React Best Practices (Muse)

A performance review for React and Next.js code, built from Vercel Engineering's 70-rule set across 8 categories — reorganized into 7 prioritized check phases plus a review gate. The original is a flat reference list; this version is a working method: it version-gates the rules against the real project, runs the checks in parallel, and returns ranked findings with exact fixes instead of a wall of advice.

The user's stack is Vercel + React/Next.js, so Next.js App Router patterns are first-class here — but every rule is gated on what the project actually uses, and rules that don't apply are skipped out loud, never silently.

## The loop

1. **Triage (coordinator, before dispatching)** — read `package.json` and list the target files. Record: React version, Next.js version (or Vite/SPA if there is no Next.js), App Router (`app/`) vs Pages Router (`pages/`), whether React Compiler is on (`reactCompiler: true` in `next.config.*`), and whether `swr`, `better-all`, or `lru-cache` are installed. Hand every phase agent the file list plus these version facts. Rules that don't apply to the project's versions are out of scope — the triage note says which, and why.
2. **Check** — dispatch the 7 check phases below, one `subagent.spawn` per phase, brief = the sub-skill file path + the triage note + the file list. The phases are independent file reads, so they run in parallel. A subagent's "success" report is never evidence on its own — the review phase reads the findings, not the claims.
3. **Review** — dispatch `skills/review/SKILL.md` last: it merges the findings, dedupes overlaps, ranks by severity, and returns the contract below.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases 1–7 run in parallel; review runs last.

## Phases — one subagent per phase

| # | Phase | Sub-skill | Rules | Impact |
|---|---|---|---|---|
| 1 | Waterfalls | `skills/waterfalls/SKILL.md` | 6 `async-*` rules | CRITICAL |
| 2 | Bundle | `skills/bundle/SKILL.md` | 6 `bundle-*` rules | CRITICAL |
| 3 | Server | `skills/server/SKILL.md` | 10 `server-*` rules | HIGH |
| 4 | Client | `skills/client/SKILL.md` | 4 `client-*` rules | MEDIUM-HIGH |
| 5 | Re-render | `skills/rerender/SKILL.md` | 15 `rerender-*` rules | MEDIUM |
| 6 | Rendering | `skills/rendering/SKILL.md` | 11 `rendering-*` rules | MEDIUM |
| 7 | Hot paths | `skills/micro/SKILL.md` | 14 `js-*` + 4 `advanced-*` rules | LOW-MEDIUM |
| 8 | Review | `skills/review/SKILL.md` | Merge, dedupe, rank, return | Gate |

Priority is the point: a waterfall costs a full network round trip per sequential await, a barrel import costs every user on first load, a micro-optimization costs nothing measurable unless the code is a hot path. The review ranks findings in that order.

## Rules that never bend

- **Static review only.** This skill never runs `next build`, a bundle analyzer, Lighthouse, or the app itself — that tooling does not exist in this VM. Bundle-size and timing statements are estimates, labelled as estimates, and every one names the command the user runs to verify (`npx @next/bundle-analyzer`, `next build`, Lighthouse). Never present an estimate as a measurement.
- **Never invent a number.** The original's impact claims (e.g. "2–10× improvement" for parallel fetching) are Vercel's claims for the pattern. Quote them as the rule's claim, never as a result measured on the user's code.
- **Every finding has a fix.** A finding carries file:line, rule id, severity, and an exact before → after code change. A finding without a fix is not returned.
- **Skip what doesn't apply, out loud.** A rule gated on React 19, Next.js 15, or App Router is skipped on an older project, and the triage note or review says which rules were skipped and why. Never apply a rule to a stack it wasn't written for.
- **React Compiler changes the rerender phase.** If `reactCompiler: true` is set, the compiler memoizes automatically — the rerender phase skips the memo/derived-state/dependency rules it makes redundant and says so in its return.
- **Targeted fixes only.** Show the diff hunk for the flagged code. Never rewrite a whole file when a targeted fix exists, and never touch unrelated code.

## Return contract

The review phase returns:

- **Summary counts** — findings by severity (P0/P1/P2), and rules skipped by the version gate.
- **Findings, ranked P0 first** — each: `file:line`, rule id, severity, one line on what's wrong, incorrect → correct code.
- **Top 3 fixes** — the three findings worth doing first, in order.
- **Verify by** — for any estimate (bundle, timing), the exact command the user runs to check it.

## Examples

**Example 1 — a slow dashboard page.** Input: `app/dashboard/page.tsx` awaits `getUser()`, then `getPosts(user.id)`, then `getComments()` sequentially. Waterfalls phase flags `async-parallel` (P0) and `async-dependencies` if `getComments` needs the user; bundle phase finds nothing; review returns the P0 first with a `Promise.all` fix (or `better-all` if the dependency is partial) and the triage note that no rules were skipped.

**Example 2 — a new component with a heavy chart library.** Input: a new `ReportChart.tsx` that statically imports a 400 KB chart library used only on one tab. Bundle phase flags `bundle-dynamic-imports` (P0) with a `next/dynamic` fix and `bundle-preload` (P2) as a follow-up — preload on tab hover. Review returns the P0 with the exact dynamic-import code and a "verify by" line: run `next build` and compare the route's First Load JS.

## What this skill is not

- It does not design interfaces — that is frontend-design. It does not scaffold apps — that is app-creation.
- It does not click through a running app or check console errors — that is agent-browser's job (and webapp-testing's, once it exists). This skill reads code; it never opens a browser.
- It does not run or measure anything. If the user asks "how fast is this page", the answer is a code review plus the commands to measure it — never a made-up number.
- It does not cover React Native, Vue, Svelte, or plain JavaScript apps. Server rules assume Next.js App Router / RSC; on a Vite SPA they are out of scope and the triage says so.
- It ships no scripts and no rule database to copy: the original's 70 rule files are not copied. The checklists in the phase sub-skills encode each rule's check and fix in compact form, with the canonical pattern, so the skill is self-contained.
