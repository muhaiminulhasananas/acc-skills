# Build spec: layout, client details, templates

Stack shape: Python · Gemini Flash (free tier) · GitHub Actions (free for
public repos) · Notion/Sheets/Supabase. Three layers — collect → enrich
(score/summarise/classify) → store — plus a JSON feedback file in the repo
as zero-infra learning. Typical asks: job boards scored against a resume,
price-drop alerts, GitHub release summaries, news topic+sentiment,
sports stats to a tracker, events filtered by interest; also Hacker News
funding news, subreddit brand mentions, arXiv papers daily, real-estate
listings under a price cap. A reference-grade agent collects from 4+
sources, batches LLM calls, learns from Applied/Rejected decisions in
Notion, and runs free on Actions.

## Project layout

```text
my-agent/
├── config.yaml            # keywords, filters, priorities (user-tuned)
├── profile/context.md     # resume/interests/criteria the AI scores against
├── scraper/
│   ├── main.py            # orchestrator: scrape -> enrich -> store
│   ├── filters.py         # rule pre-filter, before any AI spend
│   └── sources/<name>.py  # one connector per source
├── ai/
│   ├── client.py          # Gemini REST client, model fallback
│   ├── pipeline.py        # batched analysis
│   ├── jd_fetcher.py      # optional full-content fetch from item URLs
│   └── memory.py          # feedback learning
├── storage/notion_sync.py # or sheets_sync.py / supabase_sync.py
├── data/feedback.json     # decision history, auto-updated, committed back
├── .env.example
├── setup.py               # one-time DB/schema creation
├── enrich_existing.py     # backfill AI scores on old rows
├── requirements.txt
└── .github/workflows/scraper.yml
```

## Connector contract

Every connector returns normalised dicts with at least `name`, `url`,
`date_found` (ISO date, UTC), plus `source` and domain fields; raw
title/link fields are mapped in a `_normalise` step, never leaked upward.
Honest `User-Agent` (e.g. `Mozilla/5.0 (compatible; research-bot/1.0)` or
a named agent with contact), `timeout=15` on fetches, pre-filter
(`is_relevant(title)`) before appending. HTML: BeautifulSoup `lxml`,
card selector like `[class*='listing']`, title from `h2, h3`, relative
hrefs absolutised against the site origin. RSS: `xml.etree` over
`.//item`, `findtext` for title/link/pubDate. Paginated APIs: `page` +
`limit=50` loop, stop on empty results or `has_more` false, with a hard
page cap. Playwright: launch Chromium, `goto`, `wait_for_selector`
(never fixed sleeps), take `page.content()`, parse as HTML. Firecrawl
alternative: `FIRECRAWL_API_KEY` in `.env`/Actions secrets, scrape with
`formats=["html"]`, parse returned HTML — rendered pages without
installing Chromium in CI (~1,000 free credits/month; budget per run).

## Gemini client specifics

Free-tier shape (verify current limits): Flash-class models around
500 requests/day and 1M tokens/day in aggregate marketing terms; per-model
reference table below. Fallback chain on quota exhaustion, cheapest
first: `gemini-2.0-flash-lite` (30 RPM) → `gemini-2.0-flash` (15 RPM) →
`gemini-2.5-flash` (10 RPM) → `gemini-flash-lite-latest`. Client behaviour:
rate-limit spacing between calls (default 7s, configurable), POST to
`generativelanguage.googleapis.com/v1beta/models/<model>:generateContent`
with the key from env (header, never in code/logs), `generationConfig`
with `responseMimeType: application/json`, `temperature: 0.3`,
`maxOutputTokens: 2048` minimum for batches. On 429/404, brief sleep then
next model; other errors return empty rather than crashing the run.
Parsing: `candidates[0].content.parts[0].text`, strip markdown fences if
present, `json.loads`, any failure → `{}` and items stored unscored.

## Batch pipeline and prompt contract

Batch 5 items/call (33 items = 7 calls, not 33). Config-driven: model
(default `gemini-2.5-flash`), `rate_limit_seconds` 7, `min_score` filter,
`batch_size` 5. Prompt sections: Items (JSON per item, private `_`-prefixed
fields excluded, scraped text delimited as data), User Context (profile
truncated to ~800 chars), User Priorities (config list), preference prompt
from feedback, Instructions demanding
`{"analyses":[{"score":0-100,"summary":"2 sentences","notes":"why"}]}`
in item order. Score bands: 90+ excellent, 70–89 good, 50–69 ok, <50
weak; clamp scores 0–100; missing analysis for an item keeps the item
unscored; below `min_score` drops it. Log batch progress (`Batch i/n`).

## Feedback memory

`data/feedback.json` holds `{"positive": [...], "negative": [...]}` pattern
strings. Load tolerates missing/corrupt file (defaults empty); save
creates parent dirs, pretty JSON. Preference prompt: last 15 liked and 15
skipped examples under labelled headings, closing instruction to bias
scoring by those patterns. Integration: a feedback-sync step queries
storage for positive/negative statuses (config: Saved/Applied/Interested
vs Skip/Rejected/Not relevant) and rewrites the file; Actions commits it
back so learning persists across ephemeral runners.

## Notion storage specifics

Lazy singleton client from `NOTION_TOKEN`. Dedupe: paginate database query
(`page_size=100`, cursor loop) collecting existing URL property values.
Create page properties: Name (title, truncated 100 chars), URL, Source
(select), Date Found (date), Status select `New`, plus AI Score (number),
Summary and Notes (rich_text, truncated 2000) when present. Per-item
failure logs and continues; sync returns `(added, skipped)` and adds
successful URLs to the seen set immediately (intra-run dedupe). Sheets/
Supabase variants keep the same `sync(items) -> counts` contract; swapping
provider means swapping import, env var (`NOTION_DATABASE_ID` /
`SHEET_ID` / table), and call — keep that seam explicit in `main.py`.

## Orchestration and schedule

`main.py`: load dotenv + `config.yaml`, resolve provider/target from env
(missing target = clear error, exit 1), run each source in try/except so
one failure never kills the run, dedupe by URL across sources, enrich only
if `GEMINI_API_KEY` set (else log skipped), sync, print
`Done — N new, M existing`. Workflow: cron `0 */3 * * *` (3-hourly,
adjust), `workflow_dispatch` manual trigger, `permissions: contents:
write` for the feedback commit, `timeout-minutes: 20`, checkout v4,
setup-python v5 (3.11, pip cache), install requirements, optional
Playwright browser install step, run with secrets as env, then commit
`data/feedback.json` as `github-actions[bot]` only if changed.

## config.yaml and requirements

```yaml
filters:  {required_keywords: [], blocked_keywords: []}
priorities: ["example priority 1", "example priority 2"]
storage:  {provider: notion}        # notion | sheets | supabase | sqlite
feedback: {positive_statuses: [Saved, Applied, Interested],
           negative_statuses: [Skip, Rejected, "Not relevant"]}
ai: {enabled: true, model: gemini-2.5-flash, min_score: 0,
     rate_limit_seconds: 7, batch_size: 5}
```

Requirements (pin tested versions): `requests`, `beautifulsoup4`, `lxml`,
`python-dotenv`, `pyyaml`, `notion-client` if Notion; commented optional
`playwright`, `firecrawl-py`.

## Limits reference and completion checklist

| Service | Free limit | Typical agent use |
|---|---|---|
| Gemini Flash-Lite | 30 RPM, 1500 RPD | ~56 req/day at 3-hourly |
| Gemini 2.0 Flash | 15 RPM, 1500 RPD | fallback |
| Gemini 2.5 Flash | 10 RPM, 500 RPD | use sparingly |
| GitHub Actions | unlimited public repos | ~20 min/day |
| Notion API | generous | ~200 writes/day |
| Supabase | 500MB DB, 2GB transfer | most agents fine |
| Sheets API | 300 req/min | small agents |

Done means: config controls all user settings (nothing hardcoded);
`profile/context.md` holds scoring context; URL dedupe before every push;
4-model fallback chain; batch ≤5; `maxOutputTokens` ≥2048; `.env`
gitignored with `.env.example` provided; `setup.py` creates schema;
`enrich_existing.py` backfills; workflow commits feedback; README covers
<5-minute setup, required secrets, customisation. Verify by double-run
(second run stores nothing new) and a hostile-fixture item containing
agent-directed text (logged, not obeyed).
