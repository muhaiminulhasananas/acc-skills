---
name: skill-creator-testing
description: "Testing phase of skill-creator: write realistic test prompts and run with-skill vs baseline subagent runs in parallel. Use after drafting a skill, before grading it. Do NOT use for grading outputs (next phase) or for the final validation (packaging phase)."
---

# Testing (skill-creator phase 3)

Prove the skill works — with a baseline to compare against.

## Test prompts

Write 2–3 realistic test prompts — the kind of thing a real user would actually say. Show them to the user first: "Here are a few test cases I'd like to try. Do these look right, or do you want to add more?" Save them to `evals/evals.json` (schema in `references/schemas.md` — id, prompt, expected_output, files; assertions come later).

## Runs — with-skill AND baseline, same turn

For each test case, spawn two subagents in the same turn — one with the skill, one without. Launch everything at once so it finishes around the same time.

- **With-skill run:** brief = skill path + eval prompt + input files + where to save outputs.
- **Baseline run:** new skill → no skill at all, same prompt. Improving an existing skill → snapshot the old version first (`cp -r <skill-path> <workspace>/skill-snapshot/`) and point the baseline at the snapshot.

Muse has no `claude -p` CLI — test runs are `subagent.spawn` tasks, not CLI calls.

## Workspace layout

```
<skill-name>-workspace/iteration-<N>/eval-<descriptive-name>/
├── with_skill/outputs/ | without_skill/outputs/ (or old_skill/)
├── eval_metadata.json   (eval_id, eval_name, prompt, assertions — empty at first)
└── timing.json          (total_tokens, duration_ms — capture from each handoff immediately; this data is not persisted anywhere else)
```

## While runs are in progress

Draft quantitative assertions (objectively verifiable, descriptive names) and explain them to the user. Don't force assertions onto subjective output (writing style, design) — that is judged qualitatively. Update `eval_metadata.json` and `evals/evals.json` once drafted.
