---
name: plan-canvas
description: Present a plan or HTML/Markdown artifact in a local browser canvas where the human annotates specific elements, chats in-page, and approves or requests changes, while the agent blocks on a CLI call returning feedback as JSON. Use when a plan needs a confirm/approve decision or feedback is easier pointed at than typed; not for code diffs, running apps, or remote URLs.
---

# Plan Canvas: Review by Pointing, Not by Describing

"Move that section up" is ambiguous in chat and obvious when the human clicks the section. This is a review loop for plans and visual artifacts: you write the artifact, the human reviews it in the browser — annotating the exact element they mean, chatting, and delivering an **Approve plan / Request changes** verdict — while you block on a single CLI call that returns their feedback as JSON. (Inspired by [lavish-axi](https://github.com/kunchenguid/lavish-axi); rebuilt ECC-native around the `/plan` confirmation gate, with zero dependencies.)

## When to use — and when not to

Use when:

- You just wrote a plan artifact (`.claude/plans/*.plan.md` from `/plan`) and need the CONFIRM/approve decision — the canvas verdict replaces a typed "yes/proceed".
- The user should *point at* what to change: reviewing designs, comparisons, reports, or any local `.md` / `.html` artifact.
- The user asks for `/plan-canvas`, a visual review, or "open it in the browser".

Do **not** use for: code review of diffs (`/code-review`), running web apps, or remote URLs. The canvas serves local artifact files only. And pick one surface — pasting the whole plan into chat *and* opening a canvas splits the review; if the canvas is open, keep the terminal summary to one line.

## How it works

Invoke the CLI as `ecc-plan-canvas` — the bin shipped by the `ecc-universal` package (on PATH after a global/plugin install; `node "$CLAUDE_PLUGIN_ROOT/scripts/plan-canvas.js"` also works for plugin installs). Run it from the project you are reviewing in; it works from any working directory. It manages a detached loopback server (`127.0.0.1:4517`) shared by all sessions, keyed by artifact path — no session ids to track.

The workflow is a plain CLI-plus-JSON loop, so it is model- and harness-agnostic: any agent that can run a shell command and read stdout drives it the same way (Claude Code, Codex, Cursor, Gemini, OpenCode, Copilot). Trigger it however your harness surfaces skills — e.g. `/plan-canvas` in Claude Code, `$plan-canvas` in Codex — or just run the `ecc-plan-canvas` commands directly.

```bash
# 1. Open the artifact in the user's browser (returns immediately)
ecc-plan-canvas open .claude/plans/feature.plan.md

# 2. Block until the human responds. Leave running; re-run if interrupted:
#    queued feedback is never lost.
ecc-plan-canvas await .claude/plans/feature.plan.md
```

### Stay listening, or the human talks to an empty chair

Feedback only reaches you while an `await` is actually parked on the session. If your turn ends with nothing listening, the message sits in the queue and, from the human's side of the glass, sending appears to do nothing at all.

So **run `await` as a background task** when your harness supports one (in Claude Code, a Bash call with `run_in_background: true`). It exits the moment feedback arrives and the harness hands you the JSON, which keeps the loop alive across turns instead of dying with the foreground call. A foreground `await` works too, but only until the harness time-limits it.

Two backstops exist, and neither is an excuse to skip the above:

- `ecc-plan-canvas pending` lists feedback queued with no listener. Check it whenever you are unsure whether you missed something.
- The `stop:plan-canvas-pending` hook blocks your turn from ending while canvas feedback is undelivered, and hands you the messages. If you are reading feedback from that hook, you stopped listening too early.

Do not poll with `--timeout-ms` in a loop; it exists for tests. Leave the plain `await` running instead.

### Feedback JSON

`await` prints JSON when the human acts:

```json
{
  "status": "feedback",
  "items": [
    { "kind": "annotation", "text": "Split this into two phases",
      "anchor": { "selector": "h2:nth-of-type(3)", "tag": "h2", "snippet": "Phase 2: Migration" } },
    { "kind": "verdict", "verdict": "request-changes" }
  ]
}
```

- `kind: "chat"` — freeform message; answer in the canvas, not the terminal.
- `kind: "annotation"` — feedback anchored to an element. `anchor.selector` and `anchor.snippet` show what they pointed at; `anchor.textRange.text` is present when they highlighted a passage. Use the anchor to find exactly what they mean before editing.
- `kind: "verdict"` — `approve` means the plan is CONFIRMED: stop polling, end the session, and start implementing. `request-changes` means revise the artifact (the canvas live-reloads it) and keep the loop going.

Everything you need arrives via `await`; do not parse the canvas chat from state files.

### Always respond in the canvas, then keep listening

One command does both:

```bash
ecc-plan-canvas await <file> --reply "Split Phase 2 as requested. Take a look."
```

Every human message gets a reply in the canvas, even a one-liner like "On it, rewriting the risk table now." Silence in the chat panel is indistinguishable from a broken canvas, which is exactly the failure this loop exists to prevent. Answer there, not only in the terminal — the human is looking at the canvas.

While you work, keep the chat honest with the activity indicator:

```bash
# animated "agent is thinking..." bubble; refresh it during long work
ecc-plan-canvas typing <file> --state thinking
# switch to "agent is typing..." just before a reply lands
ecc-plan-canvas typing <file> --state typing
```

`await` sets `thinking` for you the moment it hands you a batch, and `--reply` clears it. Both states self-expire, so a crashed agent decays to an honest "queued" instead of leaving the human watching dots forever. Refresh `thinking` if a revision takes more than a minute.

### End the session

When review concludes: `ecc-plan-canvas end <file>`.

`{"status": "ended", "endedBy": "user"}` (or `sessionEnded: true` on a feedback batch) means the user closed the review: stop polling, deliver remaining updates in chat, and do not reopen — not even "just to show" something. A plain `open` on that session is refused; pass `--reopen` only when the user asks to resume.

## Diagrams (Mermaid)

When part of the plan is a flow, architecture, sequence, state machine, ER model, or dependency graph, author it as a fenced ` ```mermaid ` block instead of ASCII art or a wall of prose — the canvas renders it as a themed diagram the human can point at. Reach for it when a picture reads faster than a paragraph; skip it for simple lists or tables.

````markdown
```mermaid
flowchart LR
  A[Market resolves] --> B{Watchers?}
  B -->|yes| C[Enqueue jobs] --> D[Fan-out worker]
```
````

Diagrams render in the ECC dark theme with the accent palette. Mermaid loads in the browser from a pinned CDN; if that is unavailable (offline), the block degrades to showing its source, so the review is never blocked. Point a local mirror at `ECC_PLAN_CANVAS_MERMAID_URL` for air-gapped use.

## Authoring artifacts for the canvas

- Markdown artifacts render in ECC's plan template (including Mermaid blocks); `.html` artifacts render as-is with the annotation layer injected. For HTML authoring guidance use the `frontend-design-direction` and `artifact-design` skills.
- Write plans to be annotated: clear headings, numbered phases, explicit decision points and risks — the structure is what the human points at.
- Edit the artifact file to revise; the canvas live-reloads on save. Never re-run `open` to refresh.
- Sibling assets (images, CSS) must sit next to the artifact and be referenced by relative path.

## Operational notes

- The server is loopback-only (`127.0.0.1:4517`) and exits after 30 idle minutes (`ECC_PLAN_CANVAS_IDLE_MS`); `stop` shuts it down explicitly.
- State lives in `~/.claude/plan-canvas/` (`ECC_PLAN_CANVAS_STATE_DIR`), keyed by artifact path, shared across sessions and harnesses.
- Queued feedback is never lost: if an `await` is interrupted, re-run it; if unsure whether something was missed, check `pending`.

## Examples

**Plan approval flow** — `/plan` writes `.claude/plans/notifications.plan.md` and must WAIT for confirmation:

```bash
ecc-plan-canvas open .claude/plans/notifications.plan.md
ecc-plan-canvas await .claude/plans/notifications.plan.md
# → {"status":"feedback","items":[{"kind":"verdict","verdict":"approve"}]}
ecc-plan-canvas end .claude/plans/notifications.plan.md
# plan is confirmed — begin implementation
```

**Revision loop** — feedback arrives, you edit the file, reply, keep listening:

```bash
# await returned annotations → edit the .plan.md (canvas live-reloads)
ecc-plan-canvas await <file> --reply "Reworked the risk table."
# → blocks again until the next response
```

## Anti-patterns

- Polling with `--timeout-ms` in a loop. It exists for tests; leave the plain `await` running.
- Ending your turn with no `await` listening while the review is still open — the one failure the human experiences as "I sent a message and nothing happened".
- Reading the feedback but answering only in the terminal.
- Reopening after a user-initiated end "just to show" something.
- Pasting the whole plan into chat *and* opening a canvas.
- Parsing the canvas chat from state files instead of `await`.

Design notes and origin: [docs/design/plan-canvas.md](../../docs/design/plan-canvas.md).

## Verification gate

The review is complete only when: a verdict (or a user-ended session) was received through `await`; every human message was answered in-canvas; annotations were resolved against their anchors in the revised artifact; and the session was ended cleanly — or, on `request-changes`, the revised artifact was shown via live reload and listening resumed with a fresh `await`.
