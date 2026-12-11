---
name: remotion-best-practices
description: "Use when the user wants a video built programmatically with Remotion in React — a promo video, launch video, data-driven or templated video, animated title card, product video, or an MP4/WebM/GIF rendered from code; when they mention Remotion, programmatic video, video in React, or rendering a video from components. Covers the frame-based mental model, compositions, deterministic rendering, interpolate/spring animation, Sequence/Series timing, assets and audio, performance, and CLI rendering. Do NOT use for animating a live website (scroll effects, hover states, page transitions — use frontend-design or GSAP-style browser animation instead), or for AI-generating video footage from a prompt (use the Runway connector — Remotion composes and renders code-driven video, it does not invent footage)."
---

# Remotion Best Practices (Muse)

Remotion turns React components into rendered video files. Every rule in this skill exists for one reason: rendering happens frame by frame in headless browser instances, so anything non-deterministic or time-based instead of frame-based produces flicker, desync, or broken renders. A video is a pure function of the current frame: `frame -> pixels`. The same frame number must always produce the same image, on any machine, at any time, in any order.

This skill is a synthesis of Remotion's own official agent skills (`remotion-dev/skills`, v4.0.543: `remotion-best-practices`, `remotion-create`, `remotion-markup`, `remotion-studio`, `remotion-render`), the best community Remotion skills, and the official docs at remotion.dev. It is written for Muse: it says plainly what can be done here and what cannot, instead of assuming a local Node toolchain.

## The loop

1. **Create** — dispatch `skills/create/SKILL.md`: scaffold the project (or use the existing one), design the video, register compositions and stills, parameterize with Zod schemas, derive duration and props with `calculateMetadata`. Runs first.
2. **Animate** — dispatch `skills/animate/SKILL.md`: the frame-based mental model, determinism rules, `interpolate`/`spring`/`Easing`, `Sequence`/`Series`/`TransitionSeries` timing. Runs after create; can run in parallel with media once the scene structure exists.
3. **Media** — dispatch `skills/media/SKILL.md`: assets in `public/` via `staticFile()`, media components (`<Video>`/`<Audio>` from `@remotion/media`, `<CanvasImage>`, `<AnimatedImage>`), fonts, audio volume and trimming, captions. Runs after create; can run in parallel with animate.
4. **Render** — dispatch `skills/render/SKILL.md`: preview in Remotion Studio first, render only when the user explicitly asks, stills and frame ranges, codecs, concurrency and performance, diagnostics for the common pitfalls. Runs last.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). A subagent's "success" report is never evidence on its own — read the files it wrote and the render report before the next phase starts.

## Example

**Input:** "Make a 10-second promo video for ShopExample — logo fades in, then the tagline, then three feature cards sliding in one by one, 1080x1920 for Reels."

**Output:** A Remotion project (`npx create-video@latest --yes --blank shop-example-promo`), `src/Root.tsx` with a `Promo` composition (`1080x1920`, `30 fps`, `300` frames), one `Sequence` per beat (logo 0–60, tagline 60–150, cards staggered 150–300), every motion driven by `useCurrentFrame()` with clamped `interpolate`/`spring` (damping 200), assets in `public/` via `staticFile()`, Studio preview opened before any render, and `npx remotion render Promo out/shop-example-promo.mp4` handed over as the exact command with the render report saved.

**Input:** "Review this Remotion component — the title jumps on some frames."

**Output:** The animate phase's determinism checklist applied to the file: the fault found (an unclamped `interpolate` with no `extrapolateRight`, plus a `Math.random()` in a particle list), the exact fix quoted (`extrapolateLeft: "clamp", extrapolateRight: "clamp"` and `random(`particle-${i}`)` with a stable seed), and a note that the fix must be verified with a still render of the affected frames, not by reading the code again.

## Routing — what this skill does NOT do

- **Live website animation** (scroll effects, hover states, page transitions) is browser animation, not video. That belongs to frontend-design or a GSAP-style approach — never apply Remotion's frame rules to a running web page.
- **AI-generated video footage** (text-to-video, image-to-video) belongs to the Runway connector. Remotion composes, animates, and renders code-driven video; it does not invent footage. A Remotion video may use Runway-generated clips as assets.
- **General React code quality** (hooks, state, component structure beyond video) belongs to react-best-practices. This skill covers only the rules that exist because frames render independently.
- **Web app verification** (does a built app work in a browser) belongs to webapp-testing. Rendering a video and testing a web app are different jobs.
- **Map animations, captions, and SaaS architecture** are advanced topics: the skill points to the official Remotion docs for them (maps, captions, `<Player>`/Lambda) instead of inventing rules for them.

## Rules that never bend

- **A video is a pure function of the frame.** No `Math.random()`, no `Date.now()`, no `new Date()`, no `performance.now()` influencing visuals, no `setTimeout`, no `requestAnimationFrame`, no CSS `transition` or `animation`. All motion derives from `useCurrentFrame()`. Use `random(seed)` from `remotion` with a stable seed per element.
- **Always clamp unless overshoot is intentional.** Every `interpolate()` carries `{ extrapolateLeft: "clamp", extrapolateRight: "clamp" }` unless the phase explicitly says overshoot is wanted. Unclamped interpolations are the most common source of elements flying off-screen.
- **Preserve user changes.** If the user edited the code outside the conversation, do not overwrite it — assume the change was intentional or ask for confirmation.
- **Preview before rendering.** Open Remotion Studio and confirm the preview loads before any render. Render only when the user explicitly asks ("render it", "export", "give me the MP4").
- **Never claim a render ran here.** This VM has no Remotion runtime, no Node toolchain guarantee, and no headless Chromium for Remotion. The skill writes and reviews Remotion code and hands over exact commands; it never reports a video as rendered, previewed, or verified unless the parent agent actually ran the command or opened Studio and reported back. A code read is never a PASS.
- **No invented assets.** Never invent a logo, photo, audio file, or font and present it as the user's own. Missing assets are flagged `[NEED: ...]`, never filled in with a guess.
- **Durations in terms of fps.** Express every duration as `fps * seconds`, never magic frame counts, so the video stays correct if the frame rate changes.

## What this skill is not

- It does not render video in this VM — there is no Remotion runtime here. It writes correct code and exact render commands.
- It does not animate live websites — that is browser animation, not Remotion.
- It does not generate video footage with AI — that is the Runway connector.
- It does not cover map animations, caption pipelines, or Remotion SaaS/Lambda architecture in depth — it routes those to the official Remotion docs.
