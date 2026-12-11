---
name: consolidate
description: "Use in a tool-design run after Contract and Errors, when specs exist for the catalog: decide merge, split, or keep for every tool — build the overlap matrix, apply the consolidation principle and the reduction test, and return the final catalog with a reason for each decision. Never deletes a tool without a stated reason."
---

# Consolidate (Tool Design, Phase 4)

Your job: decide the shape of the catalog. A catalog with overlapping tools makes the agent pick wrong; a catalog with one over-stuffed tool makes the agent parameterise wrong. You decide merge, split, or keep for every tool — with a reason each — and you run the reduction test before any new tool is allowed to survive.

## What you receive

Inventory's overlap report, Contract's spec(s), Errors' lists, and today's date. Read `references/tool-spec-template.md` for the decision rules.

## Steps

### 1. Build the overlap matrix

Rows and columns are the tools in the catalog. Each cell answers: "Could a reasonable request activate both tools?" Mark `overlap` / `distinct` / `unsure`, with one quoted trigger each for every `overlap` or `unsure` cell. An `unsure` cell is not resolved by guessing — it goes to Verify as a test case.

### 2. Apply the merge rule

- Merge when two tools are sequential steps of one workflow (find availability → schedule; validate → execute) or when their activation scenarios are the same. The merged tool handles the whole workflow internally; the narrow tools are deleted.
- Keep separate when the tools do fundamentally different things, serve different contexts, or must be callable independently (a read that must run without the write that usually follows it).
- Record every merge as: tools merged, new tool name, what the merged tool does that the parts could not do alone.

### 3. Apply the split rule

Split a tool when it has more than 10 parameters, more than 5 required parameters, or serves fundamentally different use cases behind one name. Name each half after the job it actually does — if you cannot name the halves, you have not found the split yet.

### 4. Run the reduction test on every surviving tool

Before a tool survives, ask the four questions. A "yes" to any one is a challenge to the tool's existence, not an automatic deletion — but an unchallenged tool is a failure of this phase.

1. Could a primitive already do this (`muse.exec` + `grep`/`cat`/`find`, or an existing connector CLI) over well-documented files?
2. Does this tool constrain reasoning the model could handle on its own (pre-filtering, wrapping, validation the model doesn't need)?
3. Is the team spending more time maintaining this tool's scaffolding than improving outcomes?
4. Would the tool still be needed if the model improved one generation?

If the answer to 1 is yes and the data layer is well documented, delete the tool and record the primitive that replaces it. If safety must constrain the action, or the data is messy, or the domain needs undocumented knowledge — keep the tool and record which of those reasons saved it.

### 5. Final catalog

List every tool with its verdict (`keep` / `merge → <name>` / `split → <names>` / `remove → <primitive or reason>`), one reason per verdict, and the final count. The final catalog must have zero `overlap` cells left in the matrix, or an explicit recorded reason for each remaining overlap.

## Return schema

```json
{
  "overlap_matrix": [{"a": "...", "b": "...", "verdict": "overlap|distinct|unsure", "evidence": "..."}],
  "decisions": [{"tool": "...", "verdict": "keep|merge|split|remove", "target": "...", "reason": "..."}],
  "reduction_tests": [{"tool": "...", "q1_primitive": "yes|no", "q2_constrains": "yes|no", "q3_maintenance": "yes|no", "q4_future_model": "yes|no", "outcome": "..."}],
  "final_catalog": ["tool names"],
  "unresolved_overlaps": [{"tools": ["..."], "reason": "..."}]
}
```

## Rules that never bend

- Never delete a tool without a stated reason and, where one exists, the primitive that replaces it.
- Never merge two tools whose combined parameter count would exceed 10 — that merge creates the over-stuffed tool the split rule exists to prevent. Merge the workflow, not the parameter lists: drop parameters the merged tool can infer or default.
- An overlap you cannot resolve is reported as unresolved with its reason. It is never silently left in the catalog.
- Token discipline: the final catalog is the smallest set with non-overlapping purposes. "More tools" is never the answer to a routing failure — clearer tools are.
