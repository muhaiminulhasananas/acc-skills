# remotion-video-creation — detailed reference 9

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Easing

_Source area: `rules/timing.md`._

**Easing** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `interpolate`, `Easing.linear`, `Easing.in`, `Easing.out`, `Easing.inOut`, `Easing.quad`, `Easing.sin`, `Easing.exp`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Transcribing audio

_Source area: `rules/transcribe-captions.md`._

Start **Transcribing audio** from the contract, not from habit. Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses. Concretely, `@remotion/install-whisper-cpp`, `@remotion/whisper-web`, `@remotion/openai-whisper`, `WASM`, `WebAssembly` must keep their documented meaning.

## Fullscreen transitions

_Source area: `rules/transitions.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Fullscreen transitions**, the concrete surface is `<TransitionSeries>`, `TransitionSeries`.

**Key specifics to preserve**

- `<TransitionSeries>` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TransitionSeries` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Example usage

_Source area: `rules/transitions.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Example usage**, the concrete surface is `TransitionSeries`.

**Key specifics to preserve**

- `TransitionSeries` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Available Transition Types

_Source area: `rules/transitions.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Available Transition Types**, write the expected behaviour down first, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Slide Transition with Direction

_Source area: `rules/transitions.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Slide Transition with Direction**, write the expected behaviour down first in terms of `"from-left"`, `"from-right"`, `"from-top"`, `"from-bottom"`, `TransitionSeries`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Timing Options

_Source area: `rules/transitions.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Timing Options**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Duration calculation

_Source area: `rules/transitions.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Duration calculation**, write the expected behaviour down first in terms of `60 + 60 = 120`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Getting the duration of a transition

_Source area: `rules/transitions.md`._

Start **Getting the duration of a transition** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Concretely, `getDurationInFrames()`, `springTiming`, `durationInFrames`, `fps` must keep their documented meaning.

## Calculating total composition duration

_Source area: `rules/transitions.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Calculating total composition duration**, that means naming the exact inputs, outputs and failure modes before touching anything.

**Procedure**

1. Express start, duration and easing in frames or seconds explicitly.
2. Interpolate with clamped ranges so values cannot overshoot unexpectedly.
3. Compose sequences with explicit offsets and overlaps.
4. Preview at the first, middle and last frame.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Trim the Beginning

_Source area: `rules/trimming.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Trim the Beginning**, the concrete surface is `from`, `<MyAnimation>`, `useCurrentFrame()`, `MyAnimation`.

**Key specifics to preserve**

- `from` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `<MyAnimation>` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `useCurrentFrame()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MyAnimation` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Trim the End

_Source area: `rules/trimming.md`._

**Trim the End** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `durationInFrames`, `MyAnimation`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Trim and Delay

_Source area: `rules/trimming.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Trim and Delay**, the concrete surface is `MyAnimation`.

## Implementation unit: MyAnimation

_Source area: `rules/assets/text-animations-typewriter.tsx`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Implementation unit: MyAnimation**, the concrete surface is `PAUSE_SECONDS`, `FULL_TEXT`, `PAUSE_AFTER`, `CHAR_FRAMES`, `COLOR_BG`, `COLOR_TEXT`, `FONT_SIZE`, `FONT_WEIGHT`.
