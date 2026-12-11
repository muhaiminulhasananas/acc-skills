---
name: web-artifacts-builder-spec
description: Phase 1 of web-artifacts-builder — pin the brief, the one main job, the real content, and the route (static page, fullstack app, or hosted builder) into a spec file before anything is built. Use when starting a web artifact, before any build work.
---

# Spec (Web Artifacts Builder, Phase 1)

Pin down what is being built and where it will live. Nothing is built until this spec exists.

## Inputs

- The user's request, in their own words.
- Memory first: check `muse.memory_search` for what is already known about the subject (the user's projects, study material, preferences) before asking the user anything. The user's own records outrank a web guess.
- Any existing artifact: when the artifact tools exist, get its slug and current state with `artifact.status` before deciding to extend it — extend what already exists unless it cannot meet the need. When they do not exist, there is no existing artifact to extend; record that.

## Steps

1. **Probe the environment first** (main skill step 0) and record it in the spec as `environment:` — (a) artifact create tools present or absent (`artifact.create_web_static`, `artifact.create_web_fullstack`, `artifact.edit`, `artifact.inspect`, `artifact.status`; in a headless subagent only `restore` / `share` / `unshare` may exist); (b) browser binary present or absent (`which chromium chromium-browser google-chrome firefox`); (c) subagent spawning available or not. The probe decides the route fallback and the verify route — record both decisions in the spec so no later phase has to guess.
2. Pin the brief: who will use it, what they need to do with it, and what a good result looks like. If the brief leaves the subject vague, propose one concrete subject and one primary job — never build for a vague subject.
2. Name the one main job in one sentence. If the request holds three tools in one page, say so: split them or pick the one that matters, and record the decision.
3. List the real content the artifact needs: names, dates, prices, copy, photographs. Note what is missing and who supplies it — never invent reviews, quotes, customers, or figures to fill a gap.
4. Decide the route with the table in the main skill:
   - Static page (`artifact.create_web_static`) when nothing the visitor enters needs to be saved and the create tools exist.
   - Standalone file (fallback) when the artifact create tools are absent: a self-contained HTML file in `~/workspace/` with zero external references. This covers a static page only — never a fullstack app (see below).
   - Fullstack app (`artifact.create_web_fullstack`) when entries must persist across visits — only when the create tools exist. When they are absent, stop: a fullstack app cannot be built in this environment, and a standalone file with localStorage is not a fullstack app. Say so and hand the brief to a browser-capable agent.
   - Hosted builder (Lovable, Replit, Vercel) when other people must use it and save entries, or it needs a custom domain, a team, or an existing codebase.
   - If the request needs both a public link AND saved entries, stop: explain the tradeoff and let the user choose. Record the choice; do not silently pick one.
5. Decide the language of the artifact's own copy. Study and exam material for the user is in Bengali script; anything else follows the user's language for that artifact.
6. Set the budgets: at most 2 verify-and-fix rounds before reporting back with the open items instead of looping; at most 1 route change after the build starts (a second change means re-spec, not a patch).
7. Save the spec as a `.md` file under `~/workspace/` and report its path.

## Rules

- Ask one question when the audience is unclear — whether the artifact is only for the user or open to others decides the route. Ask nothing else the memory or the request already answers.
- A form, a shared spreadsheet, or a tracker can meet a simple collection need with less to maintain than an app — say so when it fits, and let the user choose.
- Never promise a public link for a fullstack app, and never promise saved entries for a static page.
- Never put a secret, token, or password in the spec or anywhere else.

## Return contract

Return to the coordinator: `spec_file:` the `.md` path, `route:` static / standalone file / fullstack / hosted with the one-line reason, `main_job:` the one main job in one sentence, `environment:` the probe result (artifact tools present/absent, browser present/absent, spawning available/not), and `missing_content:` what is still needed and from whom.
