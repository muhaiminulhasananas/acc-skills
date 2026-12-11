# Module file templates

One file per module in the brand directory. Every file keeps the same
spine — verbatim material first, interpretation second — so synthesis can
always trace a claim back to something a participant actually said.

```markdown
# <Module name>
Status: not-started | in-progress | saturated | done
Participants: …
Last updated: …

## Raw
<!-- Exact quotes, stories, numbers. Attribute every line.
     No paraphrase, no tidying grammar. -->

## Synthesis
<!-- Interpretation lives here, clearly separated from Raw. -->
- Candidate formulations (2–3, different registers):
- Open questions to carry forward:
- Contradictions / tensions (within or between participants):
- Bridge: what this module constrains in the next one:
```

## Prompts worth keeping per module

- **Purpose** — "What would still matter if the product changed completely?"
  "What do you refuse to do even when it pays?"
- **Positioning** — "What do clients do today instead of hiring you —
  including nothing?" "Finish: unlike ___, we ___."
- **Audience** — "Describe the last client you'd clone." "Who should
  never hire you, and how do you spot them early?"
- **Personality** — "Walk into the room as the brand." "Admired but
  wrong model — what exactly must we avoid copying?"
- **Voice** — collect real samples: one loved, one hated, with the
  specific sentence that earns each reaction.
- **Narrative** — "Tell the founding story without the polished parts."
  "If you closed in five years, what would customers miss?"
- **Founder vs company** — "What breaks the month you're unreachable?"
  "Evidence, please: do clients buy you or the firm?"
- **Synthesis** — no new interview material except corrections; resolve
  or defer every cross-module tension in a table.

## state.json shape

```json
{
  "session": "<brand>-brand-<YYYY-MM>",
  "outputPath": "<absolute path inside the project>",
  "completedModules": [],
  "inProgressModule": "purpose",
  "nextModule": "positioning",
  "participants": ["founder-a"],
  "lastUpdated": "<ISO-8601>"
}
```
