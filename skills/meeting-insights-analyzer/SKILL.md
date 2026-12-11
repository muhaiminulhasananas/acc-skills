---
name: meeting-insights-analyzer
description: "Use when the user asks how they come across in meetings, wants feedback on their speaking, listening or facilitation style, or wants to track how their communication changes over time — from a real transcript, notes or recording. Gives kind, specific, timestamped feedback with verbatim quotes: conflict avoidance, filler words, interruptions, speaking balance, active listening. Do NOT use to analyse other people, to judge a meeting's decisions, or for a meeting summary, decisions or action items — use the meeting-follow-up skill for those. Do NOT use without a transcript or recording."
---

# Meeting Insights Analyzer (Muse)

Turn meeting transcripts, notes or recordings into honest, kind feedback about how the user communicates — with real quotes and timestamps, not vague praise. The GitHub original (ComposioHQ/awesome-claude-skills, ~79.5K stars) is one flat skill written for Claude Code. This version is a main skill plus one focused sub-skill per phase, so each phase gets a dedicated agent and a better result. It also adds what the original lacks: a goal-clarification step before analysis, a dedicated trend-tracking phase for comparing periods, and evidence rules the original never enforces — "quotes or it did not happen", counter-examples for every weakness, and "not computable" instead of estimated numbers.

## Route first — is this the right skill?

Decide before doing anything else. The wrong-skill failure mode is real: this skill was once used to produce decisions and action items from a meeting that had no transcript at all. That must never happen again.

| The user asks... | Skill to use |
|---|---|
| "How do I come across?", "do I interrupt?", "filler words?", "do I dominate?", "am I improving?" | This skill |
| "What was decided?", "action items?", "send the recap/summary?" | meeting-follow-up — stop here and use that skill |
| "Transcribe this recording" | transcribe_recordings first, then this skill |
| A communication question with no transcript and no recording | Neither — stop and ask for the input (see Phase 0) |

**Decision points are evidence, not deliverables.** Analysing *how* a decision was reached — who had the final word, how a disagreement was handled, whether it was resolved or smoothed over — is communication analysis and belongs here. Producing a list of decisions or action items is meeting-follow-up's job and never belongs here. If the user wants both, run meeting-follow-up for the decisions and this skill for the communication — two separate outputs.

## Phase 0 — Input gate (before anything else)

No input, no analysis. Before goal clarification and before spawning any phase agent:

1. Confirm the input exists: a transcript file (`.txt`, `.md`, `.vtt`, `.srt`, `.docx`), a folder of transcripts, a date range of meetings, or an audio/video recording to transcribe.
2. If the input is a recording, transcribe it first with the transcribe_recordings skill — then analyse the transcript, never the recording.
3. If there is no transcript and no recording, STOP. Say exactly what is needed: the transcript file or folder, or the recording, plus which meeting and which speaker label is the user. Do not clarify the goal, do not spawn agents, do not analyse a meeting that never happened.
4. If the user named a meeting but no file exists for it, say so and name the missing file — never fill the gap by guessing what was said.

## When to use

- The user asks how they come across in meetings, or wants feedback on their speaking, listening or facilitation style.
- They want to know when they avoid difficult conversations, interrupt, use filler words, or dominate a discussion.
- They want to track whether their communication is improving over time.
- They want to compare two periods or two folders — Q1 vs Q2, before vs after a change — and see what actually moved.
- They want material for a performance review or a personal development plan, grounded in their own meetings.

## When NOT to use

- To analyse or judge other people in the meeting — this skill is about the user, unless the user explicitly asks about them.
- For a meeting summary, decisions or action items — use the meeting-follow-up skill instead.
- For a live meeting or a meeting that has not been recorded or transcribed yet.
- For a single quick question about one meeting ("what was decided?") — that is a meeting-follow-up question: use that skill instead. Do not answer it from this skill.

## Before any analysis — clarify the goal

- The user's question usually names the goal ("do I interrupt?", "when do I avoid conflict?"). Use it as the focus: check the patterns relevant to that goal first and report on it first.
- If the user asked for a general analysis with no focus, ask one short question: what do they most want to learn — a specific behaviour, facilitation, speaking patterns, or growth areas? Wait for the answer. Do not analyse everything at full depth when the user only cares about one thing.
- If the user named two periods or two folders to compare ("Q1 vs Q2", "before vs after"), that is a comparison job — run all four phases and let phase 3 compute the trends.
- Pass the goal, the focus and the comparison (if any) to every phase agent along with the task.

## Multi-agent workflow

Four phases, one subagent per phase. Phase 2 needs phase 1's evidence base; phase 3 needs phases 1 and 2; phase 4 needs phases 2 and 3. Give each agent its sub-skill file as its brief plus the task and the goal. Do not poll for results; they arrive as handoffs.

| Phase | Agent brief (sub-skill file) | What it returns |
|-------|------------------------------|-----------------|
| 1. Read | `skills/transcript-reading/SKILL.md` | The evidence base: dated meetings, the user's turns with timestamps, speaker map, per-person talk share, speaking statistics |
| 2. Analyse | `skills/pattern-analysis/SKILL.md` | Patterns found, each with frequency and the strongest 2–3 quotes; decision points as evidence; unresolved threads |
| 3. Track trends | `skills/trend-tracking/SKILL.md` | Per-period metrics, deltas, direction per pattern — only when there are two or more meetings |
| 4. Feedback | `skills/feedback/SKILL.md` | The final report: strengths, growth areas, statistics, trends, unresolved threads, follow-up questions for the next meeting, next steps |

Each agent's job is its phase only — no synthesis before phase 4, no conclusions before the evidence exists.

### Phase 1 — Read the meetings

Spawn one subagent with the brief: read `skills/transcript-reading/SKILL.md` and follow it for the meetings the user named (folder, files, or date range). It returns the evidence base.

### Phase 2 — Analyse the patterns

Spawn one subagent with the brief: read `skills/pattern-analysis/SKILL.md` and follow it, using the evidence base from phase 1. It returns patterns with frequency and quotes — no recommendations yet.

### Phase 3 — Track the trends

Spawn one subagent with the brief: read `skills/trend-tracking/SKILL.md` and follow it, using the evidence base from phase 1 and the patterns from phase 2. Skip this phase for a single meeting — trends need at least two. It returns per-period metrics and direction per pattern.

### Phase 4 — Feedback

Spawn one subagent with the brief: read `skills/feedback/SKILL.md` and follow it, using the patterns from phase 2 and the trends from phase 3 (if any). It returns the final report. Deliver it to the user in the language they are writing in.

### Small jobs

For one short transcript and one question ("do I interrupt in this meeting?"), skip the fan-out and do the phases inline in this session — the sub-skills still apply, without spawning agents. Skip phase 3 for a single meeting.

## Getting transcripts

- Text transcripts (`.txt`, `.md`, `.vtt`, `.srt`, `.docx`) in a folder: read them with `muse.read`. Consistent naming helps: `YYYY-MM-DD - Meeting Name.txt`.
- Audio or video recordings: use the transcribe_recordings skill first (bounded chunks, resume without starting over), then analyse the transcript.
- Google Meet / Zoom / Otter / Fireflies / Granola exports: same path — get the transcript file first, then analyse it.
- If there is no transcript and no recording, say so plainly and ask the user for one. Never invent meeting content.

## Worked examples

### Example 1 — "Do I interrupt in this meeting?"

**Input:** one transcript, `2026-11-10 - Sprint Review.txt`, 45 minutes, 4 speakers, timestamps present. User's question names the focus: interruptions.

**What happens:** Phase 0 confirms the file exists. Goal clarification is skipped — the question already names the focus. Phase 1 reads the transcript and counts: user spoke 38% of words, 4 interruptions given, 1 received, all with timestamps. Phase 2 finds the pattern: 3 of the 4 interruptions happened while a colleague was mid-sentence on a blocker, each with a verbatim quote. Phase 3 is skipped (one meeting). Phase 4 reports: interruptions given 4 per meeting, the pattern (jumping in on blockers), two counter-examples where the user waited and paraphrased first, and one concrete alternative ("let them finish the sentence, then say 'so the blocker is X?'").

**What does NOT happen:** no decisions list, no action items — the user did not ask for them, and this skill never produces them.

### Example 2 — "Am I improving? Q1 vs Q2"

**Input:** two folders, `meetings/q1/` (6 transcripts) and `meetings/q2/` (7 transcripts). User wants a comparison.

**What happens:** Phase 0 confirms both folders exist and contain transcripts. Phase 1 builds the evidence base for all 13 meetings with per-person talk share. Phase 2 finds filler words fell from 11 to 6 per meeting and interruptions given from 5 to 2 per meeting, each with quotes; it also finds hedging on feedback is unchanged. Phase 3 computes the deltas: filler words −45%, interruptions given −60%, hedging stable (a change under ~10% is noise). Phase 4 reports the two improvements with numbers and quotes, names hedging as the one area to work on next, and lists the unresolved threads carried into Q3.

### Example 3 — no input (the stop case)

**Input:** user asks "give me insights from yesterday's meeting" but no transcript or recording exists.

**What happens:** Phase 0 stops the job. Reply: "I have no transcript or recording for yesterday's meeting. Send the transcript file (or the recording and I will transcribe it first), and tell me which speaker label is you." No goal clarification, no agents, no analysis.

## Rules that never bend

- **About the user, not about others.** Insights describe the user's own communication. Never profile, score or judge another participant unless the user explicitly asks about them.
- **Quotes or it did not happen.** Every finding needs a real quote with a meeting date and a timestamp. A pattern with no example is a guess — label it as one.
- **Kind and specific.** Feedback names what happened, why it matters, and one concrete alternative — never vague praise, never harsh judgement. The user is trying to improve; the tone helps or it harms.
- **Meeting content stays in the task.** Never share transcript content, quotes or names outside this task. Never send it to another person or service.
- **Counts are counts.** Speaking ratios, filler-word counts and interruption counts come from the transcript itself. If the transcript has no timestamps or no speaker labels, say which numbers cannot be computed instead of estimating them.
- **Trends need at least two points.** Never claim improvement or decline from a single meeting; compare two or more dated meetings.

## Sub-skills

- `skills/transcript-reading/SKILL.md` — discover and read the meetings, build the evidence base.
- `skills/pattern-analysis/SKILL.md` — find the communication patterns in the evidence.
- `skills/trend-tracking/SKILL.md` — compare periods and report what actually moved.
- `skills/feedback/SKILL.md` — synthesise the report with strengths, growth areas, trends and next steps.
