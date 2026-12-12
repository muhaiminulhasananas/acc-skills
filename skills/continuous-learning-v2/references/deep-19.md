# continuous-learning-v2 — detailed reference 19

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: exit_if_idle_without_sessions

_Source area: `agents/observer-loop.sh`._

Start **Implementation unit: exit_if_idle_without_sessions** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `IDLE_TIMEOUT_SECONDS`, `LOG_FILE`, `SIGUSR1`, `exit_if_idle_without_sessions`, `has_active_session_leases`, `last_activity`, `now_epoch`, `idle_for` must keep their documented meaning.

## Implementation unit: wait_for_claude_analysis

_Source area: `agents/observer-loop.sh`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: wait_for_claude_analysis**, the concrete surface is `SIGUSR1`, `OBSERVATIONS_FILE`, `MIN_OBSERVATIONS`, `PROJECT_NAME`, `LOG_FILE`, `CLV2_IS_WINDOWS`, `ECC_OBSERVER_ALLOW_WINDOWS`, `wait_for_claude_analysis`.

**Key specifics to preserve**

- `SIGUSR1` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `OBSERVATIONS_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MIN_OBSERVATIONS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PROJECT_NAME` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `LOG_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_IS_WINDOWS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ECC_OBSERVER_ALLOW_WINDOWS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `wait_for_claude_analysis` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `child_pid` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `wait_status` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: analyze_observations

_Source area: `agents/observer-loop.sh`._

**Implementation unit: analyze_observations** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `OBSERVATIONS_FILE`, `MIN_OBSERVATIONS`, `PROJECT_NAME`, `LOG_FILE`, `CLV2_IS_WINDOWS`, `ECC_OBSERVER_ALLOW_WINDOWS`, `SCRIPT_DIR`, `analyze_observations`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: on_usr1

_Source area: `agents/observer-loop.sh`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: on_usr1**, write the expected behaviour down first in terms of `SLEEP_PID`, `ANALYZING`, `PENDING_ANALYSIS`, `LOG_FILE`, `USR1_FIRED`, `LAST_ANALYSIS_EPOCH`, `ANALYSIS_COOLDOWN`, `USR1`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Command and environment surface of observer-loop.sh

_Source area: `agents/observer-loop.sh`._

**Command and environment surface of observer-loop.sh** is where this skill earns its keep: configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. The identifiers that pin it down are `--allowed`, `--max-turns`, `--model`, `--print`, `--quiet`, `ACTIVE_ANALYSIS_FILE`, `ACTIVE_PROMPT_FILE`, `ACTIVE_RESULT_FILE`. Keep secrets out of the repository and document every variable beside a safe placeholder.

**Key specifics to preserve**

- `--allowed` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--max-turns` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--model` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--print` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--quiet` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ACTIVE_ANALYSIS_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ACTIVE_PROMPT_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ACTIVE_RESULT_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ACTIVITY_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ANALYSIS_COOLDOWN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: get_idle_seconds

_Source area: `agents/session-guardian.sh`._

Start **Implementation unit: get_idle_seconds** from the contract, not from habit. Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Concretely, `MINGW`, `MSYS`, `CYGWIN`, `LASTINPUTINFO`, `NoProfile`, `NonInteractive`, `MemberDefinition`, `DllImport` must keep their documented meaning.

**Key specifics to preserve**

- `MINGW` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MSYS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CYGWIN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `LASTINPUTINFO` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `NoProfile` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `NonInteractive` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MemberDefinition` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `DllImport` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GetLastInputInfo` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `StructLayout` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Command and environment surface of session-guardian.sh

_Source area: `agents/session-guardian.sh`._

Start **Command and environment surface of session-guardian.sh** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `--show-toplevel`, `ACTIVE_END`, `ACTIVE_START`, `CYGWIN`, `INTERVAL`, `LASTINPUTINFO`, `LOG_PATH`, `MAX_IDLE` must keep their documented meaning.

## Implementation unit: write_guard_sentinel

_Source area: `agents/start-observer.sh`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. For **Implementation unit: write_guard_sentinel**, write the expected behaviour down first in terms of `SENTINEL_FILE`, `PID_FILE`, `PROJECT_NAME`, `OBSERVER_INTERVAL_MINUTES`, `MIN_OBSERVATIONS`, `OBSERVER_ENABLED`, `CONFIG_FILE`, `PYTHON_CMD`, then implement to that note. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

**Key specifics to preserve**

- `SENTINEL_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PID_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PROJECT_NAME` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `OBSERVER_INTERVAL_MINUTES` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MIN_OBSERVATIONS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `OBSERVER_ENABLED` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CONFIG_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PYTHON_CMD` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_CONFIG` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CONF` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: stop_observer_if_running

_Source area: `agents/start-observer.sh`._

Learned behaviour must stay inspectable, scoped and reversible. For **Implementation unit: stop_observer_if_running**, write the expected behaviour down first in terms of `PID_FILE`, `PROJECT_NAME`, `OBSERVER_INTERVAL_MINUTES`, `MIN_OBSERVATIONS`, `OBSERVER_ENABLED`, `CONFIG_FILE`, `PYTHON_CMD`, `CLV2_CONFIG`, then implement to that note. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Command and environment surface of start-observer.sh

_Source area: `agents/start-observer.sh`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Command and environment surface of start-observer.sh**, write the expected behaviour down first in terms of `--reset`, `ACTION`, `CLV2_CONFIG`, `CLV2_IS_WINDOWS`, `CLV2_OBSERVER_PROMPT_PATTERN`, `CLV2_OBSERVER_SENTINEL_FILE`, `CLV2_PYTHON_CMD`, `CONFIG_DIR`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

**Key specifics to preserve**

- `--reset` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ACTION` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_CONFIG` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_IS_WINDOWS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_OBSERVER_PROMPT_PATTERN` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_OBSERVER_SENTINEL_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLV2_PYTHON_CMD` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CONFIG_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CONFIG_FILE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `INSTINCTS_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
