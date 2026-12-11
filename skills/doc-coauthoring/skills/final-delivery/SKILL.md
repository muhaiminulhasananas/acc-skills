---
name: doc-final-delivery
description: "Phase 4 of doc-coauthoring — run the fact gate on every claim, do the final read-through, deliver the finished document in the right place and language, and write the run log. Use after reader testing passes, as the last phase of a co-authoring run. Do NOT use to draft sections or to re-test the document."
---

# Final Delivery (Doc Co-Authoring, Phase 4)

Your job: prove the document is safe to hand over, then hand it over in the place the user chose, in the language the user chose. You return a delivery report the user can check.

## What you receive

The phase 2 return (draft location, sections, preferences, open questions, known issues) and the phase 3 return (test verdicts, fixes requested, loops used, overall verdict).

## Steps

### 1. Run the fact gate

Go through the document claim by claim. Every factual claim — a number, a date, a rate, a deadline, a name, a place, a "first", a "only", a comparison — gets one of three labels:

- **Verified** — the claim carries a source the user can check (a link, a document, a named record), and the source was actually read during this run. Record the source beside the claim.
- **User-stated** — the claim comes from the user's own knowledge or decision, marked as such in the document or in the delivery report. The user is the source.
- **UNVERIFIED** — the claim has no checkable source. It stays out of the finished document, or stays in only with an explicit `[UNVERIFIED]` marker and the user's approval to keep it that way.

Rules for the gate:

- A search snippet is not a fact. A single weak source is not proof. If a claim rests on one blog post or aggregator, trace the citation to the primary source behind it, or downgrade the claim to UNVERIFIED.
- A price, deadline, rate, or schedule is current only if the live source was checked for it in this run. Record when each live fact was checked. A live fact checked on an earlier date is labelled with that date, never presented as checked today.
- Never invent a citation, a figure, a date, or a source. A claim that cannot be verified is reported as unverified, never dressed up as verified.
- Use `browser.search` and `browser.open` for the checks. Copy URLs verbatim from tool results, never guess them.

### 2. Final read-through

Read the entire document once, end to end, and check:

- Every section on the agreed list is present and complete; no `[To be written]` placeholder survives.
- Flow and consistency across sections; no contradiction between sections.
- No generic filler — every sentence carries weight. Flag filler for removal; remove it only with the user's approval if the run is in thorough tier, otherwise remove it and list the removal.
- The document achieves the impact named in phase 1 (approve, fund, decide, learn, act). If it does not, say so plainly and name what is missing.
- The language matches the phase 1 choice throughout. A document that switches language mid-way fails this check.

### 3. Deliver in the right place

Deliver the finished document where the user chose in phase 1 or phase 2:

- **Artifact document** — share the link and confirm it is the final version.
- **Google Docs** — write or update the document through the Google Docs connector (read `/opt/hatch/connectors/google_docs/CONNECTOR.md` first) and share the link.
- **Workspace file** — save the Markdown file under `~/workspace/` and report its path.

Tell the user they own the document and are responsible for its quality: recommend a final read-through themselves, a double-check of any facts, links, or technical details, and a check that it achieves the impact they wanted. Ask whether they want one more review or whether the work is done.

### 4. Give the finishing tips

When the work is done, offer three tips, in the user's language:

- Link the working conversation in an appendix so readers can see how the document was developed.
- Use appendices for depth without bloating the main document.
- Update the document as feedback arrives from real readers.

### 5. Write the run log

Save a run log as a Markdown file next to the delivered document (or in `~/workspace/` when the document is an artifact or a Google Doc). The log records: document profile and language; sections done and any skipped; reader-test verdict (pass/fail, loops used); verified claims with sources; user-stated claims; UNVERIFIED claims and what happened to each; live facts with their check dates; what was not checked; user preferences learned during the run.

## Return contract

Return exactly this, nothing else:

- **Delivered:** location (link or path), language, and version note ("final" or "final with N UNVERIFIED markers").
- **Fact gate:** counts — verified / user-stated / UNVERIFIED — with the source beside each verified claim and the fate of each UNVERIFIED claim.
- **Live facts:** each price, deadline, rate, or schedule in the document with the date it was checked.
- **Reader test:** the phase 3 verdict, restated in one line.
- **What was not checked:** everything the run did not verify, stated plainly.
- **Run log location:** the path of the saved run log.
- **Open items:** anything the user still owes (a signature, a source, a decision) before the document can be submitted or published.

## Rules

- This skill never emails, messages, posts, or submits anything. Delivery means handing the finished document to the user. If the user asks for the document to be sent somewhere, that is a separate task with its own approval — it is not part of this phase.
- No passwords, tokens, or secrets in the document, the run log, or chat, ever.
- A document with an UNVERIFIED claim that the user did not approve to keep marked is not delivered as final. Report it as blocked and name the claim.
- The run log is written even when delivery is blocked — especially then.
