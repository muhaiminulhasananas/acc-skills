---
name: web-design-guidelines-audit
description: Phase 3 of web-design-guidelines — check every rule in the phase 2 rulebook against the code or the rendered page and return grouped file:line findings with fixed severity.
---

# Audit (Web Design Guidelines, Phase 3)

Check the rulebook against what exists. A finding without a file and a line — or without a rendered element that was seen — is not a finding.

## Inputs

- The scope from phase 1 (mode, target, viewports, tier).
- The rulebook from phase 2, in full. Check against exactly that text.

## Steps

1. **Read the target.** Audit mode: read every pinned file with `muse.read`. Rendered check: open the deployed preview URL or the artifact and inspect it at every pinned viewport. A viewport that was never rendered is reported as `not checked`, never as a pass.
2. **Measure the render with the render-check script.** When a headless Chrome is available, run `node scripts/render-check.mjs --file <target> --widths <pinned widths> --out <run folder>` from the skill folder. The script loads the page in a real browser engine at each pinned viewport and records horizontal overflow, tap-target sizes from `getBoundingClientRect`, computed contrast ratios, and a screenshot per viewport. Use its numbers in place of source arithmetic wherever the two disagree — the render wins. When no Chrome binary is found, the script exits with install instructions; record every viewport as `not checked` with the reason `no render engine in this run`, and write a browser brief (`browser-brief.md` in the run folder) listing the exact checks a live browser must still run. Never present source arithmetic as a render result.
2. **Check every rule, one at a time.** Work through the rulebook section by section (A, then B, then C…). For each rule, record pass, fail, or not checked. A rule checked against a file the run never read is `not checked`.
3. **Write each failure as one finding.** Format: `path:line - P0/P1/P2 rule violated in one short clause`. Example: `src/Button.tsx:42 - P0 icon button missing aria-label`. State the issue and the location. Skip explanation unless the fix is non-obvious.
4. **Measure, never eyeball, the measurable rules.** Contrast ratios are measured numbers. Tap targets are measured pixels. Viewport overflow is tested at the pinned widths. A contrast or size claim with no number is marked `unverified`, not a pass.
5. **Group the findings by file.** Files with no findings are listed with a `✓ pass` line. Grouping is by file, never by rule.
6. **Count and verdict.** Count findings per severity and per rule group. Verdict per rule group: pass when zero findings in that group, fail otherwise.

## Return contract

Return to the coordinator, in this exact shape:

```text
## src/Button.tsx

src/Button.tsx:42 - P0 icon button missing aria-label
src/Button.tsx:55 - P1 animation missing prefers-reduced-motion

## src/Card.tsx

✓ pass
```

Plus:

- `counts:` P0 = n, P1 = n, P2 = n.
- `verdicts:` one line per rule group — `A Layout: fail (2 findings)` or `A Layout: pass`.
- `not_checked:` each rule group or viewport that was never checked, with the reason.
- `render_check:` the render-check script output path and the screenshot paths per viewport, or `none` with the reason.
- `browser_brief:` the browser-brief path when the render could not be checked in this run, or `none`.
- `unverified:` each measurable claim that lacks a number.
- `files_read:` the list of files actually read, and the URLs actually opened with the time each was checked.

## Rules

- Never claim a rule was checked when it was not run or seen.
- Never report a live or deployed state from a search snippet. Open the live page and say when it was checked.
- Never invent a finding. Every finding cites a file and a line, or a rendered element seen in the artifact or deployed page.
- Never downgrade a severity to make the counts look better. P0 stays P0.
- Never skip a rule group because it looks clean. A group with no findings is a `✓ pass` line, not an omission.
