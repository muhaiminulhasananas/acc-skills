---
name: pattern-analysis
description: "Phase 2 of meeting-insights-analyzer: find the communication patterns in the evidence base — conflict avoidance, speaking ratios, interruptions, filler words, active listening, facilitation, clarity and directness. Use only as a phase-2 agent for a meeting-insights analysis."
---

# Pattern Analysis (meeting-insights-analyzer, Phase 2)

Your job is patterns with proof. You receive the evidence base from phase 1 (dated meetings, the user's turns with timestamps, statistics). You return patterns — each with a frequency and the strongest 2–3 quotes. No recommendations, no report, no advice. That is phase 4.

## Patterns to check

Check every pattern below, even if the answer is "not found". A pattern that is absent is also a result — say so.

### Conflict avoidance
- Hedging language: "maybe", "kind of", "sort of", "I think", "potentially", "if you think".
- Indirect phrasing instead of a direct request or a direct "no".
- Changing the subject when tension rises; agreeing without commitment ("yeah, but...").
- An obvious problem left unaddressed in the meeting.

### Speaking ratios and turn-taking
- Share of words spoken by the user; average turn length; longest turns.
- Interruptions given (user cuts someone off) and received (user is cut off).
- Questions vs. statements: does the user ask, or mostly tell?

### Filler words
- Counts from phase 1, per meeting and per minute where timestamps exist. Counts cover English fillers and, where the meeting is in Bengali, Bengali fillers too.
- Situations where they increase: nervousness, uncertainty, disagreement, speaking to seniors. Note the situation, do not diagnose the person.

### Active listening
- Questions that reference another person's earlier point.
- Paraphrasing or summarising someone else's idea.
- Building on another person's contribution.
- Clarifying questions ("do you mean...?", "so what you are saying is...?").

### Decision points (as evidence, not a deliverable)
- How each decision in the transcript was reached: who had the final word, whether the user drove it, deferred it, or stayed silent.
- How disagreements were handled: resolved, deferred, smoothed over, ignored.
- This is communication evidence about *how* decisions happen. Do NOT produce a list of decisions or action items — that is meeting-follow-up's job. If the user wants that list, say so and route them there; never slip it into this output.

### Leadership and facilitation
- Decision style: directive vs. collaborative — as communication behaviour, not as a decisions list.
- Inclusion: do quieter participants get drawn in, or talked over?
- Agenda and time: does the meeting stay on track; are requests stated clearly enough to act on?

### Unresolved threads
- Questions asked in the meeting that were never answered.
- Topics raised and then dropped without a conclusion.
- Promises to "come back to it" with no return in the transcript. Each thread gets the quote where it was raised and the point where it was dropped.

### Clarity and directness
- Rambling or very long turns where the point gets lost; turns that end without a clear request or decision.
- Direct vs. indirect requests: "please do X by Friday" vs. hinting that X should happen.
- Clarity of requests the user states: is the ask specific, with an owner and a deadline, or vague? This is evidence about how clearly the user communicates — it is not an action-items list. Never produce one here.
- Tone: flat, warm, tense — describe what the words show, do not diagnose the person.

## Rules

- **Quote or it did not happen.** Every pattern needs at least one verbatim quote with meeting date and timestamp. A pattern with no example is a guess — label it "unverified" and keep it out of the confirmed list.
- **Frequency is a number.** "X times across Y meetings", not "often" or "a lot".
- **Check the other side.** For every weakness pattern, also look for its opposite: if the user hedges on feedback, do they also give direct feedback somewhere? Report both — a one-sided picture is a wrong picture.
- **Compare across meetings when there are two or more.** Note whether a pattern is stable, growing or shrinking — but never claim a trend from one meeting.
- **Do not recommend.** Finding a pattern is your whole job. What to do about it belongs to phase 4.

## Output

Return one section per pattern, in this shape:

```markdown
### [Pattern Name]

**Finding**: [One-sentence summary]
**Frequency**: [X times across Y meetings]
**Examples**:
1. **[Meeting Name, Date]** - [Timestamp]
   > [Verbatim quote]
   **Context**: [One line: what was being discussed]
2. ...
**Counter-examples**: [Moments the user did the opposite, with a quote — or "none found"]
```

Then a short list of patterns checked but not found. No strengths section, no growth section, no next steps.
