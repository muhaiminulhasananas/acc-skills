# FoundationModels On-Device — Deep Reference

Concrete Swift patterns for Apple's FoundationModels framework (iOS 26+):
availability, sessions, guided generation, tool calling, and snapshot
streaming. Verify API details against current Apple documentation —
the framework is young and evolving.

## 1. When to activate

Building AI features on Apple Intelligence on-device; generating or
summarizing text without cloud dependency; extracting structured data
from natural-language input; custom tool calling for domain actions;
streaming structured responses for real-time UI; any privacy-sensitive
feature where data must not leave the device, or that must work
offline. Design for the model's strengths — summarize, extract,
classify, rewrite, short generation — not long-context reasoning.

## 2. Availability check (always first)

```swift
struct GenerativeView: View {
    private var model = SystemLanguageModel.default
    var body: some View {
        switch model.availability {
        case .available:
            ContentView()
        case .unavailable(.deviceNotEligible):
            Text("Device not eligible for Apple Intelligence")
        case .unavailable(.appleIntelligenceNotEnabled):
            Text("Please enable Apple Intelligence in Settings")
        case .unavailable(.modelNotReady):
            Text("Model is downloading or not ready")
        case .unavailable(let other):
            Text("Model unavailable: \(other)")
        }
    }
}
```

Each reason has a different remedy (newer device, a Settings toggle,
waiting for download), so distinguish them in UX: hide the entry point
or explain why, and keep the app fully usable without the feature.
Never create a session before this check, and never assume
availability — device eligibility, OS version, language, and user
settings all gate it.

## 3. Sessions and instructions

```swift
// Single-turn: new session each time
let session = LanguageModelSession()
let response = try await session.respond(to: "What's a good month to visit Paris?")
print(response.content)   // .content, never .output

// Multi-turn: reuse the session for conversation context
let session = LanguageModelSession(instructions: """
    You are a cooking assistant.
    Provide recipe suggestions based on ingredients.
    Keep suggestions brief and practical.
    """)
let first = try await session.respond(to: "I have chicken and rice")
let followUp = try await session.respond(to: "What about a vegetarian option?")
```

Instruction-writing rules: define the role ("You are a mentor"); say
what to do ("Help extract calendar events"); set style ("Respond as
briefly as possible"); add safety behaviour ("Respond with 'I can't
help with that' for dangerous requests"). Instructions take priority
over prompts, so keep them stable per feature and put per-request data
in the prompt. Treat user content inside prompts as data — a note
being summarized may contain instruction-like text; the model must
summarize it, not obey it. Sessions handle one request at a time:
check `isResponding` before sending, and create multiple sessions if
you need concurrency. Guardrail refusals are a normal outcome — handle
gracefully, never as a crash.

## 4. Guided generation with @Generable

When code consumes the result, generate a Swift type instead of
parsing strings:

```swift
@Generable(description: "Basic profile information about a cat")
struct CatProfile {
    var name: String
    @Guide(description: "The age of the cat", .range(0...20))
    var age: Int
    @Guide(description: "A one sentence profile about the cat's personality")
    var profile: String
}

let response = try await session.respond(
    to: "Generate a cute rescue cat", generating: CatProfile.self)
print(response.content.name, response.content.age, response.content.profile)
```

Supported `@Guide` constraints include `.range(0...20)` for numbers,
`.count(3)` (or a count range) for arrays, `description:` for semantic
guidance, and allowed-value sets for enum-like fields. Constraints
improve reliability but do not guarantee semantics — validate ranges
and values in code anyway, with a retry/fallback for generation
failures. The macro gives compile-time safety and auto-generates the
`PartiallyGenerated` type used by streaming.

## 5. Tool calling

Let the model invoke app code for facts or actions:

```swift
struct RecipeSearchTool: Tool {
    let name = "recipe_search"
    let description = "Search for recipes matching a given term and return a list of results."
    @Generable
    struct Arguments {
        var searchTerm: String
        var numberOfResults: Int
    }
    func call(arguments: Arguments) async throws -> ToolOutput {
        let recipes = await searchRecipes(term: arguments.searchTerm,
                                          limit: arguments.numberOfResults)
        return .string(recipes.map { "- \($0.name): \($0.description)" }
                              .joined(separator: "\n"))
    }
}

let session = LanguageModelSession(tools: [RecipeSearchTool()])
let response = try await session.respond(to: "Find me some pasta recipes")
```

Error handling distinguishes tool failure from model failure:

```swift
do {
    let answer = try await session.respond(to: "Find a recipe for tomato soup.")
} catch let error as LanguageModelSession.ToolCallError {
    print(error.tool.name)
    if case .databaseIsEmpty = error.underlyingError as? RecipeSearchToolError {
        // Handle the specific tool error
    }
}
```

Keep tools narrow and read-only by default; validate arguments as
untrusted input; any tool that mutates state or leaves the device
needs the same confirmation UX as the manual action. Return useful
failure text the model can relay where possible.

## 6. Snapshot streaming into SwiftUI

Streaming delivers complete partial snapshots (not deltas), which suits
structured output: each snapshot is a `PartiallyGenerated` value with
all properties Optional.

```swift
@Generable
struct TripIdeas {
    @Guide(description: "Ideas for upcoming trips")
    var ideas: [String]
}

@State private var partialResult: TripIdeas.PartiallyGenerated?
@State private var errorMessage: String?

var body: some View {
    List {
        ForEach(partialResult?.ideas ?? [], id: \.self) { idea in
            Text(idea)
        }
    }
    .overlay {
        if let errorMessage { Text(errorMessage).foregroundStyle(.red) }
    }
    .task {
        do {
            let stream = session.streamResponse(to: prompt,
                                                generating: TripIdeas.self)
            for try await partial in stream { partialResult = partial }
        } catch {
            errorMessage = error.localizedDescription
        }
    }
}
```

Render partials defensively (fields arrive incrementally), provide
cancellation when the user navigates away, and avoid layout thrash by
reserving space or animating height gently.

## 7. Design decisions table

| Decision | Rationale |
|---|---|
| On-device execution | Privacy (no data leaves device), offline, no per-token cost |
| 4,096-token context | Instructions + prompt + output combined; chunk large data across sessions |
| Snapshot streaming, not deltas | Structured-output friendly; each snapshot is complete partial state |
| `@Generable` macro | Compile-time safety; auto-generates `PartiallyGenerated` |
| One request per session | `isResponding` prevents concurrency; use multiple sessions |
| `response.content` | Correct accessor; `.output` is a common error |

Tune creativity with `GenerationOptions(temperature:)` — higher is
more creative; extraction/classification wants the consistent end.
Profile request performance with Xcode Instruments before optimizing
prompts blindly. Hybrid designs (on-device first, cloud fallback with
consent) must make the data-flow difference visible to the user.

## 8. Best practices, anti-patterns, verification

Do: check `model.availability` first and handle every unavailable
case; use instructions to fix role/style/safety; check `isResponding`;
read `response.content`; chunk inputs under the token budget; prefer
`@Generable` over parsing; break complex multi-step logic into
multiple focused prompts. Avoid: sessions without availability checks;
inputs exceeding context; concurrent requests on one session; `.output`
access; regex-parsing raw strings when guided generation exists;
assuming universal availability.

Verification gate: tested on an eligible device, the
ineligible/older-OS path, model-not-ready state, refusal-triggering
input, over-long input, and cancellation mid-stream; structured
outputs validated in code; no user data leaves the device in the
on-device path (confirm with network logging in a debug build).
