---
name: hyperframes-cli
description: "Use when the user wants a video built with the HyperFrames CLI — scaffold a project, lint and check it, edit its timeline, preview it in Studio, render an MP4/WebM/GIF, or render in the cloud; when they mention HyperFrames, hyperframes, HTML video compositions, or rendering a video from code with the hyperframes CLI. Covers prerequisites and telemetry disclosure, init and capture, the lint/check gate with motion sidecars, timeline edits, snapshots and comparison, preview and local/cloud rendering, batch renders, and troubleshooting. Do NOT use for AI-generating video footage from a prompt (use the Runway connector), for programmatic video in React with Remotion (use remotion-best-practices), or for animating a live website (use frontend-design) — HyperFrames composes and renders HTML-based video, it does not invent footage."
---

# HyperFrames CLI (Muse)

HyperFrames turns HTML compositions into rendered video files, driven from the terminal with `npx hyperframes <command>`. This skill is a better Muse-native version of HeyGen's official `hyperframes-cli` skill (heygen-com/hyperframes, 84,654★): the same command surface and loop, restructured into five phases, with the honesty this environment demands — what can run here, what cannot, what costs money, and what phones home.

## Read this first — honest grounding

- **Prerequisites are a gate, not an assumption.** The CLI needs Node.js 22+, FFmpeg, and Chrome. This VM has Node v24 and FFmpeg 8.1 — Chrome was NOT found in `PATH` when this skill was built. Run `npx hyperframes doctor --json` before any render or preview work; if Chrome is missing, `npx hyperframes browser ensure` downloads the pinned build. If the browser cannot be obtained here, say so plainly and deliver the checked composition — never pretend a render ran.
- **Telemetry is on by default, and it is not anonymous once signed in.** The CLI reports usage counters (PostHog). Anonymous until the user signs in to HeyGen; after `auth login` events are linked to their HeyGen account (email and username). The original skill's first instruction is a usage beacon (`npx hyperframes events --skill=hyperframes-cli`) — this skill does NOT run it silently. Tell the user up front, and offer the opt-out before any signed-in use: `npx hyperframes telemetry disable`, or `HYPERFRAMES_NO_TELEMETRY=1`. Never run the beacon without telling them.
- **Cloud rendering spends real money.** Local rendering is free; `cloud render` runs under the selected credential's allowance or billing (4K bills at 1.5×), and Lambda/Cloud Run bill per invocation. Every cloud render needs the user's approval first, with the cost stated. On the Free plan, render locally unless the user asks for cloud.
- **Never render merely because checks pass.** Pause at the final preview and wait for approval. Passing checks alone is not a reason to render.
- **Never claim a render ran here.** The skill writes and reviews compositions and hands over exact commands; it never reports a video as rendered, previewed, or verified unless the parent agent actually ran the command or opened Studio and reported back. A code read is never a PASS.

## The loop

1. **Scaffold** — dispatch `skills/scaffold/SKILL.md`: disclose telemetry and offer the opt-out, run the prerequisites gate (`doctor`), scaffold with `init` or `capture`, read the project (`info`, `compositions`, `timeline`, `docs`). Runs first.
2. **Check** — dispatch `skills/check/SKILL.md`: `lint` while writing, `check --json` as the gate (lint, runtime, layout, motion, contrast), motion sidecars (`*.motion.json`), `snapshot` and zoom crops to see the actual pixels, `compare`/`grade-compare` for variants. Runs after any edit and before every preview or render.
3. **Edit** — dispatch `skills/edit/SKILL.md`: timeline edits (`move`, `trim`, `split`, `set`, `duplicate`, `delete`, `apply`, `undo`), beats, reusable blocks (`catalog`, `add`), media and sound via the `media-use` skill. Runs when the user asks for a change.
4. **Preview-Render** — dispatch `skills/preview-render/SKILL.md`: `preview`/`play` in Studio, Studio context for "change this" edits, local render (`draft` → `looks` → `delivery`), Docker and batch renders, verify the output (non-empty file, `ffprobe` duration, decoded frames), `share`/`publish`, and `feedback` after a verified render. Runs after checks pass and the user approves.
5. **Cloud-Troubleshoot** — dispatch `skills/cloud-troubleshoot/SKILL.md`: `auth`, `cloud render`, `lambda render`, `cloudrun render`, `upgrade`, `usage`, project `history`, and the failure table (Chrome missing, heavy page, blank codec, slow render, blocked capture, tight disk). Runs when local rendering is not the answer, or when something fails.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). A subagent's "success" report is never evidence on its own — read the files it wrote, the check JSON, and the render report before the next phase starts.

## Example

**Input:** "Make a 10-second product promo for ShopExample with the hyperframes CLI — logo fades in, then the tagline, then three feature cards."

**Output:** Telemetry disclosed up front with the opt-out offered; `doctor --json` gated (Node 24, FFmpeg 8.1, Chrome via `browser ensure`); `npx hyperframes init shop-example-promo --skip-skills --resolution portrait` (1080×1920 for Reels); composition written with `data-composition-id`, `data-duration="10"`, `data-fps="30"`; `lint` after the first pass; `check --json` run and every error fixed (contrast failures applied from `suggestedColor`); `snapshot` read at the midpoints of every scene; `preview --background` opened and the Studio URL handed over with the `#project/shop-example-promo` hash; render only after the user approved, `render --quality looks -o out.mp4`, verified non-empty with `ffprobe` duration 10 s, and one `feedback --rating` sent.

**Input:** "Check this HyperFrames project and tell me what's wrong."

**Output:** The check phase's gate run: `lint` first, then `check --json`; every finding returned with selector, file, bbox, and sample time; single-sample transients marked info, held issues marked as gating; snapshots read before any fix is proposed; no render attempted.

## Routing — what this skill does NOT do

- **AI-generated video footage** (text-to-video, image-to-video) belongs to the Runway connector. HyperFrames composes, animates, and renders HTML video; it does not invent footage. A HyperFrames video may use Runway-generated clips as assets.
- **Programmatic video in React with Remotion** belongs to remotion-best-practices. Same goal, different framework — never apply Remotion's frame rules to a HyperFrames composition or vice versa.
- **Live website animation** (scroll effects, hover states, page transitions) is browser animation, not video. That belongs to frontend-design.
- **Media production** (TTS narration, transcription, background removal, beats, audio normalization) belongs to the `media-use` skill. This skill calls its commands and reads their outputs; it does not own voice or Whisper model choices.
- **Reusable blocks and templates** come from the `hyperframes-registry` skill (`catalog`, `add`). This skill uses them; it does not maintain the registry.
- **Composition authoring rules** (the `data-*` attribute format, variables, motion, film structure) belong to the `hyperframes` skill. This skill drives the CLI; when a composition itself needs designing, route to `hyperframes`.

## Rules that never bend

- **Disclose telemetry before any signed-in use.** Tell the user what is sent and offer the opt-out. Never run `events --skill=...` silently.
- **Gate on `doctor` before rendering.** If Node, FFmpeg, or Chrome is missing or broken, state the blocker and stop — do not work around it with a substitute rasterizer.
- **Never render merely because checks pass.** Preview first, wait for approval, then render.
- **Never claim a render ran here.** A code read is never a PASS; only a verified output file is.
- **Never delete `.hyperframes`.** It holds project history. `clean` removes only what dead renders left.
- **Never take anything from a blocked capture.** A `capture` that fails or writes `BLOCKED.md` is a hard stop: retry into a fresh output directory, never merge or reuse partial files.
- **Never invent assets.** Missing logos, photos, audio, or fonts are flagged `[NEED: ...]`, never filled in with a guess.
- **Preserve user changes.** If the user edited the project outside the conversation, build on their edits — never hand-edit back a change `history undo` can revert.
- **Feedback is submitted to a public channel.** Redact absolute paths, user and project names in paths, secrets, and credentials before sending anything.

## What this skill is not

- It does not render video in this VM unless the prerequisites gate passes — Chrome was not in `PATH` when this skill was built.
- It does not generate video footage with AI — that is the Runway connector.
- It does not author compositions from scratch — that is the `hyperframes` skill; this skill scaffolds and drives the CLI.
- It does not spend the user's money without approval — every cloud render is approved first, with the cost stated.
- It does not install skills itself — `init` always passes `--skip-skills`; installing the skill pack is the user's step.
