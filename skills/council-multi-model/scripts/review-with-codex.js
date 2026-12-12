#!/usr/bin/env node
'use strict';
/*
 * Bounded external-critique adapter (original implementation).
 *
 * Contract:
 *   stdin   : the minimum review packet (untrusted blocks included)
 *   flags   : --consent-to-openai (required, explicit transfer consent)
 *             --host-provider anthropic|openai|unknown (required)
 *             --timeout-ms N (10000..120000, default 60000)
 *   stdout  : labelled critique, or an "external review absent: ..." line
 *   exit    : 0 critique produced; 2 usage/consent error; 3 review absent
 *
 * Safety posture: installs nothing; runs the installed `codex` CLI from a
 * fresh empty temp directory (never the project); scrubs inherited
 * environment down to PATH/HOME basics; pins the exactly-tested CLI version
 * and fails closed on any other; caps packet size; kills on timeout; always
 * removes the temp directory. Any failure is reported as an absent review —
 * never silently retried, never fabricated.
 */
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const SUPPORTED_CODEX_VERSION = '0.146.0';
const MAX_PACKET_BYTES = 64 * 1024;
const DEFAULT_TIMEOUT_MS = 60_000;
const MIN_TIMEOUT_MS = 10_000;
const MAX_TIMEOUT_MS = 120_000;
const HOST_PROVIDERS = new Set(['anthropic', 'openai', 'unknown']);

function usage() {
  return 'Usage: review-with-codex.js --consent-to-openai ' +
    '--host-provider <anthropic|openai|unknown> [--timeout-ms N] < packet.txt';
}

function labelFor(hostProvider) {
  if (hostProvider === 'anthropic') return 'cross-provider external critique';
  if (hostProvider === 'openai') return 'same-provider external critique';
  return 'provider relationship unverified';
}

function parseArgs(argv) {
  const opts = { consent: false, hostProvider: null, timeoutMs: DEFAULT_TIMEOUT_MS };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--consent-to-openai') {
      opts.consent = true;
    } else if (arg === '--host-provider') {
      opts.hostProvider = argv[++i];
    } else if (arg === '--timeout-ms') {
      opts.timeoutMs = Number(argv[++i]);
    } else {
      throw new Error(`unknown argument: ${arg}\n${usage()}`);
    }
  }
  if (!opts.consent) {
    throw new Error(`explicit --consent-to-openai is required\n${usage()}`);
  }
  if (!HOST_PROVIDERS.has(opts.hostProvider)) {
    throw new Error(`--host-provider must be anthropic, openai, or unknown\n${usage()}`);
  }
  if (!Number.isFinite(opts.timeoutMs) ||
      opts.timeoutMs < MIN_TIMEOUT_MS || opts.timeoutMs > MAX_TIMEOUT_MS) {
    throw new Error(`--timeout-ms must be between ${MIN_TIMEOUT_MS} and ${MAX_TIMEOUT_MS}`);
  }
  return opts;
}

function scrubbedEnv() {
  // Deliberately minimal: no inherited secrets, tokens, or project config.
  const env = {};
  for (const key of ['PATH', 'HOME', 'LANG', 'LC_ALL', 'TMPDIR']) {
    if (process.env[key]) env[key] = process.env[key];
  }
  env.NO_COLOR = '1';
  return env;
}

function probeVersion(spawn, env) {
  const res = spawn('codex', ['--version'], { env, encoding: 'utf8', timeout: 15_000 });
  if (res.error) throw new Error(`codex CLI unavailable: ${res.error.message}`);
  if (res.status !== 0) throw new Error('codex --version failed');
  const match = String(res.stdout).match(/(\d+\.\d+\.\d+)/);
  if (!match) throw new Error('could not parse codex version');
  if (match[1] !== SUPPORTED_CODEX_VERSION) {
    throw new Error(
      `unsupported Codex version ${match[1]}; tool-less review requires ` +
      `exactly ${SUPPORTED_CODEX_VERSION} (fails closed)`);
  }
  return match[1];
}

function runReview(packet, opts, deps = {}) {
  const spawn = deps.spawnSync || spawnSync;
  const env = scrubbedEnv();
  probeVersion(spawn, env);

  const makeTemp = deps.mkdtempSync || fs.mkdtempSync;
  const removeTemp = deps.rmSync || fs.rmSync;
  const tempDir = makeTemp(path.join(os.tmpdir(), 'council-review-'));
  try {
    const outputFile = path.join(tempDir, 'critique.txt');
    // Read-only, ephemeral, no approval escalation, web search off. Tool
    // surfaces are disabled via config where the CLI supports it; the empty
    // temp cwd plus read-only sandbox is the isolation boundary, and any
    // CLI that cannot honour these flags fails the version pin above.
    const args = [
      'exec',
      '--sandbox', 'read-only',
      '--skip-git-repo-check',
      '--ephemeral',
      '--config', 'web_search="disabled"',
      '--config', 'approval_policy="never"',
      '--output-last-message', outputFile,
      '-',
    ];
    const res = spawn('codex', args, {
      cwd: tempDir,
      env,
      input: packet,
      encoding: 'utf8',
      timeout: opts.timeoutMs,
      maxBuffer: 4 * 1024 * 1024,
    });
    if (res.error && res.error.code === 'ETIMEDOUT') {
      throw new Error(`codex review timed out after ${opts.timeoutMs}ms`);
    }
    if (res.error) throw new Error(`codex invocation failed: ${res.error.message}`);
    if (res.status !== 0) {
      const detail = String(res.stderr || '').trim().split('\n').slice(-3).join(' ');
      throw new Error(`codex review failed${detail ? `: ${detail}` : ''}`);
    }
    let critique = '';
    try { critique = fs.readFileSync(outputFile, 'utf8').trim(); } catch { /* fall through */ }
    if (!critique) critique = String(res.stdout || '').trim();
    if (!critique) throw new Error('codex returned no final response');
    return critique;
  } finally {
    try { removeTemp(tempDir, { recursive: true, force: true }); } catch { /* best effort */ }
  }
}

function main() {
  let opts;
  try {
    opts = parseArgs(process.argv.slice(2));
  } catch (err) {
    process.stderr.write(`${err.message}\n`);
    process.exit(2);
  }
  const packet = fs.readFileSync(0, 'utf8');
  if (Buffer.byteLength(packet, 'utf8') > MAX_PACKET_BYTES) {
    process.stdout.write(
      `external review absent: review packet exceeds ${MAX_PACKET_BYTES} bytes\n`);
    process.exit(3);
  }
  if (!packet.trim()) {
    process.stdout.write('external review absent: empty review packet\n');
    process.exit(3);
  }
  try {
    const critique = runReview(packet, opts);
    process.stdout.write(`${labelFor(opts.hostProvider)}\n${critique}\n`);
  } catch (err) {
    process.stdout.write(`external review absent: ${err.message}\n`);
    process.exit(3);
  }
}

if (require.main === module) main();

module.exports = {
  parseArgs, labelFor, probeVersion, runReview,
  SUPPORTED_CODEX_VERSION, MAX_PACKET_BYTES,
  DEFAULT_TIMEOUT_MS, MIN_TIMEOUT_MS, MAX_TIMEOUT_MS,
};
