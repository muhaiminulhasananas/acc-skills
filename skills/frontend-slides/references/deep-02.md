# frontend-slides — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## JavaScript

_Source area: `SKILL.md`._

Start **JavaScript** from the contract, not from habit. A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content.

## Accessibility

_Source area: `SKILL.md`._

Start **Accessibility** from the contract, not from habit. A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Concretely, `main`, `section`, `nav`, `prefers-reduced-motion` must keep their documented meaning.

**Key specifics to preserve**

- `main` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `section` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `nav` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `prefers-reduced-motion` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Content Density Limits

_Source area: `SKILL.md`._

Start **Content Density Limits** from the contract, not from habit. A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content.

**Procedure**

1. Use viewport-relative sizing with safe minimums.
2. Check overflow at every validation size before delivery.
3. State the single takeaway per slide.
4. Cap words, bullets and visual elements by density limits.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Anti-Patterns

_Source area: `SKILL.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Applied to **Anti-Patterns**, the concrete surface is `-clamp(...)`.

## Related ECC Skills

_Source area: `SKILL.md`._

**Related ECC Skills** is where this skill earns its keep: a slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. The identifiers that pin it down are `frontend-patterns`, `liquid-glass-design`, `e2e-testing`. Design for the smallest viewport first and let larger screens add breathing room, not more content.

## Deliverable Checklist

_Source area: `SKILL.md`._

**Deliverable Checklist** is where this skill earns its keep: a slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content.

## Style Presets Reference

_Source area: `STYLE_PRESETS.md`._

**Style Presets Reference** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `frontend-slides`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

**Key specifics to preserve**

- `frontend-slides` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Viewport Fit Is Non-Negotiable

_Source area: `STYLE_PRESETS.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. For **Viewport Fit Is Non-Negotiable**, write the expected behaviour down first, then implement to that note. Design for the smallest viewport first and let larger screens add breathing room, not more content.

## Golden Rule

_Source area: `STYLE_PRESETS.md`._

Start **Golden Rule** from the contract, not from habit. A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content.

## Density Limits

_Source area: `STYLE_PRESETS.md`._

**Density Limits** is where this skill earns its keep: a slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. The identifiers that pin it down are `cqw`. Design for the smallest viewport first and let larger screens add breathing room, not more content.

**Key specifics to preserve**

- `cqw` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Single-Slide / One-Pager Architecture Mode

_Source area: `STYLE_PRESETS.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Single-Slide / One-Pager Architecture Mode**, the concrete surface is `container-type: inline-size`, `cqw`, `left: ingestion/inputs`, `center: core processing/engine`, `right: outputs/integrations`, `bottom: infrastructure/telemetry`.

## Mandatory Base CSS

_Source area: `STYLE_PRESETS.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. For **Mandatory Base CSS**, write the expected behaviour down first in terms of `VIEWPORT`, `FITTING`, `MANDATORY`, `BASE`, `STYLES`, `--slide-padding`, `--title-size`, `--h2-size`, then implement to that note. Design for the smallest viewport first and let larger screens add breathing room, not more content.

## Viewport Checklist

_Source area: `STYLE_PRESETS.md`._

**Viewport Checklist** is where this skill earns its keep: a slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. The identifiers that pin it down are `.slide`, `height: 100vh`, `height: 100dvh`, `overflow: hidden`, `clamp()`, `max-height`, `auto-fit`, `minmax()`. Design for the smallest viewport first and let larger screens add breathing room, not more content.

**Key specifics to preserve**

- `.slide` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `height: 100vh` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `height: 100dvh` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `overflow: hidden` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `clamp()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `max-height` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `auto-fit` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `minmax()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `700px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `600px` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Mood to Preset Mapping

_Source area: `STYLE_PRESETS.md`._

Start **Mood to Preset Mapping** from the contract, not from habit. A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content.

**Procedure**

1. Use viewport-relative sizing with safe minimums.
2. Check overflow at every validation size before delivery.
3. State the single takeaway per slide.
4. Cap words, bullets and visual elements by density limits.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.
