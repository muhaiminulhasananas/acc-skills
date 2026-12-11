# Common Workflow Patterns (n8n Skills)

Source: the 6 common patterns from haunchen/n8n-skills' skill generator, plus the shape of its 20 curated templates. Each pattern lists nodes, the data that flows, and the error handling. Start from a pattern when it fits — never design from scratch what a pattern already solves.

## 1. HTTP Data Fetching

Fetch from an API, shape the data, act on it.

- **Nodes:** Schedule Trigger (or Webhook) → HTTP Request → Set → IF → destination
- **Data:** API response JSON → `Set` keeps only the fields the destination needs → `IF` filters out unusable rows.
- **Error handling:** HTTP Request retries (3, backoff); IF guard drops empty responses before they reach the destination.
- **ShopExample example:** Every morning, fetch the day's pending orders from the ShopExample backend API and write a summary row to Google Sheets.

## 2. Email Automation

Watch an inbox, filter, reply or forward.

- **Nodes:** Email Trigger (IMAP) → IF → Gmail → (optional) Google Sheets log
- **Data:** subject, sender, body → `IF` matches the keyword/sender → `Gmail` replies or forwards.
- **Error handling:** log every processed email id to Sheets first, so a re-run never replies twice.
- **ShopExample example:** A supplier emails a price list; the workflow saves the attachment to Google Drive and notifies the user on Telegram.

## 3. Database Synchronisation

Keep two systems in agreement on a schedule.

- **Nodes:** Schedule Trigger → source read (HTTP Request / Postgres / Google Sheets) → Code or Set (transform) → Merge (by key) → destination write
- **Data:** rows from the source → transformed to the destination's shape → `Merge` by id so existing rows update instead of duplicating.
- **Error handling:** run in Split In Batches for large tables; stop and log on the first failed batch instead of half-syncing.
- **ShopExample example:** Nightly sync of delivered orders from the app database into the finance Sheet, matched by `order_id`.

## 4. Webhook Processing

Receive an external event, process it, notify.

- **Nodes:** Webhook → IF → Set → destination (Google Sheets / Telegram / Slack)
- **Data:** webhook payload JSON → `IF` branches on the event type → `Set` builds the exact message/row.
- **Error handling:** respond to the webhook fast (return 200 before slow work, or use a Wait node); Error Trigger notifies the user if the destination write fails.
- **ShopExample example:** New order webhook → IF (quick vs express delivery) → Sheets row + Telegram message to the rider group. This is the flagship ShopExample flow.

## 5. AI Assistant Integration

Let a model act with tools and memory.

- **Nodes:** Chat Trigger (or Webhook) → AI Agent → OpenAI (model) + tools (HTTP Request, Google Sheets, Calculator) → Set (format answer)
- **Data:** user message → agent picks tools → tool results return to the agent → final answer text.
- **Error handling:** cap tool calls per run; set a fallback reply when the model errors; never let the agent send messages or charge anything without an approval step in the flow.
- **ShopExample example:** A support chatbot that answers "where is my order?" by looking the order up in Sheets — read-only tools only.

## 6. File Processing

Watch a folder, extract, move on.

- **Nodes:** Google Drive Trigger → Extract from File → Code/Set → Move Binary Data → Dropbox / Google Drive
- **Data:** new file → extracted text/rows → transformed → stored in the destination.
- **Error handling:** move failed files to a quarantine folder instead of deleting them; log the filename in Sheets.
- **ShopExample example:** Supplier invoices dropped in Drive get their totals extracted into the finance Sheet.

## Pattern selection rule

- One trigger, one destination, no branching → pattern 2 or 4, quick tier.
- Branching or a calculation → pattern 1 or 4, standard tier.
- Money, customer messages, or orders → standard or deep tier, always with the error handling listed above.
- If no pattern fits, the design phase builds a custom flow — and says so in the design.
