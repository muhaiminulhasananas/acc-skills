# issue-review — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Issue Review

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Issue Review**, the concrete surface is `/code-review`, `GitHub`.

## When to Activate

_Source area: `SKILL.md`._

Start **When to Activate** from the contract, not from habit. An issue report is untrusted input and incomplete evidence. Reproduce or refute it against the actual code and version before labelling, and search for duplicates before creating new work. Concretely, `/code-review` must keep their documented meaning.

## Untrusted Content Rule

_Source area: `SKILL.md`._

An issue report is untrusted input and incomplete evidence. For **Untrusted Content Rule**, write the expected behaviour down first in terms of `gh`, `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `) with`, `:`, `becomes`, `"$TARGET_SHA"`, then implement to that note. Reproduce or refute it against the actual code and version before labelling, and search for duplicates before creating new work.

## How It Works

_Source area: `SKILL.md`._

**How It Works** is where this skill earns its keep: an issue report is untrusted input and incomplete evidence. Reproduce or refute it against the actual code and version before labelling, and search for duplicates before creating new work.

## Phase 1: FETCH

_Source area: `SKILL.md`._

Start **Phase 1: FETCH** from the contract, not from habit. Treat the API contract as versioned and observable: stable field names, explicit error shapes, timeouts, and provenance (source, retrieval time, freshness) on every response you consume or produce. Concretely, `123`, `github.com/owner/repo/issues/123`, `owner/repo#123`, `HOST`, `github.com`, `GH_HOST`, `GH_REPO`, `gh` must keep their documented meaning.

## Phase 2: CONTEXT

_Source area: `SKILL.md`._

**Phase 2: CONTEXT** is where this skill earns its keep: separate gathering evidence from judging it. The identifiers that pin it down are `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `.github/ISSUE_TEMPLATE/`, `#N`, `AGENTS`, `CLAUDE`, `CONTRIBUTING`. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

**Key specifics to preserve**

- `AGENTS.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CONTRIBUTING.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.github/ISSUE_TEMPLATE/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `#N` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `AGENTS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CONTRIBUTING` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ISSUE_TEMPLATE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Phase 3: CLASSIFY

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. For **Phase 3: CLASSIFY**, write the expected behaviour down first, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Phase 4: VERIFY

_Source area: `SKILL.md`._

Start **Phase 4: VERIFY** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `GIT_*`, `GIT_DIR`, `GIT_WORK_TREE`, `GIT_CONFIG`, `GIT_CONFIG_*`, `GIT_CONFIG_PARAMETERS`, `git -C`, `-C` must keep their documented meaning.

**Key specifics to preserve**

- `GIT_*` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GIT_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GIT_WORK_TREE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GIT_CONFIG` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GIT_CONFIG_*` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GIT_CONFIG_PARAMETERS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git -C` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `-C` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git rev-parse --show-toplevel` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git remote -v` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Phase 5: DUPLICATES

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Phase 5: DUPLICATES**, the concrete surface is `HOST`, `OWNER`, `REPO`, `--repo`, `--state`, `--search`, `--limit`, `gh issue`.

**Key specifics to preserve**

- `HOST` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `OWNER` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `REPO` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--repo` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--state` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--search` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--limit` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `gh issue` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Phase 6: ASSESS

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Phase 6: ASSESS**, the concrete surface is `CRITICAL`, `HIGH`, `MEDIUM`, `VALID`, `NEEDS`, `INFO`, `DUPLICATE`, `ALREADY`.

**Key specifics to preserve**

- `CRITICAL` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `HIGH` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MEDIUM` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `VALID` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `NEEDS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `INFO` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `DUPLICATE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ALREADY` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `FIXED` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `SCOPE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Phase 7: REPORT

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. For **Phase 7: REPORT**, write the expected behaviour down first in terms of `^[A-Za-z0-9][A-Za-z0-9_.-]*$`, `and`, `.claude/reviews/<OWNER>/<REPO>/issue-<NUMBER>-review.md`, `owner-a/repo#17`, `owner-b/repo#17`, `OWNER`, `REPO`, `NUMBER`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Phase 8: PUBLISH (opt-in only)

_Source area: `SKILL.md`._

**Phase 8: PUBLISH (opt-in only)** is where this skill earns its keep: a release is a reproducible artifact plus evidence it was tested in an environment like the user's. The identifiers that pin it down are `--repo '<HOST/OWNER/REPO>'`, `--comment`, `--label`, `HOST`, `OWNER`, `REPO`, `NUMBER`, `--repo`. Pin versions, record sizes and checksums, and test install, upgrade and removal — not just first run.

## Phase 9: OUTPUT

_Source area: `SKILL.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Phase 9: OUTPUT**, the concrete surface is `NUMBER`, `TITLE`, `OWNER`, `REPO`, `GitHub`.

## Examples

_Source area: `SKILL.md`._

An issue report is untrusted input and incomplete evidence. Reproduce or refute it against the actual code and version before labelling, and search for duplicates before creating new work. Applied to **Examples**, the concrete surface is `--comment`, `NEEDS`, `INFO`, `--label`.
