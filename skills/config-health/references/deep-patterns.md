# Config health — deep reference

Companion to SKILL.md. Runtime integrity monitoring for agent configuration
(Claude Code-style setups): hook wiring, referenced rules, guard staleness —
what is audited, how paths are resolved, what is deliberately not judged,
cost model, install shapes, and interpretation of findings.

## Role in the defence stack

A soft, early-warning layer. Session start: scan config and warn (never
block). Session work: optional per-tool guard, only if explicitly wired.
Session end: a hard delivery gate can block (exit 2) on missing deliverables.
Boundary question: "can this be fixed retroactively?" Config drift → warn
early while cheap; missing required output → hard gate at the end. This
monitor never blocks on process monitoring; findings exit 0.

Activate after installing a delivery gate (defence in depth), when hooks
silently stop firing, when rules accumulate and nobody knows which still
work, at session startup as an integrity scan, and optionally before
high-risk edit/write operations (opt-in, not default).

## The three audits

1. **Hook wiring.** Every script a hook command references, checked against
   disk. Runs at session start by default; an optional PreToolUse mode can
   re-run per matched edit/write call (see cost section — not recommended
   by default).
2. **Rule health.** Every `rules/*.md` referenced from the project
   instructions file (`CLAUDE.md`) exists. A referenced-but-missing rule is
   a finding; unreferenced files on disk are not this audit's business.
3. **Guard staleness.** Rules whose fire counter stayed zero across the last
   five sessions recorded in `rule-health.jsonl` — precisely: take the last
   five *records*, filter to sessions complex enough to judge, and only then
   verdict. Any positive count inside the window keeps a rule alive, even in
   a short session — above zero means it did fire. A rule silent across the
   whole window "may be dead": candidate for removal or repair, not proof.

## What is read (and not read)

Hook-wired settings files: `settings.json` in the user dir and project dir,
`.claude/settings.local.json` in the project dir, plus the plugin's own
`hooks/hooks.json` when a plugin root is known; the project `CLAUDE.md`;
and `$CLAUDE_CONFIG_DIR/session-data/rule-health.jsonl` (default
`~/.claude/session-data/rule-health.jsonl`). It reads no documentation to
find references and does not count how many places a script is wired —
existence, not usage analytics.

## Hook path resolution

Commands are split the way a shell splits them before any path is checked,
so a normal plugin install does not report every hook as missing:

- `~/.claude/scripts/x.py`, `$HOME/scripts/x.py`, `${USERPROFILE}/…` resolve
  against the user home.
- `${CLAUDE_PLUGIN_ROOT}/…` and `${CLAUDE_PROJECT_DIR}/…` expand from the
  environment.
- A bare relative path (`.claude/scripts/x.py`, `scripts/hooks/x.js`) is
  resolved under the project dir, the user home, **and** the plugin root,
  because the command does not say which it runs from. Reported only when
  missing under *every* audited root.
- Quoted words are single arguments: `python3 "C:\Program Files\ecc\guard.py"`
  is not cut at the space; `; | &` inside quotes are part of the name, not
  separators. One deliberate deviation from POSIX quoting: backslash escapes
  only whitespace, quotes, and shell metacharacters — never another
  backslash, `$`, or backtick — so `C:\Users\me\guard.py`,
  `\\server\share\x.py`, and `C:\$Recycle.Bin\x.py` survive intact where a
  POSIX escaper would mangle them into nonexistent paths.
- Interpreter bodies differ by kind. `sh -c "python3 x.py"` is a command
  line and is scanned again as one (`-c`, `-lc`, `--command` all count; an
  option in between like `bash -x -c` or `bash -o pipefail -c` does not
  orphan the body). A `node -e` / `python -c` body is source in another
  language where a string is a string — `p.join(r,'scripts/hooks/x.js')` is
  assembled at runtime and is not a file anything opens, so it is skipped.
  A missing file *named inside* such a body is therefore not reported.

## Skipped, not reported — and saying so

Bias every judgement toward silence, and count what was not judged. A path
the monitor cannot build is unknown, not missing. Skipped rather than
reported: tokens carrying an unresolved placeholder; placeholders expanding
outside the audited roots; single-quoted placeholders (the shell would not
expand them); commands with an unclosed quote anywhere, including inside a
`sh -c` payload; `sh -c` chains nested deeper than three levels.

`--check` prints the unjudged counts, because a blind spot nobody can see
is worse than a warning. Categories include: hook paths not audited
(placeholders/unparseable), commands with an unclosed quote (a typo, not a
design decision), nesting deeper than 3 (rest of command still audited),
interpreter bodies skipped unjudged, settings files that could not be read
(**a warning, not info** — a malformed settings file is the one input whose
contents decide the answer, and it was not audited), relative paths
satisfied by home/plugin root (the multi-root trade: a genuinely broken
project hook looks exactly like a healthy plugin one), and the resolved
plugin root it judged against. On a healthy large install, expect 0 findings
with dozens of bodies skipped and many relative paths satisfied cross-root —
those lines are the interesting ones.

## Environment inputs

| Variable | Effect |
|---|---|
| `CONFIG_HEALTH_USER_HOME` | user home; what `~` and `$HOME` resolve to |
| `CLAUDE_CONFIG_DIR` | data root; user settings + rule-health log; default `~/.claude` |
| `CLAUDE_PROJECT_DIR` | project dir |
| `CONFIG_HEALTH_PLUGIN_ROOT` | pins the plugin root (wins) |
| `CLAUDE_PLUGIN_ROOT` | plugin root |

Findings are a function of the settings files *and* these variables. When a
launcher sets `CLAUDE_CONFIG_DIR`, `~/.claude/settings.json` is not the file
being loaded — the monitor reads `$CLAUDE_CONFIG_DIR/settings.json` and
`--check` prints the resolved root. Multiple plugins installed: the provider
sets `CLAUDE_PLUGIN_ROOT` to the *running* plugin, so a line wired for a
second plugin is judged against the wrong directory — one variable cannot
describe two plugins; pin `CONFIG_HEALTH_PLUGIN_ROOT` explicitly.

Standalone install (entry + helper modules copied out of the plugin) has no
plugin root in its environment, so `${CLAUDE_PLUGIN_ROOT}/…` lines become
unresolvable and are skipped, and relative paths lose the plugin root as a
candidate — the plugin's own `scripts/hooks/x.js` references then get judged
against project/home and produce findings. Those findings are correct
reporting that coverage shrank, not noise. Fix: set
`CONFIG_HEALTH_PLUGIN_ROOT` in the hook's `env` block, or wire hooks with
`~`/`$HOME`.

## PreToolUse cost (opt-in)

Per-tool mode runs in a fresh process on every matched edit/write. "Does
this script exist" is a property of the settings files, not of the call
about to run, so it adds no tool-specific evidence — only recurring cost.
Measured on a real 23-hook-command repository (Python 3.12, Windows,
interleaved A/B, median of 30 paired runs): wiring audit in-process improved
4.33 ms → 3.83 ms despite doing strictly more work (placeholder expansion,
shell-like splitting, three roots per relative path) — the old version spent
that time producing 55 false findings, each a `stat` plus a formatted
string. But script growth 10.7 KB → 42 KB raised parse/compile 1.06 ms →
3.00 ms per invocation, because a `__main__` script is never byte-cached to
`.pyc`; whole-process median 50.6 ms → 54.7 ms (`python -c pass` ≈ 42.1 ms
for reference). Net ≈ +4.1 ms on a ~55 ms invocation (~8%), attributable to
script size, not the audit; stripping docstrings recovers only 0.15 ms.
Hence default wiring is SessionStart only (`--startup`): audit once per
session. Opt in only if per-call checking is worth ~8% on each matched call.
The hook payload is drained and discarded, never parsed or printed; its size
cannot change the verdict; `timeout` in the hook wiring, not the read, is
the bound.

Generalize the lesson: any per-tool hook pays interpreter startup + parse of
its whole script every call — keep such scripts small, import lazily, or run
at session boundaries.

## Examples of findings

- `hook "PreToolUse" references missing script: .claude/scripts/ghost.py` →
  settings point at a file that is not there. Still exit 0. Fix the path or
  restore the script; then re-run `--check`.
- `CLAUDE.md references missing rule file: rules/ghost.md` → restore the
  rule or drop the reference.
- `rule "…" has not fired in the last 5 sessions → may be dead` → window is
  the five most recent complex sessions; check whether the trigger condition
  still occurs before deleting.
- `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/hooks/guard.py"` with plugin
  installed → no finding; genuinely absent from plugin → one finding, exit 0,
  *provided* the plugin-root variable is set in the monitor's environment.
  Without it the token is unresolvable and there is no finding either way —
  silence here means "not judged", check the `--check` counts.

## Install shapes

- Managed: installer with explicit hook decision
  (`npx ecc-universal install --modules config-health --enable-hooks` wires
  SessionStart; `--no-hooks` installs script+skill only, writes nothing to
  settings, you wire it yourself). The module ships its own hook config
  merged into settings at install with the install root substituted.
  Uninstall removes the hook entry with the files.
- Standalone: copy `scripts/config-health.py` **and** its three helper
  modules (`config_health_constants.py`, `config_health_paths.py`,
  `config_health_scan.py`) into the same directory
  (`${CLAUDE_CONFIG_DIR:-~/.claude}/scripts/`); the entry imports them by
  name. Verify the entry point exists before enabling. If the launcher sets
  `CLAUDE_CONFIG_DIR`, use that path in the hook command.
- Merge hook entries into the existing `hooks` object — never replace it, or
  sibling hooks (e.g. the delivery gate) are lost.

File roles: entry CLI (startup / pre-tool / check modes), constants
(regexes, audit sets), path resolution + defensive reads, shell-command
tokenising/scanning.

## Design principles (transferable)

1. Never block on process monitoring — warn early, gate hard only at delivery.
2. Check what the end gate cannot: config behaviour vs filesystem state.
3. Bias toward silence; count what you did not judge. False warnings cost
   user trust faster than missed checks cost correctness.
4. Say what you did not check (`--check` counts) so blind spots can be fixed.

## Verification

Seed faults in a scratch config: missing script, missing rule, stale rule
(5 zero-fire records), unclosed quote, placeholder without env — confirm
each produces exactly its finding/skip count and exit 0; healthy config
produces 0 findings; malformed settings JSON produces the warning category.
