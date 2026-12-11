---
name: remotion-best-practices-animate
description: Use when animating a Remotion video — Phase 2 of remotion-best-practices: the frame-based mental model, determinism rules, interpolate/spring/Easing animation, and Sequence/Series/TransitionSeries timing. Do NOT use for live website animation (that is browser animation, not Remotion) or for scaffolding compositions (use the create phase).
---

# Animate (Remotion Best Practices, Phase 2)

Make things move — using only the frame number. Every rule here exists because frames are captured independently and possibly in parallel: there is no continuous time during rendering.

## Inputs

- The scene list and composition registrations from the create phase.
- The components to animate, and the motion the user described for each (entrance, exit, emphasis, transition between scenes).
- Any existing animation code to review — the determinism checklist in step 5 applies to it as well.

## Steps

1. **Read the frame, nothing else.** Every animated component starts with `const frame = useCurrentFrame()` and `const { fps, durationInFrames, width, height } = useVideoConfig()`. Convert seconds to frames as `seconds * fps` and frames to seconds as `frame / fps`. At 30 fps, frame 0 is t=0s, frame 30 is t=1s, frame 60 is t=2s. Keep `useCurrentFrame()` in the smallest component that needs it — extract frame-dependent pieces (titles, overlays, audio volume) into their own components instead of subscribing the whole scene, or unrelated descendants re-render on every frame.
2. **Map frames to values with `interpolate()`.** `interpolate(frame, [inputRange], [outputRange], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })` is the primary animation primitive. Always clamp both sides unless overshoot is intentional — unclamped interpolations are the most common source of elements flying off-screen before or after their animation window. Input ranges must be monotonically increasing. Multi-stop ranges express keyframes: `interpolate(frame, [0, 20, 80, 100], [0, 1, 1, 0])` fades in, holds, fades out. Add easing with `Easing` from `remotion` (`Easing.out(Easing.cubic)` is the most common). Keep the `interpolate()` call inline in the `style` prop so Studio can edit it, and prefer the `scale`, `translate`, and `rotate` CSS properties over `transform` strings.
3. **Use `spring()` for natural motion.** `spring({ frame, fps, config: { damping: 200 } })` returns a value travelling from 0 to 1 with physics. `damping: 200` is smooth with no overshoot and is the default for UI entrances; lower damping is bouncier. Always pass `fps` from `useVideoConfig()` — a spring feels wrong at a different fps without it. Use `durationInFrames` on the spring (v4) to fit it into a fixed slot. Combine the two primitives: drive `interpolate` with a spring's output to map 0–1 onto any range. Use `spring()` for entrances, bounces, and scale-ups; use `interpolate()` for precise control, linear movement, progress bars, and timed sequences.
4. **Time scenes with `Sequence`, `Series`, and transitions.** `<Sequence from={N} durationInFrames={M}>` shifts its children's local frame to 0 at frame N and unmounts them outside the window — inside a Sequence, `useCurrentFrame()` returns the local frame, so write child animations starting at 0. Use `premountFor={frames}` when children load assets, so they mount invisible before appearing. `<Series>` with `<Series.Sequence durationInFrames={...}>` chains scenes back-to-back without manual offset arithmetic; a negative `offset` overlaps scenes. Stagger repeated elements by rendering each in its own Sequence or by offsetting the frame per index. For animated scene transitions use `@remotion/transitions` (`<TransitionSeries>` with `fade()`, `slide()`, `wipe()`, `flip()`, or `clockWipe()`) instead of hand-rolling crossfades.
5. **Run the determinism checklist on every animated file before handing it over.** Each item is a failure, not a preference:
   - No `Math.random()` — use `random(seed)` from `remotion` with a stable seed per element (`random(`particle-${i}`)`).
   - No `Date.now()`, `new Date()`, or `performance.now()` influencing visuals.
   - No CSS `transition` or `animation` properties, and no Tailwind animation classes — set styles directly from interpolated values each frame. CSS transitions doing the work in the browser is the classic "looks fine in preview, linear in output" bug.
   - No `useEffect`-driven animation state (counters, tick loops). Derive everything from `useCurrentFrame()`.
   - No `setTimeout` or `requestAnimationFrame`.
   - Async data inside a component is wrapped in `delayRender()` / `continueRender()` (and `cancelRender(err)` on failure) — and `calculateMetadata` is preferred over in-component fetching, because it runs once instead of once per render instance.

## Return contract

Return to the coordinator:

- `animations:` per scene, the motion applied (primitive, input/output ranges, easing or spring config).
- `timing:` the Sequence/Series structure with start frames and durations.
- `determinism:` the checklist result — pass, or each violation with file, line, and the exact fix.
- `known_gaps:` any motion the user asked for that this phase could not express with frame-based animation, stated plainly.

## Rules

- Motion derives from `frame` and nothing else. If a value cannot be computed from the frame number, it does not belong in the video.
- Clamp every interpolation unless overshoot is explicitly wanted and named.
- Never use CSS transitions, Tailwind animation classes, timers, or wall-clock time in Remotion code.
- Never animate a live website with this phase — Remotion renders video files; browser animation is a different job.
- A spring without `fps` is a bug, not a style choice.
