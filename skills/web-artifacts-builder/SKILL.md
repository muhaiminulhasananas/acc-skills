---
name: web-artifacts-builder
description: "Use when the user asks for a web page, tool, calculator, dashboard, tracker, game, or small app built as a Muse artifact, or asks to fix or extend an existing artifact. Builds it from spec to a verified render — picking the right kind (static page, fullstack app, hosted builder, or standalone file when the artifact tools are absent), building with the artifact tools, and proving it against a render actually seen before calling it ready; anything without a seen render is labelled DRAFT ONLY, never ready. Do NOT use for a static poster or print piece (use canvas-design), an editable Canva design (use the Canva connector), a document that is mostly text (use documents), or a hosted production app with a team, custom domain, or existing codebase (use app-creation with Lovable, Replit, or Vercel)."
---

# Web Artifacts Builder (Muse)

Builds web artifacts — interactive pages and apps that live in Muse — from a pinned spec to a render that has actually been seen and checked. The original this skill is rebuilt from is Aston1690/web-artifacts-builder (7 stars, the most-starred `web-artifacts-builder` on GitHub, read in full 2026-11-16): a Claude.ai skill that scaffolds a React + Tailwind + shadcn/ui project with shell scripts and bundles it into one HTML file, with testing explicitly optional and discouraged upfront. That workflow does not exist in Muse — there is no shell scaffold, no bundle script, and no Claude.ai artifact upload here — so this version keeps only its good ideas (a named stack, an anti-slop rule, a bundle-then-show order) and rebuilds the rest on Muse's real artifact tools, with the render gate the original lacks.

## The loop

0. **Probe** — before any phase, probe what this environment can actually do, and record it in the spec as `environment:`. Check (a) whether the artifact create tools exist (`artifact.create_web_static`, `artifact.create_web_fullstack`, `artifact.edit`, `artifact.inspect`, `artifact.status` — in a headless subagent only `restore` / `share` / `unshare` may be present, which means no artifact object can be created here); (b) whether a browser binary exists (`which chromium chromium-browser google-chrome firefox`) or a live render is otherwise reachable; (c) whether subagent spawning is available. The probe decides the fallbacks below — never discover a missing tool at the end of a run. When subagent spawning is unavailable, run the four phases inline, in order, in one session; the 175-skill test ran them inline and that is a valid execution, not a shortcut.

1. **Spec** — dispatch `skills/spec/SKILL.md`: pin the brief, the user, the one main job, the real content, and the route (static page, fullstack app, hosted builder, or standalone file). Nothing is built until the spec file exists.
2. **Build** — dispatch `skills/build/SKILL.md`: build the artifact with the artifact tools, or as a standalone HTML file when the probe found the create tools absent, following the spec and the design tokens exactly. An existing artifact is changed with `artifact.edit`, never rebuilt from scratch.
3. **Verify** — dispatch `skills/verify/SKILL.md`: run the render gate (see below) against a render actually seen — the main flow, the empty / loading / error states, the relevant screen sizes, and basic accessibility — or Route D headless verification when no render is available, which proves the file and its logic but never the render. Fix what it flags and re-prove.
4. **Deliver** — dispatch `skills/deliver/SKILL.md`: hand over the artifact through its card, state plainly which kind it is and whether it is VERIFIED or DRAFT ONLY, and share publicly only when the user asks.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). When spawning is unavailable (a headless subagent at max depth cannot spawn), run the four phases inline, in order, in one session instead. Phases run in order; build waits for the spec; verify runs after every build and after every fix; deliver runs last. A subagent's "success" report is never evidence on its own — read the files and the artifact status it produced before the next phase starts.

## Route decision — pick before building

| Route | When | Tool | Data | Public link |
|---|---|---|---|---|
| Static page | The page shows content or runs logic in the browser; nothing the visitor enters needs to be saved | `artifact.create_web_static` | Nothing saved; every visitor runs it alone | Yes, with `artifact.share`, only when the user asks |
| Standalone file (fallback) | The artifact create tools are absent in this environment (probe step 0), so no artifact object can be created; the page still shows content or runs logic in the browser and nothing needs to be saved | A self-contained HTML file in `~/workspace/`, written by the build phase: zero external references — no CDN, no script src, no http(s) URLs | Nothing saved; the file runs alone in any browser | No — hand over the file path; a public link needs a browser-capable agent to rebuild it as an artifact |
| Fullstack app | The app must save what the user enters and remember it across visits | `artifact.create_web_fullstack` | Saved in its own database in Muse, persists across restarts and updates | No — private to the user |
| Hosted builder | Other people must use it and save entries, or it needs a custom domain, a team, or an existing codebase | Lovable, Replit, or Vercel (per app-creation) | Per the builder | Per the builder |

When the request needs both a public link AND saved entries, stop and explain the tradeoff and let the user choose before building anything — do not silently pick one. A page that must start saving data, or an app that must be shared, needs a new artifact of the other kind; saved data does not carry over. Never promise a route the tool cannot deliver. **The standalone-file fallback covers a static page only.** A fullstack app with no artifact create tools cannot be built here at all — do not fake persistence with localStorage in a standalone file and call it a fullstack app; stop, say the create tools are absent in this environment, and hand the brief to a browser-capable agent.

## Render gate — prove it before you call it done

No artifact is "ready", "finished", or "working" until a render of it has actually been seen and checked. The builder's own word is never proof. This is the same gate as canvas-design, applied to a living page instead of a still image — and the deliberate reversal of the GitHub original, which told the builder to avoid testing upfront because it "adds latency".

**Routes, in order:**

- **Route A — live render (default).** Open the artifact's own rendered page and look at it: run the main flow the way its user will, then the empty, loading, and error states, at the relevant screen sizes. Record what was actually seen — the artifact slug and the flow exercised — never a claim about the source code.
- **Route B — live-browser check.** When Route A is inconclusive, or the user asked for a screen-accurate check: write a short browser brief (the artifact page URL, the target size, the flow to exercise, what to screenshot) and hand it to the parent agent to run — a subagent cannot run the live browser itself. The brief goes in the verify phase's return as `browser_brief:`. No render, no verdict until the parent returns the screenshot.
- **Route C — hosted deployment.** For a hosted-builder route: check the deployment status and run the main flow on the returned URL with the live browser before reporting it live. After an interrupted deployment, check the existing job before starting another.
- **Route D — headless verification (fallback, when no render is available).** When the probe found no browser binary and no live render is reachable, run the checks below and record them as `headless:` evidence in the verify return. These checks prove the file is sound and its logic runs — they do **not** score the five render checklist items, which stay UNCHECKED, and the label stays **DRAFT ONLY** until a Route B browser brief passes. Route D exists so a headless run produces real, checkable evidence instead of a blank verdict; it never upgrades the label.
  1. **HTML parses** — `python3 -c` with `html.parser`: no parse errors, tag count recorded.
  2. **JS syntax** — extract each embedded `<script>` block and run `node --check` on it.
  3. **Data trace** — every sourced figure in the page recomputed from its source data (sums, percentages, bar widths); any figure that cannot be traced is flagged, not charted.
  4. **Logic execution** — extract the page's logic (filters, sort, quiz scoring, state changes) and run it in node against a minimal DOM stub with real inputs; record the inputs tried and the outputs seen.
  5. **No external references** — grep for `src=` / `href=` / `http://` / `https://` outside comments; a standalone file must have zero.
  6. **No secrets** — grep for token / password / secret / key patterns; any hit stops the run.
  Each item is PASS / FAIL with the command and its output recorded. A Route D pass still ends with a `browser_brief:` for Route B — the render is unproven until a browser-capable agent runs it.

**Proof checklist** (each item PASS / FAIL / UNCHECKED, recorded in the verify phase return):

1. **Main flow** — the one job from the spec completes end to end, with real content, on the running artifact.
2. **States** — empty, loading, and error states each render sensibly; nothing shows a blank page, a spinner forever, or a raw error.
3. **Layout** — every element inside the viewport at the checked sizes; no clipping, no overlap, no horizontal scroll that should not be there.
4. **Interaction** — every button, input, and control does what its label promises; nothing is dead or misleading.
5. **Accessibility** — text readable against its background, tap targets usable, keyboard focus visible, reduced-motion respected where motion exists.

**Labels:** all five PASS on a seen render → **VERIFIED**. Any FAIL → fix it and re-prove. Any UNCHECKED (no render was seen) → **DRAFT ONLY**, and the delivery says so plainly — even when every Route D headless check passed. Never call a DRAFT ONLY artifact "ready", "working", "finished", or "live" — it is a draft awaiting proof. A successful build does not prove the app works, and a passed headless check does not prove the render works.

## Rules that never bend

- **Probe before building.** No phase starts until the capability probe has recorded which tools and renders this environment actually has. A missing artifact tool or browser is a fact to route around, not a surprise at delivery.
- **Spec before build.** No artifact work starts until the spec file exists with the route decided. A build without a spec is a guess.
- **One memorable job per artifact.** One main action carries the page; everything around it stays quiet and disciplined. If the user asks for three tools in one page, say so and split them or pick the one that matters.
- **Real content, real images.** Copy is written for the real subject before building. Photographs come from image-search or the user's own files. A stand-in image is labelled as one, never shown as the subject's real product, people, or place. Never invent reviews, quotes, customers, or figures.
- **No AI slop.** No excessive centered layouts, purple gradients, uniform rounded corners, or default Inter-everywhere look. If a design choice would fit any brief, it fits none — ground it in the subject. Where the brief pins a direction, follow it exactly, including when it asks for a default look.
- **Edit, don't rebuild.** An existing artifact is changed with `artifact.edit`. When the user reports that an artifact misbehaves or asks how it behaves, use `artifact.inspect` rather than reading its source yourself. Deleting an artifact is permanent — warn the user first, always.
- **Share only on ask.** Publish with `artifact.share` only when the user asks for a public link, and give them the exact URL it returns. Every publish and every later update needs a fresh one-tap approval; approvals never persist. A shared page serves a static snapshot — an app's saved data never leaves.
- **Never claim what wasn't run or seen.** No "it works" without a seen render. No price, availability, schedule, or account state presented as current unless the live source was checked for it. Estimates are labelled estimates.
- **Bengali where the user reads Bengali.** Study and exam material for the user is delivered in Bengali script, including the artifact's own copy when the artifact is study material. ShopExample, HSC Chemistry, and ExampleApp work keeps its own context: Vercel + Supabase is the preferred hosted stack, Stripe and Zapier are connected, and no secret, token, or password ever appears in chat, in a skill file, or in an artifact.

## What this skill is not

- It does not make static posters or print pieces — canvas-design owns those, with its own render gate.
- It does not design a page's look in isolation — frontend-design owns aesthetic direction, tokens, and layout; this skill consumes that design and builds + proves the working artifact. When a brief needs both, run frontend-design's phases first, then this skill's build phase.
- It does not build hosted production apps with a team, custom domain, or existing codebase — app-creation owns the hosted-builder choice, and this skill routes there instead of forcing an artifact.
- It does not scaffold a React + Vite + Tailwind + shadcn/ui project with shell scripts — that is the GitHub original's method, and it does not exist in Muse. Muse artifacts are built with the artifact tools; a React scaffold is not the deliverable.
- It does not test by reading source code — a build that compiles is not a build that works. Only a seen render proves it.
- It does not publish, email, message, or post anything without the user's explicit approval for that exact action.

## Examples

**Input:** "A Bengali HSC Chemistry revision quiz for Chapter 3 — periodic properties — with a score at the end."

**Spec:** User the user, studying for HSC Chemistry; one job: answer 10 questions, see a score. Route: static page (nothing needs saving). Copy in Bengali script. **Build:** `artifact.create_web_static` with the quiz, one question per screen, instant feedback, final score screen. **Verify:** Route A — answered all 10 on the live render, checked the empty state (no questions loaded) and the score screen, desktop + phone widths; layout PASS, interaction PASS, accessibility PASS. **Deliver:** card + VERIFIED label.

**Input:** "A habit tracker that remembers my streaks."

**Spec:** One job: tick today, see the streak. Route: fullstack app — streaks must persist, so a static page cannot do it. **Build:** `artifact.create_web_fullstack`. **Verify:** Route A — ticked a habit, reloaded, streak still there; empty state (no habits yet) renders with a clear first step. **Deliver:** card + VERIFIED label, and a plain note that it is private to the user and cannot be shared as a public link.

**Input:** "Make the ShopExample delivery-zone page public so investors can see it."

**Spec:** Route: static page (investors only read it). **Build:** `artifact.create_web_static`. **Verify:** render gate passes. **Deliver:** card + VERIFIED label — and the public link only after the user asks for it in so many words; `artifact.share` is not run on the strength of "so investors can see it" alone.

## Return contract

- Spec phase returns: the spec file path, the route (static / fullstack / hosted) with the one-line reason, and the one main job in one sentence.
- Build phase returns: the artifact slug, the kind built, and the exact prompt / source handed to the artifact tool — or, on the standalone-file fallback, `standalone_file:` the HTML path and `hosting:` standalone file (no artifact object), with no slug claimed.
- Verify phase returns: the render route used (A, B, C, D, or none), what was actually seen (slug + flows exercised, or the browser brief handed to the parent), the `headless:` evidence block when Route D ran (parse, JS syntax, data trace, logic execution, external-refs, secrets — each PASS / FAIL with the command run), the proof checklist (main flow, states, layout, interaction, accessibility — each PASS / FAIL / UNCHECKED), and the label VERIFIED or DRAFT ONLY.
- Deliver phase returns: the card presented, the label restated, the public URL only if shared, and anything the user still needs to do.
