---
name: claude-api-call
description: "Phase 2 of claude-api — write the first Messages API call: messages.create, system prompt, multi-turn history, streaming, and prompt caching. Use when the setup phase is done and the task needs its first working Claude call."
---

# Call — The First Working Messages API Call

Everything goes through `POST /v1/messages`. This phase ends with a minimal working call that compiles and is ready for the harden phase's verified run.

## The minimal call

```python
import anthropic

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=[{"role": "user", "content": "What is the capital of France?"}],
)

for block in response.content:
    if block.type == "text":
        print(block.text)
```

Rules: `response.content` is a list of content blocks — always check `.type` before accessing `.text`. The first message must be `user`. `max_tokens` is required and must be a positive integer.

## System prompt

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    system="You are a helpful coding assistant. Always provide examples in Python.",
    messages=[{"role": "user", "content": "How do I read a JSON file?"}],
)
```

For operator instructions that arrive mid-conversation, append `{"role": "system", ...}` to `messages` instead of editing top-level `system` — this preserves the cached prefix. It must follow a user message (or an assistant message ending in server-tool use), cannot be `messages[0]`, and unsupported models return a 400.

## Multi-turn — the API is stateless

Send the full conversation history every time. Consecutive same-role messages are allowed (the API combines them). Never edit earlier turns when thinking blocks are in play — pass thinking blocks back unchanged on the same model; edited history invalidates them (preserved thinking, 400 on newer accounts).

```python
messages = []
messages.append({"role": "user", "content": user_message})
response = client.messages.create(model="claude-opus-5-5", max_tokens=16000, messages=messages)
messages.append({"role": "assistant", "content": response.content})  # full content, not only the text
```

## Thinking and effort (current models)

- Use `thinking: {"type": "adaptive"}` on Fable 5/5.1, Opus 5.5/5/4.8/4.7/4.6, Sonnet 5.5/5/4.6, Haiku 5.5. On Opus 5.5 and Opus 5, omitting `thinking` runs adaptive anyway.
- **Never** send `budget_tokens` on those models (400). **Never** send `temperature` / `top_p` / `top_k` on them either (400). Control depth with `output_config: {"effort": "low" | "medium" | "high" | "xhigh" | "max"}` — default is `high`, except Opus 5.5 and Haiku 5.5, whose default is `medium` (set it explicitly there).
- Thinking text is omitted by default — set `display: "summarized"` to get a readable summary. Display controls visibility only; thinking is billed the same either way.
- Older models (Haiku 4.5 and earlier) still use `thinking: {"type": "enabled", "budget_tokens": N}` with `budget_tokens < max_tokens`, minimum 1024.

## Streaming

Default to streaming for any request that may involve long input, long output, or high `max_tokens` — it prevents request timeouts.

```python
with client.messages.stream(
    model="claude-opus-5-5",
    max_tokens=64000,
    messages=[{"role": "user", "content": "Write a story"}],
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
    message = stream.get_final_message()  # the complete response, accumulated
```

`messages.stream()` is the recommended helper — it accumulates state and exposes `text_stream` / `get_final_message()`. Raw `stream=True` on `messages.create()` gives only the event iterator with no accumulation.

## Prompt caching — the free win

Cache large repeated context (up to ~90% cheaper on the cached portion). Caching is a prefix match — any byte change in the prefix invalidates everything after it, so keep the system prompt frozen and put volatile content (timestamps, UUIDs, unsorted JSON) at the end.

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    cache_control={"type": "ephemeral"},  # auto-caches the last cacheable block
    system="You are an expert on this large document...",
    messages=[{"role": "user", "content": "Summarize the key points"}],
)
```

Verify hits with `response.usage.cache_read_input_tokens` — if it stays zero across repeated identical-prefix requests, a silent invalidator (a `datetime.now()` in the system prompt, unsorted `json.dumps()`, a varying tool set) is at work.

## Stop reasons — check before reading content

| `stop_reason` | Meaning | What to do |
|---|---|---|
| `end_turn` | Finished naturally | Read the text blocks |
| `max_tokens` | Hit the limit | Raise `max_tokens` or stream |
| `stop_sequence` | Hit a custom stop sequence | Expected — handle per task |
| `tool_use` | Claude wants to call a tool | Execute tools, continue the loop (tool-use phase) |
| `pause_turn` | Paused, can resume | Resume per the agentic flow |
| `refusal` | Declined for safety reasons | Read `stop_details` (category, explanation) — do not read the text as an answer |

For Fable 5.1 / Opus 5.5 / Opus 5 / Sonnet 5.5, include the server-side `fallbacks` parameter by default (`betas: ["server-side-fallback-2026-07-01"]` + `fallbacks: "default"`) and tell the user it is enabled; drop it only if they decline.

## Return contract

Deliver the minimal working call (or the updated call code) plus: the exact model ID used, the thinking/effort settings chosen and why, whether streaming and caching are on, and what is still untested (the live run belongs to the harden phase — do not run a live call here without approval).
