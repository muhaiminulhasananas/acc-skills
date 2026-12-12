# Spec Validation, Build Contract, and Schedule A

## What this generator is, and is not

One master template, one small JSON spec per counterparty, one draft
build step. It fits framework agreements (NDA, referral/sourcing
fee, non-circumvention, master services) issued to many
counterparties on the same terms with a few party-specific fields,
where deals are added over time and re-papering each one is the
bottleneck, documents must be reproducible from tracked source and
diffable with no hand edits, and signature fields are placed by
automation needing a stable page layout.

The generator **always labels output DRAFT**, including documents
built from a completed template. A successful conversion proves
artifact generation — not legal completeness, authority to contract,
or readiness to send or sign. There is no execution-copy mode. The
example template deliberately contains unresolved bracketed drafting
directives; filling `{{PLACEHOLDER}}` tokens does not complete those
legal provisions. Before preparing an execution document, obtain
separate review of the completed clauses, party details, authorized
signer, commercial terms, and exact document version, and preserve
the draft and the reviewed execution copy as distinct records. Even
a successful DOCX conversion does not authorize an upload, send, or
signature (see the esign-field-placement approval workflow).

## Template placeholders

Every party-specific value is a placeholder; everything else is
fixed, counsel-approved text. Replace the skeleton's generic
sentences with your own approved clauses.

| Placeholder | Source |
|---|---|
| `{{DATE}}` | `spec.date`, default today |
| `{{CP_SHORT}}` | `spec.short` |
| `{{CP_LEGAL}}`, `{{CP_JURIS}}`, `{{CP_ADDR}}` | spec fields, or a blank line when the counterparty completes them at signing |
| `{{ROLE_CLAUSE}}`, `{{FEE_TITLE}}`, `{{FEE_CLAUSE}}` | selected by `spec.role` from the role table |
| `{{SCHEDULE_ROWS}}` | `spec.schedule`, or one "no entries at signing" row |
| `{{SUPPLEMENT_CLAUSE}}` | `spec.supplement`, rendered with a trailing separator or empty |
| `{{CP_SIGBLOCK}}`, `{{CP_SIGNER}}`, `{{CP_TITLE}}`, `{{CP_EMAIL}}` | signature-block fields, blanks when unknown |

An unfilled placeholder after substitution is a build failure, never
a document with `{{...}}` left in it. Role clauses may themselves
reference `{{CP_SHORT}}`; substitution must resolve those too, and
the leftover check runs last, over the fully rendered text.

## Spec format

```json
{
  "file": "AcmeSupplier",
  "short": "Acme",
  "role": "supplier",
  "date": "September 2, 2026",
  "legal": "Acme Compute Ltd",
  "juris": "England and Wales company",
  "addr": "1 Example Street, London",
  "signer": "A. Person",
  "title": "Director",
  "email": "signer@example.com",
  "schedule": [["1", "2026-08-20", "Lot A (16 nodes)", "introducer", "12 months", "standard"]],
  "supplement": "the Data Processing Addendum dated 2026-09-01"
}
```

Only `file`, `short`, and `role` are required for a draft. Missing
signature/party fields render as blank lines for review and
completion — that is also how "counterparty fills its own details at
signing" is expressed: omit `legal`, `juris`, `addr`, `signer`,
`title`, `email`. A separately reviewed execution workflow decides
which details may be completed by the counterparty and verifies the
actual fields; the generator creates and approves no e-sign envelope.

### `file` validation

`file` must be a nonempty portable filename (`AcmeSupplier`,
`Acme Supplier`) without directory components. Reject either path
separator, drive/UNC syntax, control characters, Windows-reserved
punctuation or device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`…),
and trailing dots or spaces. Invalid names are rejected **without
sanitizing or renaming them**, before creating output or invoking
any converter — silent renaming produces a document whose filename
nobody chose, filed where nobody looks.

### Schedule validation

Omit `schedule` or use `[]` for the "no entries at signing"
placeholder row. A supplied schedule must otherwise be a dense array
of six-cell arrays in this order: number, date, protected
counterparty or lot, role, terms, fee. Each cell must be a valid
Unicode string or a finite number; empty strings are allowed for
intentional blanks. Nulls, booleans, objects, nested cell arrays,
missing cells, holes in the array, and non-finite numbers are
rejected with a row/cell index **before any artifact write or
converter activity**. Unpaired UTF-16 surrogates are rejected rather
than replaced during UTF-8 output; valid supplementary characters
(emoji etc.) remain supported. Malformed input is never silently
replaced with an empty schedule — an empty Schedule A and a broken
Schedule A are legally different documents.

Cells are plain text, not Markdown or HTML. The builder encodes
syntax characters so literal pipes, backslashes, backticks, and
markup stay inside their original fields. Each CRLF, bare CR, or LF
becomes a space; text around line breaks is retained; other
whitespace and literal punctuation are preserved. The source spec is
not modified. Note the asymmetry: ordinary template substitutions
outside Schedule A are markup-capable, not a sanitizer for untrusted
documents — use operator-reviewed templates and specs only.

## Role table

`spec.role` selects three strings: the standing-arrangement clause,
the fee section title, and the fee clause opener. Unknown roles are
rejected at build time.

| Role | Who pays | Clause shape |
|---|---|---|
| buyer | Counterparty pays on transactions with introduced parties | Counterparty appoints us, non-exclusively, to source and introduce |
| supplier | Counterparty pays on transactions with introduced parties; where we buy as principal we contract on the schedule terms | Counterparty offers capacity to us and to buyers we introduce |
| mutual | Whoever closes with the other's introduction pays | Each party may introduce; the closing party pays |

The role wording in any bundled example is illustrative placeholder
text. The fee schedule, payment timing, and reporting duties are
counsel-approved content that belongs in the template, not invented
by the generator or the agent operating it.

## Build contract

```sh
node scripts/build-agreement.js <template.md> <spec.json> <out_dir>
node scripts/build-agreement.js <template.md> <spec.json> <out_dir> --markdown-only
```

- Writes `out/<file> MASTER.md` with the mandatory DRAFT notice.
- By default (or `--require-docx`) it requires installed pandoc to
  produce a nonempty regular `.docx`; missing pandoc, failed
  conversion, or missing/empty output exits 1. Each pandoc probe or
  conversion is bounded to ten seconds, with a bounded output buffer.
- `--markdown-only` is the explicit escape: it never probes or
  invokes pandoc, reports `docxSkipped: true`, and provides no DOCX
  for an e-sign workflow. Library callers pass `{ markdownOnly: true }`;
  `{ pandoc: false }` alone fails the DOCX requirement — opting out
  of the artifact must be a deliberate, visible choice.
- Unknown, duplicate, or conflicting flags exit 2 (usage error),
  distinct from exit 1 (build failure) so automation can tell "fix
  your command" from "fix your inputs".
- The result always reports `documentStatus: 'draft'` and absolute
  artifact paths.
- Existing generated DOCX is removed when rebuilding its Markdown,
  and failed conversion leaves no partial DOCX, so an earlier
  artifact cannot masquerade as current output.
- Both destinations must be direct children of the resolved output
  directory. An existing symlink at either destination — including a
  dangling link — is rejected before either artifact is written,
  even with DOCX disabled. Ordinary regular files can be rebuilt.
  These checks do not isolate against concurrent hostile filesystem
  changes; use an output directory you control.
- Keep both generated files out of version control; template and
  specs are the source. Diff the generated Markdown on rebuild to
  see exactly what a spec change did.
- Pandoc can read referenced local or remote resources; the
  generator does not sandbox the converter's filesystem or network
  access. Review template references and run conversion in an
  appropriately restricted environment. Focused tests with a
  synthetic converter certify neither real DOCX layout nor isolation.

## Template anatomy (what each section must decide)

1. **Definitions** — Transaction (covered dealings, renewals,
   replacements), Contract Value (the fee base), Protected
   Counterparty (party/lot first identified in writing by Schedule A
   notice, with affiliates/nominees), Schedule A notice (dated,
   approved, counterparty-specific, delivered through the authorized
   channel, no internal detail; takes effect on notice date unless
   objection within the stated window with dated evidence of a
   substantive pre-existing relationship), Protection Period per entry.
2. **Standing arrangement** — the role clause, plus
   independent-introducer language: no authority to bind, not a party
   to the Transaction unless an entry says otherwise, direct contact
   permitted provided economics are preserved.
3. **Fee** — fee clause opener, standard fee schedule, the limit on
   varying the fee by notice (only as expressly authorized;
   otherwise signed amendment first), payment timing relative to
   funds received, reporting documents and cadence.
4. **Non-circumvention, both directions** — limited to counterparties
   first introduced by the other party, with carve-outs for
   pre-existing and independently sourced relationships.
5. **Mutual non-disclosure** — confidential information definition,
   exclusions, permitted and compelled disclosure, return/destruction,
   no publicity, survival.
6. **No commitment; term** — no obligation to transact; term and
   renewal; survival of protection periods and confidentiality.
7. **General** — liability cap and carve-outs, injunctive relief,
   governing law and forum, assignment, notices to signature-page
   emails, entire agreement, supplement clause, amendment only in
   signed writing except Schedule A entries expressly authorized by
   notice, electronic signatures and counterparts.
8. **Schedule A (rolling)** — six-column table; only entries within
   express notice authority are added by notice.
9. **Signatures** — our block then counterparty block, each By /
   Name / Title / Email / Date, starting on a fresh page.

Bracketed directives in every section are decisions for counsel.
Shipping a draft with brackets resolved by an agent's guesswork is
the failure this whole workflow exists to prevent.

## Signature page geometry

The template ends the body with an OpenXML page break so the
signature block requests a fresh page in a compatible DOCX renderer:

````markdown
```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```
````

Block structure is consistent, but pagination changes with text,
fonts, renderer, and format. Inspect the actual reviewed document
and its page geometry before placing e-sign fields; a field placed
from assumed pagination lands on the wrong page silently.

## Schedule A append workflow

Authority first: an executed agreement *may* permit designated
opportunities to be added by notice. That authority must be
established from the executed text before this workflow runs; a
notice cannot create its own exception.

1. Review opportunity economics and negotiation strategy in an
   **internal** negotiation/approval channel; obtain commitment
   approval before sending contractual content. A shared counterparty
   channel is not an internal channel.
2. Confirm the proposed entry, role, terms, fee, and effective date
   fall within the agreement's express Schedule A notice authority.
   Changes to standing terms, or variations outside that authority,
   require the amendment procedure.
3. Draft an approved, counterparty-specific dated notice for the
   recipient and channel the executed agreement authorizes. Include
   the protected counterparty/lot, authorized role, commercial
   terms, and applicable fee. Exclude internal margins, negotiation
   strategy, other parties' economics, system traces, raw errors,
   and internal filing notices.
4. File the exact notice for operator approval before sending (see
   operator-approval-loop). Preserve silence in the counterparty
   channel while approval or participation authority is absent.
   Approval is distinct from evidence that an authorized sender
   actually delivered the notice.
5. Record authorized delivery evidence, effective date, and any
   objection under the executed agreement's actual requirements —
   example periods are not defaults. Keep the executed document
   immutable; update the tracked schedule record and rebuild a draft
   consolidated view for internal review, referencing the executed
   version and approved notice. The rebuild replaces neither the
   signed agreement nor proves legal effect.

Illustrative notice (terms/dates only when the executed agreement
authorizes them and the operator approves this exact text):

```text
Schedule A notice, 2026-09-02
Agreement: Master Agreement dated 2026-08-14 between Us and Acme
Entry 2: Lot B, 8 nodes, region EU-West
Role: introducer
Terms: 6 month term, start no later than 2026-10-01
Fee: standard
This entry takes effect today unless you object within ten business
days with dated written evidence of a prior relationship.
```

Then add the entry to the spec's `schedule`, rebuild, diff the draft
Markdown, and attach the consolidated draft to the internal record
alongside the unchanged executed document and notice evidence.

## Verification gate

- Build succeeds with no leftover placeholders; output labelled DRAFT;
  `documentStatus` reported as draft.
- Invalid `file`, role, or schedule rejected before any artifact write.
- DOCX present and nonempty, or `--markdown-only` chosen explicitly.
- No bracketed directive silently resolved; lawyer-review gate passed
  before anything is sent or signed.
- Schedule A notices only within executed authority, approved, and
  evidenced.
