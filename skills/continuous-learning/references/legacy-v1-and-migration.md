# Legacy v1 mechanics and migration to v2

**Deprecated 2026-04-28.** `continuous-learning-v2` is the successor and a
strict superset: Stop-hook observation becomes PreToolUse/PostToolUse
observation, full skills become atomic instincts with confidence scoring,
and global-only storage becomes project-scoped plus global promotion. When
continuous learning, session learning, or pattern extraction is requested,
route to v2. This v1 material is archival reference and backward
compatibility for existing installs; keep v1 only when the simpler Stop-hook
flow or older learned-skill compatibility is explicitly wanted.

Activate this legacy path only for: setting up automatic pattern extraction
from sessions, configuring the Stop hook, reviewing/curating learned skills
in `~/.claude/skills/learned/`, adjusting thresholds/categories, or comparing
v1 vs v2.

## How v1 works

A **Stop hook** runs at the end of a response cycle:

1. **Session evaluation** — enough messages? (default 10+ user messages)
2. **Pattern detection** — extractable patterns in the session
3. **Skill extraction** — useful patterns saved to `~/.claude/skills/learned/`

Why Stop: lightweight (once per response cycle, not per message),
non-blocking (no latency on every prompt), complete context (full transcript
available). The trade-off is reliability: anything that depends on the model
noticing a signal fires probabilistically.

## Configuration (`config.json` beside the skill)

| Key | Default | Meaning |
|---|---|---|
| `min_session_length` | `10` | user messages required before evaluation |
| `extraction_threshold` | `"medium"` | how strong a pattern must be |
| `auto_approve` | `false` | review-first; keep it that way |
| `learned_skills_path` | `"~/.claude/skills/learned/"` | extraction destination |
| `stop_nudge_opt_in` | `false` | deliver the signal to the model (below) |
| `patterns_to_detect` | see below | categories to extract |
| `ignore_patterns` | see below | categories to skip |

Detect: `error_resolution` (how specific errors were fixed),
`user_corrections` (patterns from corrections), `workarounds`
(framework/library quirks), `debugging_techniques` (effective approaches),
`project_specific` (project conventions). Ignore: `simple_typos`,
`one_time_fixes`, `external_api_issues`. Tuning guidance: raise
`min_session_length` if trivial sessions produce noise; never enable
`auto_approve` to fix low yield — a wrong lesson applied forever is worse
than no lesson. Curate `learned/` periodically; delete or merge stale notes,
especially ones contradicted by later sessions.

## Hook setup

```json
{
  "hooks": {
    "Stop": [{
      "matcher": "*",
      "hooks": [{
        "type": "command",
        "command": "~/.claude/skills/continuous-learning/evaluate-session.sh"
      }]
    }]
  }
}
```

Important limitation: the shell entry (`evaluate-session.sh` in this folder)
only counts messages and logs to stderr. It never delivers a nudge to the
model and does not read `stop_nudge_opt_in`. Delivery requires the
JavaScript evaluator (`scripts/hooks/evaluate-session.js`) registered
through the plugin hooks, which also registers the SessionStart hook that
writes the lease delivery depends on.

## Stop delivery (opt-in, gated)

By default the hook only logs to stderr (debug log); the model never sees
it. With `"stop_nudge_opt_in": true`, delivery uses the native Stop contract
(`decision: "block"` + `reason`) and only when **every** gate passes:

- session reached the message threshold;
- session holds a lease written by SessionStart (unregistered sessions never
  deliver);
- first Stop, not a re-fired one (`stop_hook_active` passes through
  untouched, so the hook cannot loop);
- no nudge already delivered this session (once per session);
- delivery marker successfully recorded — if it can't be written, delivery
  is skipped rather than sent without once-per-session protection;
- hook registered synchronously — an async Stop registration cannot block,
  so the delivery entry must not carry `"async": true`.

Stop fires whenever the model finishes responding, not only at session
close. Blocking the first eligible Stop buys one extra turn to extract and
save patterns; later Stops pass through without ending the session.
Failure-mode table: nudge every turn → `stop_hook_active`/marker gate
broken; nudge never arrives → opt-in off, no lease, or async registration;
extraction loops → marker not persisted. Diagnose in that order.

## The shell evaluator in this folder

`evaluate-session.sh` is a small own implementation of the counting/logging
half: reads hook JSON on stdin, extracts `transcript_path` (falling back to
`CLAUDE_TRANSCRIPT_PATH`), counts `"type":"user"` entries, compares against
`min_session_length` from `config.json` (defaults if config or a JSON parser
is unavailable), ensures the learned-skills directory exists, and logs the
verdict to stderr. It exits 0 quietly when there is no readable transcript —
a learning hook must never break the session it observes. Verify it with a
synthetic transcript before wiring the hook (see the script header).

## v1 vs instinct-based approaches (research notes, Jan 2025)

| Feature | v1 (this) | Homunculus v2 / successor shape |
|---|---|---|
| Observation | Stop hook, end of session | PreToolUse/PostToolUse hooks, ~100% reliable |
| Analysis | main context | background agent (small model) |
| Granularity | full skills | atomic "instincts" |
| Confidence | none | 0.3–0.9 weighted |
| Evolution | direct to skill | instincts → cluster → skill/command/agent |
| Sharing | none | export/import instincts |

Key insight: v1 relied on skills to observe, and skills fire
probabilistically (~50–80%); hooks observe deterministically, and instincts
are the right atomic unit. Successor enhancements: instinct-based learning
with confidence scoring, background observer, confidence decay when
contradicted, domain tagging (code-style, testing, git, debugging),
evolution path clustering instincts into skills/commands. Full spec:
`docs/continuous-learning-v2-spec.md` in the upstream project; manual
mid-session extraction is the `/learn` command; background reading is the
longform guide linked from the upstream skill.

Migration checklist: install v2 → confirm observation hooks firing →
import/curate existing `learned/` notes as instincts with modest initial
confidence → disable the v1 Stop hook (both running double-extracts) →
keep v1 files only for archival reference.
