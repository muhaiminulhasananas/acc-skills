---
name: connect-apps
description: "Connect Muse to third-party apps through Composio integrations — Gmail, Slack, GitHub, Notion and 1000+ more — so the agent can take real actions in them. Use when the user asks to wire an app into a workflow, or to send, create, post or update something in an app no native Muse connector covers. Requires a Composio API key the user creates himself; never obtain or paste a key."
---

# Connect Apps (Muse)

Wire a third-party app into an agent workflow so Muse can take real actions in
it — send an email, create an issue, post a message, update a doc — instead of
only writing text about it. Composio is the bridge: one integration layer over
the apps it lists (1000+ by Composio's own count — every app is verified
individually in Phase 2 before anything is planned), with per-app OAuth so
each app is authorised separately.

## Hard gate — read this first, it decides everything

**A Composio API key is required, and the user does not have one.**

- This skill NEVER obtains a key, never signs up for one, never asks the user to
  paste one in chat, and never connects anything by itself.
- If no key is on file, the run STOPS at the assess phase with the key-gate
  message (see Phase 1). The rest of the phases do not run.
- When the user decides he wants one, HE creates it himself at
  platform.composio.dev (free tier), and it is stored through Muse's approved
  secure setup flow (Secure Vault / custom connector setup) — never in chat,
  never in a workspace file, never in a skill file.
- Until the key exists AND the app is authorised by the user via OAuth, no
  Composio action can run. Say that plainly; never pretend otherwise.

## Native first — Composio is the last resort, not the default

Muse already has native connectors for most of what the user asks for. Composio is
only used when no native route covers the app or the action. The assess phase
checks in this order:

1. **Native connector** — Gmail, GitHub, Google Calendar / Docs / Sheets /
   Slides / Drive, Notion, Stripe, Shopify, Spotify, Canva, Figma, Lovable,
   Vercel, Replit, Runway, Google Tasks, Google Forms, 1Password. Read the
   connector doc and run its status check; connected means use it directly.
2. **Zapier** (connected) — Zapier actions cover hundreds of apps with no
   extra key. Check `muse.connector_search` for the app before reaching for
   Composio.
3. **Composio** — only when routes 1 and 2 both fail for this app/action,
   AND the key gate is passed.

If a native route exists, the skill says so and routes there — it does not
build a Composio connection for an app Muse already reaches. Example: a GitHub
issue goes through the GitHub connector, never through Composio.

## When to use

- the user asks to wire an app into a workflow ("connect Slack so you can post
  deploy updates", "can you add things to my Airtable?").
- the user asks Muse to send, create, post, or update something in an app that
  has no native Muse connector and no Zapier action for it.
- the user asks which apps can be connected for a job, and the answer needs a
  real check rather than a guess.

## When NOT to use

- The app already has a native connector or a Zapier action — use that
  instead (see Native first).
- A read-only question answerable from a connected app — just read it; no
  connection work is needed.
- Instagram or Facebook — the user decided not to connect them. Never route
  social posting through Composio to get around that decision.
- Scraping, automated outreach, mass messaging, or anything that breaks an
  app's terms of service — refuse that part and say why.
- Study and exam work (HSC Chemistry in Bengali), ExampleApp work, or
  anything that does not touch a third-party app — this skill adds nothing.
- The key gate has not passed — stop, do not work around it.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents don't inherit context). Sequential phases wait
for the previous handoff. A subagent's "success" report is never evidence on
its own — verify the files and claims on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Assess | `skills/assess/SKILL.md` | Native-first check, key gate, route decision: NATIVE / ZAPIER / COMPOSIO / BLOCKED |
| 2. Plan | `skills/plan/SKILL.md` | App + actions, minimal scopes, approval plan, risks, fallback |
| 3. Connect | `skills/connect/SKILL.md` | Guided human setup: key via secure flow, per-app OAuth by the user, read-only probe |
| 4. Execute | `skills/execute/SKILL.md` | Run approved actions one at a time, read each result back |
| 5. Verify | `skills/verify/SKILL.md` | Confirm every effect in the target app, log the connection, report |

Phases 2–5 run only when Phase 1 returns COMPOSIO with the key gate passed.
Phase 1 returning NATIVE or ZAPIER ends this skill — the work continues under
that connector's own rules, not under Composio.

## Budgets and stop conditions

- Assess: one pass, at most 3 connector-doc/status checks. No retries on a
  failed status check beyond one re-check.
- Setup (Phase 3): at most 2 guided setup attempts. If OAuth fails twice,
  stop and report the exact error — do not loop.
- Execute (Phase 4): at most 2 retries per action, only on transient errors
  (rate limit, timeout). A permission or auth error stops the run immediately.
- Stop at once when: the key gate fails, the user declines an approval, an app
  refuses OAuth, or an action returns a permission error. Report the state
  reached and what is needed next; never work around a stop.

## Approval rules — never bend

- **Read-only checks** (list apps, check a connection, read a message) need
  no per-action approval once the connection exists.
- **Every outward action** (send, post, create, update, delete) needs the user's
  explicit approval naming the action AND the destination, before it runs.
  A draft shown to the user is not approval; a "yes, send it" for one message is
  not approval for the next one.
- **Destructive actions** (delete, revoke, remove) need a separate explicit
  approval that names the item being destroyed.
- **Never** connect an app, authorise OAuth, or paste/type a key on the user's
  behalf. He does the sign-in himself; Muse guides and verifies.
- **Never** put a key, token, or password in chat, in a file, in a URL, or in
  a skill. If a key appears in any output, stop and remove it before
  continuing.

## Least privilege

- One app at a time, one OAuth authorisation per app, minimal scopes for the
  actions actually planned. No "connect everything" step exists.
- Record every connected app, the date, and the scopes in the connection log
  (Phase 5). If the user asks to disconnect, the skill gives the exact revoke
  path for that app and verifies it is gone.

## Worked examples

**Example 1 — key gate stops the run.** the user: "Connect Slack so you can post
ShopExample deploy updates." Assess finds no native Slack connector, then checks
Zapier — if a Zapier Slack action covers the post, route ZAPIER, not Composio.
If Zapier does not cover it, assess finds no Composio key on file, returns
BLOCKED with the key-gate message, and the run ends there. No setup is
attempted.

**Example 2 — Composio is genuinely needed.** the user has a key stored via the
secure flow and asks to add ShopExample launch notes to Airtable (no native
connector, no Zapier action). Assess returns COMPOSIO, Plan lists exactly
two actions (create record, update record) with minimal scopes, Connect
verifies the Airtable OAuth the user authorised, Execute runs each action after
his approval and reads the created record back, Verify confirms both records
in Airtable and logs the connection.

**Example 3 — native wins.** the user: "Create a GitHub issue for the ExampleApp
Tracker login bug." Assess finds the GitHub connector connected — route
NATIVE. This skill ends; the issue is created through the GitHub connector.

## Rules that never bend

- The key gate is absolute. No key, no Composio work — no exceptions, no
  workarounds, no "temporary" key.
- Native first, always. A Composio connection for an app Muse already
  reaches is a failure of this skill, not a success.
- Never claim an action succeeded without reading its result back from the
  target app. A "sent" claim with no returned ID, link, or read-back is
  UNVERIFIED, not done.
- Never invent a Composio capability, app, or action. If the toolkit for an
  app cannot be verified, say so and stop that part.
- Public setup docs only. Never use credentials, private accounts, or paid
  access the user did not approve.
- Say what was not checked. Every report ends with what is still unverified
  or unconnected.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the phase sub-skill.
- `muse.connector_search` + connector docs in `/opt/hatch/connectors/` —
  the native-first check and the status check for each candidate.
- `muse.skill_search` — find `custom_connector_setup` when the key exists
  and a Composio-backed connection needs building as a connector.
- `muse.memory_search` — check whether this app was already connected, and
  what the user decided about it before.
- `browser.search` / `browser.open` — Composio's public docs only, to verify
  an app is supported and which actions its toolkit offers. Never a
  substitute for the key gate or for OAuth.
- Workspace files — the connection log lives at
  `~/workspace/connect-apps-log.md`, written by Phase 5, never by hand.
