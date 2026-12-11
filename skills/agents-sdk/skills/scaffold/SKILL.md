---
name: scaffold
description: "Use when setting up a new Agents SDK project or adding an agent to an existing Workers app: install packages, write wrangler.jsonc bindings and migrations, wire secrets, and get a minimal agent that deploys."
---

# Scaffold (Agents SDK, Phase 2)

Your job: turn the phase-1 design into a project that builds and deploys.
You write setup and the minimal agent only — no feature code. You return a
skeleton the implement phase builds on, with proof it works.

## What you receive

The phase-1 design (agent type, class names, state type, instance identity,
stack-fit verdict). The project path. Whether this is a new project or an
existing Workers app.

## Steps

### 1. Retrieve before writing

Fetch the current docs pages for this phase from
`references/docs-index.md` with `browser.open` — at minimum the quick-start
(or add-to-existing-project) page and the configuration page. Check the
installed versions they assume against the project's `package.json`. If the
docs and your memory disagree, the docs win. If a page fails to load, note
it and use the next source — never invent config to fill the gap.

### 2. Install

New project — follow the current quick-start exactly as the docs show it.
Existing project:

```bash
npm install agents
```

For chat agents:

```bash
npm install agents @cloudflare/ai-chat ai @ai-sdk/react
```

Run `npm ls agents` afterwards and record the installed version. If the
project already has `agents` installed, record its version and check it
against the docs — an old version is a design-phase question, not something
to silently upgrade: upgrading can break `@callable` or chat persistence,
so confirm with the user before a major-version bump.

### 3. Write wrangler.jsonc — bindings and migrations

```jsonc
{
  "compatibility_flags": ["nodejs_compat"],
  "durable_objects": {
    "bindings": [{ "name": "MyAgent", "class_name": "MyAgent" }]
  },
  "migrations": [{ "tag": "v1", "new_sqlite_classes": ["MyAgent"] }]
}
```

Rules:

- `class_name` must match the Agent class name exactly.
- Each agent class needs its own binding + migration entry.
- **Migrations are append-only.** Never edit an old migration tag — always
  add a new tag (`v2`, `v3`, …) for new classes or changes.
- Add `"ai": { "binding": "AI" }` only if the agent uses Workers AI.

### 4. TypeScript config — the one gotcha

Do NOT enable `experimentalDecorators` in `tsconfig.json` — it breaks
`@callable`. Check the project's tsconfig and say explicitly whether the
flag is present. If it is present, remove it and note the change; if the
project needs it for other code, stop and report the conflict instead of
breaking either side.

### 5. Secrets — never in code, never in chat

- API keys and tokens go in `wrangler secret put <NAME>` for deploys and in
  `.dev.vars` (never committed) for local dev.
- Never paste a secret in chat, never write one into a source file, never
  commit `.dev.vars`. If a key is needed and the user has not provided one,
  stop at this step and list exactly which secrets are missing — do not
  invent placeholders that look like real keys.

### 6. Minimal agent + routing

Write the smallest agent from the design — the Counter pattern, adapted to
the design's class and state names:

```typescript
import { Agent, routeAgentRequest, callable } from "agents";

type State = { count: number };

export class Counter extends Agent<Env, State> {
  initialState = { count: 0 };

  @callable()
  increment() {
    this.setState({ count: this.state.count + 1 });
    return this.state.count;
  }
}

export default {
  fetch: (req, env) => routeAgentRequest(req, env) ?? new Response("Not found", { status: 404 })
};
```

Requests route to `/agents/{agent-name}/{instance-name}` — e.g. `Counter`
at `/agents/counter/user-123`. For custom routing, use
`getAgentByName(env.MyAgent, "instance-id")` then `agent.fetch(request)`.

### 7. Prove it works

Run `npx wrangler dev` (or the project's dev command) and hit the agent
route. Record the real output. Then, only with the user's approval, run
`npx wrangler deploy` — deployment is an outward action and needs explicit
approval first.

## Gate — scaffold is done only when all of these hold

- [ ] Docs pages retrieved (URLs + versions recorded).
- [ ] Packages installed; `npm ls agents` output recorded.
- [ ] `wrangler.jsonc` has one binding + one migration entry per agent
      class; no old migration edited.
- [ ] `experimentalDecorators` checked and absent (or the conflict reported).
- [ ] Secrets listed: which exist, which are missing — none in code or chat.
- [ ] Minimal agent written; `wrangler dev` serves the agent route (real
      output recorded, or the exact error reported).
- [ ] Deploy done only with approval, or explicitly not done.

## Return schema

```markdown
## Scaffold: <project>
- Docs retrieved: <URL + date checked>
- Installed: agents <version> (+ @cloudflare/ai-chat <version> if chat)
- wrangler.jsonc: <bindings + migration tags added>
- tsconfig: experimentalDecorators <absent | removed | conflict — details>
- Secrets: <present: names> / <missing: names — blocking or not>
- Minimal agent: <file + class name>
- Dev proof: <wrangler dev output, or exact error>
- Deploy: <done — URL | not done — needs approval>
- Open issues: <bullets>
```
