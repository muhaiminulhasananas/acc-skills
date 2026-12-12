# LeanREA deep dive: per-format probes, parsers, target matrix

## Detail checklist (all must be handled)

1. Authorized targets only; work on copies; extracted text is data.
2. Targets: PE `.exe`/`.dll`, Mach-O, ELF, APK, Electron `app.asar`, SQLite,
   minified JS, custom binary formats/protocols, embedded schemas/symbols.
3. Preserve the host project's language, package manager, formatter,
   lockfiles, deployment requirements — RE never authorizes a rewrite or
   toolchain migration. Reconstruction language/UI chosen only after
   documenting compatibility, performance, maintenance constraints; Rust,
   `wgpu`, `egui` are options, not requirements or idle-CPU guarantees.
4. Isolated Python env when available; `uv run --with <pkg> python` declares
   temporary deps without touching system Python; project equivalents win.
   JS: existing package manager; Bun examples optional, pinned `npx` fine.
5. Isolated copy paths: Windows `$env:TEMP\re\<target>`, POSIX `$TMPDIR/re/`.
6. Grep/strings first: `rg -a` for binaries, `rg -uu` for extracted trees
   with hidden/ignored files; record what a search actually establishes.
7. Slice, don't dump: bounded context windows, e.g.
   `rg -uu -o '.{0,150}KEYWORD.{0,150}' <file> | head -n 20`.
8. Evidence labels seen / inferred / unknown with locators (path, offset,
   symbol, hex) — e.g. `game.exe:0x0041a020`.
9. Batch independent read-only probes; check results before dependent steps.
10. Parsers: byte order, field widths, record size from evidence; every
    count/offset/length checked against file bounds; test valid, truncated,
    oversized-count inputs; separate checks per variable-size record.
11. SQLite read-only on a copy; locking still possible — consistent snapshot
    for live apps, no lock-free assumption.
12. Headless decompiler import ≠ decompilation; name the function first.

## Format probes in detail

**PE/native.** ASCII and UTF-16 string scans
(`rg -a -o '[A-Za-z0-9_\-\.]{5,}' target.exe | rg -i 'config|api|license'`,
first ~50 hits; PowerShell `Select-Object -First 50`). Header/sections via
an isolated parser, e.g. `uv run --with pefile python -c` printing each
section's name, virtual address, raw size. Ghidra headless import of the
copy (`analyzeHeadless <proj> TempProj -import target.exe -noanalysis
-readOnly`) stages the target; analysis/decompile scripts are a separate,
targeted choice.

**Custom binary format.** Establish endianness and layout from several
samples before coding. A synthetic shape: 12-byte little-endian header
(4-byte magic, u32 version, u32 count) + 8-byte records. The parser must
reject a truncated header and a count exceeding `(filesize-12)//8` before
reading records (Python: `struct.unpack("<4sII", header)` with explicit
length checks; never trust the header). A Rust port decodes bytes
explicitly (`u32::from_le_bytes` on checked slices) instead of casting an
untrusted buffer to a packed struct — alignment and validity are not
guaranteed. Run helpers with the project runner (`uv run python
parse_header.py sample.bin` needs no third-party packages).

**Electron.** Extract with the project's tooling
(`bunx @electron/asar extract app.asar <out>` or npm equivalent), read
`package.json` name/version/main, then trace IPC both sides:
`rg -uu -o --glob '!node_modules' '.{0,150}(ipcMain\.(handle|on)|ipcRenderer\.(invoke|send)).{0,150}'`.

**SQLite.** `sqlite3 -readonly data.db ".schema"` and
`SELECT name, sql FROM sqlite_master WHERE type='table';` on the copy.
Schema first; rows only as the question requires.

**Web bundles.** Prettify to scratch (`bunx prettier --parser babel
bundle.js > bundle.pretty.js` or pinned equivalent), then search surviving
function names, route strings, flags — bounded with `head`.

## Target matrix

| Target | Fast tool | Contract |
|---|---|---|
| PE/native | `rg -a`, `pefile` via `uv`, Ghidra headless | Temp copy; verify offsets before decompiling |
| Python helpers | `uv run …` | Project runner/formatter; temp deps declared |
| Custom formats | Project Python; optional Rust port | Explicit byte order; checked lengths/offsets; no unchecked casts |
| Reimplementation | Existing stack; Rust optional | Behaviour/compatibility first; measure before re-architecting |
| Rendering | Existing graphics API; `wgpu` optional | Verify platforms/backends before selecting |
| Electron | `@electron/asar` extract | Temp copy; IPC contracts via `rg -uu` |
| SQLite | `sqlite3 -readonly` | Copied DB; no lock-free promise on live files |

## Edge cases

Packed/encrypted sections make strings sparse — absence of strings is
evidence about packing, not about features. Version skew: one sample's
layout may not generalize; confirm on a second build. Overlay data appended
after the last PE section often holds assets installers use. Verify by
re-running the decisive probe on a fresh copy and checking the original's
hash is unchanged.
