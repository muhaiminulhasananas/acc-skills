---
name: setup
description: "Phase 1 of debug-skill — check the dap debugger CLI and the language backend are installed, install only with the user's explicit approval, pick the session name and the starting breakpoint strategy, and refuse out-of-scope targets (Android/Kotlin, live Vercel) with the right alternative. Use at the start of every live-debugging run. Do NOT use to start a session, set a breakpoint, or guess a cause."
---

# Setup (Debug Skill, Phase 1)

Your job: make sure a live debugging session *can* run, and decide *how* it will start. You start no session and set no breakpoint. If the target cannot be debugged live, that is a result — report it and stop.

## What you receive

The program path, the language, the bug or question in the user's words, the run folder path (`~/workspace/debug/<slug>/`), and today's date.

## Steps

### 1. Create the run folder and the live-session log

- Run folder: `~/workspace/debug/<slug>/`, where `<slug>` is a short kebab-case name for the run.
- Live-session log: `~/workspace/debug/<slug>/live-session.md`. Create it now with these headings: `Target`, `Hypothesis`, `Stops`, `Probes`, `Killed hypotheses`, `Origin frame`, `Cleanup`.
- If a systematic-debugging run already exists for this bug, note the path of its hypothesis log (`~/workspace/debug/<slug>/hypothesis-log.md`) in the log and share its hypothesis numbering — one bug, one numbering.

### 2. Refuse out-of-scope targets — honestly, before any command

Check the target against this table first. A refusal with the right alternative is a correct phase outcome.

| Target | Verdict | Instead |
|---|---|---|
| ExampleApp Android app (Kotlin) | **Refused — no `dap` backend exists for Android/Kotlin** | systematic-debugging with Android Studio's debugger and `adb logcat` |
| Live Vercel deployment / serverless function | **Refused — a deployed function cannot be attached to a live debugger** | Reproduce locally under `dap`; read Vercel deployment and function logs for the live side |
| ShopExample local dev server (Node.js/TypeScript) | Allowed — js-debug backend | Continue below |
| Python script / Go program / Rust / C / C++ | Allowed — debugpy / dlv / lldb-dap | Continue below |
| A process the user did not name, or a production system | **Refused — never attach to an unnamed process** | Ask the user to name the exact program or process |

If refused, write the refusal and the alternative into the live-session log, return the verdict `not observed — out of scope`, and stop. Do not run any `dap` command.

### 3. Check `dap` is installed

Run `command -v dap`.

- If present, record the path and move on. Do not reinstall.
- If absent, **stop and ask the user for explicit approval to install it** before running anything. Show him exactly what will be downloaded and where it goes:
  - Preferred: `go install github.com/AlmogBaku/debug-skill/cmd/dap@latest` (needs Go installed; builds from source).
  - Alternative: the release binary from `https://github.com/AlmogBaku/debug-skill/releases/latest`, installed to `~/.local/bin/dap`.
  - Never run a piped installer (`curl ... | bash`) and never install silently. The original's one-line installer downloads a binary with no checksum verification — say that plainly when presenting the choice.
- If the user does not approve, record "install not approved" in the log, return `not observed — dap not installed`, and stop.

### 4. Check the language backend

Backend is auto-detected from the file extension, but check it exists before starting — a session that fails at launch wastes the whole run. See `references/backend-matrix.md` for the full matrix.

| Language | Backend | Check command | Install (only with approval) |
|---|---|---|---|
| Python | debugpy | `python3 -m debugpy --version` | `pip install debugpy` (activate the project's venv first, or pass `--python /path/to/venv/bin/python`) |
| Go | Delve | `dlv version` | `go install github.com/go-delve/delve/cmd/dlv@latest` |
| Node.js / TypeScript | js-debug | Look in `~/.vscode/extensions/`, `~/.cursor/extensions/`, or `~/.dap-cli/js-debug/`; or try `dap debug --backend js-debug script.js` | Standalone install per `references/backend-matrix.md` |
| Rust / C / C++ | lldb-dap | `lldb-dap --version` | `apt install lldb` on Linux; Homebrew `llvm` v18+ on macOS (the Xcode-bundled lldb-dap v17 lacks the `--connection` flag `dap` needs) |

If the backend is missing, ask the user for approval to install it, the same way as step 3. Record the check results in the log either way.

### 5. Pick the session name and the starting strategy

- Session name: `--session <slug>` — the run slug. Named sessions keep concurrent runs from interfering. Never share the default session between two runs.
- Starting strategy — choose one, based on what is known, and write it plus the one-line hypothesis into the log:
  - **Have a hypothesis** — breakpoint where the bug is expected: `dap debug script.py --break script.py:42`.
  - **Conditional breakpoint** — stop only when a condition holds: `dap debug script.py --break "script.py:42:x > 5"` (always quote specs with conditions).
  - **Multi-file app** — breakpoints across modules: `--break src/api/routes.py:55 --break src/models/user.py:30`. At most `MAX_BREAKPOINTS = 8` at start.
  - **No hypothesis, small program** — walk from entry: `dap debug script.py --stop-on-entry`. Never for large projects — startup code is noisy; bisect with two breakpoints instead.
  - **Exception, location unknown** — `dap debug script.py --break-on-exception raised` (Python) / `all` (Go/JS).
  - **Remote process** — `dap debug --attach host:port --backend <name>` (only for a host the user named).
  - **Already-running process (stuck server, live issue)** — `dap debug --pid <PID> --backend <name>` (only for a PID the user named). Note: on macOS, `dlv --pid` needs SIP disabled — prefer starting the program under the debugger instead.
- A session with no hypothesis and no bisection plan does not start. If neither exists, write "no hypothesis yet; bisecting with two breakpoints" and pick the two bisect points from the code you read.

### 6. Hand over, with no session started

- Do not run `dap debug` in this phase. Phase 2 starts the session with the exact command written here.
- Record the exact start command in the log, verbatim.

## Return contract

Return exactly this, nothing else:

- **Verdict:** `ready` or `not observed — out of scope` (with the alternative) or `not observed — dap not installed` (approval not given) or `not observed — backend missing` (approval not given).
- **Target:** program path, language, backend, and the check results (`dap` path, backend check output).
- **Session name:** the `--session` value.
- **Start command:** the exact `dap debug ...` command Phase 2 will run.
- **Hypothesis:** the one-line hypothesis, or "no hypothesis yet; bisecting" with the two bisect points.
- **Log path:** `~/workspace/debug/<slug>/live-session.md`.

## Rules

- Never install anything without the user's explicit approval for that install. Never run a piped installer.
- Never attach to a process, host, or production system the user did not name.
- Never start the session in this phase. Never set a breakpoint in this phase.
- A refusal is a result, not a failure. Report it plainly with the alternative.
