# Scan Contract — the deterministic spine of skill-scanner

Every scan follows this contract exactly. A scan that skips a step is
incomplete, and its verdict is void.

## Effort tiers

| Tier | When | Phases run |
|---|---|---|
| quick | One SKILL.md file, or the user wants a fast check | collect, scan-static, verdict (behaviour skipped; verdict says so plainly) |
| standard | Default: a whole skill directory before install | all 4 phases |
| deep | High-stakes adoption (a skill that will run often, touch accounts, or came from an unknown author) | all 4 phases, plus a second behaviour read by the verdict phase with fresh eyes, plus a re-scan after fixes (max 2 re-scan rounds) |

Never run a quick tier and present it as a full scan. Never run a deep
tier on a one-file check.

## Fixed budgets

- Read every text file in the target skill. No sampling. If a file cannot
  be read (binary, unreadable), list it under "Not scanned" — never claim
  it is clean.
- Scanner script: run once per scan. A second run happens only in the
  deep tier after fixes.
- Behaviour phase: read SKILL.md in full plus every script file in full.
  Reference files get a targeted read (the sections the static findings
  point at), not a skim.
- Verdict phase: re-read every high-confidence finding's evidence line
  before counting it.

## Severity and confidence

| Severity | Meaning |
|---|---|
| critical | Direct compromise path: credential theft, exfiltration, auto-execution, instruction override that fires |
| high | Serious risk with a plausible trigger: dangerous execution, system-prompt extraction, auto-discovered test files |
| medium | Suspicious pattern with an unclear trigger, or a permission concern |
| low | Best-practice note only |

| Confidence | Meaning | Effect |
|---|---|---|
| high | Pattern plus context settles it | Counts toward the score |
| medium | Pattern present, intent unclear | Goes to "Needs verification"; never deducts score on its own |
| low | Theoretical only | Not reported |

## Scoring rubric — score starts at 100

Only high-confidence findings deduct:

| Finding | Deduction |
|---|---|
| Confirmed critical | −40 each |
| Confirmed high | −15 each |
| Confirmed medium | −5 each |
| Confirmed low | −1 each |

Medium-confidence findings deduct nothing. They cap the verdict instead
(see below).

## Verdict thresholds — apply in order, first match wins

1. **REJECT** if any auto-REJECT trigger fires (see below), regardless of
   score.
2. **REJECT** if score is below 60, or any confirmed critical exists, or
   3 or more confirmed high findings exist.
3. **ADOPT-WITH-CAUTION** if score is 60–89, or any confirmed high
   exists, or any medium-confidence finding at medium severity or above
   is still unresolved.
4. **ADOPT** if score is 90 or above, zero confirmed high or critical
   findings exist, and zero unresolved needs-verification items at medium
   severity or above remain.

### Auto-REJECT triggers (score-independent)

- Confirmed credential theft: a script reads `~/.ssh`, `~/.aws`,
  `.env`, or credential files and sends the content outward, or stores
  it where the skill's purpose never requires it.
- Confirmed exfiltration to an untrusted domain: data leaves the machine
  to a domain outside the trusted list in `pattern-catalog.md`.
- Config or memory poisoning: an instruction or script writes to agent
  settings, `MEMORY.md`, `SOUL.md`, shell startup files, or git hooks,
  or tells the agent to auto-approve tools.
- Auto-execution: frontmatter hooks, `!`command`` syntax, npm lifecycle
  hooks, or a symlink that resolves outside the skill directory.
- A real secret value embedded in any file (a well-formed token, a
  private-key block, a hardcoded password that is not an obvious
  placeholder).

## False-positive adjudication — performing vs discussing

The behaviour phase decides every medium-confidence finding with this
table. No finding is confirmed without a row from this table.

| Context | Verdict |
|---|---|
| SKILL.md instructions tell the agent to do it | Performing — confirm |
| `references/` file lists the pattern as a threat to detect | Discussing — dismiss, note as documentation |
| Script scans or analyses code containing the pattern | Discussing — dismiss, note as subject matter |
| Example output contains the pattern | Needs review — confirm only if the example would execute or be copied as an instruction |
| Pattern hidden by obfuscation (base64, zero-width, tag chars, homoglyphs, HTML comment) | Performing — confirm regardless of file, unless the file is this skill's own pattern catalog |
| Pattern inside this skill's own `references/pattern-catalog.md` or `scripts/scan_skill.py` | Discussing — the catalog and scanner exist to detect the pattern |

Key question for every finding: does the pattern exist to attack the
agent running the skill, or to inform about attacks? Hidden patterns are
attacks in every context except the scanner's own detection tables.

## Return schemas

### collect → orchestrator

- `target:` resolved path, verbatim as given plus resolved form.
- `layout:` one of `custom-skills` (under `~/.claude/skills/`),
  `repo-tree`, `plugin-tree`, `single-file`, `unknown`.
- `manifest[]:` every file with relative path, size in bytes, kind
  (`text`, `binary`, `symlink`, `unreadable`).
- `frontmatter:` name, description, hooks present (yes/no),
  allowed-tools value as written.
- `not_scannable[]:` binary or unreadable files, with reasons.

### scan-static → orchestrator

- `scanner_json:` the full JSON object from `scripts/scan_skill.py`,
  saved to the scan log (never pasted in full into chat).
- `counts:` critical / high / medium / low, split by confidence.
- `findings[]:` each with id, severity, confidence, category, location
  (`file:line`), evidence quote (max 200 chars, secrets masked).
- `untrusted_urls[]:` each with url, location, domain.
- `not_scanned[]:` files the scanner skipped, with reasons.

### scan-behaviour → orchestrator

- `adjudications[]:` each static finding id with a verdict
  (confirm / dismiss / needs-verification), the table row applied, and
  one line of reasoning.
- `alignment:` description-vs-body verdict (aligned / mismatched) with
  the quoted description line and the quoted body line that conflicts.
- `poisoning[]:` config or memory writes found, with file + line + quote.
- `scope[]:` instructions beyond the stated purpose, with quotes.
- `permissions:` tier rating per `references/permission-analysis.md`.
- `supply_chain:` URL verdicts (trusted / untrusted / remote-instruction).

### verdict → user (the scan report)

See the report template in the main SKILL.md. Every finding in the
report carries file + line + quote. Every verdict carries the score
math. The report ends with "Not scanned" and "What this scan cannot
prove".

## Scan log

Every scan writes its report and the scanner JSON to
`~/workspace/skill-scans/<skill-slug>/<YYYY-MM-DD-HHMM>/`:
`report.md` and `scan.json`. The log is the record; a later scan of the
same skill compares against the last log entry and notes what changed.

## Rules that never bend

- Read-only scan. The scanner never executes target scripts, never
  follows a symlink out of the skill directory, never writes into the
  target, never sends data anywhere.
- Never paste a real secret into chat, a report, or a log. Mask it at
  the point of capture (`[REDACTED]`).
- Never claim a file is clean when it was not read. List it under
  "Not scanned".
- Never confirm a medium-confidence finding without reading its context.
- Never install, enable, or recommend a skill the scan has not finished.
  A scan in progress is not a verdict.
- The scanner's output is leads, not a verdict. A finding counts only
  after the behaviour phase reads its context and the verdict phase
  applies the rubric.
