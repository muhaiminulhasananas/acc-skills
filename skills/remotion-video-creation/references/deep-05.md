# remotion-video-creation — detailed reference 5

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Sizing and fit

_Source area: `rules/gifs.md`._

**Sizing and fit** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `fit`, `AnimatedImage`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Playback speed

_Source area: `rules/gifs.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Playback speed**, write the expected behaviour down first in terms of `playbackRate`, `AnimatedImage`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Looping behavior

_Source area: `rules/gifs.md`._

**Looping behavior** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `AnimatedImage`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Styling

_Source area: `rules/gifs.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Styling**, the concrete surface is `style`, `width`, `height`, `AnimatedImage`.

**Key specifics to preserve**

- `style` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `width` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `height` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `AnimatedImage` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Getting GIF duration

_Source area: `rules/gifs.md`._

Start **Getting GIF duration** from the contract, not from habit. Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses. Concretely, `getGifDurationInSeconds()`, `@remotion/gif`, `CalculateMetadataFunction`, `npx remotion`, `npm
bunx` must keep their documented meaning.

## Alternative

_Source area: `rules/gifs.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Alternative**, write the expected behaviour down first in terms of `<AnimatedImage>`, `<Gif>`, `@remotion/gif`, `AnimatedImage`, `MyComposition`, `npx remotion`, `npm
bunx`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Using fonts in Remotion

_Source area: `rules/fonts.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. For **Using fonts in Remotion**, write the expected behaviour down first, then implement to that note. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Google Fonts with @remotion/google-fonts

_Source area: `rules/fonts.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses. Applied to **Google Fonts with @remotion/google-fonts**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Waiting for font to load

_Source area: `rules/fonts.md`._

**Waiting for font to load** is where this skill earns its keep: media work is mostly about knowing dimensions, durations and readiness before rendering. The identifiers that pin it down are `waitUntilDone()`. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

**Key specifics to preserve**

- `waitUntilDone()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Local fonts with @remotion/fonts

_Source area: `rules/fonts.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. For **Local fonts with @remotion/fonts**, write the expected behaviour down first in terms of `@remotion/fonts`, then implement to that note. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Loading a local font

_Source area: `rules/fonts.md`._

**Loading a local font** is where this skill earns its keep: media work is mostly about knowing dimensions, durations and readiness before rendering. The identifiers that pin it down are `public/`, `loadFont()`, `MyFont`, `MyComposition`. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Loading multiple weights

_Source area: `rules/fonts.md`._

**Loading multiple weights** is where this skill earns its keep: energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Available options

_Source area: `rules/fonts.md`._

**Available options** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `MyFont`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Using in components

_Source area: `rules/fonts.md`._

**Using in components** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `loadFont()`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.
