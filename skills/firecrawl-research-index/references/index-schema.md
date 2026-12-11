# Index schema

## `manifest.json`

One manifest per index, at `~/workspace/research-index/<slug>/manifest.json`.
Created by phase 2, updated by phase 4. Provenance is never rewritten.

```json
{
  "slug": "supabase-auth",
  "corpus": "docs.supabase.com/auth",
  "provenance": "keyless-browser",
  "created": "2026-11-16",
  "updated": "2026-11-16",
  "stale": false,
  "budgets": {"pages": 20, "credits": 50, "questions": 5},
  "tier": "standard",
  "pages": [
    {"file": "pages/01.md", "url": "https://docs.supabase.com/auth/otp", "fetched": "2026-11-16", "title": "Email OTP"}
  ],
  "failed": [
    {"url": "https://docs.supabase.com/auth/old-page", "reason": "404"}
  ],
  "credits_spent_total": 0,
  "questions": ["How does email OTP login work?"]
}
```

Field rules:

- `provenance` — `firecrawl` or `keyless-browser`. Set once at build time,
  never changed by a refresh.
- `stale` — `true` when the index is past its fresh window (see phase 4).
- `failed` — every URL that could not be indexed, with the reason. A failed
  URL is never listed under `pages`.
- `credits_spent_total` — cumulative Firecrawl credits for this index.
  `0` on the keyless path.

## Page file (`pages/<n>.md`)

```markdown
---
source_url: https://docs.supabase.com/auth/otp
fetched: 2026-11-16
title: Email OTP
---

<cleaned markdown content>
```

## Answer file (`answers/<slug>-<date>.md`)

Answer-first, then findings with citations (page file + URL + fetched
date), then killed/unverified claims, then run stats and "what I did not
check". The file header states provenance (`firecrawl` or
`keyless-browser`) on the first line.
