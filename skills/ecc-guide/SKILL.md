---
name: ecc-guide
description: Answer questions about a shared agent skill library from its live contents — find the right skill/command/agent/hook for a task, explain install profiles and onboarding, and troubleshoot setup — by inspecting the repository instead of relying on memory. Use when a user asks what the library includes, which piece fits their task, or how to install/reset it.
---

# Skill Library Guide

Libraries like this change weekly; memorised catalogs go stale and hallucinated skill names waste everyone's time. Answer from the repository as it exists now.

## Core principle

Inspect before answering. With the library checkout available, use the smallest reads that settle the question:

```bash
find skills -maxdepth 2 -name SKILL.md | sort        # what skills exist
rg -n "<topic>" skills commands agents docs          # find by intent
ls commands agents rules hooks 2>/dev/null           # other surfaces
```

Read the candidate skill's frontmatter/description to confirm fit before recommending it. If no checkout is available, say so and answer only at the level you can support — never invent component names, counts, or install commands.

## Repository map (typical layout — verify locally)

- `README.md` — install paths, reset/uninstall, FAQs
- `skills/*/SKILL.md` — reusable workflows (primary surface)
- `commands/` — slash-command shims, often compatibility layers over skills
- `agents/` — delegated subagent role prompts
- `hooks/` — event hooks and safety gates; read before enabling
- `rules/` — language/harness conventions
- `manifests/` or install scripts — profiles, selective install, targets
- `docs/` — harness guides, architecture, contribution process

## Answering well

Lead with the recommendation, then why, then the exact file/command, then one next step. Don't dump the whole catalog when one skill fits. Prefer skills over command shims when both exist; mention agents when delegation genuinely helps; warn before stacking duplicate install methods (plugin + manual copy) since duplicates cause confusing double behaviour.

## Common tasks

- **"What should I use for X?"** Search by intent terms, read top candidates' descriptions, recommend one primary + at most one alternative, with the trade-off.
- **New user onboarding.** Offer a short menu (install, pick skills for a project, skills vs commands vs agents, hooks/safety, find a workflow) and follow their choice instead of lecturing through all of it.
- **Install guidance.** Use the library's managed installer/profiles with a dry-run first; show what would change and get approval before applying. Selective install beats installing everything.
- **Project onboarding.** Detect the stack from project files, propose a minimal skill set for it, inspect existing agent config, ask before writing anything.
- **Troubleshooting.** Establish harness + install method first, then inspect the relevant config directories, hook definitions, and install-state files. Suggest the repo's own audit/test commands where they exist.

## Output shapes

```text
Use <skill>. It fits because <reason>.
Canonical file: <path>   Verify: <command>   Next: <one action>
```

```text
Best matches:
- <path>: <why>
Recommendation: <which first, and why>
```

## Pitfalls

Recommending from memory without checking existence · catalog dumps · retired shims over current skills · manual copy instructions where a managed installer exists · applying install changes without a dry-run/approval.
