# Delivery Gate — Design Reference

Depth reference: why a mechanical gate, exact check semantics, installation,
learning-library layout, configuration, worked scenarios, and limits. The
bundled `scripts/delivery_gate.py` implements this design with the standard
library only (Python 3.8+, cross-platform).

## 1. Why mechanical, why a stop hook

Built-in checks cover code quality (build → type → lint → test). The failure
this gate targets is different: working code shipped while session hygiene
was neglected — learning not captured, shortcuts rationalised, disk silently
filling. Over many "ship and forget" sessions nobody grows. A Stop hook with
**deterministic checks only** — file mtimes, disk usage, regex over the
transcript tail, no model inference — is the CI-gate pattern applied to
session completion: verify machine-readable facts instead of trusting
self-reported status.

It complements reasoning gates (self-audit style: completeness, consistency,
groundedness, honesty across the output). Delivery gate asks "was the learning
library touched today, is disk safe?"; self-audit asks "is the content
correct and honest?". Defense in depth — neither substitutes for the other.
Companions: verification-loop (code checks), gateguard-style PreToolUse
safety gates (before actions, where this one acts after).

## 2. Check semantics (exact)

| Check | Mechanism | On hit |
|---|---|---|
| Rationalisation patterns | 4 regexes over last 8,000 transcript chars | Warning only, never blocks |
| Stale learning libraries | mtime vs today, 5 configurable paths | Warn if some stale; block complex tasks when ≥3 stale **or** growth-log stale |
| Disk < 50 GB | `shutil.disk_usage` on home volume | Reminder |
| Disk < 30 GB | same | Warning |
| Disk < 15 GB | same | **Block** (exit 2), every Stop |

Precise rules:
- **Complex task** = ≥3 Edit/Write tool calls, counted from structured
  tool-call JSON in the transcript (`"name": "Edit"|"Write"`) so ordinary
  prose mentioning editing doesn't inflate the count. An explicit
  `edit_count` in the payload overrides counting.
- **Block conditions**: disk critical (any session); or complex task with
  ≥3 of 5 libraries stale; or complex task with `growth-log` specifically
  stale. Passing a complex task therefore requires growth-log fresh **and**
  at most 2 stale — updating only `output-index.md` still blocks.
- **No memory directory** → learning checks skipped with a warning; complex
  tasks are not blocked (blocking would deadlock new setups); disk checks
  still apply. Only the current project's directory is consulted, never
  another project's — a privacy boundary.
- **Block at most once**: when the harness re-runs the hook with
  `stop_hook_active: true`, exit 0 immediately. An unfixable condition (disk)
  must not trap the session forever.
- **Short sessions** (<40 transcript chars) skip content checks after disk.
- **Transcript resolution**: payload may carry `transcript_path` (read the
  file; missing/unreadable → warn and fall back to inline text) or inline
  `transcript_tail`, or raw text. Feedback goes to **stderr**; never echo the
  payload to stdout, which would overwrite the blocking reason.
- **Per-file error tolerance**: one unreadable library counts as stale; the
  scan continues for the rest. Directory libraries are fresh if *any* file
  inside was modified today.

Rationalisation patterns target surface signals of cut-short thinking:
"pre-existing bug/issue" dismissals (unless qualified with that/which/and),
"skipping tests/lint/coverage/type-check for now", "tests are failing but
we'll fix later", "leaving/not fixing the failing tests/build". Warn-only
because regex heuristics false-positive; the human/model decides.

## 3. Install

Copy the script somewhere stable and register it as a Stop hook with a short
timeout (it runs at every stop; keep it fast):

```bash
mkdir -p ~/.claude/scripts
cp scripts/delivery_gate.py ~/.claude/scripts/
```

```json
{ "hooks": { "Stop": [ { "hooks": [ {
  "type": "command",
  "command": "python3 ~/.claude/scripts/delivery_gate.py",
  "timeout": 5
} ] } ] } }
```

## 4. Learning libraries

Create in the project memory directory
(`~/.claude/projects/<encoded-project-path>/memory/`, where every
non-alphanumeric character of the project path becomes `-`):

```text
memory/
├── growth-log/             # daily learning entries (directory)
├── decisions/log.md        # decision log
├── output-index.md         # index of session outputs
├── ratings-tracker.md      # skill ratings over time
└── tooling_capabilities.md # known-tools inventory
```

Create the files *before* enabling blocking; a gate over nonexistent files
teaches people to disable it. Customise the `LIBS` mapping to your structure.

## 5. Configuration (top of script)

| Setting | Default | Purpose |
|---|---|---|
| `RATIONALISATIONS` | 4 patterns | Shortcut-language regexes |
| `LIBS` | 5 libraries | Paths checked for today's mtime |
| `REQUIRED_LIB` | `growth-log` | Must be fresh on complex tasks |
| `MAX_STALE_ON_COMPLEX` | 2 | Block above this stale count (≥3) |
| `COMPLEX_EDIT_THRESHOLD` | 3 | Edit/Write calls = complex |
| `MIN_TRANSCRIPT_CHARS` | 40 | Skip content checks below this |
| `TAIL_CHARS` | 8,000 | Rationalisation scan window |
| `DISK_REMIND/WARN/BLOCK_GB` | 50 / 30 / 15 | Disk tiers |

Adoption path: warn-only for a week, read warnings, tune; then enable
blocking for the near-zero-false-positive checks. Test every path: simple
passes, complex-with-logs passes, complex-without blocks once, second stop
passes, low disk blocks, missing memory dir warns.

## 6. Worked scenarios

- Simple session, 1 edit → not complex → exit 0.
- Complex, 5 edits, growth-log + 2 others updated today (2 stale) → exit 0.
- Complex, 4 edits, all 5 stale → exit 2, "5 learning libraries stale…".
- Complex, only output-index updated → growth-log stale → exit 2.
- Disk 12 GB free → exit 2 regardless of task size; re-stop with
  `stop_hook_active` → exit 0 (warned once, not trapped).
- Transcript says "skipping tests for now" → warning naming the phrase,
  session may still end — the signal is recorded, judgement stays human.

## 7. Limits, honestly

The gate enforces the *habit* of touching libraries, not the quality of what
was recorded; empty entries pass. That is by design — mechanical gates check
machine-verifiable facts — but if gaming appears, fix the culture or remove
the gate rather than adding content policing to a regex script. Mtime checks
use local calendar days, so work spanning midnight can look stale/fresh
oddly; thresholds are starting points, not laws. (The reference design this
pattern is drawn from went through four automated review rounds with nine
real bugs found and fixed — budget similar hardening if you extend it.)
