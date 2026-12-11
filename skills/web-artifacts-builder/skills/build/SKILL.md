---
name: web-artifacts-builder-build
description: Phase 2 of web-artifacts-builder — build the artifact with Muse's artifact tools from the pinned spec, following the design tokens exactly. Use after the spec phase, when the route is decided.
---

# Build (Web Artifacts Builder, Phase 2)

Build the artifact the spec describes. This phase creates things; it proves nothing — verification is the next phase's job.

## Inputs

- The spec file from the spec phase: route, one main job, real content, language, budgets.
- Any frontend-design output for this brief (tokens, layout plan, copy) — follow it exactly; do not redesign on the fly. If no design exists and the brief needs one, the coordinator runs frontend-design first; this phase does not invent a design system mid-build.

## Steps

1. Read the spec in full. If the route is hosted, stop this phase and hand the build to app-creation with the spec attached — do not force an artifact.
2. For a new artifact, pass the user's exact request plus the spec to the artifact tool and follow `~/docs/artifacts.md`:
   - Static page: `artifact.create_web_static`.
   - Fullstack app: `artifact.create_web_fullstack`.
3. **Standalone-file fallback — when the spec route is "standalone file" (artifact create tools absent):** write the page as one self-contained HTML file under `~/workspace/` (e.g. `~/workspace/skills-fix-175/web-artifacts-builder/<slug>.html`). Rules: zero external references — no CDN, no `<script src>`, no `<link href>` to a remote host, no `http://` or `https://` URLs anywhere in the file; all CSS in one `<style>` block, all JS in one `<script>` block at the end of `<body>`; all data inline in the page (no fetch); charts as plain CSS bars, never a chart library. Record `standalone_file:` the path and `hosting:` standalone file (no artifact object). Never claim a slug exists.
4. For an existing artifact, change it with `artifact.edit` — never rebuild it from scratch. When the user reports misbehaviour or asks how it behaves, use `artifact.inspect` rather than reading its source yourself. (Both need the artifact tools; on the standalone-file route, edit the HTML file directly and re-verify.)
4. Keep content that comes from data or props dynamic. Use the original assets in their intended positions rather than redrawing them, and never use a screenshot as the implementation.
5. Keep implementation details out of the artifact's own copy unless they help its user decide something.
6. Build the main flow first, end to end, before any secondary feature. Secondary features wait until the main flow exists.
7. Real photographs come from image-search or the user's own files. A stand-in image is labelled as one, never shown as the subject's real product, people, or place.

## Rules

- Never scaffold a React + Vite + Tailwind + shadcn/ui project with shell scripts — that is the GitHub original's method and it does not exist in Muse. Muse artifacts are built with the artifact tools.
- Never copy a reference site's code, copy, or signature effect.
- No AI slop: no excessive centered layouts, purple gradients, uniform rounded corners, or default Inter-everywhere look where the brief leaves the axis free. Where the brief pins a direction, follow it exactly.
- One system: one button pair, one card style, one radius scale, one link look, one heading scale. Two boxes deep at most.
- Never claim the artifact works — that verdict belongs to the verify phase, after a render has been seen.
- Never put a secret, token, or password in the artifact or its prompt.
- A standalone file is a fallback, not a downgrade to hide: its return states the file path and that no artifact object exists, so the verify and deliver phases route correctly.

## Return contract

Return to the coordinator: `artifact_slug:` the slug, `kind:` static page / fullstack app / hosted, `prompt:` the exact prompt handed to the artifact tool, and `built:` what exists now, in one short list — with no claim about whether it works. On the standalone-file fallback, return instead: `standalone_file:` the HTML path, `kind:` standalone file, `hosting:` standalone file (no artifact object), and `built:` the same one-short-list — with no slug claimed and no claim about whether it works.
