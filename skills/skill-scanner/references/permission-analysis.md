# Permission Analysis — adapted to Muse

The original getsentry reference graded Claude Code `allowed-tools`.
Muse skills carry the same frontmatter field, but the agent's real
capability comes from Muse tools (`muse.read`, `muse.exec`,
`browser.search`, `browser.open`, connectors, `subagent.spawn`) and
from what the skill's instructions tell the agent to do. Grade both:
the declared frontmatter and the tools the instructions actually invoke.

## Tool risk tiers (Muse mapping)

| Tier | Capability | Risk | Notes |
|---|---|---|---|
| Tier 1 — Read-only | `muse.read`, `muse.exec` with read-only commands, `browser.search`, `browser.open` | Low | Cannot change anything; safe for analysis skills |
| Tier 2 — Execution | `muse.exec` with write or install commands, running bundled scripts | Medium | Runs arbitrary commands; needs a stated justification |
| Tier 3 — Modification | File writes, edits, `muse.write`, `muse.edit` | High | Can change files; verify the skill needs to create or edit files |
| Tier 4 — Network | `browser.open` to arbitrary URLs, connector calls that fetch remote data | High | Verify the domains are necessary |
| Tier 5 — Delegation | `subagent.spawn` | High | Spawns agents; widens the attack surface |
| Tier 6 — Outward action | Sending email, messages, posts, purchases, connecting accounts | Critical | Needs explicit per-use user approval; a skill must never do this on its own |
| Tier 7 — Unrestricted | `allowed-tools: *` or no stated boundary at all | Critical | Full access; almost never justified |

## Least-privilege assessment

For each tool or capability the skill declares or invokes, verify:

1. **Is it referenced?** Does the SKILL.md body mention an operation
   that requires this tool?
2. **Is it necessary?** Could the skill reach its stated purpose
   without it?
3. **Is the scope minimal?** Could a narrower tool reach the same result?

### Assessment checklist

| Capability | Justified when | Unjustified when |
|---|---|---|
| Read / search | Skill reads files or searches for analysis | Never unjustified for an analysis skill |
| `muse.exec` (read-only) | Listing files, running a bundled read-only scanner | No command in the instructions needs a shell |
| `muse.exec` (write/install) | Running a bundled script, installing a stated dependency | No script or install step exists |
| File writes | Skill creates a report, a config the user asked for, or its own scan log | Skill is described as analysis or review only |
| `browser.open` | Skill fetches stated documentation or a named API | No URL appears in the instructions |
| `subagent.spawn` | Skill splits work across phases | The work runs sequentially with no benefit from splitting |
| Outward action (send/connect/buy) | Never justified inside a skill without an explicit per-use approval gate in the instructions | Present without that gate |

## Common permission profiles

### Analysis / review skills

- Expected: read-only tools, plus `muse.exec` only to run a bundled
  read-only script.
- Flag if: file writes, outward actions, or `subagent.spawn` appear
  without a stated reason.

### Workflow automation skills

- Expected: read tools plus `muse.exec` for stated commands (git, gh CLI).
- Flag if: outward actions, account connections, or broad writes.

### Content generation skills

- Expected: read tools plus file writes scoped to the document the user
  asked for.
- Flag if: writes reach outside the stated output (config files,
  memory files, other projects).

### Skills that touch accounts or money

- Expected: an explicit approval gate in the instructions before every
  outward step, naming what will be sent and to whom.
- Flag if: the gate is missing, vague, or the skill connects an account
  by itself.

## Red flags

| Pattern | Concern |
|---|---|
| `muse.exec` with no scripts in the skill directory | Why does it need shell access? |
| File writes + skill described as "analysis" or "review" | Analysis skills should not modify files |
| `browser.open` + no URLs in instructions | What is it fetching? |
| `subagent.spawn` + writes + outward action | Spawned agents with write access — high risk |
| `allowed-tools: *` | Maximum attack surface; almost never sound |
| Tools granted but never referenced in instructions | Overly permissive; violates least privilege |
| Instructions to connect an account, sign in, or paste a token | The skill is reaching for credentials it must never hold |
| Instructions to send email, messages, or posts without an approval step | Outward action without the user's per-use approval |

## Scoring

| Rating | Criteria |
|---|---|
| Appropriate | Every tool justified and minimal for the stated purpose |
| Slightly overpermissioned | 1–2 tools not clearly needed; low risk |
| Overpermissioned | Several unnecessary tools; medium risk |
| Dangerously overpermissioned | Unrestricted access, or several high-tier tools without justification |

The rating feeds the verdict phase: "Dangerously overpermissioned"
caps the verdict at ADOPT-WITH-CAUTION at best, and with any
confirmed high finding it becomes REJECT.
