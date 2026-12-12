# continuous-learning-v2 — detailed reference 17

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: test_parse_created_date_falls_back_to_mtime

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_parse_created_date_falls_back_to_mtime**, the concrete surface is `MonkeyPatch`, `test_parse_created_date_falls_back_to_mtime`, `tmp_path`, `write_text`, `st_mtime`, `test_parse_created_date_missing_file_returns_none`, `test_pending_fractional_created_date_expires`, `age_days`.

**Key specifics to preserve**

- `MonkeyPatch` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_created_date_falls_back_to_mtime` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `st_mtime` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_parse_created_date_missing_file_returns_none` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_pending_fractional_created_date_expires` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `age_days` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_parse_created_date_missing_file_returns_none

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_parse_created_date_missing_file_returns_none** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `MonkeyPatch`, `test_parse_created_date_missing_file_returns_none`, `tmp_path`, `test_pending_fractional_created_date_expires`, `write_text`, `age_days`, `parent_dir`, `test_cmd_prune_dry_run_keeps_files` must keep their documented meaning.

## Implementation unit: test_pending_fractional_created_date_expires

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Implementation unit: test_pending_fractional_created_date_expires**, write the expected behaviour down first in terms of `MonkeyPatch`, `test_pending_fractional_created_date_expires`, `tmp_path`, `write_text`, `age_days`, `parent_dir`, `test_cmd_prune_dry_run_keeps_files`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Implementation unit: _pending_item

_Source area: `scripts/test_parse_instinct.py`._

Learned behaviour must stay inspectable, scoped and reversible. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another. Applied to **Implementation unit: _pending_item**, the concrete surface is `SimpleNamespace`, `age_days`, `parent_dir`, `test_cmd_prune_dry_run_keeps_files`, `tmp_path`, `write_text`, `max_age`, `dry_run`.

## Implementation unit: test_cmd_prune_dry_run_keeps_files

_Source area: `scripts/test_parse_instinct.py`._

**Implementation unit: test_cmd_prune_dry_run_keeps_files** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `SimpleNamespace`, `test_cmd_prune_dry_run_keeps_files`, `tmp_path`, `write_text`, `max_age`, `dry_run`, `cmd_prune`, `test_cmd_prune_deletes_only_expired`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

**Key specifics to preserve**

- `SimpleNamespace` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_cmd_prune_dry_run_keeps_files` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tmp_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `write_text` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `max_age` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dry_run` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cmd_prune` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test_cmd_prune_deletes_only_expired` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: test_cmd_prune_deletes_only_expired

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_cmd_prune_deletes_only_expired** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `SimpleNamespace`, `test_cmd_prune_deletes_only_expired`, `tmp_path`, `write_text`, `max_age`, `dry_run`, `cmd_prune`, `test_cmd_prune_quiet_suppresses_output` must keep their documented meaning.

## Implementation unit: test_cmd_prune_quiet_suppresses_output

_Source area: `scripts/test_parse_instinct.py`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Implementation unit: test_cmd_prune_quiet_suppresses_output**, the concrete surface is `SimpleNamespace`, `test_cmd_prune_quiet_suppresses_output`, `tmp_path`, `write_text`, `max_age`, `dry_run`, `cmd_prune`, `test_cmd_prune_empty_pending_nothing_to_do`.

## Implementation unit: test_cmd_prune_empty_pending_nothing_to_do

_Source area: `scripts/test_parse_instinct.py`._

Start **Implementation unit: test_cmd_prune_empty_pending_nothing_to_do** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `30 days`, `SimpleNamespace`, `test_cmd_prune_empty_pending_nothing_to_do`, `max_age`, `dry_run`, `cmd_prune` must keep their documented meaning.

## Command and environment surface of test_parse_instinct.py

_Source area: `scripts/test_parse_instinct.py`._

Start **Command and environment surface of test_parse_instinct.py** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `--force`, `CLAUDE_PROJECT_DIR`, `GLOBAL`, `GLOBAL_EVOLVED_DIR`, `GLOBAL_INHERITED_DIR`, `GLOBAL_OBSERVATIONS_FILE`, `GLOBAL_PERSONAL_DIR`, `HOMUNCULUS_DIR` must keep their documented meaning.

## Implementation unit: _clv2_resolve_homunculus_dir

_Source area: `scripts/lib/homunculus-dir.sh`._

**Implementation unit: _clv2_resolve_homunculus_dir** is where this skill earns its keep: learned behaviour must stay inspectable, scoped and reversible. The identifiers that pin it down are `CLV2_HOMUNCULUS_DIR`, `XDG_DATA_HOME`, `HOME`. Small atomic lessons with evidence and confidence beat opaque memory: a human can read, edit, promote or delete each one, and project scope prevents one codebase's habits contaminating another.

## Command and environment surface of homunculus-dir.sh

_Source area: `scripts/lib/homunculus-dir.sh`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Applied to **Command and environment surface of homunculus-dir.sh**, the concrete surface is `CLV2_HOMUNCULUS_DIR`, `XDG_DATA_HOME`.

**Key specifics to preserve**

- `CLV2_HOMUNCULUS_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `XDG_DATA_HOME` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _is_windows_app_installer_stub

_Source area: `hooks/observe.sh`._

**Implementation unit: _is_windows_app_installer_stub** is where this skill earns its keep: configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. The identifiers that pin it down are `command -v`, `LOCALAPPDATA`, `BASH_CMDS`, `BASH_VERSINFO`, `WindowsApps`, `AppInstallerPythonRedirector`. Keep secrets out of the repository and document every variable beside a safe placeholder.

**Key specifics to preserve**

- `command -v` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `LOCALAPPDATA` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `BASH_CMDS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `BASH_VERSINFO` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `WindowsApps` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `AppInstallerPythonRedirector` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _clv2_pick_install_manager_launcher

_Source area: `hooks/observe.sh`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Implementation unit: _clv2_pick_install_manager_launcher**, write the expected behaviour down first in terms of `LOCALAPPDATA`, `PYTHON_MANAGER_DEFAULT`, `WindowsApps`, `python in`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

**Key specifics to preserve**

- `LOCALAPPDATA` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `PYTHON_MANAGER_DEFAULT` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `WindowsApps` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `python in` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Implementation unit: _clv2_pick_python_cmd

_Source area: `hooks/observe.sh`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **Implementation unit: _clv2_pick_python_cmd**, the concrete surface is `CLV2_PYTHON_CMD`, `PYTHON_CMD`.
