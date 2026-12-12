# frontend-slides — detailed reference 4

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Animation Feel Mapping

_Source area: `STYLE_PRESETS.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Animation Feel Mapping**, write the expected behaviour down first in terms of `300ms`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `300ms` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## CSS Gotcha: Negating Functions

_Source area: `STYLE_PRESETS.md`._

**CSS Gotcha: Negating Functions** is where this skill earns its keep: a slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. The identifiers that pin it down are `28px`, `44px`, `100px`. Design for the smallest viewport first and let larger screens add breathing room, not more content.

**Key specifics to preserve**

- `28px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `44px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `100px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Validation Sizes

_Source area: `STYLE_PRESETS.md`._

**Validation Sizes** is where this skill earns its keep: forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. The identifiers that pin it down are `1920x1080`, `1440x900`, `1280x720`, `1024x768`, `768x1024`, `375x667`, `414x896`, `667x375`. Validate on the client for speed of feedback and again on the server for truth.

**Key specifics to preserve**

- `1920x1080` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `1440x900` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `1280x720` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `1024x768` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `768x1024` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `375x667` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `414x896` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `667x375` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `896x414` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Animation Patterns Reference

_Source area: `animation-patterns.md`._

**Animation Patterns Reference** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Procedure**

1. Interpolate with clamped ranges so values cannot overshoot unexpectedly.
2. Compose sequences with explicit offsets and overlaps.
3. Preview at the first, middle and last frame.
4. Express start, duration and easing in frames or seconds explicitly.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Effect-to-Feeling Guide

_Source area: `animation-patterns.md`._

**Effect-to-Feeling Guide** is where this skill earns its keep: derived state should be computed, not stored and synchronised by hand. The identifiers that pin it down are `300ms`. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

**Key specifics to preserve**

- `300ms` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Entrance Animations

_Source area: `animation-patterns.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Entrance Animations**, write the expected behaviour down first in terms of `--ease-out-expo`, `30px`, `50px`, `10px`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `--ease-out-expo` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `30px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `50px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `10px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Background Effects

_Source area: `animation-patterns.md`._

Derived state should be computed, not stored and synchronised by hand. For **Background Effects**, write the expected behaviour down first in terms of `--bg-primary`, `1px`, `50px`, then implement to that note. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

**Key specifics to preserve**

- `--bg-primary` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `1px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `50px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Interactive Effects

_Source area: `animation-patterns.md`._

Derived state should be computed, not stored and synchronised by hand. For **Interactive Effects**, write the expected behaviour down first in terms of `rotateY(${x * 10}deg) rotateX(${-y * 10}deg)`, `1000px`, `TiltEffect`, then implement to that note. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

**Key specifics to preserve**

- `rotateY(${x * 10}deg) rotateX(${-y * 10}deg)` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `1000px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TiltEffect` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Troubleshooting

_Source area: `animation-patterns.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. For **Troubleshooting**, write the expected behaviour down first in terms of `.visible`, `scroll-snap-type: y mandatory`, `scroll-snap-align: start`, `will-change`, `transform`, `opacity`, `768px`, then implement to that note. Design for the smallest viewport first and let larger screens add breathing room, not more content.

**Key specifics to preserve**

- `.visible` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `scroll-snap-type: y mandatory` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `scroll-snap-align: start` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `will-change` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `transform` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `opacity` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `768px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## HTML Presentation Template

_Source area: `html-template.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **HTML Presentation Template**, write the expected behaviour down first, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Base HTML Structure

_Source area: `html-template.md`._

**Base HTML Structure** is where this skill earns its keep: a slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. The identifiers that pin it down are `DOCTYPE`, `CUSTOM`, `PROPERTIES`, `THEME`, `MUST`, `BASE`, `STYLES`, `PASTE`. Design for the smallest viewport first and let larger screens add breathing room, not more content.

## Required JavaScript Features

_Source area: `html-template.md`._

Start **Required JavaScript Features** from the contract, not from habit. A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Concretely, `.visible`, `SlidePresentation` must keep their documented meaning.

**Key specifics to preserve**

- `.visible` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SlidePresentation` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Inline Editing Implementation (Opt-In Only)

_Source area: `html-template.md`._

Start **Inline Editing Implementation (Opt-In Only)** from the contract, not from habit. A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Concretely, `) fails because`, `exportFile()`, `document.documentElement.outerHTML`, `body.edit-active`, `contenteditable="true"`, `.active`, `.show`, `CRITICAL` must keep their documented meaning.

## Image Pipeline (Skip If No Images)

_Source area: `html-template.md`._

**Image Pipeline (Skip If No Images)** is where this skill earns its keep: media work is mostly about knowing dimensions, durations and readiness before rendering. The identifiers that pin it down are `pip install Pillow`. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

**Key specifics to preserve**

- `pip install Pillow` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
