---
name: slicing-map
description: "Phase 2 of slicing-code-context: build the repo map for the anchor neighbourhood only — import graph plus symbol index, language-agnostic via grep with Python AST where available. Use after scope, before any expansion."
---

# Phase 2 — Map

Build the map of the anchor neighbourhood: which files import which, and where every relevant symbol is defined. Map only the neighbourhood — never the whole repo.

## Inputs

- The phase 1 return: anchors, tier, repo root.

## Steps

1. **Locate each anchor on disk** with `grep -rn` (or `git grep` in a git repo). One grep per anchor, exact name first, then a case-insensitive fallback only if the exact grep returns nothing. Record `file:line` for every hit. An anchor with zero hits is dropped from the map and reported as NOT FOUND — never guessed.
2. **Build the import graph around the anchors only.**
   - Python: `python3 -c "import ast,sys; ..."` or `grep -rn "^import \|^from "` on the anchor files; parse with the `ast` module where possible (the genpark original's one good idea: `ast.parse` + a regex fallback when parsing fails).
   - TypeScript / JavaScript / Kotlin / other languages: `grep -rn "import \|require("` on the anchor files. No language gets a whole-repo parse — only anchor files and their direct imports.
   - Record edges as `file A imports file B`, with the imported symbol names where the import names them.
3. **Build the symbol index for anchor files + their direct imports.** For each file, list top-level definitions only: function names, class names (with method names), route/handler names, and their line numbers. Use `grep -n "^def \|^class \|^fun \|^function \|^export "` per language, or `ast` for Python. Do not read file bodies in this phase.
4. **Write the map to disk:** `~/workspace/slices/<task-slug>/MAP.md` — anchors with `file:line`, import edges, symbol index. The map is the evidence the next phase expands from; expansion never re-greps what the map already holds.

## Return schema (hand to phase 3)

```json
{
  "anchors_found": [{"anchor": "<value>", "file": "<path>", "line": 0}],
  "anchors_not_found": ["<value>"],
  "import_edges": [{"from": "<file>", "to": "<file>", "symbols": ["<name>"]}],
  "symbol_index": [{"file": "<path>", "symbols": [{"name": "<name>", "kind": "function | class | method | route", "line": 0}]}],
  "map_file": "~/workspace/slices/<task-slug>/MAP.md"
}
```

## Rules

- Never read a file body in this phase — `grep` line numbers and definitions only. Bodies are read in phase 3, and only for symbols the expansion keeps.
- Never map the whole repo. If the anchor neighbourhood keeps growing past ~30 files before expansion even starts, stop and re-scope: the anchors are wrong or the tier is wrong.
- Excluded always: vendored code, generated files, `node_modules/`, `.venv/`, build output, lockfiles. If a grep hit lands in one of those, it does not count as an anchor hit.
- Never claim what wasn't run: every `file:line` comes from a grep result in this run, not from memory.
