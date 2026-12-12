
# Validator Implementations and Test Matrix

Reference implementations in your own codebase's idiom — the invariants
matter, not the language. Agent identifiers have a hard maximum of 64
characters from the governing requirement; deployment config may choose a
stricter positive limit but can never raise that boundary, and a non-integer
or boolean limit is a configuration error, not a value to coerce.

```python
import re
_ID = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_-]*$")
HARD_MAX = 64

def checked_agent_id(value, *, configured_max):
    if isinstance(configured_max, bool) or not isinstance(configured_max, int) \
            or not 1 <= configured_max <= HARD_MAX:
        raise RuntimeError("configured agent ID limit must be within 1..64")
    if not isinstance(value, str) or len(value) > configured_max \
            or not _ID.fullmatch(value):
        raise ValueError("invalid agent identifier")
    return value

def required_env(name, environ):
    value = environ.get(name)
    if value is None or not value.strip():
        raise RuntimeError(f"{name} is required")
    return value
```

Filesystem containment, portable across platforms: normalise both separator
styles before inspecting components; reject absolute paths and `..`; reject
per component any `:` (drive-relative / NTFS alternate-data-stream syntax
such as `report.txt:ads`), trailing dot or space (Win32 strips them, so
`name.` and `name` collide), and reserved device names — `CON`, `PRN`,
`AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9` (including superscript-digit
variants), with or without an extension (`nul.txt` is still `NUL`). Then
resolve root and candidate and require component-aware containment.

```python
import re
from pathlib import Path
_RESERVED = re.compile(r"(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(\..*)?",
                       re.IGNORECASE)

def contained_path(workspace: Path, requested: str) -> Path:
    rel = Path(requested.replace("\\", "/"))
    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError("path must be workspace-relative")
    for part in rel.parts:
        if ":" in part or part.endswith((".", " ")) or _RESERVED.fullmatch(part):
            raise ValueError("path component is not portable")
    root = workspace.resolve(strict=True)
    candidate = (root / rel).resolve(strict=False)
    if not candidate.is_relative_to(root):
        raise ValueError("path escapes workspace")
    return candidate
```

URL handling sequence per hop: parse → scheme allowlist → host required →
embedded credentials rejected → private destinations blocked for
attacker-controlled URLs → resolve and pin/verify the connected peer
(rebinding defence) → HTTPS with certificate verification before attaching
credentials → on scheme/origin change strip credentials and reauthorise or
reject. Redirects restart the sequence; they never inherit trust.

## Completion criteria per step

- **Boundaries:** every write, command, network mutation, and credential use
  has one named authorization boundary, with identity/scope, final
  validator, size bounds, audit evidence, and interrupted-operation recovery.
- **Validators:** tests reject empty, oversized, malformed,
  traversal-shaped, credential-bearing, and unauthorized-destination values
  before any side effect; rebinding and cross-origin redirects demonstrably
  cannot carry credentials to an unapproved peer.
- **Filesystem:** sibling-prefix (`/work/app` vs `/work/application`),
  nested `..`, absolute paths, symlink escapes, reserved names, trailing
  dots/spaces, ADS syntax — all rejected, filesystem unchanged — and a valid
  nested workspace path still succeeds.
- **Temp/credentials:** mode checks (`0o600`/`0o700`), forced-error cleanup,
  and log-capture tests prove secrets never persist outside the boundary.
- **Tool output:** oversized, invalid-encoding, terminal-control, malformed
  structured, and normal responses each have deterministic tests; truncation
  markers carry the original byte count; a content hash is kept when
  forensic comparison matters.

Report per verification: command, exit status, rejected input, and observed
absence of the side effect. Activate when building an autonomous agent, tool
gateway, memory service, or agent-to-agent protocol; reviewing code that maps
model output into commands/paths/URLs/credentials/mutations; isolating
tenants/projects/sessions/workspaces in a long-running process; or hardening
temp files, logs, tool responses, and external-content ingestion. Neighbours:
`agent-harness-construction`, `security-review`, `security-scan`.
