---
name: kaggle-skill-compete
description: Phase 4 of kaggle-skill — read a Kaggle competition's rules and evaluation, build a submission file locally, verify its format against the sample submission, and hand the user the exact manual submit steps without submitting anything.
---

# Compete (Kaggle Skill, Phase 4)

Prepare a competition entry locally. Muse builds and verifies the submission file; the user submits it himself on kaggle.com.

## Inputs

- `discover.md`, `profile.md`, and `analyse.md` from `~/workspace/kaggle/<slug>/`.
- The competition slug and the sample submission file, when the user supplied one.

## Steps

1. Open the competition page and its rules page with `browser.open` and record in `compete.md`: competition slug, evaluation metric, deadline, team and submission limits, and the exact submission-file format (header names and row count) from the sample submission.
2. Check the authentication gate with `muse.exec`: run `ls ~/.kaggle/kaggle.json` and `which kaggle`. Record the result in `compete.md`. If both fail, write "No Kaggle API key is present here; submission by Muse is not possible" and continue with the local steps below.
3. Write one script with `muse.write` to `~/workspace/kaggle/<slug>/make_submission.py` that loads the test file the user supplied, applies the baseline model from phase 3, and writes `submission.csv` with the exact header from step 1.
4. Verify the file with `muse.exec`: compare its header and row count against the sample submission, and record the result in `compete.md`. Run the verification at most twice; if it fails twice, return the exact mismatch and stop.
5. Return the verified row count, the header, the evaluation metric, the deadline, and the exact manual submit steps (open the competition page, click Submit, upload `submission.csv`). State plainly that Muse did not submit anything.

## Budget

- At most 2 submission-format verification runs; zero submissions sent by Muse.

## Rules that never bend

- Never submit to a competition, never upload a file to Kaggle, and never claim a submission was made.
- Never ask the user for his Kaggle API key or password in chat. If he wants API submission, he creates the token himself and tells Muse only that it is ready.
- Never use competition test labels, and never share a submission file outside the workspace without the user's explicit approval for that exact file.

## Return contract

Return to the coordinator:

- `metric:` evaluation metric as read on the competition page.
- `deadline:` deadline as read on the competition page.
- `submission:` path of `submission.csv`, row count, and header.
- `verified:` yes or no, with the exact check that passed or failed.
- `auth:` result of the `kaggle.json` and `which kaggle` checks.
- `submit_steps:` the exact manual steps for the user.
- `file:` path of `compete.md`.
