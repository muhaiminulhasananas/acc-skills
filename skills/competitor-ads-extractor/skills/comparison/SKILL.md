---
name: competitor-ads-comparison
description: Phase 3 of competitor-ads-extractor — compare several competitors' ad analyses: common patterns, differences, positioning, messaging gaps nobody is using, and change since the last snapshot. Judges only the analyses; never invents ads or performance claims.
---

# Comparison (Competitor Ads Extractor, Phase 3)

Across competitors, not within one. Every claim here must trace to a Phase 2 analysis — a theme count, a quoted problem, a positioning line. No analysis, no claim.

## Inputs

- The Phase 2 analyses for each competitor in the set, plus each one's coverage limits.
- The latest snapshot file for each competitor when one exists (`snapshot-<date>.md` in the same folder) — for trend comparison. No snapshot means no trend claim.

## Steps

1. **Common patterns.** What most or all competitors do: shared themes, shared problems, shared CTAs. Report each as "N of M competitors" with one example quote. A pattern in one competitor is not common.
2. **Differences.** Where competitors diverge: themes one uses and others ignore, different audiences, different tone or format mix. One line per difference, with the evidence.
3. **Positioning map.** In plain words, where each competitor sits: who they speak to, what promise they lead with, what they never say. Keep it to one short paragraph per competitor.
4. **Messaging gaps.** The angles nobody in the set is using — an audience unaddressed, a problem unmentioned, a promise unmade. Each gap needs its evidence: the theme counts that show the absence, not a feeling. Rank gaps by how large the absence is and how close it is to the user's own offer. A gap is an opportunity to test, never a proven win.
5. **Trend since last snapshot.** Only when snapshots exist: themes that appeared, disappeared, grew or shrank, with the numbers from both snapshots. No snapshot, no trend — write "no previous snapshot" and stop.

## Rules

- **Compare like with like.** A competitor with 3 collected ads and one with 40 are not equally covered — say the counts next to every comparison so the reader can weigh it.
- **Carry every coverage limit forward.** If one competitor's library was unreadable, its absence from a pattern is unknown, not a difference.
- **Frequency is investment, not performance.** The same rule as Phase 2, at every level of comparison.
- **Gaps are hypotheses.** A messaging gap means "untested", not "good". Phrase every gap as something to test, with what a test would look like in one line.
- **Deep dives go to deep-research.** If a gap needs sourced market evidence (e.g. whether the unaddressed audience actually exists in this market), hand that question to the deep-research skill — do not assert the audience from the ads alone.

## Output contract

Return: common patterns + differences + positioning map + ranked messaging gaps with evidence + trend vs snapshot (or "no previous snapshot"). Save the comparison section into the report file Phase 4 produces — do not deliver a separate comparison document. No recommendations (that is Phase 4).
