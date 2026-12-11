---
name: assess
description: "Use at the start of any connect-apps run, before any planning or setup: check native connectors and Zapier first, apply the Composio key gate, and return a route decision of NATIVE, ZAPIER, COMPOSIO or BLOCKED."
---

# Assess (Connect Apps, Phase 1)

Your job: decide whether Composio is even needed, and whether it can run at
all. You do no planning, no setup, and no actions in any app. You return a
route decision the orchestrator acts on.

## What you receive

The user's request as asked (app name, what they want done in it), plus any
context the orchestrator has — earlier conversation, the user's own records
it already checked, today's date.

## Steps

### 1. Name the app and the actions

- Extract the app name verbatim from the request. If the request names no
  app ("connect my apps"), stop and ask which app — never guess one.
- List the concrete actions wanted (send, post, create, update, read). A
  vague "connect X" with no action becomes a read-only check: list what the
  connection would allow, and ask which actions the user actually wants.
- Check `muse.memory_search` for this app: was it already connected, refused,
  or decided against? Instagram and Facebook were refused by the user — if the
  app is either, return BLOCKED with that reason and stop.

### 2. Native-first check (in this order, at most 3 checks)

1. **Native connector:** `muse.connector_search` for the app name. If a
   connector doc exists, read it and run its status check. Connected and
   covering the action → route NATIVE.
2. **Zapier:** the Zapier connector is connected. Check whether a Zapier
   action covers this app/action. Covered → route ZAPIER.
3. **Neither covers it** → Composio is the candidate. Continue to step 3.

Record exactly which checks ran and what each returned. A check you did not
run is "not checked", never "not available".

### 3. The Composio key gate (candidate Composio only)

- Ask: is a Composio API key on file through Muse's approved secure setup
  flow? Check the connection state the orchestrator can see — never ask the user
  to paste a key, never look for a key in files, chat, or environment.
- **No key on file → return BLOCKED.** The run ends here. Your return must
  carry the exact key-gate message for the user (see Return contract).
- Key on file → route COMPOSIO, and note the gate passed with the date. Do
  not record, repeat, or display any part of the key.

### 4. Sanity check the request

- Refuse the Composio route when the request is scraping, automated
  outreach, mass messaging, or anything that breaks the app's terms of
  service. Return BLOCKED with the reason in one line.
- A read-only request (check a message, list items) never needs Composio
  setup work — route it to the cheapest read path and say so.

## Return contract

Return exactly this, nothing else:

- **app:** name verbatim from the request.
- **actions_wanted:** the concrete actions, or "unspecified — read-only
  check".
- **checks_run:** each native/Zapier check, what it returned, and the date.
- **route:** NATIVE / ZAPIER / COMPOSIO / BLOCKED, with one line why.
- **key_gate:** passed / failed / not_applicable (not_applicable only when
  the route is NATIVE or ZAPIER).
- **key_gate_message (only when BLOCKED on the key):** exactly this text,
  with the app name filled in: "Composio needs an API key to connect
  [app], and there is no key on file. You can create a free key yourself
  at platform.composio.dev — I can't create one or paste one in for you.
  Once you've stored it through the secure setup flow, tell me and I'll
  continue the setup."
- **already_known:** what memory already said about this app, or "nothing".
- **out_of_scope:** anything the request did not ask for, so later phases
  don't drift into it.

## Rules

- Native first is not a suggestion. Returning COMPOSIO while a native
  connector covers the action is a wrong return.
- The key gate is absolute. No key, no COMPOSIO route — no exceptions, no
  "temporary" workaround, no asking the user to paste a key.
- Never claim an app is unsupported by Composio unless you verified it
  against Composio's public docs. "Not checked" is a valid answer.
- Never connect, authorise, or set up anything in this phase.
