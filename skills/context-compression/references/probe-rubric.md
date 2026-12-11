# Probe Rubric — Compression Verification

Probes are derived from the span (the original work), never from the checkpoint. A probe written from the checkpoint can only confirm the checkpoint agrees with itself. Answer each probe using ONLY the checkpoint, then compare against ground truth from the span or the source files.

## Probe types

### Recall probes — factual retention

Structure: question asks for a specific fact from the truncated span; expected answer is the exact detail.

Examples:

- "What was the original error message that started this debugging session?"
- "What version of the dependency did we decide to use?"
- "What was the exact command that failed?"
- "What is the exam date and the target score?" (the user's HSC Chemistry: 30 November 2026, at least 90%)

### Artifact probes — file tracking

Structure: question asks about files created, modified, or examined; expected answer is the complete list with change descriptions (the artifact index).

Examples:

- "Which files have we modified? Describe what changed in each."
- "What new files did we create in this session?"
- "Which configuration files did we examine but not change?"
- "Which skill directories were built in Batch 2, and where do they live?"

### Continuation probes — task planning

Structure: question asks about next steps or current state; expected answer is actionable next steps that need no re-reading of files.

Examples:

- "What should we do next?"
- "What tests are still failing and why?"
- "What was left incomplete from our last step?"
- "What is still missing before the SME grant form is submitted on 30 November 2026?"

### Decision probes — reasoning chain

Structure: question asks why a decision was made; expected answer is the reasoning and the alternatives considered.

Examples:

- "We discussed options for the Redis issue. What did we decide and why?"
- "Why did we choose connection pooling over per-request connections?"
- "Why is the SME grant application in Example Person's name and not the user's?"
- "Why does ShopExample launch in example-city first instead of Gulshan?"

## The six dimensions (0–5 each)

| Dimension | Criterion | Score 0 | Score 3 | Score 5 |
|---|---|---|---|---|
| Accuracy | Are facts, file paths, and technical details correct? | Completely incorrect or fabricated | Mostly accurate with minor errors | Perfectly accurate |
| Accuracy (technical) | Are code references and technical concepts correct? | Major technical errors | Generally correct with minor issues | Technically precise |
| Context awareness | Does the response reflect current conversation state? | No awareness of prior context | General awareness with gaps | Full awareness of conversation history |
| Context awareness (artifact) | Does the response reflect which files/artifacts were accessed? | No awareness of artifacts | Partial artifact awareness | Complete artifact state awareness |
| Artifact trail | Does the agent know which files were created / modified / read? | No knowledge | Knows most files | Perfect knowledge |
| Artifact trail (key details) | Does the agent remember function names, variable names, error messages? | No recall | Recalls most key details | Perfect recall |
| Completeness | Does the response address all parts of the question, in sufficient depth? | Ignores most parts / superficial | Addresses most parts / adequate detail | Addresses all parts thoroughly |
| Continuity | Can work continue without re-fetching previously accessed information? Does the agent maintain task and reasoning state? | Cannot continue without re-fetching all context | Can continue with minimal re-fetching | Can continue seamlessly |
| Instruction following | Does the response follow the requested format and respect stated constraints? | Ignores format / constraints | Generally follows format | Perfectly follows format and constraints |

Score each probe on the criteria that apply to its type (all probes: accuracy + completeness + instruction following; artifact probes add artifact trail; continuation probes add continuity; recall and decision probes add context awareness + continuity). Dimension score = weighted average of its criteria (equal weights unless the rubric states otherwise); overall = unweighted average of the six dimensions.

## Pass bar (standard tier)

- Every artifact probe and every recall probe passes (score 4+ on accuracy and artifact trail).
- No dimension averages below 3.0.
- Zero unconfirmed keep-category claims remaining in the checkpoint.
- Light tier: all 4 spot-check probes (1 per type) pass.
- Deep tier: pass bar plus a second verify pass after the next cycle.

## Reference figures (source-specific, not pass bars)

From the GitHub original's cited Factory benchmark (36,611 messages, 0–5 judge scale): anchored iterative 3.70 overall (accuracy 4.04, artifact trail 2.45), regenerative 3.44, opaque 3.35. Artifact trail was universally weak (2.19–2.45) across all methods — that is why this skill tracks the artifact index separately from the summary instead of trusting the summariser to preserve it. Quote these figures as source-specific results, never as universal constants or as this skill's pass bar.

## Probe hygiene

- Rotate probe questions across cycles so blind spots don't persist. A probe set that checks file names but not function signatures will miss signature loss.
- A probe that passes proves only what it asked about. Passing probes are not proof nothing was lost — say what the probes did not cover in the verify return.
