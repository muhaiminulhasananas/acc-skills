---
name: motion-patterns
description: Animate standard React/Next.js UI — buttons, modals, toasts, staggered lists, accordions, expanding cards, page transitions, scroll reveals — using motion/react with shared tokens/springs and correct AnimatePresence exit behaviour. Use when animating a specific component; set up tokens first with motion-foundations, and reach for motion-advanced for drag/gestures/SVG.
---

# Motion Patterns

Copy-adaptable patterns for everyday UI animation. Every value comes from the shared tokens/springs (`motion-foundations`); patterns here decide *structure* — presence, variants, layout — not new numbers.

## Rules that make exits work

1. Conditional renders that animate out need three things together: an `AnimatePresence` wrapper, a stable `key` on its direct child, and an `exit` prop on that child. Miss any one and the exit silently never plays.
2. Define `exit` when you define `initial`/`animate` — exits are part of the pattern, not an afterthought. Exits are shorter/quieter than enters.
3. `mode="wait"` for page transitions and one-at-a-time swaps; `mode="sync"` when overlap is fine (toasts, list items); `mode="popLayout"` when removed items should let siblings reflow immediately.
4. `layout` animates an element's own size/position change; `layoutId` links two elements across renders (shared-element transition). Keep `layout` to small subtrees — large nested trees get explicit transforms instead. Use `layout="position"` on text inside expanding containers to avoid distorted reflow.
5. Stagger intervals 0.05–0.10s: below feels mechanical, above feels sluggish. Cap total stagger for long lists (animate the first screenful).
6. Scroll reveals fire once (`viewport={{ once: true }}` with a sensible margin); replaying on every scroll-past is noise.
7. Reduced motion: transforms off via the foundation hook, fades only.

## Pattern picker

| Situation | Pattern |
|---|---|
| Appears/disappears | `AnimatePresence` + key + exit |
| List entrance | Variants with `staggerChildren` |
| Route change | Page-transition wrapper, `mode="wait"`, keyed by pathname |
| Size change in place | `layout` |
| Same element, new context | `layoutId` |
| Enters on scroll | `whileInView` + `viewport once` |
| Value tied to scroll | `useScroll` + `useTransform` (e.g. progress bar `scaleX`) |

## Core patterns

**Button feedback** — hover/tap scale from tokens, snappy spring, focus-visible ring untouched by animation:
```tsx
<motion.button whileHover={{ scale: motionTokens.scale.pop }}
               whileTap={{ scale: motionTokens.scale.press }}
               transition={springs.snappy} />
```

**Stagger list** — container variants orchestrate, item variants move:
```tsx
const list = { hidden: {}, show: { transition: { staggerChildren: 0.07, delayChildren: 0.05 } } };
const item = { hidden: { opacity: 0, y: motionTokens.distance.md },
               show: { opacity: 1, y: 0, transition: springs.gentle } };
<motion.ul variants={list} initial="hidden" animate="show">
  {items.map(i => <motion.li key={i.id} variants={item} />)}
</motion.ul>
```

**Modal** — overlay fade + panel scale/rise, wrapped in `AnimatePresence` at the call site. Animation never substitutes for dialog semantics: focus trap, Escape to close, scroll lock, `role="dialog"`, `aria-modal="true"`, focus returned to the trigger on close.

**Toast stack** — `mode="sync"`, `layout` on items so removal reflows smoothly, enter/exit from the same edge, auto-dismiss paused on hover/focus.

**Page transition (App Router)** — client wrapper keyed by `usePathname()`, `mode="wait"`, small `y` + opacity; keep it fast (`normal` duration max) so navigation never feels gated by animation, and skip it entirely under reduced motion.

**Scroll progress** — `const { scrollYProgress } = useScroll()` bound to `style={{ scaleX: scrollYProgress }}` with `origin-left`; transform-only, no re-renders.

**Accordion / expanding card** — animate height via the library's layout/height handling on a small subtree, or `AnimatePresence` + measured height; rotate the chevron with the same spring; keep content mounted-or-unmounted semantics accessible (`aria-expanded`, region labelling).

## Verification gate

- [ ] Every conditional animation has wrapper + key + exit; exits visibly play.
- [ ] No inline durations/springs — tokens only.
- [ ] Keyboard-only pass: focus visible, modal traps/returns focus, Escape works.
- [ ] Reduced-motion pass: no transforms, content never trapped invisible.
- [ ] Rapid toggling (open/close spam, fast navigation) doesn't strand elements mid-state.
- [ ] Long lists: stagger capped, scroll stays smooth.

## Pitfalls

- Index keys on animated lists — exits/reorders attach to the wrong item.
- `mode="wait"` on toasts (queueing delay) or `sync` on page transitions (overlapping pages).
- Animating `height: auto` by hand with layout properties instead of the library's mechanism.
- Page transitions so slow users perceive the app as laggy.
- Exit animations on elements whose parent unmounts instantly — presence must wrap at a level that survives.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
