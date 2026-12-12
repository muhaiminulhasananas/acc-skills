# Worked Examples, Anti-Patterns, Verification (Motion Advanced)

API/example catalogue: `references/api-and-examples.md`.

## End-to-end: drag-to-dismiss sheet with reduced motion

State: open/closed. `AnimatePresence` wraps backdrop (opacity) and sheet
(slide up, `springs.gentle`). Sheet `drag="y"`, constraints top 0, elastic
downward; `y` motion value drives backdrop opacity via `useTransform(y,
[0, 200], [1, 0])` so the backdrop fades as you pull. `onDragEnd`: dismiss
if offset > 120px **or** velocity > 500px/s downward (Rule 3 — a fast flick
with small offset still dismisses; a slow pull past threshold also does);
otherwise spring back to 0. `useSafeMotion` swaps large travel for fade
when the user prefers reduced motion; exit uses the safe variant too.
Focus management and Escape-to-close are part of done, not extras; drag
handle has an accessible close button alternative. Test on touch device:
threshold feel, scroll-vs-drag conflict inside sheet content (drag only
from handle/header, or `dragListener={false}` with manual controls).

## Worked example: reorderable list that persists

`Reorder.Group`/`Item` with stable IDs; `onReorder` updates local state
immediately (animation source of truth) and debounces persistence; on save
failure, revert with a toast — never leave UI order lying about server
order. Keyboard alternative (move up/down buttons or arrow-key handling)
for non-drag users. Long lists: virtualisation and Reorder conflict —
cap animated reorder to reasonable lengths or use a dedicated DnD system
(non-goal here).

## Worked example: imperative sequence with interruption

`useAnimate` scope on a card: async sequence — scale in, highlight ring,
settle. Rapid re-trigger cancels the previous run automatically; guard
against setState after unmount; scope ref checked mounted before calling
(Rule 4). Sequence steps use tokens/springs, not inline durations (Rule 6).

## Anti-pattern table

| Anti-pattern | Rule | Fix |
|---|---|---|
| `drag` tested only on desktop | 1 | Touch emulator + real device |
| `animate={{ repeat: Infinity }}` no pause | 2 | `visibilitychange` listener |
| `onDragEnd` checks offset only | 3 | Offset **and** velocity |
| `animate(scope, …)` before mount/effect | 4 | Call after mount |
| `new MotionValue(0)` in render | 5 | `useMotionValue(0)` |
| Inline `duration: 1.2` | 6 | `motionTokens.duration.crawl` |
| Effect without cleanup | 7 | Remove listener / `controls.stop()` |
| SVG morph, unequal path commands | 8 | Normalise commands first |
| State updated every animation frame | — | Motion values + refs |
| Text split without aria handling | — | Container label, spans hidden |
| Drag surface blocks scroll/click | — | Handle-only drag, touch-action care |

## Accessibility and performance checks

Reduced motion honoured via foundations gate on every pattern (transform
travel → fade/none); focus visible and logical after sheet/modal motion;
counters/reveals expose final text to assistive tech immediately; animation
uses transform/opacity only (compositor-friendly), no layout thrash;
`will-change` sparingly and temporarily; infinite animations paused
off-screen as well as hidden-tab (IntersectionObserver) for battery.

## Decision: advanced vs standard vs CSS

Standard pattern exists (button, modal, stagger, page transition, scroll
reveal) → motion-patterns. Direct manipulation, derived values, imperative
sequences, SVG drawing → here. Simple hover/opacity with no JS state → CSS
may be honest and cheaper; don't import motion for a fade. Full DnD,
canvas/WebGL, game loops → other tools, stated as non-goals.

## Verification gate

- [ ] Tokens/springs only; no inline magic durations; motion values stable.
- [ ] Drag dismiss/swipe uses offset+velocity; tested on touch.
- [ ] Infinite animations pause hidden/off-screen; cleanups present.
- [ ] Reduced-motion path verified; aria/focus/keyboard alternatives work.
- [ ] Transform/opacity only; no per-frame React state.
