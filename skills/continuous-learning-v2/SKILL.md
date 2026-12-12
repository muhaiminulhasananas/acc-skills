---
name: continuous-learning-v2
description: Automated, instinct-based learning for agent sessions — observe work via hooks, distill small atomic lessons with confidence scores, scope them per project, and promote proven ones into skills or rules. Use when setting up or managing self-improving agent memory.
---

# Continuous Learning v2 — Instincts

The manual variant (`continuous-learning`) reviews a session after the fact. This system observes continuously: hooks note what happens during work, recurring patterns become small atomic "instincts" with confidence scores, and instincts that keep proving themselves graduate into full skills, commands, or rules. It is harness-agnostic in design — any setup with session/tool hooks and a writable store can implement it.

## Core idea: the instinct

An instinct is one learned behavior, small enough to be obviously right or wrong:

```markdown
---
id: prefer-result-types
trigger: writing error handling in this codebase
confidence: 0.8
scope: project
evidence_count: 6
---
Return Result<T, E> instead of throwing; callers here don't use try/catch.
Evidence: user corrected thrown errors 3 times; codebase has 40+ Result usages, 2 throws.
```

Atomicity matters: "write good error handling" can't be scored; the above can. Each instinct carries its trigger, the action, evidence, scope, and a confidence that moves with experience.

## How the loop runs

1. **Observe.** Lightweight hooks on tool use / session events append compact observations (what was attempted, what the user corrected, what failed then succeeded) to a local log. Observation must be cheap and must never block or slow the actual work; if logging fails, work continues.
2. **Distill.** Periodically (session end, or a background pass), cluster observations into candidate instincts. A single occurrence is an anecdote; repetition or an explicit user correction is a signal.
3. **Score.** New instincts start low-confidence. Each confirming observation raises confidence; each contradiction lowers it. Below a threshold, an instinct is a suggestion the agent may mention; above it, it applies by default. Explicit user statements ("always do X") start high — the user outranks inference.
4. **Scope.** Default every instinct to the project where it was learned. Promote to global only when it recurs across projects or is plainly universal ("validate input at boundaries"). Project scoping prevents the classic contamination: one repo's conventions haunting every other repo.
5. **Promote.** High-confidence, frequently-triggered instincts graduate: into a skill (multi-step workflow), a rule (always-on constraint), or a command (repeatable procedure). Promotion is a human-reviewed step, not automatic — it changes default behavior.
6. **Retire.** Instincts contradicted repeatedly, or untouched for a long time, decay and are archived. Memory that only grows becomes noise.

## Managing instincts

Provide the user simple operations, whatever the underlying store:

- **List** instincts by scope/confidence, with evidence counts.
- **Inspect** one: trigger, action, evidence trail, history of confidence changes.
- **Promote/demote** scope (project ↔ global), **edit** wording, **delete** outright. User edits pin confidence — don't let the scorer override a human correction.
- **Export/import** as plain files (markdown/YAML) so learning is portable and auditable, never locked in a binary blob.

## Privacy and safety

- Observations stay local by default. Nothing is uploaded, shared, or sent to a model provider beyond the session's normal operation without explicit consent.
- Never record secrets, credentials, personal data, or private message content as observations. Redact aggressively; when in doubt, don't store.
- Instincts influence style and approach; they must never override safety rules, user instructions in the current session, or project documentation. Current explicit instruction > instinct, always.
- Make the store inspectable: the user can read, grep, and delete everything the system believes. Opaque memory is untrustworthy memory.

## Setup checklist

- [ ] Observation hooks installed and verified firing (check the log after a real session).
- [ ] Store initialized with separate global and per-project areas; project identity derived from repo root, not folder name alone.
- [ ] Distillation trigger chosen (session-end is the sane default) and tested on one real session.
- [ ] Confidence thresholds set: suggest-only vs. apply-by-default.
- [ ] User shown where instincts live and how to list/delete them.

## Pitfalls

- **Learning from noise.** One-off fixes and typos becoming instincts. Require repetition or explicit correction.
- **Confidence inflation.** If everything reaches 0.9, the score means nothing. Contradictions must actually hurt.
- **Global-by-default.** Cross-project contamination is the fastest way to make users disable the whole system.
- **Heavy observation.** Hooks that add latency or break tool calls get removed; keep them tiny and failure-proof.
- **Silent behavior change.** When an instinct first starts applying by default, that's visible in a summary — never a surprise.
- **No retirement.** Stale instincts about removed tools or old conventions actively mislead. Decay is a feature.

## Detailed reference index

The reference files below expand every topic of this skill with procedures,
worked examples, decision tables, edge cases and verification checklists.
Read the entry for the exact topic you are touching before improvising.

- [references/deep-01.md](references/deep-01.md)
- [references/deep-02.md](references/deep-02.md)
- [references/deep-03.md](references/deep-03.md)
- [references/deep-04.md](references/deep-04.md)
- [references/deep-05.md](references/deep-05.md)
- [references/deep-06.md](references/deep-06.md)
- [references/deep-07.md](references/deep-07.md)
- [references/deep-08.md](references/deep-08.md)
- [references/deep-09.md](references/deep-09.md)
- [references/deep-10.md](references/deep-10.md)
- [references/deep-11.md](references/deep-11.md)
- [references/deep-12.md](references/deep-12.md)
- [references/deep-13.md](references/deep-13.md)
- [references/deep-14.md](references/deep-14.md)
- [references/deep-15.md](references/deep-15.md)
- [references/deep-16.md](references/deep-16.md)
- [references/deep-17.md](references/deep-17.md)
- [references/deep-18.md](references/deep-18.md)
- [references/deep-19.md](references/deep-19.md)

- [references/core-depth.md](references/core-depth.md) — hand-written core depth: decision tables, worked examples, verification

### Topic coverage

- Continuous Learning v2.1 - Instinct
- When to Activate
- What's New in v2.1
- What's New in v2 (vs v1)
- The Instinct Model
- How It Works
- Project Detection
- Data Directory
- Quick Start
- Enable Observation Hooks
- Initialize Directory Structure
- Use the Instinct Commands
- Commands
- Configuration
- Python versions
- Observer platform support
- File Structure
- Scope Decision Guide
- Instinct Promotion (Project -> Global)
- Confidence Scoring
- Why Hooks vs Skills for Observation?
- Backward Compatibility
- Privacy
- Related
- Implementation unit: _clv2_resolve_python_cmd
- Implementation unit: _clv2_normalize_remote_url
- Implementation unit: _clv2_main_worktree_root
- Implementation unit: _clv2_detect_project
- Implementation unit: _clv2_update_project_registry
- Implementation unit: atomic_write_json
- Implementation unit: _clv2_project_cache_remote
- Implementation unit: _clv2_project_cache_prepare
- Implementation unit: _clv2_project_cache_same_root
- Implementation unit: _clv2_project_cache_load
- Implementation unit: _clv2_project_cache_store
- Command and environment surface of detect-project.sh
- Implementation unit: _resolve_homunculus_dir
- Implementation unit: _strip_remote_credentials
- Implementation unit: _normalize_remote_url
- Implementation unit: _stream_can_encode
- Implementation unit: _confidence_bar
- Implementation unit: _project_hash
- Implementation unit: _ensure_global_dirs
- Implementation unit: _validate_file_path
- Implementation unit: _validate_instinct_id
- Implementation unit: _validate_import_url
- Implementation unit: _fetch_import_url
- Implementation unit: _yaml_quote
- Implementation unit: _git_repo_root
- Implementation unit: _main_worktree_root
- Implementation unit: detect_project
- Implementation unit: _registry_lock
- Implementation unit: _update_registry
- Implementation unit: load_registry
- Implementation unit: _write_registry
- Implementation unit: _validate_project_id
- Implementation unit: parse_instinct_file
- Implementation unit: _load_instincts_from_dir
- Implementation unit: _project_counts
- Implementation unit: _remove_project_storage
