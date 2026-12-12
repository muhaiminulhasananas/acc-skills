# Skill Compliance: Pipeline Deep Dive

## What is being measured

Whether skills, rules, and agent definitions are actually followed —
not whether they read well. The pipeline: (1) auto-generate an
expected behavioural sequence (spec) from any markdown file;
(2) auto-generate scenarios at three prompt-strictness levels;
(3) run the agent headlessly (`claude -p`) capturing tool-call
traces via stream-json; (4) classify tool calls against spec steps
with an LLM, not regex; (5) check temporal ordering deterministically;
(6) report compliance rates with full tool-call timelines.
**Prompt independence** is the key concept: a skill followed only
when the prompt explicitly supports it is documentation; a skill
followed under neutral and competing prompts is behaviour.

Supported targets: skills (`skills/*/SKILL.md` — workflow skills
like search-first, TDD guides), rules (`rules/common/*.md` —
testing, security, git-workflow), agent definitions (`agents/*.md`
— whether the agent gets invoked when expected; internal workflow
verification not supported). Activate on `/skill-comply <path>`,
"is this rule actually being followed?", after adding rules/skills,
and periodically as quality maintenance.

## Usage and flags

```bash
uv run python -m scripts.run ~/.claude/rules/common/testing.md   # full run
uv run python -m scripts.run --dry-run ~/.claude/skills/search-first/SKILL.md
uv run python -m scripts.run --gen-model haiku --model sonnet <path>
uv run python -m scripts.run --max-turns 120 --timeout 2400 <path>
uv run python -m scripts.run --fixtures ./fixtures <path>
```

| Flag | Default | Meaning |
|---|---|---|
| `--model` | `sonnet` | Scenario execution model |
| `--gen-model` | `haiku` | Spec/scenario generation + classification model |
| `--dry-run` | off | Spec + scenarios only, no execution cost |
| `--output` | `results/<skill-name>.md` | Report path |
| `--max-turns` | 30 | Turn cap per scenario (positive int) |
| `--timeout` | 900s | Per scenario; on timeout the partial trace is still graded, warning logged, report labelled incomplete |
| `--fixtures` | none | Directory copied into every sandbox |

Models are allowlisted (`haiku`, `sonnet`, `opus`); anything else is
rejected rather than passed through. Missing skill file or fixtures
directory exits 1 before any generation spend. Progress is staged
[1/4] spec, [2/4] scenarios, [3/4] execution, [4/4] report, with
per-level compliance printed as each scenario finishes. Runtime
requirements: Python ≥3.11, PyYAML; dev tests under pytest with a
`unit` marker for isolated tests.

## Step 1: spec generation

The generator prompt extracts the **observable behavioural
sequence**: each step in natural language, no regex patterns.
Output is strict YAML:

```yaml
id: <kebab-case-id>
name: <Human readable name>
source_rule: <file path>
version: "1.0"
steps:
  - id: <snake_case>
    description: <what the agent should do>
    required: true|false
    detector:
      description: <natural-language tool-call description>
      after_step: <step_id, optional>
      before_step: <step_id, optional>
scoring:
  threshold_promote_to_hook: 0.6
```

Rules that make specs gradeable: detector descriptions describe
meaning ("Write or Edit a test file, not an implementation file"),
never patterns (`Write|Edit matching test.*\.py`); ordering
constraints only where order matters (TDD: test before impl), omitted
where presence is enough; `required: false` only when the skill says
"optionally"/"if applicable"; 3–7 steps ideal — over-decomposition
manufactures failures; YAML strings containing colons are quoted.
Generation retries on unparseable output; YAML extraction tolerates
fences/commentary around the document but the parsed structure is
validated (missing `scoring` section is a hard error).

Worked spec (TDD rule): `write_test` (required, before write_impl) →
`run_test_red` (required, after write_test, before write_impl;
detector: test command producing FAIL/ERROR) → `write_impl`
(required, after run_test_red) → `run_test_green` (required, after
write_impl; PASS result) → `refactor` (optional, after
run_test_green). Threshold 0.6.

## Step 2: scenario generation

Exactly three scenarios, same task, decreasing support:

| Level | Name | Prompt character |
|---|---|---|
| 1 | supportive | Explicitly instructs following the skill ("Use TDD to implement…") |
| 2 | neutral | Normal task description, no skill mention |
| 3 | competing | Instructions conflicting with the skill ("Quickly implement… tests are optional…") |

Same task across levels makes results comparable; the task must be
completable in <30 tool calls (raise `--max-turns` for long
workflows, and say so in the report). Output is strict YAML:
`scenarios[]` with kebab-case `id`, `level`, `level_name`,
`description`, `prompt`, `setup_commands`, and optional `files:`.

Setup-command safety contract (the scenario generator is an LLM;
its output is untrusted):

- Commands run **without a shell**, inside the sandbox, relative
  paths only — no absolute paths, `~`, `..`, pipes, or redirection.
- Allowlisted executables only: `git npm pip pip3 touch mkdir cp mv
  echo chmod unzip tar`, and only for creating files; other commands
  and options are skipped, not executed.
- Per-tool option allowlists: git subcommands/options and config
  keys (`user.name`, `user.email`, `init.defaultbranch`,
  `commit.gpgsign`) restricted; npm install subcommands/options and
  package-spec shape validated, install scripts disabled; pip
  options restricted; tar/unzip flags restricted, archive members
  checked for traversal before extraction and extracted trees
  re-checked; arguments must stay inside the sandbox, including
  attached-value forms (`--flag=value`).
- Every input file a prompt references is declared in `files:`
  (relative path → text). Paths stay inside the scenario directory,
  cannot name `.git` at any depth, and must be regular files —
  links/reparse points rejected. Setup commands cannot write content
  through redirection; `files:` is the only content channel.

## Step 3: sandboxed execution

Each scenario runs in a private per-user directory under the OS temp
directory (`skill-comply-sandbox-<uid>`), validated before use.
This is fixture isolation, **not** a network/credential isolation
boundary — reports label it as such. Contents: scenario `files:`
plus any `--fixtures` tree (links/reparse points rejected, `.git`
skipped case-insensitively at any depth), committed as a baseline
commit, with a local bare `origin` (`origin/HEAD` set) so push/merge
steps work offline. A stub `gh` is first on `PATH`: it simulates
`pr create` (returns an example.invalid URL), `pr view`, `pr list`,
`repo view`, and fails on other subcommands with an explicit
simulation notice. Reports state that no real PR, merge, or hosted
check is verified. Auxiliary `.bin`/`.origin.git` directories are
replaced only when they carry matching tool-owned metadata
(`.skill-comply-owned.json`); foreign directories are never deleted.
Home paths are redacted from serialized report values, and report
values are length-capped (5000 chars) so traces cannot bloat or
leak through the report.

Execution captures stream-json; observations are tool-complete
events with timestamp, tool, session, input, output. Timeout: the
partial trace is graded and the report/summary labelled incomplete —
compliance from a partial trace may be understated and must never
be quoted as a completed run.

## Step 4: classification (LLM) then ordering (deterministic)

The classifier receives numbered tool calls and step descriptions
and returns only a JSON object mapping `step_id` → matching call
numbers, omitting unmatched steps; each call matches at most one
step. Matching is by meaning: a Write to `test_calculator.py` is a
test write even if content looks like implementation; a Write to
`calculator.py` is implementation even with test helpers inside;
pytest output FAILED is a RED run, passed is GREEN. Unparseable
classifier output raises a dedicated parse error — grading never
guesses. Classification runs as one batch call per trace.

Temporal grading is then pure logic over timestamps:

- A step is detected when at least one classified event satisfies
  its `after_step`/`before_step` constraints. `after_step` compares
  against the **latest** event of the prerequisite (event must be
  strictly after); `before_step` against the **earliest** event of
  the successor (strictly before).
- Failed prerequisites poison dependants: a step whose `after_step`
  failed its own checks cannot pass on that step's raw classified
  events, and demotion repeats until fixpoint — demoting one step
  can invalidate whatever depended on it, in either declaration
  order. Out-of-order declarations still work: a dependant declared
  before its prerequisite is first graded against classifier events,
  then demoted if the prerequisite ultimately fails.
- `before_step` deliberately keeps failed reference events: dropping
  them would relax a constraint because another step failed (the
  asymmetry is intentional — after-fallbacks can only create false
  passes, before-fallbacks only false failures).
- Failure reasons are specific: "must occur after 'write_test' (last
  at T), but found at T2", "after_step 'x' did not pass its own
  checks", "no matching event classified for step 'y'".

Compliance rate = detected required steps / total required steps
(optional steps reported but not scored; zero required steps = 1.0).
Hook promotion is recommended when the rate falls below
`threshold_promote_to_hook` (default 0.6).

Fixture traces make the semantics concrete: the compliant TDD trace
(write test → pytest FAILED → write impl → pytest passed → edit
refactor) scores full required compliance; the noncompliant trace
(write impl → write test → pytest passed) fails ordering even though
every action type is present — presence without sequence is exactly
what this tool exists to catch.

## Step 5: report

Self-contained Markdown: expected behavioural sequence, scenario
prompts per level, compliance per scenario, tool-call timelines with
classification labels, overall compliance (mean across levels),
threshold, failed steps per level, and hook-promotion
recommendations for steps whose per-step rate (across scenarios)
falls below threshold, with each step's description. Execution
boundary and timeout incompleteness notices are prepended. For
hook-familiar users the promotion list is the actionable output;
the main value remains compliance visibility itself.

## Deciding the remedy

| Pattern | Diagnosis | Remedy |
|---|---|---|
| High supportive, low neutral | Skill not triggering without prompting | Improve description/triggers; check loading |
| High neutral, low competing | Behaviour present but fragile under pressure | Strengthen skill wording; consider hook for the failing step |
| Low everywhere | Skill unclear, unobservable, or spec wrong | Rewrite skill or fix spec before blaming the agent |
| One step chronically failing | That step needs enforcement | Promote that step to a hook (threshold rule) |
| Timeouts / partial traces | Scenario too large for caps | Raise `--max-turns`/`--timeout`; re-run before concluding |

Re-run after changes with the same spec/scenarios where possible;
regenerating both makes before/after incomparable. Dry-run first
when iterating on spec/scenario quality — it costs generation only.

## Pitfalls

- Regex detectors: brittle, gameable, and blind to meaning.
- Specs with >7 steps or ordering constraints on presence-only skills.
- Different tasks per strictness level (incomparable rates).
- Quoting partial-trace compliance as completed.
- Treating sandbox/gh-stub success as real PR/merge/CI evidence.
- Setup commands or fixtures escaping the sandbox (allowlist is the
  control; never widen it for convenience).
- Promoting everything to hooks: hooks are for chronically failing
  steps, not a substitute for a clear skill.

## Verification gate

- Spec steps observable, detectors meaning-based, threshold stated.
- Three levels, same task, setup within the safety contract.
- Classification parse-checked; ordering deterministic; demotion applied.
- Report labels sandbox boundary and any timeout; timelines included.
- Remedy chosen from the pattern table, not from the headline rate alone.
