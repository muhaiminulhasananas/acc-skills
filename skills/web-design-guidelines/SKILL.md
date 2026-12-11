---
name: web-design-guidelines
description: "Use when building a web page, reviewing UI code, or checking a site against design rules — layout, typography, colour, spacing, accessibility, and responsive behaviour. Use when asked to 'review my UI', 'check accessibility', 'audit design', 'review UX', 'check my site against best practices', 'make this page look right', or 'fix the layout'. Applies Vercel's Web Interface Guidelines as a deterministic checklist with file:line findings, plus Bengali text, Vercel deploy, and Muse artifact rules. Do NOT use for choosing a distinctive visual identity or art direction (use frontend-design), for app logic (use app-creation), or for a quick one-line style fix with no review burden."
---

# Web Design Guidelines (Muse)

A deterministic rulebook for building and reviewing web pages — layout, typography, colour, spacing, accessibility, responsive rules — applied as a checklist, never as taste. The spine is Vercel's Web Interface Guidelines (`vercel-labs/web-interface-guidelines`, `command.md`, read in full 2026-11-16; the `iizcm/web-design-guidelines-skill` wrapper points at the same source). The original is a single flat prompt that fetches its rules from a URL at run time and only reviews code. This version keeps its rules and adds what the original lacks: the rules baked in (no run-time fetch, no stale-URL failure), a build mode with token, spacing, type, colour and breakpoint scales, Bengali text rules, Vercel deploy checks, Muse artifact checks, fixed severity levels, and a fix-and-verify loop that re-runs the audit until the page passes.

## When to use

- The user asks to review UI code, check accessibility, audit a design, review UX, or check a site against best practices.
- The user asks to build, rebuild, or fix a web page, landing page, dashboard, or artifact page and wants it to follow stated design rules.
- A page looks wrong — overflow, broken layout on mobile, unreadable text, missing focus states — and the cause is unknown.

## When NOT to use

- Choosing a distinctive visual identity, palette personality, or art direction — use `frontend-design`. This skill decides whether a page follows the rules; `frontend-design` decides what makes it memorable.
- App logic, data fetching, or deployment plumbing — use `app-creation` / `deploy-to-vercel` for the build, this skill for the design rules on top.
- A single one-line style fix with no review burden — fix it directly, do not run the full audit.

## Two modes

| Mode | When | Output |
|---|---|---|
| Audit | Existing code or a live/deployed page is given | Grouped `file:line` findings with severity, plus a pass/fail verdict per rule group |
| Build | A new page is to be built | A token + layout spec (phase 2 output) that the build follows, then an audit of the built page before delivery |

Every run ends with an audit. A build that was never audited is not delivered as finished.

## What closes a run

A run is closed (a pass) only when every item below holds. A run that misses one is reported as partial, with the missing item named — never as a pass.

- Audit ran on every pinned file and viewport, against the phase 2 rulebook.
- Fix loop ran: P0/P1 findings fixed and re-audited, on the target — or on a scratch copy when the target is read-only (see `fix-verify`). A quick-tier run with open P0/P1 findings is partial by definition.
- Render checked at every pinned viewport: the render-check script, a live browser, or the artifact render. A viewport never rendered is `not checked`, and the run writes a browser brief for it.
- Bengali rules (§N) exercised whenever the page carries Bengali text; Vercel deploy rules (§O) checked whenever a preview URL exists, else recorded `not checked` with the reason.
- Every `not checked` item is listed in the final report with its reason.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope | `skills/scope/SKILL.md` | Pin the mode, the files or URL, the page kind, the audience, and the effort tier |
| 2. Rules | `skills/rules/SKILL.md` | Produce the rulebook for this run: Vercel rules + build scales + Bengali + Vercel deploy + artifact rules |
| 3. Audit | `skills/audit/SKILL.md` | Check every rule against the code or the rendered page; return grouped `file:line` findings with severity |
| 4. Fix & verify | `skills/fix-verify/SKILL.md` | Fix P0/P1 findings, re-run the audit, report the before/after counts and what remains |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; phase 3 waits for phase 2's rulebook; phase 4 waits for phase 3's findings. A subagent's "success" report is never evidence on its own — read the files and findings it produced before the next phase starts.

**Build step (build mode only, between phases 2 and 3, done by the main agent — not a subagent phase).** After phase 2 returns the rulebook, the main agent builds the page with the artifact tools (or in the repo when the target is a repo), following the rulebook's token, type, spacing, colour, and breakpoint scales exactly, with real content and real images. The build is then handed to phase 3 for audit. A build that skips straight to delivery without phase 3 is an unfinished run.

## Severity levels (fixed — never invent a new level)

- **P0 — Blocker.** Breaks access or breaks the page: missing label on a form control, `user-scalable=no`, horizontal overflow on a 360 px viewport, text below WCAG AA contrast, a `<div onClick>` that is the only way to complete an action.
- **P1 — Must fix.** Degrades the experience for a real group of users: missing focus-visible style, image without dimensions (layout shift), `transition: all`, no `prefers-reduced-motion` handling, Bengali text clipped by `line-clamp` on a conjunct.
- **P2 — Polish.** Copy and consistency: `...` instead of `…`, straight quotes, vague button label, inconsistent radius scale.

## Worked examples

**Example 1 — audit.** User: "Check my ShopExample landing page against best practices." Scope pins audit mode, the repo files, and the deployed Vercel preview URL. Rules returns the rulebook. Audit reads the files and the rendered page and reports: `src/Hero.tsx:31 - P0 icon button missing aria-label`, `src/Pricing.tsx:12 - P1 image without width/height`, `src/Footer.tsx:8 - P2 "..." → "…"`. Fix & verify applies the three fixes, re-runs the audit, and reports 3 fixed, 0 remaining.

**Example 2 — build.** User: "Build a Bengali HSC Chemistry revision page." Scope pins build mode, artifact output, Bengali content. Rules returns the rulebook with the Bengali section active (Noto Sans Bengali, line-height 1.7, `lang="bn"`, `Intl.NumberFormat("bn-BD")` for marks). The build follows the token spec; audit checks the built artifact at 360 px and 1280 px before delivery.

## Rules that never bend

- Never claim a rule was checked when it was not run or seen. A rule group with no evidence is reported as `not checked`, never as a pass.
- Never report a live or deployed state from a search snippet. Check the live page or the deployed preview directly, and say when it was checked.
- Never copy a reference site's code, copy, pictures, or signature effect. Figma.com and x.ai are the quality bar, not a source to lift from.
- Never invent a finding. Every finding cites a file and a line, or a rendered element seen in the artifact or deployed page.
- Never approve outward action (deploy, publish, post) without the user's explicit approval for that action.
- Never end a run with open P0/P1 findings and call it a pass. Quick tier with open findings is a partial result.
- No passwords, tokens, or secrets in chat or in skill files, ever. No apps connected, no emails or messages sent, no purchases, no GitHub writes.
- Bengali content is delivered in Bengali script, never Roman Bengali, and exam-preparation pages follow `bengali-exam-prep` for content while this skill governs the page design.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.read` / `muse.exec` — read the files under review; run a local build or screenshot check where the task needs it.
- `scripts/render-check.mjs` — headless-Chrome render measurement (overflow, tap targets, computed contrast, screenshots) at the pinned viewports; run with `node` from the skill folder. Needs a Chrome binary: install with `npx -y @puppeteer/browsers install chrome@stable` (free, no account). When no Chrome is available, the script exits with install instructions and the run records the render as `not checked`.
- `browser.open` — fetch a deployed page's text; copy URLs verbatim from tool results, never guess them.
- Artifact tools — build and inspect the page when the output is an artifact.
- `deploy-to-vercel` — deploy when the user asked for a live page; audit the deployed preview URL after deploy, not the local build alone.
- `frontend-design` — only when the brief also asks for a distinctive visual identity; this skill's rules still govern the result.
