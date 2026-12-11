# Debug Backends — What `dap` Can and Cannot Debug

`dap` is a stateless CLI wrapper around the Debug Adapter Protocol (DAP). A background daemon holds the session; each `dap` command sends one instruction over a Unix socket and gets back full context. `dap` itself debugs nothing — it needs a language-specific debug adapter (a *backend*) for each language. Many IDEs already ship them — **check before installing**.

## Backend matrix

| Language | Backend | Check | Install (only with the user's explicit approval) |
|---|---|---|---|
| Python | debugpy | `python3 -m debugpy --version` | `pip install debugpy`. Activate the project's venv first (`source .venv/bin/activate`) or pass `--python /path/to/venv/bin/python`. Without either, `dap` falls back to `python3` on PATH, which may not have debugpy or may be the wrong interpreter version. `dap` picks up the active venv automatically via `$VIRTUAL_ENV`. |
| Go | Delve (`dlv`) | `dlv version` | macOS: `brew install delve`, or `go install github.com/go-delve/delve/cmd/dlv@latest`. Linux: `go install github.com/go-delve/delve/cmd/dlv@latest`. macOS note: debugging may need `sudo DevToolsSecurity -enable`. Attaching by PID on macOS needs SIP disabled — prefer starting the program under the debugger instead. |
| Node.js / TypeScript | js-debug | Look for js-debug in `~/.vscode/extensions/`, `~/.cursor/extensions/`, or `~/.dap-cli/js-debug/`; or run `dap debug --backend js-debug script.js` and see if it fails | Standalone install only if not found: download the latest `js-debug-dap` release tarball from `microsoft/vscode-js-debug` on GitHub and extract it to `~/.dap-cli/js-debug/`. Also supports Chrome DevTools debugging for browser-side JavaScript. |
| Rust / C / C++ | lldb-dap | `lldb-dap --version` | macOS: `brew install llvm` (v18+ required) and put the Homebrew `llvm` bin on PATH. Linux: `apt install lldb` (or the distro equivalent). Gotcha: the lldb-dap bundled with Xcode Command Line Tools (v17) lacks the `--connection` flag `dap` requires — use the Homebrew build instead. |

## What `dap` cannot do — the honest gaps

- **Kotlin / Android (ExampleApp): no backend exists.** Do not attempt a `dap` session on the Android app. Use Android Studio's debugger and `adb logcat`, inside a systematic-debugging run.
- **Live Vercel deployments / serverless functions: cannot be attached.** A deployed function has no debugger endpoint to attach to. Reproduce the failure locally under `dap` (ShopExample's Next.js dev server works), and read Vercel deployment and function logs for the live side. A bug that only happens live is a systematic-debugging run first — reproduce, isolate, then decide what can be observed locally.
- **Languages without a DAP adapter** are out of scope for this skill. If a backend fails to start, re-check the table above before assuming the program is at fault.

## How a session works

```
dap <cmd>  →  Unix socket  →  Daemon  →  DAP protocol  →  debugpy / dlv / js-debug / lldb-dap  →  your program
```

The daemon starts automatically on `dap debug` and shuts down on `dap stop` (or after 10 minutes idle). It is invisible — it is never managed directly. Named sessions (`--session <name>`) give each run its own daemon and socket, so concurrent runs do not interfere.

## The `dap` command set (for reference — phases decide when each runs)

| Command | Does |
|---|---|
| `dap debug <script>` | Start debugging (local, `--attach host:port`, or `--pid PID`) |
| `dap stop` | End session |
| `dap step [in\|out\|over]` | Step (default: over) |
| `dap continue` | Resume execution (`--to file:line` for a temporary breakpoint) |
| `dap context [--frame N]` | Re-fetch current state |
| `dap eval <expr> [--frame N]` | Evaluate an expression in the current frame |
| `dap inspect <var> [--depth N]` | Inspect a variable, expanding nested objects |
| `dap output` | Drain buffered stdout/stderr since the last stop |
| `dap pause` | Pause a running program |
| `dap restart` | Restart the session, preserving breakpoint changes |
| `dap threads` | List all threads |
| `dap thread <id>` | Switch to a different thread |
| `dap break list\|add\|remove\|clear` | Manage breakpoints mid-session |

Global flags: `--json` (machine-readable output), `--session <name>` (named sessions), `--socket <path>` (custom socket path), `--context-lines <int>` (lines of source context). For all commands and flags: `dap --help` or `dap <cmd> --help`.
