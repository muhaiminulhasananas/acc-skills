---
name: context-budget
description: Answer "how much context is left?" from the harness's native meter, and audit installed context overhead (skills, rules, instructions) only when explicitly asked. Use for remaining-capacity, token-usage, or context-bloat questions.
---

# Context Budget

Two questions hide under "context budget", and they need opposite methods:

1. **Live usage** — how full is *this session's* window right now?
2. **Installed overhead** — how much context do my skills/rules/instructions consume before I type anything?

Conflating them produces confident, wrong numbers. Keep them separate.

## Live usage: use the native meter

Only the harness knows the true live figure — it accounts for system prompt, tool definitions, compaction, and caching in ways no file scan can reconstruct. So for "how much is left / what's my usage / are we near the limit":

- Point the user at the harness's built-in command (e.g. `/context` for the window breakdown, `/usage` or `/cost` for consumption, in harnesses that provide them).
- Do not scan files, read transcripts, or estimate from message counts and present it as the live number. An estimate dressed as a measurement is worse than no number.
- If the harness exposes usage to the agent directly, report that figure with its source ("per the harness meter").

One short reply is usually right: the command, what it shows, and — if the user is worried about running out — one practical lever (compact, start fresh with a summary, trim installed overhead per below).

## Installed overhead: explicit audit only

Run a static audit only when the user asks for one ("audit my setup", "what's eating my context", "which skills are heaviest"). It is an estimate of *potential* load, and must be labeled as such.

### Method

1. Inventory the components that can enter context: global/project instruction files, rule files, skill descriptions (the always-loaded frontmatter) vs. skill bodies (loaded on activation), MCP/tool definitions, memory files.
2. Measure each in bytes and convert to approximate tokens (roughly 4 bytes/token for English prose; code and non-English text differ — state the divisor used). Prefer a real tokenizer if one is available for the model in question.
3. Separate **always-on** cost (instructions, skill descriptions, tool schemas) from **on-demand** cost (skill bodies, referenced docs). Always-on is the number that matters for every session; on-demand matters only when triggered.
4. Rank contributors and flag: duplicates (same guidance in two files), dead weight (skills never used, rules for removed tools), and oversized descriptions (frontmatter is paid every session — keep it tight).

### Output

A compact table: component, approx tokens, always-on or on-demand. Then the total always-on estimate, the top three savings opportunities with concrete actions, and the caveat that this estimates installed overhead — live usage comes from the native meter.

## A note on transcript files

Persisted session files (JSONL transcripts) measure disk bytes, not context. Attachments, tool results, and metadata inflate them; compaction means the live window may hold far less. If asked to analyze one, report byte shares by record type honestly labeled as persisted size — never convert to "tokens used" or "context remaining".

## Pitfalls

- **Estimating live usage from files.** The single most common failure; don't.
- **Auditing unprompted.** A full inventory when the user asked "how much is left?" is slow, noisy, and answers the wrong question.
- **Counting skill bodies as always-on.** That inflates overhead and leads to deleting useful skills; descriptions are the standing cost.
- **False precision.** "~3.2k tokens (estimated at 4 bytes/token)" is honest; "3,187 tokens" from a byte count is not.
- **Recommending cuts without usage evidence.** A heavy skill used daily earns its place; a light one never triggered may not.
