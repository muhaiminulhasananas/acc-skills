# Resolve Fusion Presets: Building Your Own

## Principle

Reusable Fusion effects (highlight bloom, RGB fringe/displacement, subject halo/luma glow) should be presets you built or are licensed for, with documented parameters and provenance. Compatibility-example graphs copied from elsewhere often carry visual defects — blown highlights, channel remaps that shift color, translated borders — and unknown licensing. Build restrained starting points, tune per shot, verify renders.

## Highlight bloom (restrained starting point)

SoftGlow-style node: threshold ~0.70 (only highlights bloom), gain ~0.10–0.15, glow size ~5–8, blend ~0.2, alpha preserved, frame clamping. Tune: raise threshold if skin tones bloom; lower gain if halation looks foggy. Check stills at 100% + motion (flicker on speculars).

## RGB fringe / displacement

Separate channels via ChannelBoolean-style operations, offset R/B by ±1–2 px in opposite directions, recombine. Subtlety is everything: 1px at 1080p reads as lens character, 6px reads as broken. Mask to edges/subject where full-frame fringe distracts; watch text/graphics (fringe destroys legibility).

## Subject halo / luma glow

Derive mask from luminance (threshold low ~0.07, high ~0.35 as starting points) or subject rectangle/segmentation, blur mask, composite glow. Rectangle masks are crude — feather heavily or use proper rotoscope/segmentation for hero shots. Halo color sampled from scene lighting, not default white.

## Preset packaging

Save as Fusion `.setting` macros with exposed controls (threshold, gain, size, blend), named clearly, versioned. Installer scripts (Lua/fuscript) only from trusted sources, reviewed before running; idempotent install (rerun doesn't duplicate/corrupt), existing presets untouched, backup before overwrite. Provenance note per preset: author, date, parameters, verified Resolve version, render checks performed (import, parameter readback, save/reopen, short render).

## Verification

Import into clean project · apply to test clip · parameter readback matches spec · save/reopen project · render 30+ frames · visual review stills + motion at 100% · performance acceptable at delivery resolution. Visual approval is per-shot; a preset passing technical checks can still look wrong on new footage.

## Pitfalls

Blown highlights from gain+threshold interaction · green channel remap artifacts · full-frame border translation from transform nodes · unfeathered rectangle halos · presets tuned on one shot applied blindly to a sequence · running unreviewed installer scripts.
