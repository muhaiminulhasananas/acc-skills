---
name: kaggle-skill-profile
description: Phase 2 of kaggle-skill — profile a Kaggle dataset file the user already supplied, reporting schema, row counts, missing values, target distribution, and leakage risks, with the report written to disk.
---

# Profile (Kaggle Skill, Phase 2)

Profile a dataset file the user supplied. This phase runs only on a file already in the workspace; it never downloads from Kaggle.

## Inputs

- The dataset file path (CSV, Parquet, or ZIP containing one of those), supplied by the user or named in `discover.md`.
- The work directory: `~/workspace/kaggle/<slug>/`.

## Steps

1. List the file with `muse.exec` (`ls -lh`, and `unzip -l` for a ZIP) and record its exact size and contents. If the file does not exist, stop and return the exact path that was missing.
2. Write one Python script with `muse.write` to `~/workspace/kaggle/<slug>/profile.py` that loads the file with pandas, prints the shape, column names and dtypes, the count of missing values per column, the number of duplicate rows, and the value counts of the target column when the user named one.
3. Run the script once with `muse.exec` (`python3 profile.py`) and save its full output to `profile.md` in the work directory.
4. Read the output and add three short sections to `profile.md`: data-quality notes (missing values, duplicates, constant columns), target notes (class balance or value range), and leakage risks (columns that contain the answer, such as an ID that encodes the target, or a post-outcome field).
5. Return the row count, column count, the three columns with the most missing values, and the target distribution. If the script fails, return the exact error text and stop — never invent profile numbers.

## Budget

- At most 3 analysis scripts. Each script reads the file once and writes its report to disk.

## Rules that never bend

- Never download a file from Kaggle in this phase. If the file is not in the workspace, stop and say so.
- Never report a number that did not come from the script output.
- Never write a Kaggle API key or any credential into the script or the report.

## Return contract

Return to the coordinator:

- `rows:` exact row count from the script output.
- `columns:` exact column count and names.
- `missing_top3:` the three columns with the most missing values, with counts.
- `target:` distribution of the target column, or "no target named".
- `leakage:` named leakage risks, or "none found".
- `file:` path of `profile.md`.
