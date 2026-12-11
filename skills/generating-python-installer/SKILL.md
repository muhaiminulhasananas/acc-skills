---
name: generating-python-installer
description: Ship a Python desktop app as a small, fast-starting Windows installer — Nuitka compilation, distribution slimming, DLL footprint analysis, and Inno Setup packaging. Use when a Python application (GUI or CLI) must reach end users as a professional installer with minimal size and startup time. Not for simple script-to-exe conversion where size doesn't matter.
---

# Python Windows Installer, Commercial Grade

End users judge a desktop app by installer size, install smoothness, and
how fast the first window appears. Python apps start with a handicap — an
interpreter and library tree — so the work is compilation choices plus
ruthless, verified slimming. Measure at every step; folklore about what can
be deleted breaks apps in the field.

## Decide the shape first

- **Architecture**: 64-bit unless a dependency forces 32-bit (legacy DLLs,
  old COM components). Match the Python, dependencies, and compiler target.
- **GUI framework dominates size**: Tkinter is lightest; Qt (PyQt/PySide)
  is heaviest but richest. Framework choice made for other reasons sets
  your size floor — know it before promising numbers.
- **One-file vs installed folder**: a real installer (Inno Setup) with an
  installed folder starts faster and updates cleaner than a self-extracting
  single exe, which unpacks on every launch. Prefer the installer for
  anything beyond a utility.

## Compile with Nuitka

Use standalone mode so the distribution is self-contained. Enable the
plugins your stack needs (Qt, Tkinter, numpy, etc.), exclude modules the
app provably doesn't use (test suites of dependencies, unused stdlib
corners, alternative GUI backends), and keep a written exclusion list with
reasons — exclusions are where "works on my machine" field failures breed,
because dynamic imports hide usage from static analysis. Compile, then run
the full app from the dist folder on a clean-ish environment before
slimming anything.

## Slim the distribution, verifying as you go

Typical safe removals, each followed by a smoke test of the affected
feature: debug symbols (.pdb), type stubs (.pyi), `__pycache__`, bundled
test directories, docs/examples of dependencies, duplicate DLL copies, and
oversized `.dist-info` metadata. Analyse the DLL footprint: list every DLL
with size, identify which dependency brought it, and challenge the big ones
— an unused image-format plugin or database driver can outweigh your whole
application code. Record size before/after each pass so regressions are
visible in later releases.

## Startup time is a feature

Profile cold start: interpreter init, import time of heavy modules (defer
imports behind first use), GUI construction. Lazy-load heavy features,
show the window before loading optional subsystems, and keep antivirus-
unfriendly behaviours (writing executables at runtime) out of the design.
Measure on a modest machine, not the build workstation.

## Package with Inno Setup

Script the installer: install directory, shortcuts, file associations if
needed, uninstaller that removes what it added, version info matching the
app, and silent-install switches for managed deployments. Code-sign the
installer and main executable if you distribute publicly — unsigned
installers trigger SmartScreen warnings that cost real users. Test the full
cycle on a clean VM: install, first run, upgrade over previous version,
uninstall, and install without admin rights if you claim per-user support.

## Release checklist

- Clean-VM install/upgrade/uninstall tested; app runs with no Python present.
- Size and cold-start numbers recorded against the previous release.
- Exclusion list reviewed; features touching excluded modules smoke-tested.
- Signed binaries; version numbers consistent across exe, installer, app.
- Crash/edge behaviour sane: missing data files, read-only install dir,
  non-ASCII user profile paths.

## Example trajectory

A PySide app with OpenCV and browser automation starts above 300 MB.
Framework plugins trimmed, unused Qt modules and OpenCV extras excluded,
test/doc payloads stripped, duplicate DLLs removed — each step smoke-tested
— landing at a fraction of the original with faster cold start, then
packaged and signed. The numbers matter less than the method: measure,
cut one class at a time, verify.

## Pitfalls

- Excluding modules by guesswork; dynamic imports fail only for users.
- Slimming before the un-slimmed build is proven working.
- One-file packaging chosen for looks, paid for in startup time and AV flags.
- Testing only on the dev machine, where Python and DLLs already exist.

## Verification gate

Clean-VM cycle passes, size/startup measured and recorded, exclusion list
documented, installer signed (or unsigned state explicitly accepted), and
the app's core workflows exercised from the installed copy.
