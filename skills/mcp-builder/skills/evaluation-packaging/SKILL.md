---
name: mcp-builder-evaluation-packaging
description: Phase 5 of mcp-builder — evaluate the finished server with 10 hand-verified read-only questions in the XML eval format, then package it for Claude Desktop, Claude Code, MCPB, or Vercel hosting, and write the handoff doc that states where the server runs and where it does not.
---

# Evaluation + Packaging (MCP Builder, Phase 5)

Prove the server helps a model answer real questions, package it so someone else can run it, and hand it over with no overclaim.

## Inputs

- The server directory and verification report from phases 3–4.
- The scope and design docs.
- `references/evaluation-template.md` and `scripts/eval_template.xml` in this skill — read both before writing questions.

## Steps

1. **Write 10 evaluation questions.** Each question: read-only, independent of the other nine, realistic (a human would actually ask it), complex (needs several tool calls, paging, or synthesis across calls), and answerable with one single verifiable value — a name, an ID, a number, a date, a true/false. No question may depend on current live state that changes (no "how many open orders right now"), no question may need a write or destructive call, and no question may be solvable by one keyword search. Prefer questions about closed, historical data. Read `references/evaluation-template.md` for the good/bad examples before writing.
2. **Verify every answer by hand.** Solve each question yourself using only the server's read-only tools (small, targeted calls, `limit` under 10, paginate). Replace any answer you cannot reproduce. Delete any question that needs a write or destructive operation. A question with an unverified answer is deleted, not shipped.
3. **Write the eval file** to `~/workspace/mcp-builds/<server-slug>/evaluation.xml` in the `<evaluation><qa_pair><question>…</question><answer>…</answer></qa_pair></evaluation>` format. Ten pairs, each answer a single verifiable value.
4. **Optional scored run.** When the user asks for a scored run and has an Anthropic API key available in their own environment, the original skill's harness (`scripts/evaluation.py` in anthropics/skills, needs `ANTHROPIC_API_KEY` in the environment) can run the file against the server over stdio, SSE, or HTTP. This skill does not ship that harness and does not obtain a key: the user runs it themselves, or asks for it explicitly with their key already in their environment. Never put a key in a file or in chat to run it. When no scored run happens, say so in the handoff — the hand-verified answers are the evaluation.
5. **Package the server.** Write the config the user needs, for each target they asked for:
   - **Claude Desktop (stdio):** the `mcpServers` JSON block with `command`, `args`, and `env` (key names only, values left for the user to fill in their own config).
   - **Claude Code:** the `claude mcp add <name> -- <command> <args>` command, plus `--env KEY=value` only when the user supplies values themselves.
   - **MCPB / Desktop extension:** the manifest fields (name, version, description, server command) the user needs for packaging.
   - **Vercel (Streamable HTTP):** the deploy steps — `vercel` project from the server directory, environment variables set in the Vercel dashboard (never in a file), the public `/mcp` URL, and the bearer-auth note when the server is exposed beyond localhost.
   - Always include a README in the server directory: what the server does, every tool with one line, how to run it, which environment variables it needs, and the where-it-runs note.
6. **Write the handoff doc** to `~/workspace/mcp-builds/<server-slug>/HANDOFF.md`: what was built, language + transport, tool list, verification results (copied from the verification report, not re-asserted), eval file path and how many answers were hand-verified, packaging configs delivered, where the server runs (Claude Desktop / Claude Code / MCPB / hosted URL), the one-sentence note that it does not plug into Muse itself, what was not tested, and the next steps the user asked for.

## Return contract

Return to the coordinator:

- `eval_file:` path, with the count of questions and the count of hand-verified answers.
- `scored_run:` ran / not run, with the reason.
- `packaging:` which targets were delivered (Desktop / Claude Code / MCPB / Vercel), with the file or command for each.
- `handoff:` path of the handoff doc.
- `not_tested:` copied from the verification report.

## Rules

- Never ship an eval question whose answer was not verified by solving it with the server's own tools.
- Never ship a config containing a real key, token, or password. Configs carry key names; values are filled in by the user in their own client or dashboard.
- Never claim the server works in a client it was not configured for, and never claim it plugs into Muse.
- Never deploy to Vercel, publish an extension, or send anything outward without the user's explicit approval for that step.
- Stop conditions: fewer than 10 verifiable questions exist for the server's data (report the count reached and ship what verified); the user declines packaging for a target (skip that target, deliver the rest).
