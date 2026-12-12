# Gates, examples, and invariants in depth

Companion to the main skill. This is a written workflow contract for the
runtime that owns messaging — not a second policy engine and not an
executable transport guard. Reuse the owning runtime's decisions; do not
build a competing implementation inside the skill.

Three questions stay separate, in order: Who is the audience? May the agent
participate? May this content be sent to that destination? Collapsing them
is how leaks happen.

## Gate 1: trusted destination and audience

Resolve exact platform, workspace, and channel identity from authenticated
adapter facts plus operator-controlled policy. Display labels, message text,
model output, arbitrary metadata, and synthetic internal-event flags are not
credentials. Unknown or malformed identity stays external-safe; never elevate
trust from a matching malformed policy key or a conversation's display name.
Platform access controls apply first. Unknown channels default to quiet for
unsolicited traffic; an explicit inbound request may be answered only if
access policy allows it, under external output restrictions. A one-to-one
human DM can request participation but does not establish a trusted audience.

| Audience | Permitted content for an independently authorized response |
|---|---|
| External or unknown | Useful final business answer, or concise safe error |
| Trusted internal / private operator | Final answer, safe error, concise operational facts, allowed progress |
| Muted or deferred | No output at all |

Never counterparty content: reasoning, raw exceptions, stack traces, secrets,
host paths, system/configuration details, test status, internal filing
notices. Technical evidence belongs in access-controlled internal records;
internal messages summarize necessary operational facts without copying
sensitive traces. Output classification is not text sanitization — deciding
audience class does not make arbitrary text safe to send.

## Gate 2: participation before work

Default `require_mention: true` for external groups. Participation can be
requested by a current explicit agent mention, a recognized agent-directed
command, or a direct reply to the agent. Derive the actual current reply
author; historical bot participation in a thread and active sessions never
confer consent. A message addressed to another human stays muted unless it
also carries an explicit agent or trusted-operator request. Attachments
alone never authorize a group response.

Positive controls and their limits:

- A real one-to-one human DM with substantive text or an attachment is a
  positive request within access policy. Group DMs and synthetic events do
  not get this shortcut.
- Bot-origin traffic needs a scoped operator request even when it mentions
  the agent.
- Open-question responses ("anyone know…?") require explicit trusted channel
  policy; the model believing it owns the answer is not permission.
- Automatic operator responses require trusted internal/private audience,
  trusted operator identity, substantive text, and configured policy — all
  four.

Mute or defer *before* model invocation, context enrichment, or media fetch —
spending work first and suppressing output later still leaks through logs,
cost, and side channels. Defer authorized requests during an attachment
burst; recognized stop/approval commands bypass only the burst deferral so
inline handlers stay available, while earlier target/bot/access/consent
gates still apply, and dispatch needs no model call.

`observe_unmentioned_group_messages: true` is an optional adapter capability,
not permission to invoke a model: enable passive observation only with an
explicit retention/access policy, with no enrichment, media fetch, or output
triggered. `never_silent_ack: true` applies to internal channels only and
never overrides participation consent. Deliberate silence is valid.

## Gate 3: output and delivery boundary

Carry the decision through the whole run and re-check after all prefixes,
formatting, and failure fallbacks, before every send, edit, or stream
fragment — including transport overrides and standalone helper paths, which
are where checks get bypassed. Re-resolve audience if the destination
changed; output permission is not a delivery grant.

Scheduled/tool deliveries need a genuine trusted dispatcher/operator grant
scoped to a complete destination identity. Missing target or grant mutes,
even when other request flags are set. Never fabricate mentions or request
signals for a schedule. Authorized delivery to an unknown but valid target
remains external-safe. A model or a web page cannot issue the grant.

Failures return safe errors without raw error interpolation. State capability
limits honestly in ordinary terms, then request the smallest useful input.
Internal filing/approval status stays on verified internal surfaces; a
filing notice never grants permission for a counterparty acknowledgement.

## Policy example: how to read it

`references/channel-policy.example.yaml` is illustrative portable data, not a
schema every adapter accepts. Map it to the owning runtime's reviewed
contract and verify every consumer; a YAML key or a passing prompt test alone
does not prove enforcement. Key semantics to preserve in any mapping:
unknown audience → external; unknown unsolicited participation → mute;
trusted IDs bound per channel (labels never grant trust); historical thread
and group attachments are not consent; bot traffic needs scoped operator
request; synthetic events need exact target plus grant; attachment-burst
deferral with command bypass of deferral only; observation opt-in with
retention/access policy; output classes per audience with classification
after final assembly, checked on every send/edit/stream/standalone path;
autonomy applied only after access, participation, and scoped delivery
consent.

## Communication autonomy and leakage

`default: auto` covers eligible routine content *after* access,
participation, and delivery authority exist; it creates no unsolicited-send
permission. Routine scheduling, logistics, and factual supplier questions
may be answered inside that authorization. Draft-only: prices, contractual
language, legal matters, public posts, unverified claims, unmeasured
technical specs. Tier restrictions and outbound holds still apply. Hard
stops (never): signing, moving money, entering credentials, publishing
packages, cross-counterparty disclosure.

Before sending, check content against the authorized record and other
counterparties' protected terms. A suspected leak blocks the send and is
reported only to a verified internal surface; do not expose the matched
party externally. Commercial approvals do not waive confidentiality or
transport policy.

## Worked examples

Human-addressed group message — "buyer: Jordan, can you confirm the rack
count?" → no reply, no model/media work; a prior bot message in the thread
changes nothing; authorized passive observation follows its retention policy
and triggers no acknowledgement.

Explicit agent request — "buyer: @desk what start dates are available?" →
answer only from verified dates in the authorized record ("6 and 13 October
are available. Which date works for you?"), with no test status, internal
planning, trace, or filing notice attached.

Missing capability — "buyer: @desk does the attached spec match?" → "I cannot
read that attachment here. Please paste the relevant section." Do not invent
access. For a rate or commitment, file the exact draft for operator approval
and keep filing status internal; even a clarifying question needs its own
permitted response.

## Invariants to test

Use synthetic identities and actual runtime consumer counters (not live
supplier fixtures). Verify: mute/defer before model/context/media work;
human-addressed negatives and agent-addressed positives; real DM vs group
DM; bot consent; attachment-burst vs control-command precedence;
unknown/malformed identity; synthetic grant/target failures. Check safe final
and failure output after prefix assembly across send, edit, stream, and
standalone paths. Keep scoped authorized schedules as positive controls.
Pure policy or prompt-string checks are written-contract evidence, not a
transport integration test.

Record bounded responded/muted/deferred outcomes, stable reason codes,
audience, output class, and tested consumer path with opaque correlation
IDs. Suppression is not delivery; only transport evidence records delivered.
Keep message bodies, supplier terms, channel identifiers, secrets, and raw
incident receipts out of public tests and diagnostics. Report untested
consumer paths explicitly rather than inferring coverage from passing policy
tests or open sessions.
