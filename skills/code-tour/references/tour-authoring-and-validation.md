# Tour authoring and validation, in depth

Companion to the main skill: persona sizing, the `ref` trap, step-type
selection, description writing, and a mechanical validation pass. The output
is always a CodeTour `.tour` JSON file under `.tours/`; this skill never
modifies source code.

## When a tour is the wrong artifact

| Situation | Better route |
|---|---|
| One-off explanation in chat suffices | Answer directly |
| Prose documentation wanted | Repo docs / documentation lookup |
| Implementation or refactoring requested | Do the work |
| Broad onboarding with no guided artifact | Codebase-onboarding skill |
| Reusable guided path through real files | This skill |

Good fits: onboarding a maintainer, architecture walkthrough of one service
or package, PR-review tour anchored to changed files, RCA tour along a
failure path, security tour of trust boundaries and checks, "explain how X
works" where the explanation should be replayable.

## Discover before writing

Read the README, package/app entry points, folder structure, relevant config,
and — for PR tours — the changed-file list. Do not draft steps until the shape
of the code is understood; tours written from filenames alone produce generic
descriptions and wrong anchors.

## Persona and depth

Infer the reader from the request wording; depth follows persona.

| Request shape | Persona slug | Steps |
|---|---|---|
| "onboarding", "new joiner" | `new-joiner` | 9–13 |
| "quick tour", "vibe check" | `vibecoder` | 5–8 |
| "architecture" | `architect` | 14–18 |
| "tour this PR" | `pr-reviewer` | 7–11 |
| "why did this break" | `rca-investigator` | 7–11 |
| "security review" | `security-reviewer` | 7–11 |
| "explain how this feature works" | `feature-explainer` | 7–11 |
| "debug this path" | `bug-fixer` | 7–11 |

File naming is deterministic: `.tours/<persona>-<focus>.tour`. Keep step count
proportional to repo size and persona; cut aggressively for quick tours. For
monorepos, scope to the relevant packages instead of touring everything. For
PR tours, cover changed files first.

## Anchors: verify, never guess

Every path and line must be real: file exists, line in range, selection block
exactly as claimed. For volatile files prefer a `pattern` anchor (a stable
string such as an exported class declaration) over a line number that will
drift. The first step must anchor to a real file or directory — never a
content-only opener.

## The `ref` field (the common silent failure)

`ref` binds the tour to a git branch or commit. When it differs from the
reader's checkout, CodeTour opens each step's file from that revision, not
from disk. A file absent at that revision fails with "The editor could not be
opened because the file was not found" even though it sits in the working
tree; the tour and comments still render, so the cause is easy to miss.

| Tour type | `ref` choice |
|---|---|
| PR tour | The PR branch — never the base branch (new files do not exist on base yet) |
| Onboarding / architecture | The branch readers will be on (often `main`), or omit |
| Unsure | Omit it, so files read straight from disk |

Before finishing, confirm every step's file exists at the chosen `ref`
(e.g. `git cat-file -e <ref>:<path>` per step, or `git ls-tree -r --name-only <ref>`).

## Step types and when each earns its place

- **Content** (`title` + `description` only): sparingly, typically the closing
  "next steps" step. Never first.
- **Directory** (`directory`): orientation to a module before diving in.
- **File + line** (`file`, `line`): the default workhorse.
- **Selection** (`file`, `selection.start/end` with `line`/`character`): when
  one block matters more than the whole file.
- **Pattern** (`file`, `pattern`): drift-resistant anchor for volatile files.
- **URI** (`uri`): PR, issue, or external doc worth opening mid-tour.

A minimal valid tour carries `$schema` (`https://aka.ms/codetour-schema`),
`title`, `description`, optional `ref`, and `steps`. Example shape: directory
step for `src`, file+line at the server entry, file+line at the payments
router, content step closing with what the reader can now trace.

## Writing descriptions: SMIG

Each description answers four things, compactly and grounded in the actual
code: **Situation** (what you are looking at), **Mechanism** (how it works),
**Implication** (why it matters to this persona), **Gotcha** (what a smart
reader might miss). Generic filler ("this file handles auth") fails the
mechanism and gotcha tests; name the concrete call path or pattern instead.

## Narrative arc

Default shape: orientation → module map → core execution path → edge case or
gotcha → closing/next move. Steps should depend on each other like a path,
not inventory files. Close with what the reader can now do, not a recap.
Anti-patterns and fixes: flat listing → story with dependency; generic text →
concrete path; guessed anchors → verify; too many steps → cut; content-only
opener → anchor it; persona mismatch → write for the actual reader.

## Mechanical validation script (own implementation)

Run something equivalent before delivering; adapt paths to the repo.

```python
import json, pathlib, subprocess, sys

tour_path = pathlib.Path(sys.argv[1])
tour = json.loads(tour_path.read_text())
root = pathlib.Path.cwd()
ref = tour.get("ref")
problems = []

if not tour.get("steps"):
    problems.append("no steps")
first = tour["steps"][0] if tour.get("steps") else {}
if not any(k in first for k in ("file", "directory")):
    problems.append("first step is not anchored to a file/directory")

for i, step in enumerate(tour.get("steps", []), 1):
    for key in ("file", "directory"):
        rel = step.get(key)
        if not rel:
            continue
        if ref:
            ok = subprocess.run(
                ["git", "cat-file", "-e", f"{ref}:{rel}"],
                capture_output=True).returncode == 0
            if not ok:
                problems.append(f"step {i}: {rel} missing at ref {ref}")
        elif not (root / rel).exists():
            problems.append(f"step {i}: {rel} missing on disk")
    if step.get("file") and "line" in step and not ref:
        lines = (root / step["file"]).read_text(errors="ignore").splitlines()
        if not 1 <= step["line"] <= len(lines):
            problems.append(f"step {i}: line {step['line']} out of range")
    if step.get("pattern") and step.get("file") and not ref:
        if step["pattern"] not in (root / step["file"]).read_text(errors="ignore"):
            problems.append(f"step {i}: pattern not found in {step['file']}")

print("\n".join(problems) if problems else "tour OK")
sys.exit(1 if problems else 0)
```

Edge cases this catches: renamed files after a refactor, PR tours pointed at
the base branch, selections past end-of-file, patterns broken by a rename.
It cannot judge narrative quality — re-read the tour as the persona and check
each step answers "why am I here, where next".

## Related skills

`codebase-onboarding` for prose ramp-up, `coding-standards` for conventions a
tour may reference, `council` for multi-perspective review; format upstream
is `microsoft/codetour`.
