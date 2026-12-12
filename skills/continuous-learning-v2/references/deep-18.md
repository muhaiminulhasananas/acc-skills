# continuous-learning-v2 — detailed reference 18

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: printable

_Source area: `hooks/observe.sh`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. For **Implementation unit: printable**, write the expected behaviour down first in terms of `CLV2_CONFIG_PATH`, `one_line`, `agent_id`, `config_path`, then implement to that note. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

**Key specifics to preserve**

- `CLV2_CONFIG_PATH` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `one_line` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `agent_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `config_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: one_line

_Source area: `hooks/observe.sh`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: one_line**, the concrete surface is `CLV2_CONFIG_PATH`, `one_line`, `agent_id`, `config_path`.

## Implementation unit: _clv2_bail

_Source area: `hooks/observe.sh`._

**Implementation unit: _clv2_bail** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `SIGALRM`, `HOOK_PHASE`, `hook_type`, `hook_phase`, `tool_start`, `tool_complete`, `tool_name`, `tool_input`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: scrub

_Source area: `hooks/observe.sh`._

**Implementation unit: scrub** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `REDACTED`, `OBSERVATION_CWD_ENV`, `input_value`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

**Key specifics to preserve**

- `REDACTED` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `OBSERVATION_CWD_ENV` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `input_value` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _clv2_bump_signal_counter

_Source area: `hooks/observe.sh`._

Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Applied to **Implementation unit: _clv2_bump_signal_counter**, the concrete surface is `SIGNAL_COUNTER_FILE`, `SIGNAL_EVERY_N`, `SIGNAL_COUNTER_LOCK`, `should_signal`.

**Key specifics to preserve**

- `SIGNAL_COUNTER_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SIGNAL_EVERY_N` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SIGNAL_COUNTER_LOCK` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `should_signal` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Command and environment surface of observe.sh

_Source area: `hooks/observe.sh`._

Start **Command and environment surface of observe.sh** from the contract, not from habit. Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Concretely, `--show-toplevel`, `ACTIVITY_FILE`, `BASH_CMDS`, `BASH_VERSINFO`, `BEGIN`, `CLAUDE_CODE_ENTRYPOINT`, `CLAUDE_HOOK_EVENT_NAME`, `CLAUDE_PROJECT_DIR` must keep their documented meaning.

**Key specifics to preserve**

- `--show-toplevel` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ACTIVITY_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `BASH_CMDS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `BASH_VERSINFO` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `BEGIN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE_CODE_ENTRYPOINT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE_HOOK_EVENT_NAME` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE_PROJECT_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_CONFIG` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_CONFIG_PATH` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: claude_process_alive

_Source area: `agents/observer-loop.sh`._

Start **Implementation unit: claude_process_alive** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `CLAUDE_PROCESS_GROUP`, `TERM`, `claude_process_alive`, `process_pid`, `signal_claude_process`, `signal_name`, `stop_claude_process` must keep their documented meaning.

**Key specifics to preserve**

- `CLAUDE_PROCESS_GROUP` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `TERM` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `claude_process_alive` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `process_pid` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `signal_claude_process` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `signal_name` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `stop_claude_process` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: signal_claude_process

_Source area: `agents/observer-loop.sh`._

Start **Implementation unit: signal_claude_process** from the contract, not from habit. Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Concretely, `CLAUDE_PROCESS_GROUP`, `TERM`, `KILL`, `WATCHDOG_PID`, `signal_claude_process`, `process_pid`, `signal_name`, `stop_claude_process` must keep their documented meaning.

## Implementation unit: stop_claude_process

_Source area: `agents/observer-loop.sh`._

Start **Implementation unit: stop_claude_process** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `TERM`, `KILL`, `CLAUDE_PROCESS_GROUP`, `WATCHDOG_PID`, `CLAUDE_PID`, `RESULT_FDS_OPEN`, `LOG_FIL`, `stop_claude_process` must keep their documented meaning.

## Implementation unit: cleanup_analysis_resources

_Source area: `agents/observer-loop.sh`._

Derived state should be computed, not stored and synchronised by hand. For **Implementation unit: cleanup_analysis_resources**, write the expected behaviour down first in terms of `WATCHDOG_PID`, `CLAUDE_PID`, `RESULT_FDS_OPEN`, `LOG_FILE`, `ACTIVE_ANALYSIS_FILE`, `ACTIVE_PROMPT_FILE`, `ACTIVE_RESULT_FILE`, `SLEEP_PID`, then implement to that note. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

**Key specifics to preserve**

- `WATCHDOG_PID` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE_PID` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `RESULT_FDS_OPEN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `LOG_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ACTIVE_ANALYSIS_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ACTIVE_PROMPT_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ACTIVE_RESULT_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SLEEP_PID` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cleanup_analysis_resources` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `stop_claude_process` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: cleanup

_Source area: `agents/observer-loop.sh`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: cleanup**, write the expected behaviour down first in terms of `SLEEP_PID`, `PID_FILE`, `TERM`, `SESSION_LEASE_DIR`, `OBSERVATIONS_FILE`, `cleanup_analysis_resources`, `file_mtime_epoch`, `has_active_session_leases`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Implementation unit: file_mtime_epoch

_Source area: `agents/observer-loop.sh`._

Start **Implementation unit: file_mtime_epoch** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `SESSION_LEASE_DIR`, `OBSERVATIONS_FILE`, `ACTIVITY_FILE`, `file_mtime_epoch`, `has_active_session_leases`, `latest_activity_epoch`, `observations_epoch`, `activity_epoch` must keep their documented meaning.

## Implementation unit: has_active_session_leases

_Source area: `agents/observer-loop.sh`._

Start **Implementation unit: has_active_session_leases** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `SESSION_LEASE_DIR`, `OBSERVATIONS_FILE`, `ACTIVITY_FILE`, `IDLE_TIMEOUT_SECONDS`, `has_active_session_leases`, `latest_activity_epoch`, `observations_epoch`, `activity_epoch` must keep their documented meaning.

## Implementation unit: latest_activity_epoch

_Source area: `agents/observer-loop.sh`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: latest_activity_epoch**, write the expected behaviour down first in terms of `OBSERVATIONS_FILE`, `ACTIVITY_FILE`, `IDLE_TIMEOUT_SECONDS`, `LOG_FILE`, `latest_activity_epoch`, `observations_epoch`, `activity_epoch`, `file_mtime_epoch`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `OBSERVATIONS_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ACTIVITY_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `IDLE_TIMEOUT_SECONDS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `LOG_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `latest_activity_epoch` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `observations_epoch` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `activity_epoch` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `file_mtime_epoch` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `exit_if_idle_without_sessions` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `has_active_session_leases` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
