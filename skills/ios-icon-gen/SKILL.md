---
name: ios-icon-gen
description: Create Xcode-ready icon imagesets for iOS/macOS from SF Symbols or open-license icon collections (e.g. Iconify), matching an existing project's size, weight, and color. Use when generating, searching for, or replacing icon assets in an asset catalog.
---

# iOS Icon Generation

Produce `.imageset` folders Xcode accepts without warnings, visually
consistent with icons already in the project.

## Decide the source
- **SF Symbols**: Apple-native look, works offline on macOS, licensing tied to
  Apple platforms — do not ship SF Symbols in Android/web builds or use them
  as a logo/trademark.
- **Open collections via Iconify** (`https://api.iconify.design`): far wider
  choice; check each collection's license (MIT/Apache/CC variants) and keep
  attribution where required. Record icon id + license in a credits file.

## Workflow
1. **Survey the catalog.** Find `Assets.xcassets`, open 2–3 existing
   imagesets: note point size, scales present (1x/2x/3x or single-size),
   stroke weight, corner treatment, and tint hex. New icons must match.
2. **Search candidates.** Query Iconify search
   (`/search?query=receipt&limit=20`) or browse SF Symbols by keyword.
   Shortlist by silhouette clarity at small size, not detail at large size.
3. **Preview at final size.** Render at the actual point size (e.g. 24pt) on
   light and dark backgrounds; reject icons that turn to mush or whose optical
   weight differs from neighbors.
4. **Render PNGs.** For a 24pt icon produce 24/48/72 px (1x/2x/3x), transparent
   background unless the design uses a filled tile, sRGB color space.
   - Iconify: fetch SVG (`/{prefix}/{name}.svg?color=%23RRGGBB&width=72`) and
     rasterize with a vector tool (`rsvg-convert`, `inkscape`, or macOS
     `sips` where supported) at each scale — never upscale a small PNG.
   - SF Symbols: render via a small Swift/AppKit snippet using
     `NSImage(systemSymbolName:accessibilityDescription:)` with a symbol
     configuration for point size and weight, then write PNG data.
5. **Write `Contents.json`** listing each file with `idiom`, `scale`, and
   filename; use a stable asset name (lowerCamelCase matching project style).
6. **App icon specifically**: modern Xcode accepts a single 1024x1024 PNG;
   no transparency, no rounded corners baked in (the system masks it).

## Example
Receipt icon, 24pt, tint #8E8E93, from Material Symbols:
`curl "https://api.iconify.design/material-symbols/receipt-long-outline.svg?color=%238E8E93&width=72" -o icon@3x.png`
(verify the endpoint returns SVG vs PNG for your parameters; rasterize SVG
locally if needed), repeat at 48/24 px, then write the imageset JSON.

## Pitfalls
- Mixing filled and outline styles in one tab bar.
- Baking tint into PNGs when the app expects template images tinted at
  runtime — check `template-rendering-intent` in existing assets.
- Wrong color space (Display P3 vs sRGB) causing washed-out tints.
- Forgetting dark-mode variants where the catalog uses appearance entries.

## Verification gate
Open the imageset in Xcode (or validate JSON + `file`/`sips -g pixelWidth`
each PNG): dimensions exact multiples, no missing-scale warnings, icon legible
at 1x on both backgrounds, license recorded, asset name referenced correctly
in code (`Image("receiptIcon")` / `UIImage(named:)`).

## Detailed reference index

The reference files below expand every topic of this skill with procedures,
worked examples, decision tables, edge cases and verification checklists.
Read the entry for the exact topic you are touching before improvising.

- [references/deep-01.md](references/deep-01.md)
- [references/deep-02.md](references/deep-02.md)

- [references/core-depth.md](references/core-depth.md) — hand-written core depth: decision tables, worked examples, verification

### Topic coverage

- iOS Icon Generator
- When to Activate
- Core Principles
- Two Sources, One Output Format
- Always Match Existing Style
- Output Structure
- Examples
- Step 1: Assess Requirements
- Step 2: Search for Icons
- Step 3: Preview (Optional)
- Step 4: Generate
- Step 5: Verify and Integrate
- Popular Iconify Collections
- Scripts Reference
- Best Practices
- Anti-Patterns
- Implementation unit: parseColor
- Implementation unit: parseWeight
- Implementation unit: generateIcon
- Implementation unit: requireOptionValue
- Command and environment surface of generate_icons.swift
- Implementation unit: require_value
- Implementation unit: usage
- Implementation unit: search_icons
- Implementation unit: list_collections
- Implementation unit: preview_icon
- Implementation unit: generate_icon
- Command and environment surface of iconify_gen.sh
