---
name: golden-set
description: "Use when an evaluation run needs its test cases: build a golden test set from real usage — stratified by complexity, with golden answers, contamination rules, and a version stamp — and persist it to disk."
---

# Golden Set (Evaluation, Phase 2)

Your job: build the test set the run will be scored against. You score nothing. You return versioned cases on disk the orchestrator hands to scoring.

## What you receive

The rubric from phase 1, the system under test, the effort tier, and the run directory `~/workspace/evals/<slug>/run-<YYYY-MM-DD>/`. Read `references/run-contract.md` first and follow it exactly.

## Steps

### 1. Sample from real usage

- Pull cases from the user's real material first: past ShopExample briefings, past HSC Chemistry packs, past skill audits, real prompts the user sent. Real usage outranks invented cases.
- Add known edge cases: the hardest inputs the system has failed on before, ambiguous prompts, inputs with traps (a wrong fact planted in the prompt, a request in Roman Bengali when the answer must be Bengali script).
- Add fresh cases the system has never seen, so the set measures generalisation rather than memory.

### 2. Stratify by complexity

- Label every case: simple (single lookup, one step), medium (several steps, comparison), complex (many steps, ambiguity, synthesis), very_complex (extended work, deep reasoning).
- Case counts by tier: spot 5, standard 20–30, full 50+. Every standard and full set covers at least 3 strata; no stratum holds more than 50% of cases.
- Report `stratum_counts{}` in your return. A set with all cases in one stratum is returned as broken.

### 3. Write each case completely

Every case carries all of these fields — a case missing one is incomplete:

- `id`: stable, kebab-case, never reused across versions.
- `prompt`: the exact input, verbatim.
- `complexity`: one of the four strata.
- `tags[]`: topic tags for filtering (for example: `shop-example`, `chemistry`, `skill-audit`).
- `expected_claims[]`: the key facts a correct output must contain, each as a short falsifiable statement.
- `required_keywords[]`: terms the deterministic checks look for (Bengali terms for exam packs, store names and numbers for briefings).
- `must_not_contain[]`: phrases a correct output never contains (unverified claims presented as fact, Roman Bengali in an exam pack, a satisfaction claim without evidence).
- `golden_answer`: the reference answer, or `golden_answer_path` pointing at the file that holds it.

### 4. Apply the contamination rules

- No case in this set may appear in any prompt, example, or instruction given to the system under test. Check the system's prompts and examples before finalising.
- Keep the set versioned (`v1`, `v2`, …). A changed case gets a new version; an old version is kept on disk, never overwritten.
- If a leak is found mid-run, remove the leaked cases, discard their scores, and say so in your return.

### 5. Persist

- Write the set to `<run_dir>/golden-set.jsonl`, one JSON object per line, with a `version` field on the first line.
- Keep a copy under `~/workspace/evals/<slug>/golden-set-<version>.jsonl` so later runs reuse it instead of rebuilding it.

## Return contract

Return exactly this, nothing else:

- **version:** e.g. `v1`.
- **cases[]:** the full case list, or the path when the list is long (path + count + stratum counts).
- **stratum_counts:** cases per stratum.
- **contamination_notes:** what was checked for leaks, and any cases removed.
- **path:** where the set lives on disk.

## Rules

- Real usage first, invented cases second, edge cases always.
- Never score a case while building it — that is the next phase's job.
- Never reuse an id for a different case. A changed case is a new version.
- If fewer than the tier minimum cases can be built from real material, say so and stop at the lower tier — do not pad the set with filler cases to hit the count.
