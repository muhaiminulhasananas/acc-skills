# Evaluation Template (MCP Builder)

How to write the 10-question evaluation for a finished MCP server. Distilled from Anthropic's `mcp-builder` evaluation guide (read in full 2026-11-16) and rewritten for this skill.

## What an evaluation measures

Not how completely the server implements tools, but how well those tools let a model with no other context answer realistic, difficult questions. A server that wraps 50 endpoints badly scores worse than one that wraps 6 endpoints well.

## The 10 questions — rules

1. **Read-only.** Only non-destructive, idempotent operations. A question that needs a write is deleted.
2. **Independent.** No question depends on another question's answer or on a write from another question.
3. **Realistic.** The kind of lookup a human assisted by a model would actually want.
4. **Complex.** Needs several tool calls, paging, or synthesis across calls. A question answered by one call with one keyword is too easy.
5. **No keyword giveaway.** Do not include the exact words from the target content. Use synonyms and paraphrases so the model must search, compare, and derive.
6. **One verifiable answer.** A single value: a name, an ID, a number, a date, a true/false, a multiple-choice letter. State the output format in the question when it could vary ("Respond True or False.", "Use YYYY/MM/DD."). Never ask for a list — lists cannot be verified by direct string comparison.
7. **Stable.** The answer must not change over time. Ask about closed, historical data (a completed project, a shipped order, a closed issue). Never ask about current counts ("how many open issues right now").
8. **Diverse.** Spread the answers across modalities: names, IDs, dates, numbers, booleans.
9. **Stress the tools.** Questions may need paging through many results, comparing timestamps, or reading large responses — that is the point. It exposes tools that return too much or too little.
10. **Verify by hand.** Solve every question yourself with the server's read-only tools before shipping the file. Replace any answer you cannot reproduce. Delete any question you cannot verify.

## Good question patterns

- Multi-hop: find X, then use X to find Y, then answer about Y. ("Find the repository archived in Q3 2023 that had been the most forked in the org. What was its primary language?" → `Python`)
- Context without keywords: describe the thing, never name it. ("Locate the initiative focused on improving customer onboarding that was completed in late 2023. What was the lead's role title at that time?" → `Product Manager`)
- Aggregation: filter by date and status, group, compare, answer with one value. ("Among bugs reported in January 2024 marked critical, which assignee resolved the highest percentage within 48 hours? Provide the username." → `alex_eng`)

## Poor question patterns (never ship these)

- Answer changes over time: "How many open issues are assigned to the engineering team?" → unstable.
- One keyword search answers it: 'Find the pull request titled "Add authentication feature" and tell me who created it.' → too easy.
- Answer is a list: "List all repositories with Python as their primary language." → unverifiable by string comparison.

## File format

```xml
<evaluation>
   <qa_pair>
      <question>Find the project created in Q2 2024 with the highest number of completed tasks. What is the project name?</question>
      <answer>Website Redesign</answer>
   </qa_pair>
   <!-- 9 more qa_pair elements -->
</evaluation>
```

See `scripts/eval_template.xml` for a starter file with 2 example pairs — replace both with questions about the real server's data. The original skill's example file shipped generic maths questions unrelated to any MCP server; do not repeat that mistake. Every question here must be answerable only through this server's tools.
