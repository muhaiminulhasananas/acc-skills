# frontend-slides — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Frontend Slides

_Source area: `SKILL.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Applied to **Frontend Slides**, that means naming the exact inputs, outputs and failure modes before touching anything.

**Procedure**

1. State the single takeaway per slide.
2. Cap words, bullets and visual elements by density limits.
3. Use viewport-relative sizing with safe minimums.
4. Check overflow at every validation size before delivery.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## When to Activate

_Source area: `SKILL.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. For **When to Activate**, write the expected behaviour down first in terms of `.ppt`, `.pptx`, then implement to that note. Design for the smallest viewport first and let larger screens add breathing room, not more content.

**Key specifics to preserve**

- `.ppt` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.pptx` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Non-Negotiables

_Source area: `SKILL.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. For **Non-Negotiables**, write the expected behaviour down first in terms of `STYLE_PRESETS.md`, `STYLE_PRESETS`, then implement to that note. Design for the smallest viewport first and let larger screens add breathing room, not more content.

**Key specifics to preserve**

- `STYLE_PRESETS.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `STYLE_PRESETS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Workflow

_Source area: `SKILL.md`._

Start **Workflow** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Detect Mode

_Source area: `SKILL.md`._

Start **Detect Mode** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `.ppt`, `.pptx` must keep their documented meaning.

**Key specifics to preserve**

- `.ppt` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.pptx` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Discover Content

_Source area: `SKILL.md`._

**Discover Content** is where this skill earns its keep: a slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. The identifiers that pin it down are `IMPORTANT`. Design for the smallest viewport first and let larger screens add breathing room, not more content.

## Discover Style

_Source area: `SKILL.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Discover Style**, the concrete surface is `.ecc-design/slide-previews/`, `STYLE_PRESETS.md`, `STYLE_PRESETS`.

**Key specifics to preserve**

- `.ecc-design/slide-previews/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `STYLE_PRESETS.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `STYLE_PRESETS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Build the Presentation

_Source area: `SKILL.md`._

Start **Build the Presentation** from the contract, not from habit. A release is a reproducible artifact plus evidence it was tested in an environment like the user's. Pin versions, record sizes and checksums, and test install, upgrade and removal — not just first run. Concretely, `presentation.html`, `[presentation-name].html`, `assets/`, `STYLE_PRESETS.md`, `STYLE_PRESETS` must keep their documented meaning.

## Enforce Viewport Fit

_Source area: `SKILL.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Applied to **Enforce Viewport Fit**, the concrete surface is `.slide`, `height: 100vh; height: 100dvh; overflow: hidden;`, `clamp()`, `STYLE_PRESETS.md`, `STYLE_PRESETS`.

## Validate

_Source area: `SKILL.md`._

Start **Validate** from the contract, not from habit. A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content.

## Deliver

_Source area: `SKILL.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. For **Deliver**, write the expected behaviour down first in terms of `open file.html`, `xdg-open file.html`, `start "" file.html`, then implement to that note. Design for the smallest viewport first and let larger screens add breathing room, not more content.

**Key specifics to preserve**

- `open file.html` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `xdg-open file.html` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `start "" file.html` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## PPT / PPTX Conversion

_Source area: `SKILL.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. For **PPT / PPTX Conversion**, write the expected behaviour down first in terms of `python3`, `python-pptx`, `PowerPoint`, then implement to that note. Design for the smallest viewport first and let larger screens add breathing room, not more content.

**Key specifics to preserve**

- `python3` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `python-pptx` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PowerPoint` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation Requirements

_Source area: `SKILL.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Applied to **Implementation Requirements**, that means naming the exact inputs, outputs and failure modes before touching anything.

**Procedure**

1. State the single takeaway per slide.
2. Cap words, bullets and visual elements by density limits.
3. Use viewport-relative sizing with safe minimums.
4. Check overflow at every validation size before delivery.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## HTML / CSS

_Source area: `SKILL.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Applied to **HTML / CSS**, that means naming the exact inputs, outputs and failure modes before touching anything.
