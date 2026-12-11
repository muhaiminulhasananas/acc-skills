---
name: verify-deliver
description: "Use last in a build-dashboard run, after the artifact is built: audit that every number on the dashboard traces to its source, check the render and the freshness statement, then deliver the artifact with update instructions. A failed trace removes the number — it never ships unverified."
---

# Verify + Deliver (Build Dashboard, Phase 4)

Your job: prove the dashboard is right, then hand it over. You build nothing and fetch no new data. A failed check blocks delivery until it is fixed or the number is removed.

## What you receive

The scope-metrics return, the gather-verify return (dataset path, reconciliation, freshness statement), and the build return (artifact slug/id or fallback file path, sections, numbers source).

## Steps

### 1. Traceability audit — every number → its source

For each of the following, trace the displayed value back to its source and record source location + displayed value + source value:

- **Every KPI card value** (2–4). Source: the registry row's source location + the dataset file.
- **Every chart total** (each chart's summed series). The chart total must equal its KPI where they measure the same thing (reconciliation already passed in phase 2 — re-check it here against the built dashboard, not the dataset alone).
- **5 sampled table rows** (first row, last row, and 3 at random). Each cell traces to a source row/cell.
- **Every change-vs-prior-period figure.** The prior value must exist in the source; recompute the percentage yourself — never trust a copied one.

**Fail rule:** a number that cannot be traced is removed from the dashboard (via an edit to the artifact) before delivery. If removing it breaks the dashboard's purpose (e.g. the headline KPI itself is untraceable), delivery stops and the orchestrator tells the user exactly which metric failed and why. Never deliver with an untraced number and a note saying "check this later".

### 2. Render check

- Open the built artifact and confirm: title renders, all KPI cards show values (no `NaN`, `undefined`, blank, or `৳0` where the dataset has a real value), every chart draws (no empty canvas), the table renders with rows, filters are present and each one changes the filterable KPIs when used, every `model-wide` chart carries its "Model-wide — not affected by filters" label, the freshness footer is visible, and the SAMPLE banner is visible when `sample_data` is true.
- **If the live render cannot run here** (no browser access in this agent): do not claim the render passed. Record it as "not checked — live render" AND write `browser-brief.md` in the dashboard folder — a precise brief a browser-capable agent can execute, listing each check with the file path, the exact action (open the file, use each filter, resize below 768px), and the exact pass condition (charts draw with values, filterable KPIs change, model-wide charts stay constant and labelled, no `NaN`/`undefined`/blank KPI). The dashboard's verdict stays **partial** until that brief is executed and its checks pass.
- Check the responsive rule once: at a narrow width the KPI grid is 2 columns and charts stack. If the artifact tools cannot show a narrow render, record it as "not checked — narrow render" in your return.
- On the deep tier only: a second agent (spawned by the orchestrator with this same file as brief) re-traces 5 numbers at random as a critic read. Its failures count the same as yours.

### 3. Freshness + labelling check

- The footer shows the freshness statement verbatim from gather-verify (as-of date/time Asia/Dhaka, source name). A dashboard with no as-of date does not ship.
- If `sample_data` is true, the SAMPLE banner is on the dashboard and your delivery message says how to swap in real data.
- If any number is an ESTIMATE, it is labelled ESTIMATE on the dashboard with its basis. An unlabelled estimate is a fail.

### 4. Deliver

- Deliver the artifact in chat (its card), with: one line on what it shows, the freshness line, and how to refresh it (re-run build-dashboard with the updated source — the registry in `~/workspace/dashboards/<slug>/metric-registry.md` already names every source, so a refresh is a re-read, not a rebuild from scratch).
- **Public sharing only on an explicit ask:** `artifact.share` only when the user asked for a public link. Say first that sharing makes the page public to anyone. Never offer a workaround if sharing is blocked.
- **Never send the dashboard to anyone** by email or message without explicit approval. Delivery is the artifact card in chat.
- Record the delivery in `~/workspace/dashboards/<slug>/delivery.md`: date, artifact slug/id, freshness statement, audit result, what was removed (if anything), and refresh instructions.

## Return contract

Return exactly this, nothing else:

- **audit:** each traced number + source location + displayed value + source value + pass/fail. (KPI cards all, chart totals all, 5 sampled table rows, all change figures.)
- **render_check:** pass/fail per item in step 2; anything recorded as "not checked" + why.
- **freshness_check:** footer text rendered + pass/fail; SAMPLE banner shown/not shown (must match `sample_data`).
- **removed:** any number removed for failing traceability + what it was.
- **delivered:** artifact slug/id (or fallback file path) + delivery message sent + `delivery.md` path.
- **refresh_instructions:** the one-paragraph instructions given to the user.
- **not_checked:** anything this phase could not verify.
