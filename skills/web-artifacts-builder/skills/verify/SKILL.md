---
name: web-artifacts-builder-verify
description: "Phase 3 of web-artifacts-builder — run the render gate on the built artifact: look at a render actually seen, check the main flow, states, layout, interaction, and accessibility, and label it VERIFIED or DRAFT ONLY. Use after every build and after every fix, before delivery."
---

# Verify (Web Artifacts Builder, Phase 3)

Prove the artifact works by looking at it rendered. The builder's word is never proof, and a build that compiles is not a build that works.

## Inputs

- The artifact slug and kind from the build phase.
- The spec file: the one main job and the route, which decide what "works" means.

## Steps

1. Run the render gate from the main skill, routes in order:
   - **Route A — live render (default).** Open the artifact's own rendered page and exercise it the way its user will: the main flow end to end, then the empty, loading, and error states, at the relevant screen sizes (desktop and phone widths at minimum).
   - **Route B — live-browser check.** When Route A is inconclusive, or the user asked for a screen-accurate check: write a short browser brief (artifact page URL, target size, flow to exercise, what to screenshot) and hand it to the parent agent — a subagent cannot run the live browser itself. Return `browser_brief:` and no verdict until the parent returns the screenshot.
   - **Route C — hosted deployment.** For a hosted-builder route: check the deployment status and run the main flow on the returned URL with the live browser before reporting it live. After an interrupted deployment, check the existing job before starting another.
   - **Route D — headless verification (fallback, when the probe found no browser binary and no live render is reachable).** Run each check below against the built file and record the command and its output. These prove the file is sound and its logic runs — they never score the five render checklist items, which stay UNCHECKED, and the label stays DRAFT ONLY.
     1. **HTML parses** — `python3` with `html.parser`: feed the whole file, record tag count and any parse error.
     2. **JS syntax** — extract each embedded `<script>` block to a temp file and run `node --check` on it.
     3. **Data trace** — recompute every sourced figure in the page from its source data (sums, percentages, bar widths, scores); record each recomputation, and flag any figure that cannot be traced.
     4. **Logic execution** — extract the page's logic (filters, sort, quiz scoring, state changes) and run it in node against a minimal DOM stub with real inputs; record the inputs tried and the outputs seen. A handler that exists in source but never ran is recorded as unrun, never as passed.
     5. **No external references** — grep the file for `src=` / `href=` / `http://` / `https://` outside comments; a standalone file must have zero.
     6. **No secrets** — grep for token / password / secret / key patterns; any hit stops the run.
     After Route D, still write the Route B `browser_brief:` — the render is unproven until a browser-capable agent runs it.
2. Score the proof checklist against what was actually seen, each item PASS / FAIL / UNCHECKED:
   1. **Main flow** — the one job from the spec completes end to end, with real content, on the running artifact.
   2. **States** — empty, loading, and error states each render sensibly; no blank page, no endless spinner, no raw error.
   3. **Layout** — every element inside the viewport at the checked sizes; no clipping, no overlap, no stray horizontal scroll.
   4. **Interaction** — every button, input, and control does what its label promises; nothing dead or misleading.
   5. **Accessibility** — text readable against its background, tap targets usable, keyboard focus visible, reduced-motion respected where motion exists.
3. Apply the label: all five PASS on a seen render → **VERIFIED**. Any FAIL → list the fixes, hand back to the build phase, and re-prove against a fresh render. Any UNCHECKED → **DRAFT ONLY**.
4. Respect the budget: at most 2 verify-and-fix rounds in one run. After the second failed round, stop and report the open items instead of looping.

## Rules

- Never score a checklist item from the source code or the build prompt — only from a render actually seen. Route D headless evidence is recorded in its own `headless:` block, never folded into the checklist.
- Never call a DRAFT ONLY artifact "ready", "working", "finished", or "live" — even when every Route D check passed.
- Never present a price, availability, schedule, or account state as current unless the live source was checked for it.
- A failed check is evidence, not a reason to soften the checklist — record it exactly as seen.

## Return contract

Return to the coordinator: `artifact_slug:` (or `standalone_file:` on the fallback route), `render_route:` A / B / C / D / none, `seen:` what was actually seen (slug + flows exercised) or `browser_brief:` the brief handed to the parent, `headless:` when Route D ran — parse, JS syntax, data trace, logic execution, external-refs, secrets, each PASS / FAIL with the command run and its output, `checklist:` main flow, states, layout, interaction, accessibility — each PASS / FAIL / UNCHECKED with one line of evidence, `label:` VERIFIED or DRAFT ONLY, and `open_items:` what still fails or was not checked.
