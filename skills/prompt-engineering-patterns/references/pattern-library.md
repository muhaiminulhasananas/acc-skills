# Pattern Library — Before / After (Prompt Engineering Patterns)

Every pattern below is shown as a **before → after** pair on the user's real work. Copy the after-version as a starting template; adapt the slots, don't copy the content blindly. Patterns are numbered as in the main SKILL.md.

---

## Pattern 1 — Role + Task + Constraints (the skeleton)

The mandatory skeleton. Every prompt gets all six slots; an empty slot is an unfinished prompt.

### Before (HSC Chemistry — vague)

> রসায়ন প্রশ্ন বানাও

No role, no topic, no level, no count, no format. Every run drifts: sometimes 3 questions, sometimes 10, sometimes English, sometimes no answers.

### After

> তুমি বাংলাদেশের HSC রসায়ন পরীক্ষার প্রশ্ন প্রণেতা।
>
> কাজ: অধ্যায় ৩ (পর্যায়বৃত্ত ধর্ম ও রাসায়নিক বন্ধন) থেকে ৫টি প্রশ্ন বানাও।
>
> সীমা:
> - পুরো উত্তর বাংলায় (বাংলা স্ক্রিপ্টে) লিখবে।
> - HSC স্তরের প্রশ্ন হবে; ১টি সংখ্যাভিত্তিক, ১টি যুক্তিভিত্তিক, বাকি ৩টি সংক্ষিপ্ত।
> - প্রতিটি প্রশ্নের পাশে নম্বর লিখবে।
>
> আউটপুট:
> ১. নম্বরসহ ৫টি প্রশ্ন
> ২. আলাদা "উত্তর সংকেত" অংশে প্রতিটি প্রশ্নের সংক্ষিপ্ত উত্তর
>
> যাচাই: উত্তর দেওয়ার আগে দেখো — প্রশ্ন ৫টি কি না, বাংলায় কি না, উত্তর সংকেত আলাদা কি না। না হলে ঠিক করে তারপর উত্তর দাও।

**What changed:** role added (examiner, not "helpful assistant"), one task verb, constraints as a list, exact output shape, a self-check line.

### Before (ShopExample research — drifting)

> ShopExample নিয়ে রিসার্চ করো

Some days it returns news, other days opinions, no sources, no structure.

### After

> You are a startup research analyst covering Dhaka's quick-delivery market.
>
> Task: research one question about ShopExample's competitors today: Foodpanda, Foodi, Daraz, Alfamart.
>
> Constraints:
> - Dhaka market only; ignore other cities unless the source is about Dhaka expansion.
> - Base every finding on a named source; say "I don't know" rather than guessing.
> - No opinions, no recommendations — findings only.
>
> Output (in exactly these sections, in this order):
> ## Findings
> ## Confidence (high / medium / low per finding, with one line why)
> ## What I did not check
>
> Verify before answering: every finding has a source, the sections are in order, nothing outside Dhaka is claimed.

---

## Pattern 2 — Few-shot (show, don't tell)

Use when the output shape matters and can be shown. 2–4 examples, identical format, one edge case.

### Before (AI Studio / ExampleApp — format keeps breaking)

> এই Kotlin কোডটা ঠিক করো [code]

The model returns a wall of code, sometimes with explanation, sometimes without, sometimes refactoring unrelated parts.

### After (same task + one example of the exact shape)

> You are a senior Android developer (Kotlin).
>
> Task: fix only the bug in the code below. Do not refactor anything else.
>
> Constraints:
> - Explain each change in 2–3 lines, in plain language.
> - Put fixed code in one Kotlin code block, then the explanation.
>
> Example:
>
> Input: `fun isValid(pin: String) = pin.length == 4`
> Output:
> ```kotlin
> fun isValid(pin: String) = pin.length == 4 && pin.all { it.isDigit() }
> ```
> Explanation: the old version accepted "abcd" as a valid PIN. The fix also checks every character is a digit.
>
> Edge case: if the input code has no bug, say "No bug found" and do not change the code.
>
> --- INPUT ---
> [paste code]
> --- END INPUT ---

**What changed:** one example teaches the exact shape (code block, then short explanation); the edge case ("no bug") stops the model inventing a fix where none is needed.

### Few-shot example set for HSC questions (Pattern 2, full set)

Simple case, typical case, edge case — same format throughout:

> উদাহরণ ১ (সহজ): প্রশ্ন: "পর্যায় সারণিতে মৌলের আকার বাম থেকে ডানে কমে কেন?" — উত্তর সংকেত: "কার্যকর নিউক্লিয়ার চার্জ বাড়ে, তাই ইলেকট্রন মেঘ নিউক্লিয়াসের দিকে টানা হয়।"
>
> উদাহরণ ২ (সাধারণ): প্রশ্ন: "NaCl-এর গলনাঙ্ক বেশি কেন? ২ নম্বরের উত্তর দাও।" — উত্তর সংকেত: "শক্তিশালী আয়নিক বন্ধন ভাঙতে বেশি শক্তি লাগে।"
>
> উদাহরণ ৩ (edge case — অস্পষ্ট প্রশ্ন): প্রশ্ন: "বন্ধন কী?" — উত্তর সংকেত: "প্রশ্নটি অস্পষ্ট — কোন বন্ধন (আয়নিক/সমযোজী/ধাতব) তা উল্লেখ করো।" (Do not guess which bond was meant.)

---

## Pattern 3 — Chain-of-thought (reasoning)

Use for multi-step work: chemistry numericals, debugging, planning. Zero-shot first; few-shot traces only if testing proves a need.

### Before (chemistry numerical — wrong answers)

> ২ মোল NaOH-কে প্রশমিত করতে কত গ্রাম HCl লাগবে?

The model jumps to an answer, sometimes with the wrong molar mass, no steps shown.

### After

> তুমি HSC রসায়ন শিক্ষক। প্রশ্নটি ধাপে ধাপে সমাধান করো।
>
> প্রশ্ন: ২ মোল NaOH-কে প্রশমিত করতে কত গ্রাম HCl লাগবে?
>
> ধাপগুলো এই আকারে লিখবে:
> ধাপ ১: যা জানা আছে (বিক্রিয়া সমীকরণসহ)
> ধাপ ২: যা বের করতে হবে
> ধাপ ৩: সূত্র ও মান বসানো
> ধাপ ৪: হিসাব
> ধাপ ৫: যাচাই — হিসাবটি আবার করো; উত্তরটি যৌক্তিক কি না দেখো
>
> উত্তর: [চূড়ান্ত উত্তর, এক লাইনে]
>
> পুরো উত্তর বাংলায় লিখবে।

**What changed:** numbered step shape + an explicit verification step. A reasoning chain without verification is how confident wrong answers happen.

### Least-to-most (complex planning — ShopExample example-port-city launch)

> Task: plan ShopExample's example-port-city launch (month 11).
>
> Do it in three passes, in order:
> 1. List the sub-problems (zones, shops, riders, costs) — only the list, no solutions yet.
> 2. Solve each sub-problem in order, using the earlier solutions.
> 3. Combine into the final plan with per-order economics (income Tk 71, contribution Tk 49 — recheck both numbers from the plan).
>
> Verify before answering: every number traces to the plan or a named source.

---

## Pattern 4 — Self-check / verification

Appended to any prompt whose answer will be acted on. 3–5 checks, then "fix it, don't explain it".

```
উত্তর দেওয়ার আগে যাচাই করো:
১. প্রশ্নের প্রতিটি অংশের উত্তর দিয়েছি কি?
২. প্রতিটি তথ্য দেওয়া উপাদান বা উল্লেখ করা উৎস থেকে এসেছে কি? না হলে "জানা নেই" লেখো।
৩. আউটপুটের আকার ঠিক আছে কি (প্রশ্নের সংখ্যা, শিরোনাম, ভাষা)?
৪. হিসাব থাকলে আবার করো — মিলছে কি?
কোনো যাচাইয়ে ব্যর্থ হলে উত্তর ঠিক করে তারপর দাও; ব্যর্থতার ব্যাখ্যা দিও না।
```

For factual prompts, the grounding line is mandatory:

> Base your answer only on the provided context / checked sources. If the context does not contain the answer, say "I don't know" rather than guessing.

---

## Pattern 5 — Structured output

One shape, stated once. Pick by consumer: chat reply → Markdown sections; file/next step → fixed headings; app/script → JSON only.

### Before (ShopExample briefing — unparseable)

> আজকের ShopExample আপডেট দাও

Returns a different shape every day; nothing can be compared across days.

### After (fixed sections, fixed order)

> Output (exactly these sections, in this order, nothing else):
>
> ## Findings
> - [finding] — [source]
> ## Confidence
> - [finding]: high / medium / low — [one line why]
> ## What I did not check
> - [item]
>
> If a field cannot be filled from a checked source, write `unknown` — do not invent a value.

### JSON shape (app-fed output only)

```
Output ONLY this JSON object, no text before or after it:
{
  "title": "string, required",
  "company": "string, required",
  "location": "string, or null if unknown",
  "requirements": ["string, ..."]
}
```

Note: in plain chat (Muse, Gemini in AI Studio) there is no JSON mode — the schema is enforced by instruction text plus the self-check. Expect occasional variation and say so; do not claim a guarantee the tool cannot give.

---

## Pattern 6 — Progressive disclosure (start simple)

Start at Level 1. Move up only when testing proves a failure.

| Level | Prompt | When to stop here |
|---|---|---|
| 1 Direct | "Summarize this article in 3 bullet points: {text}" | Passes the test set — stop |
| 2 + Constraints | Level 1 + format, length, language | Format failures |
| 3 + Reasoning | Level 2 + step-by-step + verification | Wrong multi-step answers |
| 4 + Examples | Level 3 + 2–4 few-shot examples | Shape/edge-case failures persist |

**Anti-pattern (from the original's own pitfall list):** opening with a Level-4 prompt for a Level-1 job. If the simple version passes, the complex version is token bloat, not quality.

---

## Pattern 7 — Iteration loop (fixed budget)

The loop, as a prompt to yourself:

```
1. Baseline: run the original prompt on 5–10 test cases. Record pass/fail per case.
2. Change ONE thing. Run again. Record the new score.
3. Stop when: the pass bar is met, OR 3 iterations are spent, OR an iteration
   improves nothing, OR the failure is in the task (needs splitting / more input).
4. Keep the winner. Version it (deep tier): prompts/<slug>-v<n>.md with date,
   score, and a one-line changelog.
```

**Before (open-ended tweaking):** "keep improving this prompt until it's perfect" — no end, no record, no proof.
**After:** the loop above — a prompt is "better" only when its test score says so.

---

## Quick reference — which pattern for which failure

| Failure | Patterns |
|---|---|
| Vague / drifting output | 1 + 5 |
| Wrong format | 5 + 2 |
| Wrong multi-step answers | 3 + 4 |
| Invented facts | 1 (grounding) + 4 |
| Examples teach the wrong thing | 2 (replace examples) |
| Prompt too long / bloated | 6 (strip back) |
| Wrong tone / language | 1 (role + language constraint) |
| Endless tweaking | 7 (fixed budget + stop rule) |
