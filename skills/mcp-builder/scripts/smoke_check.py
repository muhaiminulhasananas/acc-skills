#!/usr/bin/env python3
"""Keyless smoke test for an MCP server over stdio.

Starts the built server as a subprocess, runs the MCP handshake
(initialize), lists tools, asserts the tool names match the expected
list, calls one read-only tool with realistic arguments, and calls one
tool with an invalid argument to confirm it comes back as a readable
tool error. No API key and no model call are needed.

Usage:
    python3 smoke_check.py --command "node dist/index.js" \
        --tools example_search_users,example_get_user \
        [--read-only-tool example_search_users \
         --read-only-args '{"query": "john", "limit": 5}'] \
        [--env EXAMPLE_API_KEY=...]

The server's own upstream key, when required, is passed through the
environment (--env KEY=VALUE, repeatable). Never put a real key in a
file; pass it on the command line of your own shell only.
"""

import argparse
import json
import subprocess
import sys


def send(proc, payload):
    """Send one JSON-RPC message; MCP stdio uses a trailing newline."""
    proc.stdin.write(json.dumps(payload) + "\n")
    proc.stdin.flush()


def recv(proc):
    """Read one JSON-RPC response line, skipping notifications."""
    while True:
        line = proc.stdout.readline()
        if not line:
            raise RuntimeError("Server closed stdout without a response")
        msg = json.loads(line)
        if "result" in msg or "error" in msg:
            return msg
        # Notification (no id, no result): skip it.


def main():
    parser = argparse.ArgumentParser(description="Keyless MCP stdio smoke test")
    parser.add_argument("--command", required=True,
                        help="Launch command, e.g. 'node dist/index.js' or 'python server.py'")
    parser.add_argument("--tools", required=True,
                        help="Expected tool names, comma-separated")
    parser.add_argument("--read-only-tool", default=None,
                        help="One read-only tool to call with realistic arguments")
    parser.add_argument("--read-only-args", default="{}",
                        help="JSON arguments for --read-only-tool")
    parser.add_argument("--env", action="append", default=[],
                        help="Environment variable KEY=VALUE, repeatable")
    args = parser.parse_args()

    expected_tools = sorted(t.strip() for t in args.tools.split(",") if t.strip())
    failures = []

    def check(name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + ((" — " + detail) if detail else ""))
        if not ok:
            failures.append(name)

    env = None
    if args.env:
        import os
        env = dict(os.environ)
        for item in args.env:
            key, _, value = item.partition("=")
            env[key] = value

    proc = subprocess.Popen(args.command, shell=True, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, env=env)
    try:
        send(proc, {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                    "params": {"protocolVersion": "2024-11-05",
                               "capabilities": {},
                               "clientInfo": {"name": "smoke-test", "version": "1.0.0"}}})
        init = recv(proc)
        check("initialize", "result" in init, str(init.get("error", ""))[:200])
        send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})

        send(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        listed = recv(proc)
        got = sorted(t["name"] for t in listed.get("result", {}).get("tools", []))
        check("tools/list matches design", got == expected_tools,
              "got: " + ", ".join(got))

        if args.read_only_tool:
            send(proc, {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                        "params": {"name": args.read_only_tool,
                                   "arguments": json.loads(args.read_only_args)}})
            call = recv(proc)
            result = call.get("result", {})
            check("read-only call succeeds", not result.get("isError", False),
                  json.dumps(result.get("content", []))[:200])
            if result.get("structuredContent") is not None:
                check("structuredContent is valid JSON",
                      isinstance(result["structuredContent"], (dict, list)))

        # Invalid arguments must come back as a readable tool error.
        send(proc, {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
                    "params": {"name": expected_tools[0],
                               "arguments": {"__smoke_invalid_arg__": True}}})
        bad = recv(proc)
        bad_result = bad.get("result", {})
        check("invalid arguments rejected as tool error",
              bad_result.get("isError", False) is True or "error" in bad,
              json.dumps(bad_result.get("content", []))[:200])
    finally:
        proc.stdin.close()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        err = proc.stderr.read()
        if err.strip():
            print("--- server stderr ---")
            print(err[:2000])

    if failures:
        print(f"SMOKE TEST FAILED: {len(failures)} check(s) failed")
        return 1
    print("SMOKE TEST PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
