# Run Contract — Notion Knowledge Capture

The deterministic contract every capture and review run follows. If a step cannot be done, the run reports it — it never pretends.

## Run shape

| Step | Phase | Gate |
|---|---|---|
| 1. Capture raw, verbatim | capture | ≤ 1 min, ≤ 1 page per item, ≤ 5 items per turn |
| 2. Search Notion (≤ 3 searches) + classify | classify | No duplicate may be created |
| 3. Structure into the type template | structure | No fact may be invented; empty fields stay empty |
| 4. Fetch schema → write → link → fetch-back | write | A page is "saved" only after fetch-back confirms it |
| 5. Weekly: triage inbox, refresh stale, link orphans | review | ≤ 30 min, ≤ 5 items per bucket |

## Fixed budgets

- Quick-capture: ≤ 1 minute per item.
- Searches per capture: ≤ 3 `notion-search` calls.
- Searches per retrieval question: ≤ 3.
- Pages created per capture: ≤ 5.
- Inbox triage per review batch: ≤ 5.
- Stale pages per review: ≤ 5. Orphans per review: ≤ 5.
- Weekly review total: ≤ 30 minutes.
- Failed write retries: 1. Failed search retries: 1. Then stop and report.

## Verification gates

1. **Search gate (Phase 2):** no new page without a prior `notion-search`. Evidence: the search query and the hit list (or "no hit").
2. **Schema gate (Phase 4):** no write without a prior `notion-fetch` of the target database. Evidence: the `collection://` ID and exact property names used.
3. **Fetch-back gate (Phase 4):** no "saved" claim without a fetch-back. Evidence: title + properties as returned.
4. **Fidelity gate (Phase 3):** every command, number, date, and name in the draft traceable to the source. Evidence: "copied verbatim: yes" in the return.
5. **Staleness gate (Phase 5):** any retrieved page older than 90 days on a fast-moving topic is flagged, never presented as current.

## Return schemas

Each phase returns its own schema (see its SKILL.md). The whole run returns the main skill's "Captured" block. A run that hits a budget or a gate reports exactly where it stopped and what is left — never a partial success presented as complete.

## Salvage paths

| Failure | Salvage |
|---|---|
| No inbox found and page creation fails | Save to `~/workspace/captures/<YYYY-MM-DD>-<slug>.md`, report the path, never claim Notion |
| Search returns nothing after 3 tries | Proceed as "no hit", say so |
| Write fails once | Retry once; second failure stops the phase with a report |
| Connector `not_connected` / repeated 401 | Run `status`; tell the user to re-authorise Notion; stop |
| Database missing | Note it, ask the user for approval to create it |
| Source contradicts itself | Draft both versions, flag the contradiction, ask the user |
| Material contains a secret | Stop, tell the user, do not save it |

## Language rule

- HSC Chemistry material: Bengali script throughout (titles, headings, tags, body). Chemical symbols/formulas unchanged.
- ShopExample and Skill Library material: the language the user used.
- Review reports to the user: Bengali for study material, otherwise the user's language.
