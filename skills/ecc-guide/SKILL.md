---
name: ecc-guide
description: Answer questions about a shared agent skill library from its live contents — find the right skill/command/agent/hook for a task, explain install profiles and onboarding, and troubleshoot setup — by inspecting the repository instead of relying on memory. Use when a user asks what the library includes, which piece fits their task, or how to install/reset it.
---

# ECC Guide — Answering From the Live Repository

Libraries like this change weekly; memorised catalogs go stale and hallucinated skill names waste everyone's time. Use this skill when a user needs help understanding, navigating, installing, or choosing parts of ECC: asking what it includes; finding a skill, command, agent, hook, rule, or install profile; needing a guided path as a newcomer; asking "how do I do X with ECC?"; choosing components for a project; wanting a lightweight explanation of how commands, skills, agents, hooks, and rules relate; or untangling install paths, duplicate installs, reset/uninstall, and selective-install options.

## Core principle: current files, not memory

ECC changes quickly, so hard-coded catalog counts, feature lists, and install instructions go stale. When the repository is available, inspect the relevant files before giving a concrete answer, using the smallest set of reads that settles the question:

```bash
node scripts/ci/catalog.js --json
find skills -maxdepth 2 -name SKILL.md | sort
find commands -maxdepth 1 -name '*.md' | sort
find agents -maxdepth 1 -name '*.md' | sort
node scripts/install-plan.js --list-profiles
node scripts/install-plan.js --list-components --json
```

Read a candidate skill's frontmatter/description to confirm fit before recommending it. If no checkout is available, say so and answer only at the level you can support — never invent component names, counts, or install commands, and never claim a component exists without checking the filesystem.

## Repository map

Verify locally; the typical layout is:

- `README.md` — install paths, uninstall/reset guidance, public positioning, FAQs
- `AGENTS.md` — contributor guidance and project structure
- `agent.yaml` — exported gitagent surface and command list
- `commands/` — maintained slash-command compatibility shims
- `skills/*/SKILL.md` — reusable workflows and domain playbooks (the primary surface)
- `agents/*.md` — delegated subagent role prompts
- `rules/` — language and harness rules
- `hooks/README.md`, `hooks/hooks.json`, `scripts/hooks/` — hook behaviour and safety gates; read before enabling
- `manifests/install-*.json` — selective-install modules, components, profiles, and target support
- `docs/` — harness guides, architecture notes, translated docs, release docs

Explaining the surfaces in one breath: skills are reusable workflows the agent loads by intent; commands are slash-invoked shims, often compatibility layers over skills; agents are delegated role prompts; hooks are event-driven automation and safety gates; rules are standing conventions per language or harness.

## Response style

Lead with the answer, then give the next action. Most users do not need a full catalog dump. Good first-response shape:

1. What to use
2. Why it fits
3. Exact file or command to inspect
4. One next command or question

Avoid: listing every skill or command by default; repeating large README sections; recommending retired command shims when a skill-first path exists; claiming a component exists without checking; replacing install guidance with manual copy commands when the managed installer supports the target.

## Common tasks

### New-user onboarding

Give a short menu and follow their choice instead of lecturing through all of it:

- Install or reset ECC
- Pick skills for a project
- Understand commands vs skills
- Inspect hooks and safety behaviour
- Run a harness audit
- Find a specific workflow

Point to `README.md` for install/reset and `/project-init` for project-specific onboarding.

### Feature discovery — "what should I use for X?"

1. Search `skills/`, `commands/`, and `agents/` by intent terms.
2. Prefer skills as the primary workflow surface.
3. Use commands only when they are a maintained compatibility shim or the user explicitly wants slash-command behaviour.
4. Mention agents when delegation is genuinely useful.
5. Recommend one primary plus at most one alternative, with the trade-off.

```bash
rg -n "<query>" skills commands agents docs
find skills -maxdepth 2 -name SKILL.md | sort
```

### Install guidance

Use managed install paths, dry-run first, and show what would change before applying. Profiles:

```bash
node scripts/install-plan.js --list-profiles
node scripts/install-plan.js --profile minimal --target claude --json
node scripts/install-apply.js --profile minimal --target claude --dry-run
```

Specific skill installs:

```bash
node scripts/install-plan.js --skills <skill-id> --target claude --json
node scripts/install-apply.js --skills <skill-id> --target claude --dry-run
```

Selective install beats installing everything. Warn users not to stack plugin installs and full manual/profile installs unless they intentionally want duplicate surfaces — duplicates cause confusing double behaviour and "which version wins" debugging. For the conversational install/reconfigure wizard itself, hand off to the `configure-ecc` skill.

### Project onboarding

Use `/project-init` when the user wants ECC configured for a target repo. Expected sequence:

1. Detect the stack from project files.
2. Resolve a dry-run install plan.
3. Inspect existing `CLAUDE.md` and settings files.
4. Ask before applying changes.
5. Keep generated guidance minimal and repo-specific.

### Troubleshooting

Ask for the target harness and install path first, then inspect:

- Plugin install metadata
- Harness config directories: `.claude/`, `.cursor/`, `.codex/`, `.gemini/`, `.opencode/`, `.codebuddy/`, `.joycode/`, or `.qwen/`
- `hooks/hooks.json`
- Install-state files
- Relevant command/skill files

For repo health, suggest:

```bash
npm run harness:audit -- --format text
npm run observability:ready
npm test
```

Duplicate-surface symptoms (a skill firing twice, an old version winning) almost always mean two install methods are stacked; inventory both before deleting anything.

## Output templates

Short recommendation:

```text
Use <skill-or-command>. It fits because <reason>.

Canonical file: <path>
Verify with: <command>
Next: <one concrete action>
```

Search results:

```text
Best matches:
- <path>: <why it matters>
- <path>: <why it matters>

Recommendation: <which one to use first and why>
```

Install plan summary:

```text
Detected: <stack evidence>
Target: <harness>
Plan: <profile/modules/skills>
Dry run: <command>
Would change: <paths>
Needs approval before apply: <yes/no>
```

## Related surfaces

- `/project-init` — stack-aware onboarding plan for a target repo
- `/harness-audit` — deterministic readiness scorecard
- `/skill-health` — skill quality review
- `/skill-create` — generate a new skill from local git history
- `/security-scan` — inspect Claude/OpenCode configuration security

Verify each still exists in the checkout before recommending it; related-surface lists rot fastest.

## Pitfalls

Recommending from memory without checking existence · catalog dumps when one skill fits · retired shims over current skills · manual copy instructions where a managed installer exists · applying install changes without dry-run and approval · quoting catalog counts that were true last month · answering install questions without establishing which harness and install path the user is on.

## Verification gate

- [ ] Every named component was seen in the live checkout (or its absence was stated)
- [ ] Answer leads with the recommendation and one next action, not a catalog
- [ ] Install advice uses managed paths with a dry-run before any apply
- [ ] Duplicate-install risk flagged where relevant
