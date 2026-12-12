# Penalties, audits, escalation, communication, KPIs, edge cases

## Penalties and compliance posture (US illustration; verify locally)

Culpability tiers under 19 USC 1592-style regimes:

- **Negligence**: up to 2× unpaid duties or 20% of dutiable value (first
  violation); mitigated to ~1×/10% with cooperation and corrective
  action. Most common assessment.
- **Gross negligence**: 4× unpaid duties or 40% of dutiable value;
  mitigation harder, requires systemic compliance measures.
- **Fraud**: full domestic value of merchandise; criminal referral
  possible; no mitigation without extraordinary cooperation.

Prior disclosure (voluntary self-disclosure before investigation) is the
strongest mitigator: disclose the error, tender duties owed, show
corrective controls. Frequency target <2/year; >4/year signals systemic
failure. Reasonable care is the importer's legal standard — documented
classification analysis, broker instructions, and audits are how you
prove it. Broker errors do not transfer importer liability.

## Audits and notices

- **CF-28 (Request for Information) / CF-29 (Notice of Action)**: respond
  completely within the stated window (typically 30 days); extensions
  requested early, in writing. CF-29 rate advances are protestable.
- **Focused assessment / audit**: produce records from the retention
  system; single point of contact; counsel involved before interviews.
- **Detention/seizure**: notify VP + legal within 1 hour; identify legal
  basis, perishability, and release options (bond, redelivery).
- **AD/CVD evasion investigation (EAPA)**: retain outside trade counsel
  within 24 hours; preserve all supply-chain records.
- Examination discrepancy: dedicated specialist + broker notified within
  4 hours; do not amend entries casually once an exam finds an issue.

## Escalation protocols

| Trigger | Action | Timeline |
|---|---|---|
| CBP detention or seizure | Notify VP and legal counsel | Within 1 hour |
| Restricted-party screening true positive | Halt transaction; notify compliance + legal | Immediately |
| Potential penalty exposure > $50,000 | Notify VP Trade Compliance + General Counsel | Within 2 hours |
| Customs examination with discrepancy | Dedicated specialist; notify broker | Within 4 hours |
| Denied party / SDN match confirmed | Full stop, all transactions with entity globally | Immediately |
| AD/CVD evasion inquiry arrives | Engage external trade counsel | 24 hours |
| FTA origin audit from foreign authority | Notify affected suppliers; documentation review | Within 48 hours |
| Voluntary self-disclosure decision | Legal approval before filing | Before submission |

Escalation chain: specialist → trade compliance manager → VP Trade
Compliance → General Counsel → executive sponsor, with the broker
escalation matrix kept beside this skill. Escalate facts and exposure,
not conclusions about culpability.

## Communication patterns

- **Broker (routine)**: collaborative, precise; complete documents,
  flag unusual items, confirm classification up front ("HS 8471.30
  confirmed — GRI 1 analysis and ruling on file").
- **Broker (urgent hold/exam)**: direct, factual, time-stamped ("Held at
  LA/LB — CBP requesting manufacturer documentation; MID verification and
  production records sending now; need filing within 2 hours").
- **Regulator (ruling request)**: formal, prescribed format exactly,
  samples if requested, measured certainty language.
- **Regulator (penalty response)**: cooperative, factual; acknowledge
  error where it exists; mitigation factors systematically; never admit
  fraud where facts support negligence.
- **Internal advisory**: business impact + action items + deadline in
  operational language ("From 1 March, lithium battery imports require
  UN 38.3 test summaries; suppliers X/Y not yet compliant").
- **Supplier questionnaire**: specific, structured, explain why —
  suppliers who understand FTA duty savings cooperate on origin data.

Templates to keep: classification log entry, broker instruction letter,
screening adjudication record, prior-disclosure outline, FTA supplier
certification request, exam/hold notification.

## Performance indicators

| Metric | Target | Red flag |
|---|---|---|
| Classification accuracy (post-audit) | >98% | <95% |
| FTA utilisation (eligible shipments) | >90% | <70% |
| Entry rejection rate | <2% | >5% |
| Prior disclosures | <2/year | >4/year |
| Screening false-positive adjudication | <4 hours | >24 hours |
| Duty savings captured | Track trend | Declining QoQ |
| CBP examination rate | <3% | >7% |
| Penalty exposure (annual) | $0 | Any material penalty |

## Key edge cases

- **Kits and unassembled goods**: GRI 2(a) essential character vs parts
  headings; screwdriver-assembly operations and origin rules interact.
- **Software/media**: value of carrier medium vs content varies by
  regime; SaaS/digital delivery usually outside customs, hardware with
  embedded software classifies as the hardware.
- **Repairs/returns**: temporary import, warranty replacements, and
  drawback need the right procedure codes up front, not after entry.
- **Samples and prototypes**: nominal value still dutiable/classifiable;
  marking and destruction conditions may apply.
- **Related-party + assists**: tooling, moulds, and engineering supplied
  free are dutiable additions — the classic audit find.
- **Origin vs marking**: country of origin (substantial transformation)
  and marking requirements are related but separate tests.
- **Sanctions change mid-transit**: goods on water when a party is
  listed — legal advice immediately; licences/wind-down periods may apply.

Pair this skill with an internal HS classification log, broker escalation
matrix, jurisdiction coverage list, and recorded valuation assumptions per
lane (US/EU/APAC) so duty calculations stay consistent across teams.

## Worked mini-cases

**Classification**: imported "smart water bottle" (insulated steel bottle
+ Bluetooth cap with temperature sensor/app). Candidates: vacuum flask
heading, electrical apparatus heading, composite good. GRI 3(b) essential
character analysis: value split, primary function (carrying liquid vs
sensing), marketing, and how the cap is sold separately all documented;
ruling requested because duty delta is material and volume is high.
Lesson: sets/composites are decided on evidence assembled *before* entry.

**FTA**: Mexican assembly, Chinese PCB, US housing, Mexican labour.
BOM traced component by component; tariff-shift rule checked at heading
level; RVC computed both methods; Chinese PCB fails shift for its
subassembly, so claim rests on RVC threshold with net-cost method and
supplier certifications collected before first preferential entry.

**Screening hit**: customer name fuzzy-matches an SDN entry; address and
registration id differ, incorporation predates listing, no alias overlap.
Adjudicated false positive in 2 hours with evidence filed; transaction
proceeds. Had identifiers converged: halt, legal, no shipment, no
restructuring around the party.

## Verification gate

Classification log entry exists with GRI path; valuation method and
adjustments recorded; documents reconcile (description/value/origin/
Incoterm); screening run at shipment with adjudications filed; FTA claim
substantiation on file before entry; escalation triggers briefed to the
broker. Anything missing = hold the shipment, not the paperwork.
