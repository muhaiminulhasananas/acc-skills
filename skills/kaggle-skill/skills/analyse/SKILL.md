---
name: kaggle-skill-analyse
description: Phase 3 of kaggle-skill — read top public Kaggle notebooks for a dataset or competition and run one local baseline analysis on the profiled data, reporting findings with reproducible code.
---

# Analyse (Kaggle Skill, Phase 3)

Learn from public notebooks, then run one local baseline. This phase reads public pages and local files only; it uploads nothing to Kaggle.

## Inputs

- `discover.md` and `profile.md` from `~/workspace/kaggle/<slug>/`.
- The dataset file, when the user supplied one.

## Steps

1. Open the public notebooks tab of the dataset or competition page with `browser.open` and read at most 5 public notebooks in full. Record for each: author, title, URL, the modelling approach in one sentence, and the public score it reports, if any.
2. Summarise the shared patterns across those notebooks in `analyse.md`: the most common model, the most common feature-engineering step, and the most common mistake named in discussion.
3. Write one baseline script with `muse.write` to `~/workspace/kaggle/<slug>/baseline.py` that loads the profiled file, splits it into train and validation sets with a fixed random seed, trains one baseline model (logistic regression for classification, linear regression for regression), and prints the validation metric named on the competition or dataset page.
4. Run the script once with `muse.exec` and append its exact output to `analyse.md`.
5. Return the baseline metric, the model used, the two strongest notebook patterns, and the exact path of the script. If no dataset file was supplied, skip steps 3–4 and return the notebook summary only, with the sentence "No local baseline was run because no dataset file was supplied."

## Budget

- At most 5 public notebooks read in full; at most 2 baseline models.

## Rules that never bend

- Never present a notebook's reported public score as a score Muse achieved. Label every score with its source notebook and URL.
- Never claim a baseline ran unless `muse.exec` output in this run shows it.
- Never upload code or a notebook to Kaggle.

## Return contract

Return to the coordinator:

- `notebooks:` up to 5 entries, each with author, title, URL, approach, and reported score.
- `patterns:` the two strongest shared patterns.
- `baseline:` model, validation metric name, and metric value, or "no local baseline run".
- `file:` path of `analyse.md`.
- `script:` path of `baseline.py`, or "none".
