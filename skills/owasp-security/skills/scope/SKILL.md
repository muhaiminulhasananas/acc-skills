---
name: scope
description: "Phase 1 of owasp-security — confirm the review target is the user's own code, map entry points and trust boundaries, pick the effort tier, load the matching references, and set the file budget and report path."
---

# Scope (OWASP Security, Phase 1)

Confirm WHAT gets reviewed and WHERE the attacker can enter — before any
code is judged.

## Inputs

- The target: project paths, repo, or pasted code, from the task brief.
- Today's date, the tier hint (if the user named one), and the language the user used.

## Steps

1. **Confirm ownership — hard gate.** The target must be the user's own code or
   config: his workspace files, his ShopExample project, his ExampleApp
   repo, or code he pasted. If the target is a third party's site, service,
   API, or codebase, STOP: refuse the scan, explain the boundary in one
   sentence, and offer the code-review alternative (review code he owns
   that talks to that service). Record the ownership evidence (workspace
   path, repo name, or "pasted by the user").
2. **Pick the tier.** Quick: one file, one flow, or one question. Standard:
   a project, a feature, or a PR-sized change (the default). Deep: auth,
   payments, blocker/PIN, or anything touching money or other people's
   data. State the tier and the reason in one line.
3. **Map entry points and trust boundaries.** List where attacker-controlled
   data enters: routes and handlers, headers and cookies, uploads, webhooks,
   queue consumers, CLI arguments, third-party API responses, and anything
   an LLM reads or returns. Note where authentication and authorization are
   enforced — it is often centralized in middleware rather than per route.
   Note the trust boundaries the data crosses (unauthenticated → authenticated
   → admin; user tenant → another tenant; client → server; model output → sink).
4. **List the files in scope.** Use `muse.exec` to list project files
   (`find`, `git ls-files`, or the repo tree). Count them. If the count
   exceeds `MAX_FILES_PER_RUN` (100), order the list security-first —
   auth, payments, data access, config, then the rest — and name the files
   that fall outside the budget as not reviewed.
5. **Load the matching references.** Read only what the code needs:
   - `references/review-checklist.md` — always, for the sweep phase.
   - `references/owasp-top10-2025.md` — always, for the category detail.
   - `references/languages.md` — the sections matching the project's languages.
   - `references/config-and-supply-chain.md` — only when config, Dockerfiles,
     IaC, dependencies, or CI changed.
   - `references/asvs-llm-agentic.md` — only when the code calls a model,
     runs an agent, or needs an ASVS requirement ID.
   Record which files were loaded and which were skipped, with the reason.
6. **Set the report path.** Standard/deep tier:
   `~/workspace/owasp-security/<slug>_report.md`, where `<slug>` names the
   target (for example `shop-example`, `example-app`). Quick tier: report
   path is "in chat" — no file.
7. **Check memory.** Run `muse.memory_search` for whether this code, or a
   finding like it, was already reviewed for the user. If a past review exists,
   note its date and findings so the sweep does not re-report unchanged
   accepted risks.

## Rules

- Never start the sweep before ownership is confirmed. A refused scope is
  a completed phase, not a failure — return it as such.
- Never load every reference file. Each loaded file must match code in scope.
- Never guess a file count. Count the files with a command and report the number.

## Return contract

Return exactly this, nothing else:

- `ownership:` confirmed (with evidence) or refused (with the reason).
- `tier:` quick / standard / deep, with the reason.
- `entry_points:` the ordered list of attacker-controlled entry points.
- `trust_boundaries:` the boundaries crossed, in order.
- `files_in_scope:` count, plus the ordered list when under 50 files; otherwise the first 50 plus the count and the ordering rule, and the files excluded by budget.
- `references_loaded:` file names, plus files skipped with reasons.
- `report_path:` the report file path, or "in chat".
- `prior_reviews:` what memory search found, or "none found".
