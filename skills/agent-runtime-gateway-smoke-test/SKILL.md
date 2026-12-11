---
name: agent-runtime-gateway-smoke-test
description: Prove the full path from a remote agent sandbox back to a local API through a gateway/tunnel — health checks, anonymous probe, one tool-free task with an exact expected answer, then verified restoration of the original app route. Use when a local agent API needs an end-to-end check, a dispatched task stalls, or a web app was temporarily pointed at a local backend for testing.
---

# Agent Runtime Gateway Smoke Test

Agent setups often span three machines that pretend to be one: a web app,
a local API, and a remote sandbox that must call *back* through a tunnel or
gateway to reach that API. Each piece can look healthy while the loop as a
whole is broken. This smoke test proves the entire circuit with the
smallest possible task — and, just as importantly, puts everything back.

## What You Need Before Starting

Gather these from the project; if any is missing, report the gap instead of
guessing an endpoint or borrowing a real account:

- How to start the local API and the web app (repo instructions, not memory).
- The gateway route path and the response an anonymous probe should get
  (commonly `401` or `403`).
- An isolated test agent and a **tool-free** prompt with an exact expected
  answer (e.g. "Reply with exactly: gateway-ok").
- A way to see task status and to confirm a callback hit the local API
  (logs or an admin view).
- Credentials via the project's normal secret store. Name providers in
  reports if needed; never copy credential values into notes, URLs, or logs.

## Authorization and Cleanup Come First

- Confirm you're allowed to expose this local API through the chosen tunnel,
  dispatch a test task, and temporarily repoint the web app. Use an isolated
  local app or test deployment — **never switch a shared production app** as
  part of a smoke test.
- Keep tunnel exposure scoped to the one authenticated route required.
- **Install cleanup before changing anything.** Record the web app's current
  API target. Arrange restoration to run on success, error, timeout, and
  interruption alike. Track only the processes/resources this test creates.
- If restoration fails, say so immediately and keep the evidence needed to
  recover. A smoke test that leaves the app pointing at a dead local API
  has failed, whatever else passed.

## The Test, Step by Step

1. **Record and verify the original route.** Note the current API target and
   confirm it's healthy. This is your restoration target and your proof the
   app worked before you touched it.
2. **Start local API + tunnel.** Use a process manager that keeps both alive
   for the whole test. Verify API health directly.
3. **Probe the gateway anonymously.** Request the gateway route with no
   credentials and confirm the documented auth response (`401`/`403`).
   Then check the local API log shows the probe arrived. An edge/tunnel
   response alone does not prove the request reached your API — that
   distinction is the whole point of this step.
4. **Switch the web app — only now.** Point it at the local API and confirm
   a request from the app reaches the local API log. Re-check after any dev
   server restart or config reload; those love to silently revert routes.
5. **Run one tool-free task.** Dispatch the exact-answer prompt. Confirm all
   three: the sandbox called back through the gateway, the task reached a
   *terminal* state, and the answer matches exactly. Queued or running is
   not a pass; "close enough" text is not a pass.
6. **Restore and verify.** Set the app back to the recorded target, verify
   that target's health and a representative page load, then stop the test
   API and tunnel.

```sh
# Values come from the project; no credentials in URLs.
curl -s -o /dev/null -w '%{http_code}\n' "$LOCAL_API_HEALTH_URL"      # expect healthy status
curl -s -o /dev/null -w '%{http_code}\n' "$PUBLIC_GATEWAY_PROBE_URL"  # expect documented 401/403
# …and the second request must appear in the local API log.
```

## Only Then: Connected Tools

If the real question involves connected apps/tools, test that *separately*,
after the tool-free circuit passes, with an explicit test connection and
grants. Report "connection present" and "actions granted" as different
facts — an empty action search does not prove nothing is connected. Never
execute a write against a real account as a smoke test.

## Reading Failures

| Observation | Likely cause / next check |
|---|---|
| Page loads, API calls fail | App target ≠ listening process; compare config, restore original route |
| Probe: connection error or 404 | Tunnel dead, wrong route path, or API down — fix before dispatching |
| Probe: 401/403 but nothing in local log | Tunnel edge answered; callback path broken |
| Task stuck queued/running | Another dispatcher claimed it, or sandbox can't reach gateway |
| Task done, wrong answer | Capture status + redacted error; the test failed — don't round up |

## Report

Keep it short and factual; keep account details, credential values, tunnel
URLs, personal paths, and raw private logs out of it:

```
Local API healthy:            yes/no
Gateway probe:                <status>, seen in local log: yes/no
Remote callback observed:     yes/no
Tool-free task:               <terminal status>, exact answer matched: yes/no
Original route restored:      yes/no, healthy: yes/no
Blocker / next action:        <one item, or none>
```

## Pitfalls

- Declaring success from the tunnel's response without local-log proof.
- Testing with connected tools first, so a failure could be anywhere.
- Forgetting the route switch survives your session and breaks the app later.
- Using production data/accounts because setting up isolation felt slow.
