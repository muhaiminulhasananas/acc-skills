# Node Reference (n8n Skills)

Source: haunchen/n8n-skills v1.2.0 (n8n v2.38.7, 545 nodes, 20 templates) — its priority tiers and categories, condensed here to the nodes that cover most workflows. Any node not listed here must be looked up live on docs.n8n.io in the run; never invent its parameters.

## How to read this

- **Priority:** tier 1 = essential, memorise these; tier 2 = common integrations; tier 3 = specialised. The original ranks by usage frequency, documentation quality, and community popularity.
- **Credentials:** "yes" means the node cannot run until the user creates that credential inside n8n. Never put a credential value in a file or in chat.

## Tier 1 — Core nodes (essential)

| Node | Type | Purpose | Credentials |
|---|---|---|---|
| HTTP Request | `n8n-nodes-base.httpRequest` | Call any REST API (GET/POST/PUT/DELETE), custom headers, auth | Depends on the API |
| Code | `n8n-nodes-base.code` | Run JavaScript to transform data; one item in, items out | No |
| Webhook | `n8n-nodes-base.webhook` | Receive HTTP requests from outside (trigger) | No (auth optional) |
| Set | `n8n-nodes-base.set` | Rename, add, or remove fields; build the exact output shape | No |
| IF | `n8n-nodes-base.if` | Branch on a condition (true/false outputs) | No |
| Merge | `n8n-nodes-base.merge` | Combine items from two branches (append, merge by key, choose branch) | No |
| Split In Batches | `n8n-nodes-base.splitInBatches` | Process items in small batches (rate limits, large lists) | No |
| Switch | `n8n-nodes-base.switch` | Route to one of several outputs by value | No |
| Schedule Trigger | `n8n-nodes-base.scheduleTrigger` | Start on a cron schedule | No |
| Manual Trigger | `n8n-nodes-base.manualTrigger` | Start by hand (testing) | No |
| Error Trigger | `n8n-nodes-base.errorTrigger` | Start when another workflow fails (workflow-level error path) | No |
| Execute Workflow | `n8n-nodes-base.executeWorkflow` | Call another workflow as a sub-workflow | No |
| Wait | `n8n-nodes-base.wait` | Pause (time, webhook resume, or form resume) | No |
| Stop and Error | `n8n-nodes-base.stopAndError` | Fail deliberately with a message (guard rails) | No |

## Tier 2 — Common integrations

| Node | Type | Purpose | Credentials |
|---|---|---|---|
| Gmail | `n8n-nodes-base.gmail` | Send/read Gmail | Gmail OAuth2 |
| Google Sheets | `n8n-nodes-base.googleSheets` | Read/append/update rows | Google Sheets OAuth2 |
| Google Drive | `n8n-nodes-base.googleDrive` | List/upload/download files | Google Drive OAuth2 |
| Slack | `n8n-nodes-base.slack` | Post messages, react, read channels | Slack API |
| Telegram | `n8n-nodes-base.telegram` | Send messages, listen for bot updates | Telegram Bot API |
| Discord | `n8n-nodes-base.discord` | Post to channels, listen for messages | Discord webhook/bot |
| Notion | `n8n-nodes-base.notion` | Read/write Notion databases and pages | Notion API |
| Airtable | `n8n-nodes-base.airtable` | Read/write Airtable bases | Airtable API |
| GitHub | `n8n-nodes-base.github` | Issues, PRs, repos, releases | GitHub API |
| Postgres | `n8n-nodes-base.postgres` | Run SQL against Postgres (read-only unless the workflow writes) | Postgres |
| MySQL | `n8n-nodes-base.mysql` | Run SQL against MySQL | MySQL |
| Supabase | `n8n-nodes-base.supabase` | Query Supabase tables / auth (community + HTTP fallback) | Supabase API |
| Stripe | `n8n-nodes-base.stripe` | Charges, customers, payment events | Stripe API |
| OpenAI | `@n8n/n8n-nodes-langchain.openAi` | Chat completions, embeddings (AI sub-connections) | OpenAI API |
| AI Agent | `@n8n/n8n-nodes-langchain.agent` | Agent with tools, memory, and a model | Model credential |
| Email Trigger (IMAP) | `n8n-nodes-base.emailReadImap` | Start when a matching email arrives | IMAP |

## Tier 3 — Specialised (use when the job needs them)

| Node | Type | Purpose | Credentials |
|---|---|---|---|
| Webhook Trigger (form) | `n8n-nodes-base.formTrigger` | Start from a submitted n8n form | No |
| Extract from File | `n8n-nodes-base.extractFromFile` | Pull text/data out of PDFs, CSVs, spreadsheets | No |
| Move Binary Data | `n8n-nodes-base.moveBinaryData` | Convert between binary and JSON | No |
| Crypto | `n8n-nodes-base.crypto` | Hash, sign, encrypt | No |
| Date & Time | `n8n-nodes-base.dateTime` | Parse/format dates | No |
| HTML | `n8n-nodes-base.html` | Extract data from HTML pages | No |
| RSS Feed Read | `n8n-nodes-base.rssFeedRead` | Poll an RSS feed (trigger) | No |

## Compatibility rules (from the original's compatibility matrix)

1. Triggers only start a workflow — never place one mid-flow.
2. Main connections carry item arrays between regular nodes. One node emitting 10 items makes the next node run 10 times.
3. AI sub-connections (`ai_languageModel`, `ai_tool`, `ai_memory`, `ai_embedding`) only connect AI nodes to each other — never to a regular node.
4. Check the node's `typeVersion` in the docs before using a parameter — versions change parameter names.
5. Community nodes (30+ packages in the original, e.g. WhatsApp/Evolution API) need installing in n8n first (Settings → Community Nodes) and are outside n8n's official support. Prefer the HTTP Request node against the service's API when a community node looks unmaintained.
