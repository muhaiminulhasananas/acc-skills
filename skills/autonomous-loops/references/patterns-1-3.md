# Loop patterns 1–3: sequential pipeline, persistent REPL, parallel generation

Universal rules first (apply to every pattern): a loop needs a stop
condition (iterations, cost, time, or a completion signal it cannot fake),
a verification gate independent of the implementer, state on disk (not
only in context), and a budget. A loop without all four is a way to burn
money unattended.

## Pattern spectrum

| Pattern | Complexity | Best for |
|---|---|---|
| Sequential pipeline | Low | Daily dev steps, scripted workflows |
| Persistent session / REPL | Low | Interactive exploration with accumulated context |
| Parallel spec-driven generation | Medium | Many similar artefacts from one spec |
| Continuous PR loop | Medium | Multi-day iterative projects with CI gates |
| De-sloppify pass | Add-on | Cleanup after any implementer step |
| RFC-driven DAG | High | Large features, parallel units, merge queue |

Start at the top; move down only when the simpler pattern demonstrably
fails the job. Orchestration is a cost centre, not a virtue.

## 1. Sequential pipeline (headless steps)

Chain single-purpose headless agent invocations in a shell script; each
step gets a fresh context and a narrow job, files carry state between
steps.

```bash
#!/usr/bin/env bash
set -euo pipefail
# daily-dev.sh — feature branch pipeline
claude -p "Implement the feature described in SPEC.md. Tests must pass." \
  --permission-mode acceptEdits
claude -p "Cleanup pass: remove dead code, redundant tests, over-defensive
checks added in the last commit. Do not change behaviour."
claude -p "Verify: run the full test suite and linter; fix failures only."
git add -A && git commit -m "feat: implement SPEC.md"
```

Core insight: separation of concerns per invocation beats one mega-prompt.
The implementer is allowed to be thorough (even sloppy); a later,
differently-briefed pass cleans; a verifier only checks. Fresh contexts
also prevent one step's rationalisations from contaminating the next.

Design principles:

- **Context via files, not prompt length**: SPEC.md, NOTES.md, test
  output files. Prompts stay short and stable; state is inspectable.
- **Model per step**: deep-reasoning model for research/review, fast
  model for implementation, cheap model for mechanical transforms.
- **Read/write separation**: analysis passes run read-only (plan/permission
  mode), implementation passes write, verification passes run commands.
- **Idempotent steps**: re-running a step after failure should converge,
  not duplicate. Commit between steps so any step can be inspected,
  reverted, or re-run.
- **Fail loudly**: `set -euo pipefail`, check exit codes, stop the
  pipeline on verification failure instead of committing red.

Variations: research → implement → review with different models;
spec-first (write SPEC.md interactively, pipeline executes it);
nightly maintenance (dependency bumps, lint fixes) with PR creation as
the final step instead of a commit to main.

## 2. Persistent session / REPL

A long-lived interactive session (e.g. a `/claw`-style REPL command in
the host tool, optionally with a named session and loaded skill context)
keeps context accumulating across turns. Configure the plugin/skill root
explicitly (`CLAUDE_CONFIG_DIR` or equivalent) and only point it at
reviewed, authorised checkouts — a persistent session with broad tool
access is a standing privilege.

| Use case | Persistent REPL | Sequential pipeline |
|---|---|---|
| Interactive exploration | Yes | No |
| Scripted automation | No | Yes |
| Session persistence | Built-in | Manual (files) |
| Context accumulation | Grows per turn (compaction risk) | Fresh each step |
| CI/CD integration | Poor | Excellent |

Choose REPL for exploration, debugging, and design dialogue; pipeline
for anything that must run unattended or repeatably. Hybrid: explore in
REPL, distil findings into SPEC.md, execute via pipeline.

## 3. Parallel spec-driven generation ("infinite" loop)

Generate many artefacts (pages, components, content variants) from one
specification with parallel agents. Architecture is a two-prompt system:

1. **Spec prompt** (written once, by a human): the artefact definition,
   quality bar, constraints, output location/naming.
2. **Iteration prompt** (per agent): the spec plus its unique assignment.

Uniqueness via assignment is the key insight: each agent receives a
unique creative direction/seed, a specific iteration number (no filename
conflicts), and a snapshot of existing iterations (so it differentiates
instead of duplicating). Without the snapshot, parallel agents converge
on the same obvious output.

Batching strategy:

| Count | Execution |
|---|---|
| 1–5 | All agents simultaneously |
| 6–20 | Batches of 5 |
| Unbounded ("infinite") | Waves of 3–5, progressive sophistication; human stops the loop |

Implementation via host commands: a slash command or script that reads
the spec, computes the next iteration numbers from existing outputs,
spawns agents with their assignments, and collects results. Guardrails:
per-wave cost cap, output validation (schema/lint/render check) before
accepting an iteration, deduplication check against the snapshot, and a
human review gate before anything generated ships. "Infinite" means
open-ended generation with periodic human curation — never unsupervised
publishing.
