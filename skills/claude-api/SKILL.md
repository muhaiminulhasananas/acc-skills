---
name: claude-api
description: "Use when the user explicitly asks for the Claude API or Anthropic SDK — calling Claude from code, tool use, streaming, error handling, model choice, or cost control: a Claude-powered feature, a Messages API call, a tool-using agent loop, a streaming response, or a Claude API error. Do NOT use for the user's Gemini work in AI Studio (that is the default — this skill is for occasional Claude API tasks only), and do NOT use to convert Gemini/OpenAI code to Claude unless the user explicitly asks."
---

# Claude API (Muse)

Call Claude from code through the official Anthropic SDK or raw HTTP — one small, correct feature at a time. The original this is built from (Anthropic's official skill) is a 96-file reference dump covering Managed Agents, evals, and model migration; this version keeps only the four phases a real Claude API task needs, and it is honest about whose API this is: the user works with **Gemini in AI Studio, not the Claude API** — this skill is for the occasional Claude API task only.

## The loop

1. **Setup** — dispatch `skills/setup/SKILL.md`: detect the language, install the SDK, resolve credentials, pick the model. Runs first; nothing else starts until credentials resolve.
2. **Call** — dispatch `skills/call/SKILL.md`: the first `messages.create`, system prompt, multi-turn history, streaming, caching. Produces a working minimal call.
3. **Tool use** — dispatch `skills/tool-use/SKILL.md`: tool definitions, the Tool Runner loop (or the manual loop), structured outputs, stop-reason and refusal handling. Only when the task needs tools.
4. **Harden** — dispatch `skills/harden/SKILL.md`: typed error handling, retry policy, cost check (caching, token counting, effort), one verified run. Runs last; no code is delivered unverified.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phase 3 is skipped when the task needs no tools. A subagent's "success" report is never evidence on its own — read the code it produced and run it before the next phase starts.

## Example

**Input:** "Add a Claude-powered summarizer to this Python script — summarize a text file and print the result."

**Output:** `setup` detects Python, runs `pip install anthropic`, checks `ant auth status` (an active profile exists, so no key is asked for). `call` writes the minimal `messages.create` with `model="claude-opus-5-5"`, `max_tokens=16000`, adaptive thinking, and a `main()` that reads the file and prints the text blocks. No tools are needed, so phase 3 is skipped. `harden` adds the typed-exception chain (404 → 429 → APIStatusError → APIConnectionError), a `count_tokens` estimate printed before the call, and runs the script once against a small sample file after the user approves the live call. The key is never in the code.

**Second example — a tool-using agent.** **Input:** "Give that summarizer a tool: when the text file mentions a city, look up the weather and append one line about it."

**Output:** `tool-use` defines one typed tool with `@beta_tool` (`get_weather`, `strict: true`) and runs it through `client.beta.messages.tool_runner()` — no manual loop, because the Tool Runner fits. The loop's stop-reason handling is in place (`tool_use` → execute and continue; `end_turn` → stop). `harden` adds the same typed-exception chain plus a `max_retries=2` note (the SDK default) and verifies with one approved live run on a two-line sample file. The manual loop is not written — the Tool Runner already owns the loop.

## Routing — what this skill does NOT do

- **Gemini work in AI Studio** is the user's default. If the task mentions Gemini, AI Studio, or `google.generativeai`, do not use this skill — that work stays with Gemini. Never offer to switch a Gemini file to Claude unless the user explicitly asks.
- **Managed Agents** (Anthropic-hosted agents, scheduled deployments, outcomes) are out of scope — the original spends most of its pages there. If the user asks for a hosted/scheduled agent, say so and point them at the Managed Agents docs; do not improvise one from this skill.
- **Claude Agent SDK** (`claude-agent-sdk` / `@anthropic-ai/claude-agent-sdk`) is a separate product from the API Tool Runner — do not substitute one for the other. Point the user at `code.claude.com/docs/en/agent-sdk`.
- **Model migration, evals, and hillclimbing** are out of scope. If the user asks to migrate existing Claude code to a newer model or build an eval set, say so and ask whether to build that as a separate piece of work.
- **OpenAI-compatible shims** are never used. Claude is called through the official Anthropic SDK or raw HTTP — never through an OpenAI-compatible endpoint.

## Rules that never bend

- **Never ask for, include, or store an API key.** Credentials resolve in this order: `ANTHROPIC_API_KEY` → `ANTHROPIC_AUTH_TOKEN` → `ant auth login` profile → workload identity. Run `ant auth status` first when no key is set. A key goes through the Secure Vault flow only — never in chat, never in code, never in a file. The zero-arg client constructor (`anthropic.Anthropic()`) is the default.
- **Never guess SDK usage.** Function names, signatures, and import paths come from the documented patterns in this skill or the official SDK docs. If a binding is not documented here, look it up before writing code — do not infer one language's SDK from another's.
- **Use only exact model IDs.** Default is `claude-opus-5-5`. Never append date suffixes, never construct an ID from memory. If the user names a model by attribute ("cheapest Sonnet"), it resolves to `claude-sonnet-5-5`; "haiku" resolves to `claude-haiku-5-5`; "most capable" resolves to `claude-fable-5-1`.
- **Adaptive thinking on current models.** `thinking: {type: "adaptive"}` — never `budget_tokens` on Fable 5/5.1, Opus 5.5/5/4.8/4.7, Sonnet 5.5/5, or Haiku 5.5 (it returns a 400). Never send `temperature` / `top_p` / `top_k` on those models either (also a 400). Control depth with `output_config.effort` (`low` / `medium` / `high` / `xhigh` / `max`).
- **Check `stop_reason` before reading `content`.** A `refusal` stop reason means Claude declined — read `stop_details` for the category, do not read the text as an answer. For `tool_use`, execute the tools and continue the loop; for `max_tokens`, raise the limit or stream.
- **History is append-only.** Never edit earlier turns when thinking blocks are in play — edited history invalidates them (preserved thinking, 400 on newer accounts). Pass thinking blocks back unchanged on the same model.
- **Every live call spends real money.** Never run a live API call as a "quick test" without the user's approval. Dry-run everything else first (compile, lint, a mocked response), and get approval before the first real call.
- **Never mix SDK and raw HTTP.** Official SDK when one exists for the language; raw HTTP only when the user asks for cURL/REST or the language has no SDK.

## What this skill is not

- It is not the user's default LLM skill — Gemini in AI Studio is. This skill covers the occasional Claude API task.
- It does not cover Managed Agents, the Claude Agent SDK, model migration, or evals — those are named as out of scope above.
- It does not run the user's API calls for them on a standing basis — each run is one feature, verified, then delivered.
- It does not invent pricing. Prices in this skill are cached from the source (October 2026); when the user asks what something costs, check the live pricing or the Models API instead of quoting from memory.
