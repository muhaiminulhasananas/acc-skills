---
name: hermes-imports
description: Turn a private, local operator workflow (Hermes or similar) into a sanitized, shareable skill or handoff document without leaking paths, credentials, account names, or personal data. Use when a repeated local workflow is ready for public or team reuse.
---

# Importing Local Workflows Safely

A workflow that runs on one person's machine accumulates private context:
absolute paths, account names, client details, tokens in examples, data
from real inboxes. Publishing it as-is leaks that context. This skill
converts the *pattern* into a reusable artifact while leaving the private
state behind.

## Decide whether it should be imported at all

Import when the workflow has repeated enough to be stable, the value is in
the procedure rather than the private data, and a stranger could run it
with their own inputs. Keep it local when it only makes sense with your
specific accounts, datasets, or relationships — a sanitized version would
be either useless or still revealing. Saying "this stays local" is a
valid outcome.

## Conversion workflow

1. **Extract the loop.** Write the workflow as inputs → steps → outputs,
   ignoring the specific files and accounts it currently touches. If a step
   cannot be described without private detail, generalize it ("review the
   week's metrics") or cut it.
2. **Replace specifics with roles and placeholders.** Absolute paths become
   repo-relative paths or `<workspace>/...`; account and client names
   become role labels (`operator`, `workspace owner`, `the client`);
   real examples become invented ones with the same shape.
3. **Describe credentials by provider only.** "Requires a GitHub token
   with repo scope, supplied via environment variable" — never a value,
   a partial value, or a screenshot of a settings page.
4. **Define the public contract.** When to use it, required inputs,
   expected outputs, and what the operator must supply themselves.
5. **Scan before sharing** (checklist below), then have the diff reviewed
   as if by a stranger: what could they learn about the original operator?

## Sanitization checklist

Search the draft — mechanically where possible — for:

- Absolute home paths (`/Users/...`, `/home/...`, `C:\Users\...`) and
  tool-specific private directories
- API keys, tokens, cookies, OAuth files, bearer headers, connection strings
- Email addresses, phone numbers, personal handles not already public
- Client, family, or account names; revenue, health, or CRM details
- Raw logs or tool output pasted from private systems
- Screenshots, which leak through filenames, notifications, and EXIF data
- "Harmless" specifics: exact dates, amounts, or project codenames that
  identify the source context

Run a secret scanner over the result and also read it once with fresh
eyes — scanners miss prose, and prose is where context leaks.

## Before / after

Local version:

```text
Read the launch notes in my workspace and draft the announcement
using last week's numbers from the dashboard.
```

Shareable version:

```text
Inputs: release notes under docs/releases/<version>/, a metrics summary
the operator provides.
Output: one announcement draft, one changelog entry, and a list of
missing assets. Do not invent metrics; flag any figure not supplied.
```

The second version is *better*, not just safer: explicit inputs, explicit
outputs, and an honesty rule the original left implicit.

## Output contract for an import

Report: proposed skill/artifact name, sanitized workflow summary, public
inputs required, private material removed (by category, not by quoting
it), remaining risks, and the files to create or update. If removal
gutted the workflow, recommend keeping it local instead.

## Verification gate

- [ ] No absolute paths, credentials, or personal identifiers remain
- [ ] Examples are invented and labeled as examples
- [ ] A stranger could run the workflow with their own inputs
- [ ] Secret scan clean and a human read-through done
- [ ] Removed material described by category only — never quoted in the report

## Pitfalls

- Renaming the client but keeping their exact figures and dates.
- Sanitizing the document but not the commit history, filenames, or images.
- Over-generalizing until the workflow is vacuous ("do the task well").
  Keep the operational detail; remove only the private detail.
- Assuming "internal team" sharing needs no sanitization — internal docs
  get forwarded, and access scopes change.
