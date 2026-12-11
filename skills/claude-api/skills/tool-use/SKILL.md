---
name: claude-api-tool-use
description: "Phase 3 of claude-api — define tools, run the Tool Runner loop (or the manual loop), validate tool inputs, and handle stop reasons and refusals. Use when the Claude API task needs Claude to call tools, run an agentic loop, or return structured output. Skip when the task needs no tools."
---

# Tool Use — Tools, the Loop, and Structured Output

Only run this phase when the task needs tools. Everything still goes through `POST /v1/messages` — tools are a feature of that one endpoint, not a separate API.

## Define tools — typed, with strict validation

Define tools as typed functions and let the SDK generate the schema. In Python, the `@beta_tool` decorator turns a typed function into a tool; in TypeScript, `betaZodTool` with a Zod schema does the same.

```python
import anthropic
from anthropic import beta_tool

client = anthropic.Anthropic()

@beta_tool
def get_weather(location: str, unit: str = "celsius") -> str:
    """Get current weather for a location.

    Args:
        location: City and state, e.g., San Francisco, CA.
        unit: Temperature unit, either "celsius" or "fahrenheit".
    """
    return f"72°F and sunny in {location}"
```

Use `strict: true` on tool schemas so the API validates arguments — schema-invalid arguments are rejected instead of silently passed to your function.

## The Tool Runner (recommended)

The Tool Runner is the SDK's helper that runs the request → execute → loop cycle for the tools you define. No built-in tools, no filesystem access, no sandbox — you supply every tool and host the compute.

```python
runner = client.beta.messages.tool_runner(
    model="claude-opus-5-5",
    max_tokens=16000,
    tools=[get_weather],
    messages=[{"role": "user", "content": "What's the weather in Paris?"}],
)

for message in runner:  # each iteration yields a message; stops when Claude is done
    print(message)
```

Per-turn hooks still give you approval gates, error interception, result modification (e.g. `cache_control`), and retries. For async Python, use `@beta_async_tool` with `async def`.

## The manual loop (when you must own the loop)

Use it only when no beta dependency is acceptable, or the control flow does not fit the Tool Runner's hooks.

```python
messages = [{"role": "user", "content": user_message}]

while True:
    response = client.messages.create(
        model="claude-opus-5-5",
        max_tokens=16000,
        tools=[tool_schema],
        messages=messages,
    )
    if response.stop_reason != "tool_use":
        break
    messages.append({"role": "assistant", "content": response.content})
    for block in response.content:
        if block.type == "tool_use":
            result = run_tool(block.name, block.input)  # your function
            messages.append({
                "role": "user",
                "content": [{"type": "tool_result", "tool_use_id": block.id, "content": result}],
            })
```

Rules for the loop: validate every parsed tool input against its schema before running it (the typed runner helpers do this; `betaTool()` JSON-Schema tools and manual loops must validate themselves). Treat a failure like invalid JSON — return an `INVALID_JSON` error `tool_result` when you hold the block, re-issue otherwise. Check `max_tokens` / `refusal` stop reasons before running tools. Never edit earlier turns mid-loop (preserved thinking).

## Streaming with tools

When a streaming request defines user-defined (client) tools, set `eager_input_streaming: true` on each tool so large tool inputs (file contents, code, documents) stream as they are generated instead of arriving in one burst. The client then owns validation: the SDKs' tolerant parsers can return a silently truncated input instead of raising, so validate each parsed tool input against its schema before running it. Leave it off for non-streaming requests, for server tools, and when the request goes through a proxy or an older deployment that rejects the field.

## Forced tool choice is gone on current models

On Fable 5.1, Opus 5.5, Sonnet 5.5 (and Fable 5 / Opus 5), `tool_choice: {"type": "any"}` or `{"type": "tool", "name": ...}` returns a 400. Use `{"type": "auto"}` plus a prompt instruction naming the tool (with `strict: true` for schema-valid arguments), or structured outputs.

## Structured outputs

Constrain the response format with `output_config.format` on `messages.create()` and/or `strict: true` tool parameter validation. The recommended approach is `client.messages.parse()`, which validates responses against your schema automatically. (The old `output_format` parameter is deprecated — use `output_config`.)

## Refusals

A `refusal` stop reason (HTTP 200, not an error) means safety classifiers declined the request — check `stop_details` for the category before doing anything else. On Fable 5.1 / Opus 5.5 / Opus 5 / Sonnet 5.5, the server-side `fallbacks` parameter (see the call phase) re-runs the same request on a fallback model inside the same call; a `refusal` on the final response means the whole chain refused.

## Tool Runner is not the Claude Agent SDK

Do not confuse them: the Tool Runner is part of the regular Anthropic SDK and loops over tools **you** define. The Claude Agent SDK (`claude-agent-sdk` / `@anthropic-ai/claude-agent-sdk`) is Claude Code packaged as a library, with built-in tools (file read/write/edit, bash, grep, web search), subagents, and sessions. This skill covers the API Tool Runner only — if the user actually wants the Agent SDK, point them at `code.claude.com/docs/en/agent-sdk` and do not substitute one for the other.

## Return contract

Deliver: the tool definitions, the loop (runner or manual, and why), the validation step for tool inputs, the stop-reason handling, and what is still untested (the live run belongs to the harden phase). If the task turns out to need a hosted or scheduled agent rather than a client-side loop, stop and say so — Managed Agents are out of this skill's scope.
