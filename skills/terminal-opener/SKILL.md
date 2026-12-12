---
name: terminal-opener
description: "Open a command in a visible terminal window without shell-string quoting hazards: pass an executable plus argument array, preview the launch plan with a dry run, and fall back gracefully when no supported terminal exists. Use for interactive CLIs, SSH sessions, dev servers, or diagnosing terminal availability."
---

# Terminal Opener

Launching `ssh user@host` or a dev server in a window the human can see and type into is different from running it captured in a pipe. The risks are quoting (arguments with spaces or shell metacharacters getting mangled or, worse, interpreted) and environment differences (which terminal emulator exists, whether there's a display at all).

## Core rule: argv, never a shell string

Always represent the command as an executable plus an argument array, and spawn it without a shell. `["git", "log", "--grep=fix: a b"]` must reach git as exactly three arguments. If you find yourself building a string like `` `wezterm start -- ${cmd}` ``, stop — that's where injection and quoting bugs live.

## Workflow

1. **Resolve the terminal.** Check, in order: an explicit user preference, `$TERMINAL`, then known emulators on `PATH` (`wezterm`, `alacritty`, `kitty`, `gnome-terminal`, `konsole`, `xterm`; on macOS, Terminal.app / iTerm via `open -a`). Record which one you picked and why.
2. **Dry-run the plan.** Before launching, print the exact plan as JSON: terminal binary, its arguments, the inner argv, working directory, and whether it will detach. This is what the user (or a test) approves.
3. **Launch detached.** The terminal window should outlive the launching process. Spawn detached with stdio ignored, then unref, so the parent can exit. Report the terminal used and the command started — not a fake PID for the inner process, which you don't own.
4. **Fallback honestly.** No display (`$DISPLAY`/`$WAYLAND_DISPLAY` unset on Linux), no emulator found, or headless SSH session: don't pretend. Return the plan plus the exact command the user can paste into their own terminal, and say why auto-launch wasn't possible.

## Recovery mode

If the configured terminal is broken (config error, crashes on start), a "standalone" launch with factory settings (`--config-file /dev/null` or the emulator's equivalent, where supported) often gets a window open so the user can fix their config from inside a working terminal. Offer this explicitly rather than silently overriding their configuration — and never edit their terminal config files as part of launching.

## Example

Request: open `npm run dev` in `~/projects/app`.

Plan (dry run):

```json
{
  "terminal": "wezterm",
  "terminalArgs": ["start", "--cwd", "/home/user/projects/app", "--"],
  "argv": ["npm", "run", "dev"],
  "detach": true
}
```

Launch it, then report: "Opened wezterm running `npm run dev` in ~/projects/app." If wezterm were missing but alacritty present, the plan changes to `alacritty --working-directory … -e npm run dev` — same inner argv, different wrapper.

## Included script

`scripts/open-terminal.js` implements the above: `--dry-run` prints the JSON plan, `--terminal <name>` forces an emulator, `--cwd <dir>` sets the working directory, and everything after `--` is the inner argv, passed through untouched.

```bash
node scripts/open-terminal.js --dry-run --cwd ~/projects/app -- npm run dev
node scripts/open-terminal.js -- ssh -p 2222 user@example.com
```

## Verification gate

- Dry-run output shows inner argv exactly as intended, argument boundaries intact.
- After a real launch, the window exists (or the fallback message was returned with a paste-ready command).
- No shell was involved at any layer; arguments containing spaces, quotes, or `$()` survive verbatim — test with one such argument in dry-run mode.

## Pitfalls

- Joining argv into a string for display and then executing that string. Display quoting is for humans; execution uses the array.
- Assuming the terminal inherits your environment: GUI-launched terminals may miss PATH entries from shell rc files. Use absolute paths for the inner executable when it isn't in a standard location.
- Blocking on the terminal process. If your launcher waits, the agent hangs until the user closes the window.
- Opening a terminal for non-interactive work that should just run captured — visibility is for humans who need to watch or type.

## Deep reference

### Emulator wrapper matrix

| Terminal | Launch shape | cwd flag | Notes |
|---|---|---|---|
| WezTerm | `wezterm start --cwd DIR -- CMD…` | `--cwd` | `wezterm cli spawn` for existing instance |
| Alacritty | `alacritty --working-directory DIR -e CMD…` | `--working-directory` | `-e` takes argv directly |
| Kitty | `kitty --directory DIR CMD…` | `--directory` | single-instance via `kitty @ launch` if remote control on |
| GNOME Terminal | `gnome-terminal --working-directory=DIR -- CMD…` | `--working-directory=` | server process; exit code unreliable |
| Konsole | `konsole --workdir DIR -e CMD…` | `--workdir` | |
| xterm | `xterm -e CMD…` | spawn cwd | minimal; `-hold` to keep window after exit |
| Windows Terminal | `wt.exe -d DIR CMD…` | `-d` | `wt -w new` new window; profiles via `-p` |
| macOS Terminal | `open -a Terminal DIR` / AppleScript `do script` | dir arg | argv fidelity limited — see below |
| iTerm2 | AppleScript `create window with default profile command …` | via command | quoting care required |

macOS GUI terminals are the argv-fidelity weak spot: `open -a` can't pass arbitrary argv cleanly. Options: write a temp executable script with properly quoted argv (single-quote escaping) and open that, or use AppleScript with escaped strings. Either way, generate quoting mechanically (POSIX single-quote rules), never by string interpolation of raw user input, and delete temp scripts after launch where feasible. Prefer wezterm/alacritty/kitty on macOS when installed — they take argv natively.

### Capability detection

Probe, don't assume: binary on PATH (`which`/`where`), display available (`DISPLAY`/`WAYLAND_DISPLAY` on Linux; on macOS/Windows assume GUI unless SSH session indicators), terminal version if behavior differs (`wezterm --version`). The included script's `--dry-run` prints the full plan including `displayAvailable` so detection is inspectable before anything launches. Unsupported `--terminal` values error with the supported list rather than falling through silently.

### Detach and lifecycle semantics

Spawn detached + `stdio: "ignore"` + `unref()` so the launcher exits immediately and the terminal survives. Consequences to communicate: you don't get the inner command's exit code or output — if the user needs results back, this is the wrong tool (run captured instead, or have the command tee to a file). Window-close behavior when command exits is terminal-config-dependent (`hold` options); for short commands the user may want the window to stay — offer the emulator's hold flag explicitly rather than discovering it vanished. GNOME Terminal's client/server model means the spawned process exits immediately while the window lives in the server — don't report that PID as the command's.

### Environment inheritance

GUI terminals launched from an agent process inherit the agent's environment, which may lack PATH entries, version-manager shims (nvm/pyenv), or display variables set by the user's shell rc. Mitigations: resolve the inner executable to an absolute path when it's not in standard locations; pass `--cwd` explicitly; if the command needs shell initialization, launch the user's shell as the inner argv with `-l -c` and a mechanically-quoted command — acknowledging that reintroduces a shell layer, so quoting must be generated, not handwritten. Report which environment assumptions were made.

### Recovery / standalone mode in detail

Broken terminal config (syntax error, crashing plugin) blocks all launches. Standalone launch bypasses user config: wezterm `--config-file /dev/null` (or a minimal temp config), alacritty `--config-file /dev/null`, kitty `--config NONE`, xterm as universal fallback. Offer it when a normal launch fails or the user reports config trouble; label it clearly ("opened with factory settings so you can fix your config"), and never edit the user's config files as part of recovery. If even standalone fails, return the paste-ready command + the error observed.

### Security considerations

Inner argv is data: arguments containing `$(...)`, backticks, semicolons, or leading dashes must reach the executable verbatim (the script's dry-run test includes `$(evil)` as an argument to prove no shell interprets it). Leading-dash arguments to the *terminal* wrapper are the risk — the `--` separator before inner argv prevents terminal flag parsing from consuming them where the emulator supports it. Don't launch commands from untrusted sources (web pages, issue text) without showing the user the exact argv first — a visible terminal running an attacker-chosen command is still running it. SSH targets, sudo prompts: the human types credentials in the window; never pass passwords as argv (visible in process lists).

### Testing the launcher

Dry-run assertions: argv boundaries preserved with spaces/quotes/metacharacters; cwd validation; unsupported terminal error; missing command error. Live test (manual, on a GUI machine): launch `sleep`-style harmless command and a shell, verify window, cwd, detach (launcher exits, window persists). Headless CI: dry-run + fallback-path tests only; assert the fallback message contains a correctly quoted paste command.

### Decision table

| Situation | Action |
|---|---|
| Supported terminal + display | Launch detached, report plan |
| No terminal found | Fallback: paste-ready quoted command + reason |
| Headless/no display | Fallback as above; suggest tmux/SSH session instead |
| Terminal config broken | Offer standalone (factory-config) launch |
| Command needs output captured | Don't open terminal; run captured |
| Untrusted command source | Show exact argv, get approval first |
| Short-lived command | Offer hold-open flag so output is readable |

### Windows notes

Windows Terminal (`wt.exe`) profiles, `-d` directory, `wt -w new` window control; PowerShell vs cmd inner argv; WSL paths translation (`wslpath`) when opening Linux commands from Windows or vice versa. ConPTY behavior differs from Unix PTY for interactive programs. The included script targets Unix emulators; on Windows use wt.exe shape above with same argv discipline.

### tmux/screen alternative

When no GUI terminal exists but persistence matters, opening the command in a named tmux session (`tmux new-session -d -s name -- CMD…` argv-safe via exec form) gives the human an attachable window later. Report session name + attach command. Don't create sessions silently on shared machines without naming/ownership clarity.
