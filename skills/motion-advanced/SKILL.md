---
name: motion-advanced
description: Advanced React/Next.js motion with motion/react — drag and drag-to-dismiss, reorderable lists, swipe/long-press gestures, imperative useAnimate sequences, motion values, text reveals, counters, SVG path drawing, and loaders. Use when standard patterns (motion-patterns) aren't enough; requires motion-foundations tokens and gates.
---

# Motion Advanced

Direct-manipulation and sequenced animation. The physics rule: things the user drags, flicks, or interrupts want springs and motion values; things that merely play want durations. All values still come from `motion-foundations` tokens/springs, and reduced-motion/low-end gates still apply.

## API picker

| Need | Reach for |
|---|---|
| Value that changes without re-rendering (drag position, scroll) | `useMotionValue` |
| Derived value (opacity from x, scale from scroll) | `useTransform` |
| Smooth a raw value (cursor follow, progress) | `useSpring` on a motion value |
| Multi-step sequence, interruptible | `useAnimate` with async/await |
| Declarative enter/exit/hover | Variants/props (motion-patterns) |

Motion values live outside React state: updating one doesn't re-render, which is why drag/scroll animations stay smooth. Create them with hooks at component top level — never `new MotionValue()` during render.

## Gestures and drag

- **Draggable card:** `drag` with `dragConstraints` (ref or bounds), `dragElastic` for resistance at edges, `whileDrag` scale/shadow lift. Snap back with the `release` spring via `dragSnapToOrigin` or animate on `onDragEnd`.
- **Drag-to-dismiss sheet:** drag on one axis only (`drag="y"`, constraints top 0), dismiss when offset *or* velocity passes an explicit threshold — combine both; velocity alone misfires on slow deliberate drags, offset alone misses flicks. Animate out, then unmount through `AnimatePresence`.
- **Reorderable list:** `Reorder.Group`/`Reorder.Item` with stable value keys; persist order on reorder end, not every intermediate change. Provide a non-drag alternative (buttons/keyboard) — drag-only reordering excludes keyboard and many touch users.
- **Swipe detection:** decide intent from offset + velocity thresholds, cancel cleanly when the gesture reverses, and don't fight vertical scroll — lock the axis or use touch-action appropriately.
- **Long press:** timer on pointer down, cancel on move/up/leave, visual progress feedback, and suppress the subsequent click. Clean up every listener/timer on unmount.

Test all of it on a real touch device or faithful emulation: thresholds and feel differ from mouse, and scroll interference only shows up there.

## Imperative sequences with useAnimate

```tsx
const [scope, animate] = useAnimate();
async function run() {
  await animate(scope.current, { opacity: 1, y: 0 }, springs.gentle);
  await animate(".badge", { scale: [1, 1.15, 1] }, { duration: motionTokens.duration.fast });
}
```
The scope ref must be attached to a mounted element before calling `animate`. Sequences are interrupt-safe: a new `animate` on the same target supersedes the running one — design for interruption (user navigates/taps mid-sequence) rather than assuming completion. Prefer declarative variants until sequencing genuinely needs imperative control.

## Text, numbers, SVG

- **Word/character reveal:** split into spans, stagger from tokens, keep the full text accessible (`aria-label` on the container, `aria-hidden` on fragments) and don't split in ways that break screen-reader order or copy/paste expectations. Cap character animation to short headlines.
- **Number counter:** animate a motion value and render via `useTransform` + `useMotionValueEvent`, formatting with tabular numerals; land exactly on the target value, and show the final value immediately under reduced motion.
- **SVG path draw-on:** animate `pathLength` 0→1 with `pathOffset` if needed. Morphing between paths requires equal command structure/count, otherwise it snaps — normalise paths first or cross-fade instead.
- **Progress ring:** stroke-dashoffset driven by a motion value; include a text equivalent of the percentage.

## Loaders and infinite animation

Spinners, shimmer skeletons, pulse dots: keep them subtle, match skeleton geometry to real content to avoid layout shift, and **pause when the tab is hidden** (`document.visibilityState`) and when off-screen — background tabs must not burn GPU. Button loading states preserve width/label space, disable repeat submission, and announce via `aria-busy`/live region where appropriate.

## Custom hooks

Hooks like scroll-reveal, hover-scale, or in-view-once must: guard browser globals for SSR, remove every listener/observer in cleanup, respect reduced motion internally so callers can't forget, and return stable values. If a hook needs tokens, import them — no local constants.

## Verification gate

- [ ] Drag/gesture tested with touch; thresholds explicit (offset + velocity).
- [ ] Keyboard/non-drag alternative exists for reorder and dismiss actions.
- [ ] Sequences survive interruption without stranded states.
- [ ] Infinite animations pause when hidden/off-screen; reduced motion honoured.
- [ ] Text effects remain accessible; counters land on exact values.
- [ ] No motion values recreated per render; listeners cleaned up (check unmount).

## Pitfalls

- State-driven drag (`useState` per pointer move) — re-render storm; use motion values.
- Dismiss thresholds tuned only with a mouse.
- `animate()` called before scope mounts, failing silently.
- SVG morphs between incompatible paths.
- Cursor followers/magnetic buttons on touch devices, where they only add jank — gate by pointer type.

## References
- `references/api-and-examples.md` — principles, 8 rules, API decision table, core concepts, example catalogue, non-goals.
- `references/worked-examples.md` — sheet/reorder/sequence end-to-end, anti-patterns, accessibility/performance, gate.
