---
name: foundation-models-on-device
description: Add on-device LLM features with Apple's FoundationModels framework (iOS 26+) — availability checks, language-model sessions, guided generation with @Generable structured output, tool calling, and snapshot streaming into SwiftUI. Use when building Apple Intelligence on-device text generation, extraction, summarisation, or classification that must work offline and privately.
---

# Foundation Models On-Device (Apple)

Apple's FoundationModels framework runs a system LLM on the device: private,
offline, no per-token cost — and smaller than a cloud model. Design for its
strengths (summarise, extract, classify, rewrite, short generation) and
never assume it is available: device, OS version, language, and Apple
Intelligence settings all gate it. Verify API details against current Apple
documentation; this framework is young and evolving.

## Availability is a feature state, not an error

Check model availability before offering the feature and design the
unavailable path as a first-class state: hide the entry point or explain
why, and keep the app fully usable without it. Distinguish reasons where
the API exposes them (device ineligible, OS too old, model not ready /
downloading, language unsupported) because the remedy differs.

## Sessions and instructions

Create a session with clear instructions: role, task boundaries, output
style, and what to refuse or ignore. Keep instructions stable per feature;
put per-request data in the prompt. Treat user content inside prompts as
data — a note being summarised may contain text that looks like
instructions, and the model must summarise it, not obey it. Bound output
length through generation options where available, and handle guardrail
refusals as a normal outcome with a graceful message, not a crash.

## Guided generation: structured output

When code consumes the result, do not parse free text. Define a
`@Generable` type with `@Guide` constraints (descriptions, ranges, allowed
values, array counts) and request that type directly:

```swift
@Generable
struct TripSummary {
    @Guide(description: "One-sentence summary")
    var headline: String
    @Guide(description: "Up to 5 key stops", .count(1...5))
    var stops: [String]
    @Guide(description: "Budget tier", .anyOf(["low", "mid", "high"]))
    var budget: String
}
```

Constraints improve reliability but do not guarantee semantics — validate
ranges and enums in code anyway, and design a retry/fallback for generation
failures.

## Tool calling

Expose app capabilities as tools with typed arguments when the model needs
facts or actions (look up a contact, fetch calendar events, search notes).
Keep tools narrow, read-only by default, and validate arguments as
untrusted input. Any tool that mutates state or leaves the device needs the
same confirmation UX as a manual action. Handle tool errors by returning a
useful failure the model can relay, not by throwing through the session.

## Streaming into SwiftUI

Use snapshot streaming for long outputs so text appears progressively;
render partial structured snapshots defensively (fields arrive
incrementally). Provide cancellation when the user navigates away, and
avoid layout thrash by reserving space or animating height changes gently.

## Design decisions

- **On-device vs cloud**: privacy, offline use, latency, and cost favour
  on-device; long context, deep reasoning, and multilingual breadth may
  still need a server model. A hybrid (on-device first, cloud fallback with
  consent) must make the data-flow difference visible to the user.
- **Context budget**: the on-device context window is modest. Chunk or
  pre-summarise long inputs instead of truncating silently.
- **Determinism**: sampling options trade creativity for consistency;
  extraction/classification wants the consistent end.

## Example

Notes app "Summarise" button: availability check hides it on ineligible
devices; session instructions fix tone and length; guided generation
returns headline + action items; streaming shows progress; refusal or
failure falls back to "Couldn't summarise this note" with the note untouched.

## Pitfalls

- Shipping without the unavailable-state design; half your users may see it.
- Parsing free-text output with regex when guided generation exists.
- Feeding entire documents past the context limit and trusting the result.
- Tools with broad write access and no confirmation.

## Verification gate

Tested on: eligible device, ineligible/older OS path, model-not-ready
state, refusal-triggering input, long input, and cancellation mid-stream.
Structured outputs validated in code; no user data leaves the device in the
on-device path.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
