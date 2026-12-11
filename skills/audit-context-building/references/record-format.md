# Record Format — Audit Context Building

Adapted from Trail of Bits `ANALYSIS_FORMAT.md` (the per-function record format
of the `audit-context-building` original). The format never changes; what fills
each slot changes with the target mode. Mode A: the item is one context item.
Mode B: the item is one function or logical block of code.

One document per item, sections in this order, separated by `---`:

```markdown
## `<item-name>` in path/to/location (L40-L88)

**Purpose:** Its role in the task or system and what breaks without it.

**Inputs & Assumptions:**
- `param` (type): what it is. Trust: untrusted | semi-trusted | trusted.
- Implicit: state read, caller identity, environment, clock.
- Preconditions: what must hold on entry, and what establishes each.
  Write `nothing found` where nothing establishes one.

**Outputs & Effects:**
- Returns, state writes, events or messages, external interactions,
  postconditions.

**Block-by-Block:**

```language
// L52-L54
<the content>
```
- **What:** one sentence.
- **Why here:** what its position in the order buys.
- **Assumes:** what must hold for it to be correct.
- **Establishes:** the invariant it creates, if any.
- **Depended on by:** the later logic that rests on it.

**Cross-Item Dependencies:**
- Reference `name` (internal | external-source-available | external-black-box):
  what this item depends on it to establish, and on which paths.
- Referenced by: who reaches this, and what they assume it enforces.
- Shared state: which other items touch it.
- Invariant couplings: how this item's invariants interact with the system's.

**Open Questions:**
- unclear; need to inspect X
```

## Conventions

- Cite locations as `file:line` or `L45` / `L98-L102`. Label content blocks
  with the language. For every assumption, say what makes it true — and write
  `nothing found` when nothing does.
- Spend words where the item earns them. References out, and anything that
  changes stored data, deserve real attention; three lines that copy a value
  deserve three lines back. There is no minimum number of anything. Padding a
  section to hit a count produces text that looks like analysis and is not.
- Leave a section out only when it is genuinely empty, and say so: "No external
  references." A missing section could mean "none" or "never checked", and the
  reader cannot tell which.
- Every claim either cites a location or sits in Open Questions. Follow every
  path through each referenced item, not only the one that succeeds. If
  something written earlier turns out to be wrong, fix it where it stands and
  say what changed.
- Cut the hedges. "Probably", "seems to", and "should be" each become either a
  claim with a location or an open question.
- Finishing with open questions is a complete analysis. Finishing with open
  questions never written down is not.

## Compact record (what returns to the main context)

The full record lives on disk; only this returns:

```yaml
item: <location>
record_path: <file the full record was written to>
purpose_one_line: <one line>
assumptions_total: <n>
nothing_found: [<assumption names>]
dependencies_total: <n>
dependencies: [<name>: resolved | black-box | broken]
trust: trusted | semi-trusted | untrusted
staleness: current | stale | unchecked
open_questions: [<each naming what would settle it>]
```
