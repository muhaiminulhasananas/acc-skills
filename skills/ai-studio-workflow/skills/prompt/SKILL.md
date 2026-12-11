---
name: ai-studio-workflow-prompt
description: "Use when writing the AI Studio prompt for a ExampleApp fix or feature, from code actually read on GitHub — phase 1 of ai-studio-workflow. Use when the user asks for a fix, a feature, or a new version prompt for AI Studio. Do NOT use to verify a push (phase 2), to download an APK (phase 3), or to write Kotlin directly."
---

# Prompt (AI Studio Workflow, Phase 1)

Write the prompt the user pastes into Google AI Studio — from code actually read, never from a guess.

## Inputs

- The user's bug report or feature request, in his words.
- The current code, read on GitHub first (`get_file_contents` on the files the bug touches). If the code has not been read, read it before writing a word of the prompt.
- The current version: versionName + versionCode from the app's `build.gradle` / `build.gradle.kts` on GitHub. The next version bumps both (e.g. 1.3.8 / code 30 → 1.3.9 / code 31).

## Steps

1. **Read the code the bug touches.** Open each relevant file with `get_file_contents` and find the exact lines behind the bug. Note file name + line numbers.
2. **Write the bug report from the code.** State what happens, what should happen, and the root cause with file:line evidence. Never invent a root cause — a cause with no code behind it is a guess, and the prompt must not present it as fact.
3. **Write the required fix as numbered steps.** Each step names the file and the change. Add a "Do NOT change" list for behaviour that must stay (auto-back + PIN behaviour, the 1-minute unlock window, the detection list, Guardian alerts, the PIN itself — adapt the list to the task).
4. **Write acceptance tests.** Every test is checkable on the phone (e.g. "enable the guard, force-stop the app, within 15 minutes the OFF notification must appear"). No test that cannot be observed.
5. **Set the version bump.** versionName and versionCode both rise by one step. State the exact new values in the prompt.
6. **Set the reply format.** AI Studio must reply with: (1) the files it changed and what changed in each, (2) which acceptance test each change covers, (3) anything it could NOT fix and why. No unrelated rewrites.
7. **Deliver the prompt inline in chat** in one fenced block, ready to copy.
8. **Optionally save a backup copy** as a `.md` file under `~/workspace/goals/example-app-app/files/` — backup only, never the delivery.

## Example

**Input:** "The guard fires too early on the launcher long-press menu. Write the v1.3.8 prompt."

**Output:** prompt delivered inline in chat — bug report citing `isOurAppInfoOrTamperText` in `ProtectionService.kt` with line numbers, root cause (launcher packages not excluded), required fix, do-not-change list (auto-back + PIN, 1-minute unlock), 3 acceptance tests, version bump to 1.3.8 / code 30, model Argon. `code_read:` `ProtectionService.kt` lines around the trigger check. `unverified:` nothing — the launcher long-press was confirmed from the code.

**Input:** "Add a 'Protection status' card to the Home screen."

**Output:** prompt delivered inline in chat — feature request with the four live-status requirements (Accessibility enabled, battery exemption real value, OEM auto-start, Recents lock), each with its fix button, do-not-change list, acceptance tests, version bump to the next version, model Argon.

## Model choice

- App development work (features, real fixes): **Gemini 4 Argon**.
- Quick fixes (small, obvious change): **Hydrogen** is faster and cheaper.
- If the user did not name a model, use Argon and say so in one line.

## Prompt template

```markdown
# AI Studio Prompt — <short title> (ExampleApp v<next>)

Copy the prompt below and paste it into Google AI Studio for the ExampleApp project.
Do not change <the feature that must stay>: <one-line behaviour>. Fix ONLY <the bug / add ONLY the feature>.

---

## PROMPT (paste everything below into AI Studio)

### Bug report / Feature request (verified from the code — do not guess, fix exactly this)

<what happens now, what should happen, root cause with file:line evidence>

### Root causes found in the code (fix ALL of them)

1. **<title>.** <file> ~line N — <evidence and why it breaks>
2. ...

### Required fix (implement all of it, then verify)

A. <step, file named>
B. ...

### Do NOT change

<behaviour that must stay — auto-back + PIN, 1-minute unlock, detection list, Guardian alerts, PIN itself, as relevant>

### Acceptance tests (all must pass before you call this done)

1. <observable test on the phone>
2. ...

### Reply format

Reply with: (1) a short list of the files you changed and what changed in each, (2) confirmation of which acceptance test each change covers, (3) anything you could NOT fix and why. Do not rewrite unrelated features.

Build the APK, confirm it compiles, and bump versionName to <next> and versionCode to <next code>.
```

## Rules

- **Inline in chat, never as a file alone.** The user copies from chat. A file without the chat text is an undelivered prompt.
- **Every root cause cites code.** File + line, read this run. No citation, no cause.
- **One bug or feature per prompt.** Two unrelated changes in one prompt produce a push that cannot be verified cleanly.
- **Never paste a secret into the prompt.** No token, password, PIN, or key — not even a placeholder that looks real.
- **Never ask AI Studio to change the version bump rule.** Every build prompt bumps versionName and versionCode.
- **Never promise the push.** This phase writes the prompt only. The push is verified in phase 2, from GitHub, not from AI Studio's word.

## Return contract

Return to the coordinator:

- `prompt:` the full prompt text (also delivered inline in chat).
- `code_read:` files + lines the root causes rest on.
- `version_bump:` old versionName/versionCode → new versionName/versionCode.
- `model:` Argon or Hydrogen, and why.
- `unverified:` anything in the bug report that could not be confirmed from the code — stated plainly, not folded into the prompt as fact.
