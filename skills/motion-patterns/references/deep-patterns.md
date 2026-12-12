# Motion patterns — deep reference

Companion to SKILL.md. Production animation patterns for React/Next.js with
Motion (`motion/react`): presence, stagger, modal, toast, page transitions,
scroll, layout/shared-element, accordion — built on shared tokens/springs
from a foundations layer. No raw duration/easing numbers in components;
import tokens. Drag/gestures, text animation, SVG morphing, and custom
hooks belong to an advanced layer and are out of scope here, as are
CSS-only transitions not using Motion.

## The eight rules

1. Wrap conditional renders in `AnimatePresence` with a stable `key` on the
   direct child — without a key, exit animations never fire.
2. Always define `exit` alongside `initial` + `animate`. An animation
   without an exit is incomplete.
3. Page transitions use `mode="wait"`: enter starts only after exit completes.
4. Never `layout` on subtrees with more than ~5 children or deeply nested
   DOM — use explicit `x`/`y` transforms. Layout animation measures and
   animates the subtree; large ones jank and distort.
5. Stagger interval 0.05–0.10s. Below feels mechanical, above sluggish;
   cap total stagger so item 20 is not still waiting (stagger a window,
   not an unbounded list).
6. Modals always include focus trap, Escape close, scroll lock,
   `role="dialog"`, `aria-modal="true"` (see frontend-a11y).
7. Scroll reveals use `viewport={{ once: true }}` — repeating on scroll-out
   distracts rather than informs.
8. All token values imported from foundations. Inline
   `transition={{ duration: 0.3 }}` is a review defect; use the token
   (`motionTokens.duration.normal` style).

Accessible and SSR-safe by construction: respect reduced motion via the
foundations hook (`useSafeMotion` pattern — returns instant/opacity-only
variants when the user prefers reduced motion), avoid animating on first
server render in ways that cause hydration mismatch or content flash
(`initial={false}` where entrance on mount is unwanted).

## Pattern picker

| Situation | Pattern |
|---|---|
| Element appears/disappears | `AnimatePresence` + key + exit |
| List loading in sequence | stagger variants |
| Route navigation | page transition wrapper, `mode="wait"` |
| Element changes size in place | `layout` prop (small subtree) |
| Same element across contexts | `layoutId` shared element |
| Enters when scrolled into view | `whileInView` + `viewport once` |
| Value tied to scroll position | `useScroll` + `useTransform` |
| Stacked notifications | `AnimatePresence mode="sync"` |
| Removal from reflow list | `mode="popLayout"` |

`mode` choice: `wait` for one-at-a-time swaps (pages, tab panels where
overlap looks broken); `sync` where overlap is fine (toasts, list items);
`popLayout` pops exiting items out of layout flow so siblings reflow
immediately instead of waiting — right for deletable lists.

## Core concepts

**AnimatePresence contract** — three parts, all required: presence wrapper
around the conditional, `key` on the direct child, `exit` prop on that
child. Custom components must forward props/ref appropriately (motion
components or `forwardRef`) or exit tracking silently fails. Nested
presence needs its own wrapper per level.

**layout vs layoutId.** `layout` animates an element's own size/position
change in place (expanding card, accordion panel, reordering). `layoutId`
links two separate elements across renders/trees, crossfading/morphing
between them (thumbnail → hero, tab underline). Use `layout="position"` on
text inside an expanding container so text does not stretch/reflow-animate;
scale distortion on children (border radius, shadows) is the known cost of
layout animation — counter with `layout` on children or accept and test
visually. `LayoutGroup` scopes ids when the same pattern repeats.

**Variants** orchestrate parent/children: parent variant propagates to
children, `staggerChildren`/`delayChildren` in the parent transition,
`when: "beforeChildren"/"afterChildren"` sequencing. Variants can be
functions of custom props (direction-aware slide for carousels/wizards:
`custom={direction}`).

**Springs vs tweens.** Springs for physical, interruptible motion (layout,
drag release, expanding); tokenized durations/easings for fades and page
transitions. Interruption must be graceful: re-targeting mid-animation
continues from current value/velocity with springs — test by toggling
rapidly.

## Pattern recipes

**Button feedback.** `whileTap` scale ~0.97, `whileHover` subtle lift only
where hover exists; respect reduced motion (no scale). Feedback must not
delay the action; disabled state has no motion.

**Stagger list.** Parent variants hidden/show with `staggerChildren` in
0.05–0.10 range; items fade+rise small distance. Cap: for long lists,
stagger first ~10 and show the rest, or stagger by index modulo window.
Conditional presence wraps the list so removal animates (popLayout).

**Modal.** Backdrop fade + panel scale/translate spring; exit reverses.
Focus trap, Escape, scroll lock, dialog semantics (rule 6); return focus to
trigger on close — after exit completes or immediately, consistently.
Reduced motion: fade only.

**Toast stack.** `AnimatePresence mode="sync"`, each toast keyed by id,
enter from edge, exit swipe/fade, layout animation for stack reflow (small
subtrees — rule 4 satisfied). Auto-dismiss timers pause on hover/focus;
toasts are announced via live region, motion is decoration (frontend-a11y).

**Page transition (Next.js App Router).** Client wrapper keyed by pathname
inside `AnimatePresence mode="wait"`, enter/exit from tokens; keep duration
short (navigation must feel faster, not theatrical); preserve scroll
behaviour expectations; move focus to main heading on route change for
keyboard/screen-reader users. Template vs layout placement determines
whether the wrapper remounts per navigation — verify exit actually runs.

**Scroll reveal.** `whileInView` with `viewport={{ once: true, margin: … }}`
so elements reveal slightly before fully visible; small rise+fade; content
must be visible if JS/animation fails (no permanently hidden SSR content).

**Scroll progress.** `useScroll` → `scaleX` via `useTransform` (or spring-
smoothed `useSpring(scrollYProgress)`), `transform-origin: left`, fixed bar.
Sticky story sections: scroll-linked transforms on a sticky child; test
performance (transform/opacity only, no layout thrash) and reduced-motion
fallback (static).

**Expanding card / accordion.** `layout` on container, `AnimatePresence`
for revealed content with height/opacity animation, `layout="position"` on
text; accordion headers are real buttons with `aria-expanded`/
`aria-controls`; one-open vs multi-open is a product decision encoded in
state, animation follows. Height animation of large content is expensive —
cap content or animate transform/clip instead.

**Shared-element crossfade.** Same `layoutId` on thumbnail and detail hero;
ensure only one instance mounted per id at a time (or use presence +
crossfade settings); border-radius/image aspect differences will morph —
test with real images, and provide reduced-motion instant swap.

## End-to-end example shape

A staggered list that enters on mount, handles conditional presence, and
respects reduced motion combines: tokens + springs from foundations,
`useSafeMotion` variants (full vs reduced), `AnimatePresence` with keyed
items and exits, parent stagger variants within rule 5, popLayout removal.
Write it once as the reference implementation other lists copy.

## Anti-patterns

| Anti-pattern | Rule | Fix |
|---|---|---|
| Presence child missing `key` | 1 | stable key on direct child |
| `initial`+`animate`, no `exit` | 2 | define all three together |
| Page transition without `mode="wait"` | 3 | add mode wait |
| `layout` on 50-item list | 4 | popLayout / explicit transforms |
| `staggerChildren: 0.2` on 10 items | 5 | cap 0.08–0.10, window the stagger |
| Modal without focus trap | 6 | focus-trap library / Radix Dialog |
| `whileInView` repeating | 7 | `viewport={{ once: true }}` |
| Inline duration numbers | 8 | import tokens |

More: animating width/height/top/left where transform suffices (layout
thrash); motion as the only feedback for state change (pair with text/aria);
entrance animations delaying interactive content; auto-playing looping
motion beside text; exit animations blocking navigation or deletion
confirmation; forgetting `initial={false}` causing every list to re-animate
on filter change.

## Verification gate

- Toggle every conditional rapidly: exits fire, no stuck/ghost elements,
  no layout jump.
- Keyboard: modal trap/Escape/focus-return; accordion operable; focus
  visible throughout motion.
- Reduced motion emulated (DevTools rendering): movement removed/replaced,
  content still appears, nothing stuck at opacity 0.
- SSR/hydration: no mismatch warnings, no content flash-then-hide.
- Performance: 60fps on a mid-tier device profile; only transform/opacity
  animated in scroll paths; layout used within rule 4.
- Long lists: stagger capped; removal reflows cleanly (popLayout).
