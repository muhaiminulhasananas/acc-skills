# Cost tracking deep dive: log anatomy, snapshot cache, reporting

## Detail checklist (all must be handled)

1. Data source: JSONL metrics log appended per session-stop (ECC example:
   `~/.claude/metrics/costs.jsonl`, written by a `stop:cost-tracker` hook).
2. Rows are cumulative snapshots per session: latest row per `session_id`,
   summed across sessions. Summing every row multiply-counts.
3. Row schema: `timestamp` (ISO), `session_id`, `transcript_path`, `model`,
   `input_tokens`, `output_tokens`, `cache_write_tokens`,
   `cache_read_tokens`, `estimated_cost_usd` (precomputed cumulative USD).
4. Prefer `estimated_cost_usd` over hand-calculating from tokens: model and
   cache prices change; the tracker is the source of truth. Never hard-code
   current model pricing in user-facing answers.
5. Missing log: do not fabricate. Say tracking populates after the first
   session ends with the tracker hook enabled. Verify existence first —
   `node` (cross-platform) rather than assuming `sqlite3`; it is JSONL.
6. Report shape: today vs yesterday, total across sessions, by-model
   breakdown, session count; sub-dollar amounts to four decimals, larger
   to two. Drilldowns/CSV iterate the same latest-per-session set (raw rows
   only for a raw export, labelled as such).
7. Anti-patterns: summing all rows; re-estimating when the precomputed cost
   exists; assuming the log exists; recommending unreviewed hooks/plugins
   that execute arbitrary code.
8. Related: `/cost-report` command over the same log,
   `cost-aware-llm-pipeline` (routing/budget design), `token-budget-advisor`
   (context planning), `strategic-compact` (compaction to cut repeat spend).

## The per-session snapshot cache (why reports ignore it)

ECC-style trackers also keep internal per-session files under
`~/.claude/metrics/cost-snapshots/` so hooks can read the current session
total without rescanning history. Treat them as a rebuildable cache, never
the reporting source. Mechanics worth knowing when numbers look stale:
each snapshot stores a byte cursor so only newly appended rows are scanned
(stable reads O(1), updates O(new bytes)); stale entries prune after 30
days or beyond 512 sessions; cold catch-up is capped at 16 MiB per hook
invocation; malformed unterminated rows over 1 MiB are discarded with a
resumable cursor. Reports and exports always use `costs.jsonl` itself.

## Worked computation (own implementation sketch)

```js
const fs = require("fs"), os = require("os"), path = require("path");
const file = path.join(os.homedir(), ".claude", "metrics", "costs.jsonl");
if (!fs.existsSync(file)) { console.log("cost log not found: " + file); process.exit(0); }
let skipped = 0;
const rows = fs.readFileSync(file, "utf8").split(/\r?\n/).filter(Boolean)
  .map(l => { try { return JSON.parse(l); } catch { skipped++; return null; } })
  .filter(Boolean);
const latest = new Map();
for (const r of rows) {
  const key = r.session_id || r.transcript_path || r.timestamp;
  const prev = latest.get(key);
  if (!prev || String(r.timestamp) > String(prev.timestamp)) latest.set(key, r);
}
const sessions = [...latest.values()];
const cost = r => Number(r.estimated_cost_usd) || 0;
const total = sessions.reduce((s, r) => s + cost(r), 0);
console.log(`total $${total.toFixed(4)} across ${sessions.length} sessions, ${skipped} lines skipped`);
```

Key fallback order matters: sessions without an id fall back to transcript
path, then timestamp, so they are counted once rather than merged wrongly
or dropped. By-model and by-day views group this same `sessions` set;
bucket days in the user's timezone and say so (timestamps are ISO/UTC).

## Edge cases and decision table

| Observation | Interpretation | Action |
|---|---|---|
| One session, 40 rows, cost rising | Cumulative snapshots | Latest row only |
| Cost resets mid-session | New session reusing id, or log rotation | Split by transcript_path/time gap; disclose |
| `estimated_cost_usd` absent | Older tracker version | Estimate from tokens, label as estimate, cite price date |
| Cache tokens dominate | Prefix reuse working | Report cache-read share; see cost-aware pipeline |
| Log starts mid-period | Coverage gap | State coverage window; never annualize silently |

Budget questions: spend vs budget for the period, burn rate, projected
end-of-period at current pace, and the top sessions driving it — a mean
without the distribution hides the one session that is the story.

## Verification

Hand-check one session's latest row against the report; confirm session
count equals distinct ids; confirm today+yesterday+earlier = total; rerun
after a session ends and confirm only that session's figure moved.
