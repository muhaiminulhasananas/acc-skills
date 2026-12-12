# remotion-video-creation — detailed reference 7

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Dynamic image paths

_Source area: `rules/images.md`._

**Dynamic image paths** is where this skill earns its keep: media work is mostly about knowing dimensions, durations and readiness before rendering. The identifiers that pin it down are `frames/frame${frame}.png`, `avatars/${props.userId}.png`, `icons/${isActive ? "active" : "inactive"}.svg`. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Getting image dimensions

_Source area: `rules/images.md`._

**Getting image dimensions** is where this skill earns its keep: media work is mostly about knowing dimensions, durations and readiness before rendering. The identifiers that pin it down are `getImageDimensions()`, `CalculateMetadataFunction`. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

**Key specifics to preserve**

- `getImageDimensions()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CalculateMetadataFunction` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Importing .srt subtitles into Remotion

_Source area: `rules/import-srt-captions.md`._

**Importing .srt subtitles into Remotion** is where this skill earns its keep: media work is mostly about knowing dimensions, durations and readiness before rendering. The identifiers that pin it down are `.srt`, `parseSrt()`, `@remotion/captions`. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Reading an .srt file

_Source area: `rules/import-srt-captions.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Reading an .srt file**, write the expected behaviour down first in terms of `staticFile()`, `.srt`, `public`, `fetch()`, `AbsoluteFill`, `MyComponent`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `staticFile()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.srt` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `public` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `fetch()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `AbsoluteFill` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MyComponent` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Using imported captions

_Source area: `rules/import-srt-captions.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses. Applied to **Using imported captions**, the concrete surface is `Caption`, `@remotion/captions`.

## Using Lottie Animations in Remotion

_Source area: `rules/lottie.md`._

Start **Using Lottie Animations in Remotion** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Procedure**

1. Compose sequences with explicit offsets and overlaps.
2. Preview at the first, middle and last frame.
3. Express start, duration and easing in frames or seconds explicitly.
4. Interpolate with clamped ranges so values cannot overshoot unexpectedly.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Displaying a Lottie file

_Source area: `rules/lottie.md`._

Start **Displaying a Lottie file** from the contract, not from habit. Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses. Concretely, `delayRender()`, `continueRender()`, `Lottie`, `@remotion/lottie`, `LottieAnimationData`, `MyAnimation`, `lf20_zyquagfl`, `assets4.lottiefiles.com/packages/lf20_zyquagfl.json` must keep their documented meaning.

**Key specifics to preserve**

- `delayRender()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `continueRender()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `Lottie` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `@remotion/lottie` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `LottieAnimationData` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MyAnimation` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `lf20_zyquagfl` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `assets4.lottiefiles.com/packages/lf20_zyquagfl.json` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Styling and animating

_Source area: `rules/lottie.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Styling and animating**, write the expected behaviour down first in terms of `style`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Measuring DOM nodes in Remotion

_Source area: `rules/measuring-dom-nodes.md`._

**Measuring DOM nodes in Remotion** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `scale()`, `getBoundingClientRect()`, `useCurrentScale()`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `scale()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `getBoundingClientRect()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `useCurrentScale()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Measuring element dimensions

_Source area: `rules/measuring-dom-nodes.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Measuring element dimensions**, write the expected behaviour down first in terms of `MyComponent`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Measuring text in Remotion

_Source area: `rules/measuring-text.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Measuring text in Remotion**, that means naming the exact inputs, outputs and failure modes before touching anything.

**Procedure**

1. Express start, duration and easing in frames or seconds explicitly.
2. Interpolate with clamped ranges so values cannot overshoot unexpectedly.
3. Compose sequences with explicit offsets and overlaps.
4. Preview at the first, middle and last frame.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Measuring text dimensions

_Source area: `rules/measuring-text.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Measuring text dimensions**, the concrete surface is `measureText()`.

## Fitting text to a width

_Source area: `rules/measuring-text.md`._

**Fitting text to a width** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `fitText()`, `80px`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Checking text overflow

_Source area: `rules/measuring-text.md`._

**Checking text overflow** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `fillTextBox()`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.
