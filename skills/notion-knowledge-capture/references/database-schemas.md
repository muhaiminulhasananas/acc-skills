# Database Schemas — Notion Knowledge Capture

Schemas adapted from the GitHub original (`openai/skills`, `notion-knowledge-capture`, `reference/*.md`), re-grounded on Muse's real Notion connector: always `notion-fetch` the live database before writing — the live schema wins over this file. Property names below are the defaults to use when creating a database; if the live database differs, use the live names.

## How to create a database

`notion-create-database` under the collection's parent page, with the properties below. Confirm with the user before creating any database. After creating, `notion-fetch` it and record the `collection://` ID — that ID is what `notion-create-pages` needs as `data_source_id`.

## 1. Documentation database (general)

| Property | Type | Options | Purpose |
|---|---|---|---|
| Title | title | — | Document name |
| Type | select | How-To, Concept, Reference, FAQ, Decision, Post-Mortem | Content type |
| Category | select | ShopExample, HSC Chemistry, Skill Library, General | the user's collections |
| Tags | multi_select | — | Topics, tools, chapter names |
| Status | select | Draft, In Review, Final, Deprecated | Lifecycle |
| Owner | people | — | Maintainer |
| Created | created_time | — | Auto |
| Last Updated | last_edited_time | — | Auto |
| Last Reviewed | date | — | Manual review tracking |

## 2. Decision Log (ADR-style)

| Property | Type | Options | Purpose |
|---|---|---|---|
| Decision | title | — | What was decided |
| Date | date | — | When decided |
| Status | select | Proposed, Accepted, Superseded, Deprecated | Current state |
| Domain | select | Product, Business, Launch, Technology, Study | Category |
| Impact | select | High, Medium, Low | Expected impact |
| Deciders | people | — | Who decided |
| Related Decisions | relation | Links to other decisions | Dependencies |

Content template: Context → Decision → Rationale → Options Considered → Consequences → Implementation.

## 3. FAQ database

| Property | Type | Options | Purpose |
|---|---|---|---|
| Question | title | — | The question, as asked |
| Category | select | ShopExample, HSC Chemistry, Skill Library, General | Topic |
| Tags | multi_select | — | Specific topics |
| Answer Type | select | Quick Answer, Detailed Guide, Link to Docs | Response format |
| Last Reviewed | date | — | When the answer was verified |
| Audience | select | Self, Team, Public | Who may see it |
| Related Questions | relation | Links to related FAQs | Discovery |

Content template: Short Answer → Detailed Explanation → Steps/Solutions → Prevention → Related Questions.

## 4. How-To Guide database

| Property | Type | Options | Purpose |
|---|---|---|---|
| Title | title | — | "How to [Task]" |
| Complexity | select | Beginner, Intermediate, Advanced | Skill level |
| Time Required | number | — | Estimated minutes |
| Prerequisites | relation | Links to other guides | Required knowledge |
| Category | select | ShopExample, HSC Chemistry, Skill Library, General | Topic |
| Last Tested | date | — | When the procedure was verified |
| Tags | multi_select | — | Tools/topics |

Content template: Overview → Prerequisites → Steps → Verification checklist → Troubleshooting → Related docs.

## 5. Learning / Post-Mortem database

| Property | Type | Options | Purpose |
|---|---|---|---|
| Title | title | — | Event or project name |
| Date | date | — | When it happened |
| Type | select | Incident, Project, Experiment, Retrospective | Learning type |
| Severity | select | Critical, Major, Minor | Impact (incidents) |
| Team | people | — | Who was involved |
| Action Items | relation | Links to tasks | Follow-ups |

Content template: What Happened → What Went Well → What Didn't Go Well → Root Causes → Learnings → Action Items. Blameless: systems and processes, never individuals.

## 6. Team Wiki database

| Property | Type | Options | Purpose |
|---|---|---|---|
| Title | title | — | Page name |
| Section | select | Getting Started, Processes, Tools, Reference, Onboarding | Organisation |
| Tags | multi_select | — | Topics |
| Owner | people | — | Maintainer |
| Last Updated | last_edited_time | — | Auto |
| Visibility | select | Private, Shared | Access level |

## 7. Inbox (not a database)

A plain page titled "Inbox" with one child page per unprocessed capture. Each child carries `Source`, `Captured` (date-time), `Status: Unprocessed`. No schema, no properties to maintain — the weekly review files items into the databases above and marks them `Processed`.

## the user's three collections — where each type lives

| Collection | Databases used | Notes |
|---|---|---|
| ShopExample | Decision Log, Documentation, FAQ, Learning | Rollout, competitor, SME grant, launch decisions |
| HSC Chemistry | Documentation, How-To, FAQ | All content in Bengali; tags include chapter names |
| Skill Library | Documentation, Wiki | One page per skill: purpose, trigger, gaps, rebuild notes |

## Best practices (from the original, kept)

1. Start with the Documentation database — most flexible. Add specialised databases only as needs emerge.
2. Keep properties minimal: add one only when a real capture needed it.
3. Use relations to connect related docs; link from hub pages.
4. Review properties quarterly; remove unused ones.
5. Record the schema in the database description.
