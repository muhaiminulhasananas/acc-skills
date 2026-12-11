---
name: mcp-builder-verification
description: Phase 4 of mcp-builder — prove the built server works: compile check, a keyless smoke test that starts the server and calls its tools as a real client would, a pass through the MCP Inspector, and the language quality checklists, with a capped fix loop.
---

# Verification (MCP Builder, Phase 4)

A server is not done because it was written. It is done because it started, listed its tools, answered a real call, and rejected a bad one — each observed, not assumed.

## Inputs

- The server directory from phase 3.
- The design doc from phase 2 (the expected tool list).
- `scripts/smoke_check.py` in this skill (`~/.claude/skills/mcp-builder/scripts/smoke_check.py`) — the keyless smoke test. Read it before running it.

## Steps

1. **Compile check.** TypeScript: run `npm run build` again from a clean state and confirm zero errors. Python: run `python -m py_compile` on every source file. A compile failure ends the phase as failed — return the error text, do not proceed to the smoke test.
2. **Run the keyless smoke test.** `python3 ~/.claude/skills/mcp-builder/scripts/smoke_check.py --command "<launch command>" --tools <expected tool names, comma-separated>`. The script starts the built server over stdio, runs `initialize`, calls `tools/list`, asserts the tool names match the design doc exactly, calls one read-only tool with realistic arguments, asserts the result is not an error, and calls one tool with an invalid argument and asserts it comes back as a tool error the model can read. It needs no API key and no model call — the only key it needs is the server's own upstream key, passed through the environment when the server requires one, and only for read-only calls.
3. **Inspect with the MCP Inspector.** Run `npx @modelcontextprotocol/inspector <launch command>` for stdio, or point it at the running HTTP URL for Streamable HTTP. In the Inspector: confirm every designed tool appears, open one tool and confirm its description, input schema, and annotations read correctly, and execute one read-only call by hand. Record what was seen — tool count, one description quoted, call result.
4. **Run the quality checklist.** TypeScript: every tool has `title`, `description`, `annotations`; inputs are Zod object schemas with constraints and `.describe()` text; `createServer()` returns a new instance per call; nothing writes to stdout; HTTP keeps Host/Origin validation and bearer auth when exposed; `package.json` depends on `@modelcontextprotocol/server` (not `sdk`) and `zod` ^4.2.0 or later. Python: every tool has a Pydantic model and a full docstring; all network calls are async with `httpx`; no manual validation where Pydantic already validates; transport is stdio or Streamable HTTP.
5. **Fix loop (max 3 rounds).** Each round: fix the failures found, rebuild, re-run the smoke test. After 3 rounds with failures remaining, stop and report the failures as blockers — do not keep retrying, do not declare the server verified.
6. **Write the verification report** to `~/workspace/mcp-builds/<server-slug>/verification.md`: build result, smoke test result (pass/fail per assertion), Inspector observations, checklist result, fix rounds used, and anything not tested (destructive tools not exercised live, HTTP transport not tested when only stdio was requested).

## Return contract

Return to the coordinator:

- `build:` pass/fail with the command run.
- `smoke:` pass/fail, with the per-assertion result (tool list match, read-only call, invalid-argument rejection).
- `inspector:` what was seen (tool count, one quoted description, one call result) — or `not run` with the reason.
- `checklist:` pass/fail per item, or the items that failed.
- `fix_rounds_used:` 0–3.
- `not_tested:` everything deliberately not exercised (destructive tools, unrequested transport), stated plainly.
- `verification_report:` path of the report on disk.

## Rules

- Never report a check as passed when it was not run. "Not run" is a valid result; a claimed pass is not.
- Never run a destructive tool against a production target to verify it. Destructive tools are verified by code review against the design doc, or against a sandbox — and the report says which.
- Never paste a real API key into the Inspector, the smoke test command line, or the report. Keys travel through the environment only.
- Stop conditions: build fails after 3 fix rounds; the smoke test cannot start the server (wrong entry point, missing key the user must supply). Return the exact error and stop.
