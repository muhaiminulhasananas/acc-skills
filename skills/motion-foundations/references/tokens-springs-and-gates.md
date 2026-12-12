# Tokens, springs, runtime gates, and SSR safety

Companion to the main skill: the foundation layer every other motion skill
inherits. Load before any animation work — starting an animated component,
setting up tokens/springs/easings, implementing `prefers-reduced-motion`,
debugging hydration mismatches from initial states, or deciding whether an
animation should exist at all. Downstream `motion-patterns` (button, modal,
stagger, page transition, scroll) and `motion-advanced` (drag, gestures,
SVG, text, `useAnimate` sequences, custom hooks) consume these values and
never redefine them. Out of scope: CSS-only/Tailwind `animate-*` without
`motion/react`, third-party libraries (GSAP, anime.js), and motion design
decisions about what to emphasize.

Outputs of this layer: a shared `motionTokens` object (duration, easing,
distance, scale), a `springs` preset map (5 named configs), a
`shouldAnimate()` gate used by all components, accessibility defaults via
`useReducedMotion`, and SSR-safe initial states with zero hydration warnings.

## Principles

Motion must guide attention, communicate state, or preserve spatial
continuity — otherwise remove it. Responsiveness outranks smoothness: a
60 fps animation that delays input is worse than none. Motion degrades
gracefully; it must never vanish abruptly in a way that shifts layout or
confuses orientation.

## The eight non-negotiable rules

1. `motion/react` only. Never import `framer-motion`; never mix both in one
   tree.
2. `initial` must match server output. Server renders `opacity: 1` →
   `initial` is `opacity: 1`. No exceptions.
3. Reduced motion overrides everything: when `useReducedMotion()` or
   `prefersReduced` is true, all transforms are disabled; opacity-only fades
   at ≤ 0.2s are the only permitted fallback.
4. Never animate layout properties: `width`, `height`, `top`, `left`,
   `margin`, `padding` are banned from `animate`. Transform and opacity only
   (e.g. `scaleX` instead of animating width).
5. All token values come from `motionTokens`; hardcoded durations/easings in
   components are forbidden.
6. All spring configs come from the `springs` map; inline
   `stiffness`/`damping` forbidden.
7. `"use client"` on every file importing `motion/react`.
8. Never read `window`/`navigator` at module level; guard with
   `typeof window !== "undefined"` (same for `navigator`).

## Token system (canonical values)

```ts
// lib/motion-tokens.ts
export const motionTokens = {
  duration: { instant: 0.08, fast: 0.18, normal: 0.35, slow: 0.6, crawl: 1.0 },
  easing: {
    smooth: [0.22, 1, 0.36, 1],
    sharp:  [0.4, 0, 0.2, 1],
    bounce: [0.34, 1.56, 0.64, 1],
    linear: [0, 0, 1, 1],
  },
  distance: { xs: 4, sm: 8, md: 16, lg: 24, xl: 48 },
  scale: { subtle: 0.98, press: 0.95, pop: 1.04 },
}

export const springs = {
  snappy:  { type: "spring", stiffness: 300, damping: 30 },
  gentle:  { type: "spring", stiffness: 120, damping: 14 },
  bouncy:  { type: "spring", stiffness: 400, damping: 10 },
  instant: { type: "spring", stiffness: 600, damping: 35 },
  release: { type: "spring", stiffness: 200, damping: 20, restDelta: 0.001 },
}
```

Choosing a duration: `instant` tooltip/focus ring/badge; `fast` button
feedback, icon swap, chip toggle; `normal` modal open, card expand, element
enter; `slow` hero entrance, full-page transition; `crawl` deliberate
storytelling, sparingly. Choosing a spring: `snappy` default UI (buttons,
chips, nav); `gentle` cards/modals/panels landing softly; `bouncy` playful
empty states/onboarding; `instant` tooltips/popovers/dropdowns; `release`
drag release with natural physics.

## Runtime gates and priority order

```ts
// lib/motion-config.ts
export const motionConfig = {
  isLowEnd() {
    return typeof navigator !== "undefined" &&
      navigator.hardwareConcurrency <= 4
  },
  prefersReduced() {
    return typeof window !== "undefined" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches
  },
  shouldAnimate({ essential = false } = {}) {
    if (this.prefersReduced()) return false
    if (!essential && this.isLowEnd()) return false
    return true
  },
  duration() {
    return this.isLowEnd() || this.prefersReduced()
      ? motionTokens.duration.instant
      : motionTokens.duration.normal
  },
}
```

Disable animation entirely (`shouldAnimate()` false) when: reduced motion is
preferred; low-end device and the animation is non-essential; the element is
off-screen and will never enter the viewport; the animation is purely
decorative with no UX purpose. Priority, highest first: (1)
`prefers-reduced-motion: reduce` — no transforms, opacity ≤ 0.2s; (2) low-end
detection — shorter durations, drop non-essential animation; (3) design
preference.

## Accessibility helpers

```tsx
// hooks/use-reduced-motion.tsx
"use client"
import { useReducedMotion } from "motion/react"

export function useSafeMotion(fullY: number = 16) {
  const reduce = useReducedMotion()
  return {
    initial: { opacity: 0, y: reduce ? 0 : fullY },
    animate: { opacity: 1, y: 0 },
    exit:    { opacity: 0, y: reduce ? 0 : -fullY },
  }
}
```

CSS counterpart: under `@media (prefers-reduced-motion: reduce)`, transitions
collapse to `opacity 0.15s` and a utility class forces `transform: none
!important`. Tailwind counterpart: `motion-safe:animate-fade
motion-reduce:opacity-100`. Note the hook's `initial.opacity: 0` is for
client-mounted/AnimatePresence contexts; on SSR-rendered content rule 2 still
governs — see below.

## SSR / hydration safety

Wrong: server renders opacity 1 while `initial={{ opacity: 0 }}` → hydration
mismatch. Correct: defer to client mount (or AnimatePresence) with a mounted
flag — `initial={{ opacity: mounted ? 0 : 1 }}`, `animate={{ opacity: 1 }}`,
where `mounted` flips in `useEffect`. The first client render then matches
the server exactly, and animation starts after mount.

## End-to-end component pattern

A `FadeInCard` combining everything: `"use client"`; imports from
`motion/react`, tokens/springs, `useSafeMotion`, `motionConfig`; mounted
state via `useEffect`; `safeMotion = useSafeMotion(motionTokens.distance.md)`;
if `!motionConfig.shouldAnimate()` or not mounted, render a plain `<div>`
with children (content never depends on animation to exist); otherwise a
`motion.div` with safe initial/animate/exit, `transition={{ ...springs.gentle,
delay }}`, `whileHover` scale `motionTokens.scale.pop`, `whileTap` scale
`motionTokens.scale.press`. Props: `children`, optional `delay` default 0.

## Anti-pattern → rule → fix

| Anti-pattern | Rule | Fix |
|---|---|---|
| `from "framer-motion"` | 1 | `motion/react` |
| `initial={{ opacity: 0 }}` on SSR component | 2 | Mount guard |
| Skipping `useReducedMotion` | 3 | `useSafeMotion` hook |
| `animate={{ width: "100%" }}` | 4 | `scaleX` transform |
| Inline `duration: 0.4` | 5 | `motionTokens.duration.normal` |
| Inline stiffness/damping | 6 | `springs.snappy` etc. |
| Missing `"use client"` | 7 | Add directive |
| `navigator.hardwareConcurrency` at module level | 8 | `typeof` guard |

## Verification gate

- [ ] Grep: no `framer-motion`, no inline durations/springs, no layout props
      in `animate`, `"use client"` wherever `motion/react` is imported
- [ ] SSR pages hydrate with zero warnings; initial states match server HTML
- [ ] With reduced motion emulated: no transforms, opacity ≤ 0.2s only
- [ ] Low-end path (≤4 cores) drops non-essential animation, content intact
- [ ] Every animation justifies itself: attention, state, or continuity
