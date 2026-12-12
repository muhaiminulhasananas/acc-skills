# remotion-video-creation — detailed reference 8

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Best practices

_Source area: `rules/measuring-text.md`._

Start **Best practices** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Concretely, `outline`, `border`, `0.5px`, `2px`, `MyCustomFont` must keep their documented meaning.

**Key specifics to preserve**

- `outline` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `border` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `0.5px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `2px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MyCustomFont` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Premounting

_Source area: `rules/sequencing.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Premounting**, write the expected behaviour down first in terms of `<Sequence>`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `<Sequence>` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Series

_Source area: `rules/sequencing.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Series**, write the expected behaviour down first in terms of `<Series>`, `<Sequence>`, `<Series.Sequence>`, `layout`, `none`, `MainContent`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Series with overlaps

_Source area: `rules/sequencing.md`._

**Series with overlaps** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Procedure**

1. Interpolate with clamped ranges so values cannot overshoot unexpectedly.
2. Compose sequences with explicit offsets and overlaps.
3. Preview at the first, middle and last frame.
4. Express start, duration and easing in frames or seconds explicitly.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Frame References Inside Sequences

_Source area: `rules/sequencing.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Frame References Inside Sequences**, write the expected behaviour down first in terms of `useCurrentFrame()`, `MyComponent`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `useCurrentFrame()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MyComponent` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Nested Sequences

_Source area: `rules/sequencing.md`._

Start **Nested Sequences** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Text animations

_Source area: `rules/text-animations.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Text animations**, write the expected behaviour down first in terms of `useCurrentFrame()`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Typewriter Effect

_Source area: `rules/text-animations.md`._

Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Applied to **Typewriter Effect**, the concrete surface is `assets/text-animations-typewriter.tsx`.

## Spring animations

_Source area: `rules/timing.md`._

Start **Spring animations** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Physical properties

_Source area: `rules/timing.md`._

Start **Physical properties** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Concretely, `mass: 1, damping: 10, stiffness: 100`, `{ damping: 200 }` must keep their documented meaning.

## Delay

_Source area: `rules/timing.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Delay**, write the expected behaviour down first in terms of `delay`, `ENTRANCE_DELAY`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Duration

_Source area: `rules/timing.md`._

Start **Duration** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Concretely, `spring()`, `durationInFrames` must keep their documented meaning.

## Combining spring() with interpolate()

_Source area: `rules/timing.md`._

**Combining spring() with interpolate()** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Adding springs

_Source area: `rules/timing.md`._

**Adding springs** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.
