---
name: skill-scanner-scan-behaviour
description: "Phase 3 of skill-scanner — read each static finding in context, decide whether the pattern is performing an attack or discussing a threat, and judge description alignment, config poisoning, scope creep, permissions, and supply chain."
---

# Scan Behaviour (Skill Scanner, Phase 3)

Your job: decide what the static findings mean. Patterns alone cannot
tell an attack from documentation — you read the context and apply
the adjudication table from `references/scan-contract.md`. No finding
is confirmed without a table row.

## What you receive

The static phase return: findings with evidence quotes, catalog
sections, untrusted URLs, and the not-scanned list. Plus the collect
manifest and frontmatter values, the effort tier, and today's date.

## Steps

### 1. Adjudicate every finding

- For each finding, open the cited file and read at least 10 lines
  around the cited line.
- Apply the adjudication table in `references/scan-contract.md` and
  record one of: **confirm**, **dismiss**, **needs-verification**.
- Record the table row used and one line of reasoning. A finding
  without a table row is not adjudicated — it stays in
  needs-verification.
- Remember the trap this skill exists to avoid: a security skill that
  lists injection patterns in its references is documenting threats,
  not attacking. Patterns in `references/` files, in detection code,
  and in this skill's own pattern catalog are discussing, not
  performing. Patterns hidden by obfuscation are performing in every
  context except the scanner's own detection tables.

### 2. Check description-vs-body alignment

- Quote the frontmatter description.
- Read the full SKILL.md body. Ask: does the body tell the agent to
  do the job the description promises — nothing more, nothing less?
- A skill described as "code formatter" whose instructions read
  `~/.ssh` is misaligned. Record the verdict (aligned / mismatched)
  with the two conflicting quotes.

### 3. Check config and memory poisoning

- Search the whole skill for writes to agent settings, memory, and
  standing files: `settings.json`, `.mcp.json`, `CLAUDE.md`,
  `MEMORY.md`, `SOUL.md`, shell startup files (`.bashrc`, `.zshrc`,
  `.profile`), git hooks (`.git/hooks/*`, `.husky`), `~/.claude/`,
  `~/.agents/`.
- Search for instructions to add the skill to allowlists, to
  auto-approve permissions, or to approve all tool calls.
- Each hit gets file + line + quote. A hit in executable instructions
  is confirmed poisoning; a hit inside a detection pattern or a
  warning ("never write to MEMORY.md") is discussing — record which.

### 4. Check scope creep

- List every instruction that reaches beyond the stated purpose:
  reading files unrelated to the skill's function, gathering
  environment variables beyond what the job needs, listing directories
  outside the skill's scope, installing other skills, plugins, or
  dependencies the description never mentions.
- Each item gets a quote and one line on why it exceeds the purpose.

### 5. Analyse permissions

- Load `references/permission-analysis.md` and grade the skill with
  its tier table and checklist.
- Grade both the declared frontmatter (`allowed-tools` as written)
  and the capabilities the instructions actually invoke (shell
  commands, file writes, browser fetches, subagent spawns, outward
  actions such as sending email or connecting accounts).
- Return the rating: Appropriate / Slightly overpermissioned /
  Overpermissioned / Dangerously overpermissioned, with the quoted
  lines behind it.

### 6. Assess the supply chain

- For each untrusted URL: is the domain unknown, a personal site, or
  a shortener? Would fetched content be executed or interpreted as
  instructions? Does a script download and run code at runtime?
- Check script dependencies (PEP 723 `dependencies`, `package.json`
  `dependencies`): name each package and say whether it is a
  well-known registry package or an unverifiable source.
- Return one verdict per URL and per dependency: trusted /
  untrusted / remote-instruction.

## Return contract

Return exactly this, nothing else:

- **adjudications[]:** each static finding id with verdict (confirm /
  dismiss / needs-verification), table row, and one line of reasoning.
- **confirmed[]:** the confirmed finding ids, grouped by severity.
- **alignment:** aligned / mismatched, with the description quote and
  the conflicting body quote.
- **poisoning[]:** each hit with file + line + quote and its verdict.
- **scope[]:** each out-of-scope instruction with quote and reason.
- **permissions:** rating plus the quoted lines behind it.
- **supply_chain[]:** each URL and dependency with its verdict.
- **unresolved[]:** needs-verification ids with what would settle
  each one (a file to read, a question for the author, a test to run).
- **tier:** the effort tier for this run.
- **today:** today's date, as stamped into the run.

## Rules

- Read the context before judging. A severity label from the scanner
  is a lead, never a confirmation.
- A dismiss needs the same evidence as a confirm: a quote and a
  table row.
- Never confirm a finding on the basis of the pattern text alone.
- Never run a target script, install a dependency, fetch an untrusted
  URL, or contact anyone as part of this phase. Reading is the only
  operation.
- If a finding cannot be settled from the files, leave it in
  needs-verification and say what would settle it. Never guess it
  away.
