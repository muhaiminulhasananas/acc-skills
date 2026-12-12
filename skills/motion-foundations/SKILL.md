---
name: motion-foundations
description: Set up the shared motion layer for React/Next.js with motion/react — duration/easing/distance tokens, named spring presets, reduced-motion and low-end-device gates, and SSR/hydration-safe initial states. Use before building animated components, or when fixing hydration mismatches and inconsistent animation values. Component patterns live in motion-patterns; gestures/SVG in motion-advanced.
---

# Motion Foundations

Every animated component should draw its numbers from one place. This skill defines that place — tokens, springs, and the gates that decide whether animation runs at all — so downstream patterns inherit consistent, accessible motion instead of inventing values per file.

## First principle

Motion must guide attention, communicate state, or preserve spatial continuity. If it does none of these, delete it. Responsiveness outranks smoothness: an animation that delays input is worse than none.

## Non-negotiable rules

1. One library: `motion/react` (check the installed package/version — import paths have changed across releases; don't mix with the legacy `framer-motion` package in one tree).
2. `initial` must match server-rendered output, or hydration mismatches/flashes follow.
3. Reduced motion overrides everything: transforms off, at most a ≤0.2s opacity fade.
4. Animate `transform` and `opacity` only — never `width`, `height`, `top`, `left`, `margin`, `padding` (layout thrash).
5. Durations/easings come from tokens; springs from the preset map. No inline magic numbers in components.
6. `"use client"` on every file importing the motion library (Next.js App Router).
7. Never read `window`/`navigator` at module level; guard for SSR.

## Tokens and springs

```ts
// lib/motion-tokens.ts
export const motionTokens = {
  duration: { instant: 0.08, fast: 0.18, normal: 0.35, slow: 0.6, crawl: 1.0 },
  easing: {
    smooth: [0.22, 1, 0.36, 1],
    sharp: [0.4, 0, 0.2, 1],
    linear: [0, 0, 1, 1],
  },
  distance: { xs: 4, sm: 8, md: 16, lg: 24, xl: 48 },
  scale: { subtle: 0.98, press: 0.96, pop: 1.03 },
} as const;

export const springs = {
  snappy:  { type: "spring", stiffness: 320, damping: 30 },  // default UI
  gentle:  { type: "spring", stiffness: 140, damping: 18 },  // cards, modals
  playful: { type: "spring", stiffness: 380, damping: 12 },  // onboarding, empty states
  instant: { type: "spring", stiffness: 600, damping: 38 },  // tooltips, popovers
  release: { type: "spring", stiffness: 220, damping: 22, restDelta: 0.001 }, // drag release
} as const;
```

Choosing: duration by size of change (tooltip `instant` → hero `slow`; `crawl` almost never); spring by feel (default `snappy`, soft landings `gentle`, playfulness sparingly). Tune values once, centrally, against real components — then leave them alone.

## Runtime gates

```ts
// lib/motion-config.ts
export function prefersReducedMotion(): boolean {
  return typeof window !== "undefined" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}
export function isLowEndDevice(): boolean {
  return typeof navigator !== "undefined" && navigator.hardwareConcurrency <= 4;
}
export function shouldAnimate(essential = false): boolean {
  if (prefersReducedMotion()) return false;
  if (!essential && isLowEndDevice()) return false;
  return true;
}
```

Priority: reduced-motion > low-end degradation > design preference. Degrade gracefully — shortened/faded, never a layout-shifting disappearance. In components, prefer the library's `useReducedMotion` hook and derive variants from it:

```tsx
const reduce = useReducedMotion();
const variants = {
  initial: { opacity: 0, y: reduce ? 0 : motionTokens.distance.md },
  animate: { opacity: 1, y: 0 },
  exit:    { opacity: 0, y: reduce ? 0 : -motionTokens.distance.md },
};
```

Mirror the rule in CSS for non-library transitions (`@media (prefers-reduced-motion: reduce)`), so the whole surface behaves consistently.

## SSR / hydration safety

The server renders final-state HTML; an `initial={{ opacity: 0 }}` on first client render disagrees with it. Options, in order of preference: animate only elements that mount after interaction/navigation (no SSR conflict); use presence/exit patterns where the library handles it; or gate entrance animation on a mounted flag so first paint matches the server and animation applies to subsequent mounts. Whatever you choose, verify with a production build — hydration warnings and content flashes are the test.

## Verification gate

- [ ] Tokens/springs defined once; grep finds no inline durations or stiffness values in components.
- [ ] Reduced-motion emulation: no transforms, short fades only, nothing hidden.
- [ ] Production build: no hydration warnings, no flash of invisible content.
- [ ] No layout properties animated; profile shows transform/opacity only.
- [ ] Low-end gate exercised (throttled CPU) — non-essential motion drops, UI stays usable.

## Pitfalls

- Mixing two animation packages/versions in one tree.
- Entrance animations on above-the-fold SSR content causing blank flashes.
- Treating reduced motion as "slower" instead of "transforms off".
- Token sprawl: a new duration per component defeats the system — extend tokens deliberately or reuse.
- Reading browser globals during render/module init.

## Deep-dive reference

See [`references/tokens-springs-and-gates.md`](references/tokens-springs-and-gates.md) for canonical tokens/springs, eight rules, runtime gates, accessibility helpers, SSR/hydration safety.
