---
name: invoice-organizer
description: "Organise messy invoices and receipts into a clean, tax-ready filing system — read every file, extract date, vendor, invoice number, amount and description, rename them consistently (YYYY-MM-DD Vendor - Invoice - Description), sort them into folders, and produce a CSV summary for the accountant. Use whenever the user asks to organise, sort, rename or file invoices, receipts or expense documents for taxes, reimbursement or bookkeeping — a messy folder, email downloads, or a multi-year archive. Do NOT use for a single invoice lookup, for tax advice or for deciding what is deductible (filing only — a tax professional decides deductibility), or for moving, renaming or deleting any financial document without showing the plan first and getting a yes."
---

# Invoice Organizer (Muse)

Turn a chaotic folder of invoices and receipts into a clean, tax-ready filing system. The original (ComposioHQ/awesome-claude-skills, invoice-organizer) is one flat skill written for Claude Code. This version splits the work into FIVE focused phases, one dedicated subagent per phase — each phase gets its own agent, its own brief, and its own checks, so nothing is rushed and no file is touched without a plan.

## When to use

- The user asks to organise, sort, rename or file invoices, receipts or expense documents — for taxes, reimbursement or bookkeeping.
- A messy folder, a pile of email downloads, or a multi-year archive.
- Setting up ongoing invoice filing.

## When NOT to use

- A single invoice lookup ("how much was the Adobe invoice?") — read that one file directly.
- Tax advice, or deciding what is deductible — this skill files documents; a tax professional decides deductibility.
- Anything that needs a file moved, renamed or deleted without showing the plan first and getting a yes.

## The workflow — one subagent per phase

Dispatch the phases IN ORDER with `subagent.spawn`. Each phase depends on the one before it, so never run them in parallel. Give each subagent its sub-skill file as the brief, plus the previous phase's output. Do the coordination yourself; do not do the phase work inline.

| Phase | Sub-skill | Agent does |
|-------|-----------|------------|
| 1. Collecting | `skills/collecting/SKILL.md` | Find every invoice/receipt file in the source folder(s). Read-only. Flags likely split-invoice parts. |
| — | **Structure choice (you, the coordinator)** | Show the user the file count + date range, then ask which folder structure they want (`muse.create_options`): By Vendor / By Category / By Year+Category (default) / By Quarter / Custom. Pass the choice to classifying. |
| 2. Extracting | `skills/extracting/SKILL.md` | Read each file; extract date, vendor, invoice number, amount, description, payment method. Groups split-invoice parts into one record. |
| 3. Classifying | `skills/classifying/SKILL.md` | Propose the folder structure and the new filename for each file; detect duplicates; build the full plan. |
| 4. Filing | `skills/filing/SKILL.md` | Execute the approved plan — copy files into place, hash-verify every copy. |
| 5. Tax summary | `skills/tax-summary/SKILL.md` | Build the CSV summary, totals by category/vendor/month, and the completion report. |

**The approval gate is between phase 3 and phase 4.** After the classifying agent returns the plan, show it to the user (proposed structure + before/after examples + file count) and wait for a yes. Only then dispatch the filing agent. If the user changes the structure, send the change back to the classifying agent first — never let the filing agent improvise.

**Needs-Review checkpoint:** after extracting, if more than ~20% of files are Needs-Review, tell the user the count and why before classifying, and ask whether to proceed or fix the unclear ones first.

**If the user only wants part of the job** (e.g. "just extract the data into a CSV"), dispatch only the phases that part needs, and say which phases were skipped.

**Ongoing use:** the user can re-run this skill monthly on new downloads — collecting finds the new files if they point it at the downloads folder, and the same structure and naming apply.

## Rules that never bend

- Show the plan and get a yes before moving, renaming or deleting ANY financial document.
- Copy by default, never move — originals stay where they were unless the user explicitly says to move them.
- Never delete a financial document permanently. If the user asks to remove originals, use `trash.put` (recoverable) and say so.
- Never invent a missing date, vendor or amount. Unknown fields stay "unknown" and the file goes to Needs-Review.
- Never convert currencies. Keep the amount and currency exactly as printed on the document; totals are per currency, never mixed.
- Split invoices (one invoice across several files) are filed together and reported as one invoice.
- Work only inside `~/workspace/` and paths the user names. Never touch files outside them.
- Deliver in the language the user is writing in. File and folder names stay in the document's own language; the summary speaks the user's language.
- This skill files documents. It does not give tax advice and does not decide what is deductible.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, in order, with the sub-skill file as its brief.
- `muse.create_options` — the structure choice after collecting (By Vendor / By Category / By Year+Category / By Quarter / Custom).
- `muse.read` — read PDFs and receipt images (text extraction).
- `muse.exec` — list files (`find`), hash duplicates and verify copies (`sha256sum`), create folders (`mkdir -p`), copy files (`cp`).
- Google Drive connector (`/opt/hatch/connectors/google_drive/CONNECTOR.md`) — when the invoices live in Drive; list with `drive files list`, download stored files with `files get --alt media`.
- `trash.put` — the only way to remove a file, and only when the user asked for it.
- Documents skill — when the user wants the summary as an `.xlsx` instead of (or as well as) a CSV.
