# Core depth: one master, every size, no surprises

## Two sources, one output

Icons come from a vector source (Iconify collections, SF Symbols-style
glyphs, a designer SVG) or from a supplied master image. Either way
the output contract is identical: an asset catalog `AppIcon.appiconset`
with exact pixel sizes, a correct `Contents.json`, opaque marketing
icon, and filenames that match the manifest. Match the existing
style first — grid, stroke weight, corner radius, colour, optical
padding — before generating anything new; a technically perfect icon
in the wrong visual language is still wrong.

## Size discipline

Render every size from the largest master (1024×1024 minimum),
downscaling with a quality filter; never upscale a small raster.
iPhone needs 20/29/40/60pt at @2x/@3x, iPad adds 76pt and 83.5pt
@2x, marketing is 1024×1024. Verify exact pixel dimensions after
export — a 1023px marketing icon fails validation late and
expensively. Flatten alpha onto the brand background; transparency in
the marketing icon is rejected, and semi-transparent edges elsewhere
halo against dark wallpapers.

## Legibility at small sizes

The 20pt notification icon is the real design test: bold silhouette,
no fine detail, no text, contrast that survives light and dark
surfaces. Preview at actual size on both backgrounds, and at arm's
length. If the glyph needs explanation at 40px, simplify the glyph,
not the explanation. Keep optical padding consistent so the icon does
not look larger or smaller than neighbours on the home screen.

## Colour and weight options

Custom colour, stroke weight and background are parameters, not new
assets: generate variants from the same master, name them
deterministically, and record which variant shipped. Search icon
collections by concept, preview candidates at small size, and check
licence terms for commercial use before committing to a glyph.

## Verification

- [ ] Every required size exists at exact pixels; Contents.json parses.
- [ ] Marketing icon is 1024×1024 and fully opaque.
- [ ] Smallest size is legible on light and dark backgrounds.
- [ ] Style matches existing icons (weight, radius, padding, colour).
- [ ] Asset catalog builds without warnings in Xcode.
