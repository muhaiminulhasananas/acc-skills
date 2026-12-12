# frontend-slides — detailed reference 5

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Image Processing

_Source area: `html-template.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses. Applied to **Image Processing**, the concrete surface is `crop_circle()`, `resize_max(max_dim=1200)`, `img.crop()`, `_processed`, `RGBA`, `LANCZOS`, `1MB`, `ImageDraw`.

## Image Placement

_Source area: `html-template.md`._

Start **Image Placement** from the contract, not from habit. Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses. Concretely, `400px`, `8px`, `1px`, `12px`, `32px`, `200px`, `logo_round`, `assets/logo_round.png` must keep their documented meaning.

## Code Quality

_Source area: `html-template.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Applied to **Code Quality**, the concrete surface is `<section>`, `<nav>`, `<main>`, `prefers-reduced-motion`, `ARIA`.

**Key specifics to preserve**

- `<section>` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `<nav>` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `<main>` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `prefers-reduced-motion` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ARIA` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## File Structure

_Source area: `html-template.md`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Applied to **File Structure**, that means naming the exact inputs, outputs and failure modes before touching anything.

**Procedure**

1. State the single takeaway per slide.
2. Cap words, bullets and visual elements by density limits.
3. Use viewport-relative sizing with safe minimums.
4. Check overflow at every validation size before delivery.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Implementation unit: info

_Source area: `scripts/export-pdf.sh`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Applied to **Implementation unit: info**, the concrete surface is `CYAN`, `INFO`, `GREEN`, `YELLOW`, `WARNING`, `ERROR`, `VIEWPORT_W`, `VIEWPORT_H`.

**Key specifics to preserve**

- `CYAN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `INFO` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GREEN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `YELLOW` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `WARNING` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ERROR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `VIEWPORT_W` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `VIEWPORT_H` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `COMPACT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `POSITIONAL` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: ok

_Source area: `scripts/export-pdf.sh`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Applied to **Implementation unit: ok**, the concrete surface is `GREEN`, `YELLOW`, `WARNING`, `ERROR`, `VIEWPORT_W`, `VIEWPORT_H`, `COMPACT`, `POSITIONAL`.

## Implementation unit: warn

_Source area: `scripts/export-pdf.sh`._

Start **Implementation unit: warn** from the contract, not from habit. A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Concretely, `YELLOW`, `WARNING`, `ERROR`, `VIEWPORT_W`, `VIEWPORT_H`, `COMPACT`, `POSITIONAL`, `--compact` must keep their documented meaning.

**Key specifics to preserve**

- `YELLOW` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `WARNING` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ERROR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `VIEWPORT_W` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `VIEWPORT_H` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `COMPACT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `POSITIONAL` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--compact` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `2MB` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `scripts/export-pdf.sh` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: err

_Source area: `scripts/export-pdf.sh`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Applied to **Implementation unit: err**, the concrete surface is `ERROR`, `VIEWPORT_W`, `VIEWPORT_H`, `COMPACT`, `POSITIONAL`, `--compact`, `2MB`, `scripts/export-pdf.sh`.

## Command and environment surface of export-pdf.sh

_Source area: `scripts/export-pdf.sh`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Command and environment surface of export-pdf.sh**, write the expected behaviour down first in terms of `--compact`, `CDPATH`, `COMPACT`, `DOCTYPE`, `ERROR`, `EXPORT_SCRIPT`, `FILE_SIZE`, `GREEN`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Implementation unit: extract_pptx

_Source area: `scripts/extract-pptx.py`._

A slide is a viewport-constrained poster: one idea, readable at distance, nothing clipped at any supported size. Design for the smallest viewport first and let larger screens add breathing room, not more content. Applied to **Implementation unit: extract_pptx**, the concrete surface is `PowerPoint`, `extract_pptx`, `file_path`, `output_dir`, `slides_data`, `assets_dir`, `exist_ok`, `slide_num`.

**Key specifics to preserve**

- `PowerPoint` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `extract_pptx` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `file_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `output_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `slides_data` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `assets_dir` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `exist_ok` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `slide_num` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `slide_data` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `has_text_frame` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
