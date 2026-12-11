# Treasury / Financial Accounts

Distilled from Stripe's `stripe-best-practices` skill in stripe/ai (read 2026-11-16).

## v2 Financial Accounts API

For embedded financial accounts (bank accounts, account and routing numbers, money movement), use the **v2 Financial Accounts API** (`POST /v2/core/vault/financial_accounts`). This is required for new integrations. See Stripe's Treasury for platforms overview for the concepts and guides.

## Legacy v1 Treasury

Do not use the v1 Treasury Financial Accounts API (`POST /v1/treasury/financial_accounts`) for new integrations. Existing v1 integrations continue to work — migration is a separate, deliberate decision, not something to do silently during another task.
