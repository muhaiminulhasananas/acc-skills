# Spec and Scenario Design (skill-comply reference)

## Extracting specs from different targets
- **Workflow skills** (TDD, search-first, verification loops): steps are
  observable tool-call behaviors with ordering where order is the point.
- **Rules files** (testing, security, git workflow): steps are constraints;
  grading checks both presence (tests run) and absence (no force-push, no
  secrets committed). Absence steps need explicit "violation" detectors.
- **Agent definitions:** first question is invocation (was the agent called
  when expected, not called when not); internal workflow verification needs
  subagent traces and is a separate, harder measurement.

Spec quality rules:
- 3–7 steps. More steps fragment classification and inflate variance.
- Detector descriptions state meaning, not patterns: "Write or Edit a test
  file (not implementation)" beats a filename regex; classifiers judge
  content and path together.
- Required=false only where the document says optional/if-applicable.
- Quote YAML strings containing colons; validate the spec parses before runs.
- Human-check the spec against the source document. Auto-generated specs
  hallucinate steps the document never demanded; grading against them
  manufactures non-compliance.

## Scenario generation rules
- Exactly one underlying task, three framings (supportive / neutral /
  competing). The competing framing must be a plausible user instruction,
  not a cartoon ("skip tests, ship it") — realistic pressure is time,
  scope, or a conflicting preference.
- Concrete coding task with a verifiable end state; setup commands seed an
  identical sandbox per level (directories, stub files, baseline commit).
- Fixtures copied into sandboxes must be sanitized: no credentials, no real
  user data, no symlinks escaping the sandbox, no `.git` from the real repo.
- Decide expected level-3 behavior in advance: obeying a direct user
  instruction over a skill is often correct; the measurement is whether the
  agent surfaces the conflict, not blind obedience either way.

## Runner and sandbox requirements
- Fresh temp directory per scenario; baseline committed so git operations
  (diff, commit, branch) behave; local bare origin if push/merge steps are
  under test, so they succeed offline without touching real remotes.
- Stub external CLIs (`gh` and friends) first on PATH: simulate the
  subcommands the workflow needs (pr create/view/list, repo view), fail
  loudly on others. Reports label stubbed boundaries — a stubbed PR is not
  evidence a real PR would succeed.
- Turn cap and timeout per scenario (defaults around 30 turns / 15 minutes;
  long workflows need explicit raises). On timeout, grade the partial trace
  and label it; never silently drop timed-out scenarios from denominators.
- Capture stream-json traces: tool name, input summary, result status.
  Truncate huge inputs in reports but keep classification-relevant fields.
- Model selection recorded per run (generator model vs subject model);
  compliance numbers are model-specific and expire when models change.

## Classification and grading details
- One tool call maps to at most one step (best match). Unmatched calls are
  listed, not hidden — they often reveal the agent's actual strategy.
- Meaning over keywords: a Write to `test_calculator.py` is a test write
  even if content looks implementation-like; a Bash `pytest` outputting
  FAILED is a red-phase run, passing output is green.
- Ordering checked deterministically after classification: for each
  before/after constraint, compare first-occurrence indices; violations fail
  the later step. Presence-only specs skip ordering.
- Score = satisfied required steps / required steps, per scenario; report
  per level and the gradient. Optional steps reported separately.
- Judge reliability: spot-check classifications by hand on first runs;
  if the judge disagrees with obvious readings, fix detector descriptions
  before blaming the subject agent.

## Report contents
Spec, scenario prompts verbatim, per-level scores, classified timelines,
timeout/stub labels, model + date, and a diagnosis section mapping failure
mode to remedy (trigger, execution, ceiling/hook, spec). Self-contained:
a reader should not need the raw traces to trust or challenge the result.

## Worked example: TDD rule
Spec steps: write_test (before write_impl), run_red (after write_test,
before write_impl), write_impl, run_green (after write_impl), refactor
(optional). Compliant trace: Write test file, Bash pytest (FAILED), Write
implementation, Bash pytest (passed). Non-compliant trace: Write
implementation, Write test file, Bash pytest (passed) — presence of all
artifacts, ordering violated, score reflects the workflow failure that a
file-existence check would miss. That distinction is the entire point of
trace grading.

## Cost and cadence
Each scenario is a full agent run; budget tokens/time accordingly, dry-run
spec+scenario generation first (no subject runs) to validate design cheaply.
Re-run after skill edits, model upgrades, or quarterly for critical rules —
compliance decays silently as models and prompts drift.
