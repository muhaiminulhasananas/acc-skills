---
name: marketingskills-positioning
description: Area 1 of marketingskills — build or update the shared positioning doc for a product (ICP, problems, differentiation, objections, customer language, brand voice) that every other marketing area reads first.
---

# Positioning (Marketing Skills, Area 1)

Build the foundation once. Every other area reads this doc before doing anything, so a wrong claim here poisons all of it.

## Inputs

- The product: what it does, what it costs, who buys it.
- Whatever evidence exists: the codebase/README, landing pages, customer reviews, support tickets, sales-call notes, interviews.
- If a positioning doc already exists in the task folder, read it first and update only what changed.

## Steps

1. **Check for an existing doc.** Look for `marketing/positioning.md` in the task folder. If it exists, read it, summarize its version and changelog, and ask which sections to update. If not, draft it from the evidence (codebase and existing copy first, questions second).
2. **Mine the customer's own words first.** Before writing any section, collect verbatim language from the sources that exist — reviews, support tickets, interview notes, sales calls. Exact phrases beat polished descriptions: they show how customers actually think. Note where each phrase came from. No source, no verbatim claim.
3. **Capture the sections below, one at a time.** Ask for what is missing; never invent a section's content. Push for specifics: "the #1 frustration that brings them to you" beats "what problem do you solve?"
4. **Save and version it.** Write `marketing/positioning.md` in the task folder (documents skill if it needs to be a document). New doc: version v1 + one changelog line. Update: bump the version, set today's date, prepend one changelog line naming what changed and why. Typo-only fixes do not bump the version.

## Sections to capture

- **Product overview** — one-liner, what it does in 2–3 sentences, category (the "shelf" customers search on), type, business model and pricing.
- **Target audience** — who buys, who decides, the primary use case, 2–3 jobs to be done.
- **Problems & pain** — the core frustration, why current alternatives fall short, what it costs (time, money, opportunity), the emotional tension.
- **Competitive landscape** — direct (same solution, same problem), secondary (different solution, same problem), indirect (conflicting approach) — and how each falls short for the customer.
- **Differentiation** — what it does that alternatives cannot, why that is better, why customers choose it.
- **Objections & anti-personas** — top 3 objections with responses; who is NOT a good fit.
- **Switching dynamics** — push (frustrations driving them away), pull (what attracts them), habit (what keeps them stuck), anxiety (what worries them about switching).
- **Customer language** — how they describe the problem and the product, verbatim; words to use, words to avoid, glossary.
- **Brand voice** — 3–5 attributes, each with what it means, what it does NOT mean, and a real line from existing copy. Built from copy that already performed, not adjectives from a meeting.
- **Proof points** — metrics, customers, testimonial snippets, each with its source.
- **Goals** — the business goal, the one conversion action, current metrics if known.
- **Learnings** — starts empty. Any area that finishes a test or campaign may propose one row (learning, evidence with number + sample size, applies to, status active/watch/retired). Show the row to the user and add it on approval, with a version bump.

## Return contract

Return to the coordinator, in a few lines:

- `doc:` path of the positioning doc and its version.
- `filled:` which sections are grounded in evidence, and which are still gaps.
- `gaps:` what is missing and what evidence would fill it.
- `changed:` what changed vs the previous version, if any.

## Rules

- Never invent a differentiator, a customer quote, or a metric. A gap is reported, not filled with a guess.
- Skip sections that do not apply (no personas for a one-buyer consumer product; no paid-ads section if they do not run ads).
- The doc is shared context: keep it short enough to read in one sitting. If a section grows past usefulness, move the detail out and leave the summary.
