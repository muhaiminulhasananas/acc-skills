# remotion-video-creation — detailed reference 4

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Folders

_Source area: `rules/compositions.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Folders**, write the expected behaviour down first in terms of `<Folder>`, `RemotionRoot`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Stills

_Source area: `rules/compositions.md`._

Start **Stills** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Concretely, `<Still>`, `durationInFrames`, `fps`, `RemotionRoot` must keep their documented meaning.

## Calculate Metadata

_Source area: `rules/compositions.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. For **Calculate Metadata**, write the expected behaviour down first in terms of `calculateMetadata`, `https://api.example.com/video/${props.videoId}`, `props`, `durationInFrames`, `width`, `height`, `fps`, `CalculateMetadataFunction`, then implement to that note. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Displaying captions in Remotion

_Source area: `rules/display-captions.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. For **Displaying captions in Remotion**, write the expected behaviour down first in terms of `Caption`, then implement to that note. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Creating pages

_Source area: `rules/display-captions.md`._

Start **Creating pages** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Concretely, `createTikTokStyleCaptions()`, `combineTokensWithinMilliseconds`, `SWITCH_CAPTIONS_EVERY_MS` must keep their documented meaning.

## Rendering with Sequences

_Source area: `rules/display-captions.md`._

**Rendering with Sequences** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `<Sequence>`, `SWITCH_CAPTIONS_EVERY_MS`, `AbsoluteFill`, `TikTokPage`, `CaptionedContent`, `CaptionPage`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `<Sequence>` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SWITCH_CAPTIONS_EVERY_MS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `AbsoluteFill` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TikTokPage` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CaptionedContent` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CaptionPage` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Word highlighting

_Source area: `rules/display-captions.md`._

Start **Word highlighting** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Concretely, `tokens`, `HIGHLIGHT_COLOR`, `AbsoluteFill`, `TikTokPage`, `CaptionPage` must keep their documented meaning.

## Extracting frames from videos

_Source area: `rules/extract-frames.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. For **Extracting frames from videos**, write the expected behaviour down first, then implement to that note. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## The extractFrames() function

_Source area: `rules/extract-frames.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **The extractFrames() function**, write the expected behaviour down first in terms of `ALL_FORMATS`, `UrlSource`, `VideoSample`, `VideoSampleSink`, `ExtractFramesTimestampsInSecondsFn`, `ExtractFramesProps`, `AbortSignal`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Creating a filmstrip

_Source area: `rules/extract-frames.md`._

**Creating a filmstrip** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `Frame at ${sample.timestamp}s`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `Frame at ${sample.timestamp}s` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Cancellation with AbortSignal

_Source area: `rules/extract-frames.md`._

**Cancellation with AbortSignal** is where this skill earns its keep: derived state should be computed, not stored and synchronised by hand. The identifiers that pin it down are `AbortController`. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

## Timeout with Promise.race

_Source area: `rules/extract-frames.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Timeout with Promise.race**, write the expected behaviour down first in terms of `10 seconds`, `AbortController`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Basic usage

_Source area: `rules/gifs.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Basic usage**, write the expected behaviour down first in terms of `<AnimatedImage>`, `APNG`, `AVIF`, `CORS`, `AnimatedImage`, `MyComposition`, `example.com/animation.gif`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `<AnimatedImage>` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `APNG` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `AVIF` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CORS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `AnimatedImage` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MyComposition` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `example.com/animation.gif` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Using Animated images in Remotion

_Source area: `rules/gifs.md`._

**Using Animated images in Remotion** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.
