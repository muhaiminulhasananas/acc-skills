---
name: logistics-exception-management
description: Handle freight and parcel exceptions — delays, visible/concealed/temperature damage, shortages, refusals, misdelivery, loss, detention and accessorial disputes — with severity triage, evidence checklists, claim deadlines by mode, escalation triggers, and absorb-vs-claim judgement. Use when a shipment goes wrong or a carrier claim/dispute needs managing.
---

# Logistics Exception Management

An exception is any shipment that deviates from plan. The job is threefold: protect the customer outcome, preserve the evidence that determines who pays, and file within deadlines that do not forgive lateness. Speed on evidence beats eloquence later.

> Legal figures below are general orientation (mainly US domestic practice), not legal advice. Confirm current statutes, contract terms, and insurer notice requirements for your lane and mode before relying on a deadline.

## First hour: classify, photograph, note

1. **Classify** the exception (table below) — classification drives evidence and deadlines.
2. **Note it on the delivery receipt/POD at delivery** whenever anything is visibly wrong. A clean signature converts a strong claim into a burden-of-proof fight.
3. **Photograph** freight, packaging, labels, seal, and vehicle before anything is moved or repaired.
4. **Count at the tailgate** for shortages; never sign a clean BOL against a short count. File the OS&D (over/short/damage) report the same day.
5. **Freeze the paper trail**: BOL, delivery receipt, commercial invoice, appointment/gate logs, tracking scans, temperature logger data.

## Exception taxonomy and what decides liability

| Type | Decisive evidence | Watch out |
|---|---|---|
| Delay | Promised date, cause (carrier fault vs weather/customs/consignee) | Most delay claims fail on fault, not on lateness |
| Visible damage | Exception noted on POD + photos | "Driver left before inspection" — note it anyway |
| Concealed damage | Packaging integrity, prompt notice (industry practice: within ~5 days) | Burden shifts to shipper; late notice kills it |
| Temperature excursion | Continuous logger download, pre-cool and set-point records | Carrier's single-point reading is not the record |
| Shortage / overage | Tailgate count vs BOL, OS&D report | Overage means someone else is short — trace it |
| Refused delivery | Reason for refusal, whose fault | Non-carrier-fault refusal → storage + return freight on shipper/consignee |
| Misdelivered | Delivery scan vs correct address | Full carrier liability; recover fast before goods are consumed |
| Lost (full/partial) | Scan history, trace with carrier OS&D | Trigger trace ~24h past ETA (FTL) / ~48h (LTL); scan gaps at busy terminals are common — call terminals before declaring loss |
| Contaminated | Exposure source, regulatory impact (food/pharma) | May require destruction regardless of claim outcome |

Mode changes the rules: LTL touches multiple terminals (each touch is damage risk, claims are process-driven); FTL is dock-to-dock (get the actual carrier's MC number — brokers add a layer and can go dark); parcel default liability is low unless value was declared; ocean liability is per-package under COGSA/Hague-Visby unless declared, and seal integrity is everything; air freight under the Montreal Convention has short notice windows (days, not months).

## Severity triage

Score financial impact, customer impact, and time sensitivity; take the highest:

- **Money:** <$1k routine · $1–5k standard claim · $5–25k escalate early · $25–100k management visibility · >$100k or regulatory/safety = critical.
- **Customer:** key account/SLA at risk raises a level; a production line or launch at risk is automatically major regardless of freight value.
- **Time:** needed within 48h with no alternative raises a level; same/next-day critical is major.

When several exceptions compete: safety/regulatory first, then customer shutdown risk, then perishables with <48h shelf life, then value, then oldest.

## Absorb vs. claim

Internal claim handling costs real money (often $150–250 of admin), so:

- **Small (<~$500) + good carrier relationship:** absorb, log it on the carrier scorecard.
- **Mid ($500–2,500):** file, standard process, accept settlements ≳70%.
- **Large ($2,500–10,000):** full process, escalate at 30 days, involve the account manager, hold out ≳80%.
- **Very large (>$10,000):** dedicated handler, independent inspection for damage, legal review if denied, hold out ≳90%.
- **Pattern override:** third exception from the same carrier in 30 days is a performance issue at any dollar value.

Adjust thresholds to your margins and contract; the shape (admin cost floor, escalation ladder, pattern override) is what matters.

## Claims clock (US domestic surface, orientation)

Under the Carmack Amendment the carrier is liable for actual loss/damage with narrow exceptions (act of God, public enemy, shipper's act, public authority, inherent vice). The shipper proves: good condition at tender, damaged/short arrival, and amount of loss. Practical deadlines: file within **9 months of delivery** or the claim is time-barred; carrier acknowledges in ~30 days and pays/declines within ~120; suit window runs from decline. Diary these dates at exception creation, not at claim drafting.

Claim pack: clean BOL, delivery receipt showing exception, commercial invoice (value), inspection report, photos, repair/replacement quotes, packaging specs.

## Escalation triggers

| Trigger | Action |
|---|---|
| Value >$25k | Notify supply-chain leadership within the hour |
| Regulated temperature excursion | Quality/regulatory within ~30 minutes |
| Carrier silent | Escalate to account manager after ~4 hours |
| High-value, no scans 24h | Trace protocol + security |
| Claim denied >$10k | Legal review of the denial basis within 48h |
| Fraud signals (staged damage, redirect requests, double-brokering: truck/BOL mismatch, driver can't name dispatcher) | Compliance immediately; halt standard processing |

## Communication

- **Carrier, routine:** collaborative, reference PRO/BOL, state need + deadline.
- **Carrier, major/pattern:** formal, cc management, cite contract section, set response deadline.
- **Customer:** proactive and solution-led; never blame the carrier by name. Lead with what you know, what you're doing, revised timeline, and a named contact. For damage/loss, lead with the resolution (replacement/credit already initiated), not the problem.

## Verification gate

- [ ] Exception classified; severity scored on all three axes.
- [ ] POD notation, photos, counts, and logger data secured (or absence explicitly recorded).
- [ ] Claim/insurer deadlines diarised from delivery date.
- [ ] Customer updated proactively with revised timeline.
- [ ] Absorb-vs-claim decision recorded with rationale; scorecard updated either way.
- [ ] Partial deliveries reconciled before any shortage claim is filed.

## Pitfalls

- Signing clean, then claiming visible damage.
- Filing a shortage claim before all partials arrive — carriers use it as evidence of shipper error.
- Accepting a carrier's single temperature reading over continuous logger data.
- Declaring loss on a scan gap without calling origin/destination terminals.
- Missing the filing window while negotiating informally — negotiate and file in parallel.
- Paying detention without reconciling GPS, appointment, and gate timestamps.

## Reference

See [references/exception-playbook.md](references/exception-playbook.md) — taxonomy, carrier behaviour by mode, Carmack/COGSA/Montreal deadlines, severity and absorb-vs-claim thresholds, edge cases, escalation, metrics. Read it before running this skill on anything non-trivial; the checklist there is part of the procedure, not optional background.
