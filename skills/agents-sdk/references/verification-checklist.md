# Verification Checklist — gates each phase must pass

Phase 5 re-checks every gate below against the files on disk. A gate that
fails stops the run — the next phase does not start on a failed gate.

## Phase 1 — Design

- [ ] Agent vs plain Worker decision written, with the reason.
- [ ] Agent type + class name(s) chosen, with the package for each.
- [ ] `State` type + `initialState` + `validateStateChange` rules written.
- [ ] SQL tables listed, or "no SQL needed" stated.
- [ ] Instance identity stated (what `name` is).
- [ ] Execution shape chosen (schedule / queue / workflow / fiber) with
      retry limits.
- [ ] Stack-fit verdict written (Cloudflare vs Vercel, server vs phone).
- [ ] Approval list written for later phases.

## Phase 2 — Scaffold

- [ ] Docs pages retrieved (URLs + versions recorded).
- [ ] `npm ls agents` output recorded.
- [ ] One binding + one migration entry per agent class; no old migration
      edited.
- [ ] `experimentalDecorators` checked and absent (or conflict reported).
- [ ] Secrets listed as present/missing — none in code or chat.
- [ ] Minimal agent serves its route under `wrangler dev` (real output).
- [ ] Deploy done only with approval, or explicitly not done.

## Phase 3 — Implement

- [ ] Docs retrieved for every behaviour added.
- [ ] State typed; invalid updates rejected per the design.
- [ ] Every `@callable` method reachable over WebSocket.
- [ ] Every schedule/queue/workflow/fiber has a bounded retry policy.
- [ ] Chat (if any): streaming works, messages persist across reconnect,
      abort cancels generation.
- [ ] No secret in code; no outward action wired without approval.
- [ ] `wrangler dev` still serves the agent route after the changes.

## Phase 4 — Client + Integrate

- [ ] Docs retrieved for every integration added.
- [ ] Client connects to the right instance (`agent` + `name`, or exact URL).
- [ ] State syncs to the client; RPC calls reach the agent.
- [ ] MCP servers listed with approval status; public MCP secured or not
      exposed.
- [ ] Email/webhook/push recipient + content approved, or not sent.
- [ ] Approval flows have a stated timeout and safe on-expiry behaviour.

## Phase 5 — Verify + Deploy

- [ ] Phases 1–4 gates re-checked against files on disk.
- [ ] Every behaviour exercised end to end locally, real output recorded.
- [ ] Invalid state update rejected (evidence recorded).
- [ ] Eviction/reconnect drill done; state and schedules survived.
- [ ] Observability events seen in logs (or "silent agent" reported).
- [ ] Deploy done only with approval; deployed route smoke-tested, or
      deploy explicitly pending approval.
- [ ] Nothing claimed that was not run or seen.
