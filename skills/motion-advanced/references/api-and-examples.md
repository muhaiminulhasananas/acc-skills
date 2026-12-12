# Advanced Motion APIs and Examples (motion/react)

Requires `motion-foundations` (tokens, springs, `useSafeMotion`, SSR
guards) set up first; standard patterns (button, modal, stagger, page
transitions, scroll reveals) belong to `motion-patterns` — reach here only
when those aren't enough. Outputs: drag/dismiss/reorder, gesture hooks,
text reveals/counters, SVG draw/morph/progress, custom hooks
(`useScrollReveal`, `useHoverScale`, `useNavigationDirection`,
`useInViewOnce`), imperative `useAnimate` sequences, loaders.

## Principles

Physics-based motion (`useSpring`, `springs.*`) feels natural for direct
manipulation; duration tweens suit discrete state. `useMotionValue` +
`useTransform` derive values without re-renders. `useAnimate` sequences are
imperative and interrupt-safe — calling `animate()` mid-flight cancels the
previous animation. Motion values are SSR-safe, no hydration errors.

## Rules (violations are review findings)

1. Drag tested on touch devices, not just mouse — feel/thresholds differ.
2. Infinite animations pause when hidden (`visibilitychange` /
   `document.visibilityState === "hidden"`).
3. Dismiss/swipe decisions check **both** `info.offset` and `info.velocity`
   in `onDragEnd`.
4. `useAnimate` scope ref attached to a mounted element; calling `animate()`
   before mount fails silently — call inside effects/handlers after mount.
5. Motion values never recreated on render: `useMotionValue(0)`, never
   `new MotionValue(0)` in a component body.
6. No inline magic durations (`transition={{ duration: 1.2 }}`); use tokens
   (`motionTokens.duration.crawl`, `springs.*`).
7. Custom hooks clean up: every `window.addEventListener` paired with
   `removeEventListener`; animation controls stopped on unmount.
8. SVG morph only between paths with equal commands; normalise first.

## Choosing the API

| Scenario | API |
|---|---|
| Drag with physics on release | `drag` + `dragTransition: springs.release` |
| Reorderable list | `Reorder.Group` + `Reorder.Item` |
| Dismiss on drag | `drag="y"` + `onDragEnd` offset+velocity |
| Swipe left/right | `drag="x"` + `onDragEnd` offset+velocity |
| Long press | `useLongPress` hook |
| Smoothed continuous value | `useSpring` |
| Derived value | `useTransform` |
| Multi-step sequence | `useAnimate` with async/await |
| One-shot imperative | `animate()` from `motion` |
| Word-by-word text | Stagger on `inline-block` spans |
| SVG draw-on | `pathLength` 0 → 1 |
| SVG morph | `d` tween, equal commands |
| Circular progress | `strokeDashoffset` tween |

`useSpring` vs spring transition: `useSpring` for continuous pointer-tracked
values (cursor follower), updates every frame, interrupts smoothly from
current velocity; `transition: springs.*` for discrete state changes,
triggered by state, restarts from current value.

## Core concepts

```tsx
const x = useMotionValue(0)
const opacity = useTransform(x, [-200, 0, 200], [0, 1, 0])  // no re-render
const [scope, animate] = useAnimate()  // imperative sequences on scope ref
```

## Example catalogue (shapes to implement)

- **Draggable card:** `drag`, `dragConstraints` (±100 both axes),
  `dragElastic={0.1}`, `dragTransition={springs.release}`, tokens imported
  from `@/lib/motion-tokens`.
- **Drag-to-dismiss sheet:** `y = useMotionValue(0)`,
  `opacity = useTransform(y, [0, 200], [1, 0])`, `drag="y"`,
  `dragConstraints={{ top: 0 }}`, dismiss on offset OR velocity threshold,
  else spring back.
- **Reorderable list:** `Reorder.Group axis="y" values={items}
  onReorder={setItems}` with `Reorder.Item key value`; stable keys are
  identity — index keys break reorder animation.
- **Swipe detection:** `drag="x"`, constraints `{left: 0, right: 0}` so it
  snaps back, decide in `onDragEnd` from offset+velocity.
- **Long press hook:** timer ref (`useRef<ReturnType<typeof setTimeout>>`),
  default 600ms, cancel on pointer up/leave/move, cleanup on unmount.
- **Word-by-word reveal:** split words into `inline-block` spans, stagger
  variants (`opacity 0→1, y→0`, `springs.gentle`); preserve accessible text
  (aria-label on container, spans aria-hidden) and reduced-motion fallback.
- **Number counter:** animate a motion value, write formatted text via ref
  in `useEffect` subscription — no state per frame; respect reduced motion
  by jumping to final value.
- **SVG path draw-on:** `pathLength` 0→1 with spring/token transition;
  **stroke progress ring:** circumference math + `strokeDashoffset` tween,
  rotate -90° to start at top.
- **useScrollReveal hook:** `useScroll({ target: ref, offset: ["start end",
  "end start"] })`, opacity over `[0, 0.3]`, y from `motionTokens.distance.lg`
  to 0; returns `{ref, style}`.
- **Cursor follower:** motion values initialised off-screen (-100), springed
  (`useSpring(x, springs.gentle)`), `mousemove` listener in effect with
  cleanup; disable on touch/reduced-motion.
- **Shimmer skeleton:** `useAnimation` controls, relative overflow-hidden
  muted surface, gradient sweep; pause when hidden (Rule 2); aria-busy.
- **Button loading state:** `AnimatePresence mode="wait"` swapping label and
  spinner with opacity, `springs.snappy`; keep button width stable, disable
  during loading, announce state.
- **Infinite animation with visibility pause:** controls + `visibilitychange`
  listener stopping/starting; cleanup removes listener and stops controls.
- **End-to-end sheet:** combines `useMotionValue`, `useTransform`,
  `useSafeMotion(motionTokens.distance.xl)` for reduced motion,
  `AnimatePresence` backdrop+sheet exit, drag-to-dismiss, token springs —
  the integration shape for real features.

## Constraints / non-goals

Token/spring definitions → motion-foundations. Standard UI patterns →
motion-patterns. Not CSS-only/Tailwind `animate-*` without motion/react, not
canvas/WebGL (Three.js/Pixi), not full drag-and-drop systems with external
state managers (dnd-kit etc.), not game loops/frame-by-frame animation.
Pinch is outlined via gesture hooks only; complex multi-touch belongs to a
dedicated gesture library decision.
