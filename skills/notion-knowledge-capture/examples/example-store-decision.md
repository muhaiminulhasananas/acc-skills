# Example: ShopExample Rollout Decision Captured

**the user's request:** "Save our decision about the ShopExample rollout order in Notion."

## What was captured

From the conversation: ShopExample launches first in example-city–Lalmatia–Mohammadpur–Shyamoli–Farmgate/Kolabagan, then example-port-city in month 11, then Gazipur in month 20. example-region was dropped from the plan because Foodi is entering example-region.

## Workflow

### 1. Search first

```
notion-search: "ShopExample rollout"
notion-search: "example-port-city month 11"
```

Found: an existing ShopExample collection page, but no decision record for the rollout order. No duplicate — proceed to create.

### 2. Classify

- Collection: ShopExample
- Type: Decision (a choice between rollout orders, with reasons)
- Database: Decision Log

### 3. Structure (decision template)

```markdown
## Context
ShopExample must choose where to launch first and in what order to expand. The original business plan said Gulshan–Banani–Baridhara first, then example-region in month 11 and example-port-city in month 19. That order no longer fits: example-region is contested, and the highest orders and profit margin are in the example-city cluster.

## Decision
Launch Phase 1 in example-city–Lalmatia–Mohammadpur–Shyamoli–Farmgate/Kolabagan, then example-port-city in month 11, then Gazipur in month 20. example-region is dropped from the rollout.

## Rationale
- Launch first where orders and profit margin are highest, then expand fast using that profit.
- example-region is dropped because Foodi is entering example-region — direct competition in the launch window.

## Options Considered
### Option A: Original plan — Gulshan–Banani–Baridhara first, example-region month 11, example-port-city month 19
- Pros: Matches the written business plan; premium areas.
- Cons: Lower initial order density than example-city cluster; example-region faces Foodi entry.
- Verdict: Rejected — order density and competition changed the math.

### Option B: example-city cluster first, example-port-city month 11, Gazipur month 20 (chosen)
- Pros: Highest orders and margin first; profit funds fast expansion; example-port-city before Gazipur matches the SME grant form.
- Cons: Business plan §12 finances were built on the old sequence and must be recalculated.
- Verdict: Accepted.

## Consequences
**Positive:**
- Fastest path to profit that funds expansion.
- Rollout matches the SME grant form already submitted in Example Person's name.

**Negative:**
- Business plan still disagrees with the form in 13 places (§12 must be recalculated in Claude for example-port-city month 11 / Gazipur month 20).
- Gazipur targets are not yet set (the form lists the Tongi zone but no targets).

## Implementation
1. Phase 1: example-city cluster launch.
2. Phase 2: Gulshan–Banani (Baridhara served only as express from Gulshan).
3. Month 11: example-port-city. Month 20: Gazipur.
**Owner:** the user (applicant of record: Example Person — the user has no NID yet)

## Success Metrics
- Orders and profit margin in Phase 1 high enough to fund Phase 2 expansion.
- §12 recalculated and plan–form mismatches closed before the 30 November 2026 submission.
```

Properties: Decision = "ShopExample rollout: example-city first, example-port-city month 11, Gazipur month 20", Date = 2026-11-12, Status = Accepted, Domain = Business, Impact = High.

### 4. Write and verify

```
notion-fetch (Decision Log database) → collection://<id>, exact property names
notion-create-pages with parent { data_source_id } → page created
notion-fetch (new page) → title and properties confirmed
```

Linked from the ShopExample collection hub page and from the SME grant-form note.

## Key success factors

- Captured while the context was fresh, with the rejected option and its reasons — not just the winner.
- The negative consequences name the real open work (§12 recalculation, Gazipur targets) instead of hiding it.
- Search-first prevented a duplicate: the old Gulshan-first plan note stays, marked Superseded, with a link to this record.
