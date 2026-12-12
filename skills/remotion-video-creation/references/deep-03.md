# remotion-video-creation — detailed reference 3

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Setting duration based on multiple videos

_Source area: `rules/calculate-metadata.md`._

**Setting duration based on multiple videos** is where this skill earns its keep: configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. The identifiers that pin it down are `CalculateMetadataFunction`. Keep secrets out of the repository and document every variable beside a safe placeholder.

**Key specifics to preserve**

- `CalculateMetadataFunction` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Setting a default outName

_Source area: `rules/calculate-metadata.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Applied to **Setting a default outName**, the concrete surface is `video-${props.id}.mp4`, `CalculateMetadataFunction`.

**Key specifics to preserve**

- `video-${props.id}.mp4` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CalculateMetadataFunction` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Transforming props

_Source area: `rules/calculate-metadata.md`._

Start **Transforming props** from the contract, not from habit. Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Concretely, `abortSignal`, `CalculateMetadataFunction` must keep their documented meaning.

**Key specifics to preserve**

- `abortSignal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CalculateMetadataFunction` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Return value

_Source area: `rules/calculate-metadata.md`._

**Return value** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `<Composition>`, `durationInFrames`, `width`, `height`, `fps`, `props`, `defaultOutName`, `defaultCodec`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Checking if a video can be decoded

_Source area: `rules/can-decode.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses. Applied to **Checking if a video can be decoded**, that means naming the exact inputs, outputs and failure modes before touching anything.

## The canDecode() function

_Source area: `rules/can-decode.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **The canDecode() function**, the concrete surface is `ALL_FORMATS`, `UrlSource`.

## Usage

_Source area: `rules/can-decode.md`._

**Usage** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Procedure**

1. Interpolate with clamped ranges so values cannot overshoot unexpectedly.
2. Compose sequences with explicit offsets and overlaps.
3. Preview at the first, middle and last frame.
4. Express start, duration and easing in frames or seconds explicitly.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Using with Blob

_Source area: `rules/can-decode.md`._

**Using with Blob** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `BlobSource`, `ALL_FORMATS`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Charts in Remotion

_Source area: `rules/charts.md`._

Start **Charts in Remotion** from the contract, not from habit. Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## No animations not powered by useCurrentFrame()

_Source area: `rules/charts.md`._

**No animations not powered by useCurrentFrame()** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `useCurrentFrame()`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `useCurrentFrame()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Bar Chart Animations

_Source area: `rules/charts.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Bar Chart Animations**, the concrete surface is `assets/charts-bar-chart.tsx`.

**Key specifics to preserve**

- `assets/charts-bar-chart.tsx` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Staggered Bars

_Source area: `rules/charts.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Staggered Bars**, the concrete surface is `STAGGER_DELAY`.

## Pie Chart Animation

_Source area: `rules/charts.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Pie Chart Animation**, the concrete surface is `${segmentLength} ${circumference}`, `rotate(-90 ${center} ${center})`.

## Default Props

_Source area: `rules/compositions.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Default Props**, the concrete surface is `defaultProps`, `Date`, `Map`, `Set`, `staticFile()`, `type`, `interface`, `MyComposition`.
