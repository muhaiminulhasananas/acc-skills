#!/usr/bin/env node
// Open a command in a visible terminal, argv-safe (no shell anywhere).
// Usage: node open-terminal.js [--dry-run] [--terminal NAME] [--cwd DIR] -- CMD [ARGS...]
"use strict";
const { spawn, spawnSync } = require("child_process");
const fs = require("fs");

// How each emulator wraps an inner argv. cwdFlag: null = rely on spawn cwd.
const TERMINALS = {
  wezterm:          { args: (cwd, argv) => ["start", ...(cwd ? ["--cwd", cwd] : []), "--", ...argv] },
  alacritty:        { args: (cwd, argv) => [...(cwd ? ["--working-directory", cwd] : []), "-e", ...argv] },
  kitty:            { args: (cwd, argv) => [...(cwd ? ["--directory", cwd] : []), ...argv] },
  "gnome-terminal": { args: (cwd, argv) => [...(cwd ? [`--working-directory=${cwd}`] : []), "--", ...argv] },
  konsole:          { args: (cwd, argv) => [...(cwd ? ["--workdir", cwd] : []), "-e", ...argv] },
  xterm:            { args: (_cwd, argv) => ["-e", ...argv] },
};

function onPath(bin) {
  const r = spawnSync(process.platform === "win32" ? "where" : "which", [bin], { encoding: "utf8" });
  return r.status === 0 ? r.stdout.trim().split(/\r?\n/)[0] : null;
}

function parseArgs(argv) {
  const opts = { dryRun: false, terminal: null, cwd: null, command: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--") { opts.command = argv.slice(i + 1); break; }
    else if (a === "--dry-run") opts.dryRun = true;
    else if (a === "--terminal") opts.terminal = argv[++i];
    else if (a === "--cwd") opts.cwd = argv[++i];
    else { console.error(`Unknown option: ${a}\nUsage: open-terminal.js [--dry-run] [--terminal NAME] [--cwd DIR] -- CMD [ARGS...]`); process.exit(2); }
  }
  return opts;
}

function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (!opts.command.length) { console.error("No command given (expected -- CMD [ARGS...])"); process.exit(2); }
  if (opts.cwd && !fs.existsSync(opts.cwd)) { console.error(`--cwd does not exist: ${opts.cwd}`); process.exit(2); }

  const candidates = opts.terminal ? [opts.terminal]
    : [process.env.TERMINAL, ...Object.keys(TERMINALS)].filter(Boolean);
  let chosen = null;
  for (const name of candidates) {
    if (!TERMINALS[name]) { console.error(`Unsupported terminal: ${name} (supported: ${Object.keys(TERMINALS).join(", ")})`); process.exit(2); }
    const path = onPath(name);
    if (path) { chosen = { name, path }; break; }
    if (opts.terminal) break;
  }

  const hasDisplay = process.platform !== "linux" || process.env.DISPLAY || process.env.WAYLAND_DISPLAY;
  const plan = {
    terminal: chosen ? chosen.name : null,
    terminalPath: chosen ? chosen.path : null,
    terminalArgs: chosen ? TERMINALS[chosen.name].args(opts.cwd, opts.command) : null,
    argv: opts.command,
    cwd: opts.cwd,
    detach: true,
    displayAvailable: Boolean(hasDisplay),
  };

  if (opts.dryRun) { console.log(JSON.stringify(plan, null, 2)); return; }
  if (!chosen || !hasDisplay) {
    console.error(JSON.stringify({ ...plan, launched: false,
      reason: !chosen ? "no supported terminal found on PATH" : "no display (DISPLAY/WAYLAND_DISPLAY unset)",
      pasteCommand: opts.command.map(a => /[\s"'$]/.test(a) ? `'${a.replace(/'/g, `'\\''`)}'` : a).join(" ") }, null, 2));
    process.exit(1);
  }

  const child = spawn(chosen.path, plan.terminalArgs, {
    cwd: opts.cwd || undefined, detached: true, stdio: "ignore", shell: false,
  });
  child.on("error", err => { console.error(`Failed to launch ${chosen.name}: ${err.message}`); process.exit(1); });
  child.unref();
  console.log(JSON.stringify({ ...plan, launched: true }, null, 2));
}

main();
