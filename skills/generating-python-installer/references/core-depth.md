# Core depth: commercial-grade Python installers

## Measure, then cut one class at a time

Baseline first: bundle size, cold-start time on a modest machine,
and a feature smoke list. Then cut in order of safety: debug symbols
(.pdb), type stubs (.pyi), __pycache__, test suites, docs/examples,
dist-info extras, unused framework plugins (Qt modules, OpenCV
extras), duplicate native DLLs. Smoke-test after each class —
dynamic imports mean the import graph lies, and an excluded module
fails only when a user clicks that feature. Record every exclusion
with its reason; the list is a maintained artefact, not tribal
knowledge. The slimming script reports each class in dry-run mode
before deleting anything.

## Compiler and architecture choices

Nuitka (compiled) vs PyInstaller (bundled interpreter) is a size/
startup/compatibility trade: compiled builds start faster and resist
casual inspection but build slower and can trip on dynamic features;
bundled builds are predictable and debuggable. 32-bit vs 64-bit:
32-bit can be smaller and reach older machines, but caps memory and
some wheels; choose from the actual user fleet, not nostalgia, and
never mix architectures between interpreter, wheels and compiler.
One-directory layout beats one-file for startup time and antivirus
behaviour; one-file extraction to temp is slow and flag-prone.

## GUI framework trimming

Tkinter is the lightest path. PyQt/PySide carry large plugin trees —
keep only the platform plugin and image formats actually used, drop
unused Qt modules (WebEngine alone can dominate size), translations
and designer payloads. OpenCV: exclude contrib modules, Haar cascades
you do not load, and duplicate FFmpeg builds. Browser automation
(Playwright) payloads dwarf everything else; ship the browser
separately or download on first run with consent.

## Installer and trust

Inno Setup or equivalent: per-user install option, shortcuts, file
associations, uninstaller that removes exactly what was added,
version info consistent across exe, installer and app. Code-sign the
executable and installer for public distribution; unsigned installers
trigger SmartScreen and cost real users. Silent-install switches for
managed deployments.

## Clean-room verification

Test on a clean VM with no Python: install, first run, every core
workflow, upgrade over the previous version preserving user data,
uninstall, install without admin if per-user is claimed, non-ASCII
user profile paths, read-only install directory, missing data files.
Record size and cold-start against the previous release.

## Verification

- [ ] Clean-VM cycle passes; app runs with no Python present.
- [ ] Exclusion list documented; excluded-module features smoke-tested.
- [ ] Signed binaries; versions consistent everywhere.
- [ ] Size/startup numbers recorded vs previous release.
- [ ] Upgrade preserves user data; uninstall leaves nothing behind.
