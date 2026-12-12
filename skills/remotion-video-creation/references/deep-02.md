# remotion-video-creation — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Using staticFile()

_Source area: `rules/assets.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Using staticFile()**, the concrete surface is `staticFile()`, `public/`, `MUST`, `MyComposition`.

## Using with components

_Source area: `rules/assets.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Using with components**, write the expected behaviour down first in terms of `url(${staticFile('font.woff2')})`, `FontFace`, `MyFont`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

**Key specifics to preserve**

- `url(${staticFile('font.woff2')})` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `FontFace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MyFont` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Remote URLs

_Source area: `rules/assets.md`._

**Remote URLs** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `staticFile()`, `example.com/image.png`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `staticFile()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `example.com/image.png` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Important notes

_Source area: `rules/assets.md`._

Start **Important notes** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Concretely, `<Img>`, `<Video>`, `<Audio>` must keep their documented meaning.

## Using audio in Remotion

_Source area: `rules/audio.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. For **Using audio in Remotion**, write the expected behaviour down first, then implement to that note. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Importing Audio

_Source area: `rules/audio.md`._

Start **Importing Audio** from the contract, not from habit. Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses. Concretely, `<Audio>`, `@remotion/media`, `MyComposition` must keep their documented meaning.

**Key specifics to preserve**

- `<Audio>` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `@remotion/media` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MyComposition` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Trimming

_Source area: `rules/audio.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Trimming**, write the expected behaviour down first in terms of `trimBefore`, `trimAfter`, `2 seconds`, `10 second`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `trimBefore` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `trimAfter` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `2 seconds` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `10 second` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Delaying

_Source area: `rules/audio.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Delaying**, the concrete surface is `<Sequence>`, `1 second`.

## Muting

_Source area: `rules/audio.md`._

Start **Muting** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Concretely, `muted` must keep their documented meaning.

**Key specifics to preserve**

- `muted` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Speed

_Source area: `rules/audio.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Speed**, the concrete surface is `playbackRate`.

## Pitch

_Source area: `rules/audio.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Pitch**, the concrete surface is `toneFrequency`, `<Player />`.

## Using calculateMetadata

_Source area: `rules/calculate-metadata.md`._

**Using calculateMetadata** is where this skill earns its keep: keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. The identifiers that pin it down are `calculateMetadata`, `<Composition>`, `MyComp`, `MyComponent`. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Setting duration based on a video

_Source area: `rules/calculate-metadata.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Setting duration based on a video**, write the expected behaviour down first in terms of `getMediaMetadata()`, `CalculateMetadataFunction`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Matching dimensions of a video

_Source area: `rules/calculate-metadata.md`._

**Matching dimensions of a video** is where this skill earns its keep: media work is mostly about knowing dimensions, durations and readiness before rendering. The identifiers that pin it down are `CalculateMetadataFunction`. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.
