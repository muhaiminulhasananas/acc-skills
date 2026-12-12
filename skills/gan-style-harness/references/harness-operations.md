# GAN-Style Harness Operations — detail expansion

Companion to the main skill. Inspiration: Anthropic's March 2026 harness
design writing for long-running application development (Prithvi
Rajasekaran). Core insight: agents asked to evaluate their own work are
pathological optimists — they praise mediocre output and talk themselves
out of legitimate issues — while engineering a separate evaluator to be
ruthlessly strict is far more tractable than teaching a generator to
self-critique. Same dynamic as GANs: generator produces, evaluator
critiques, feedback drives the next iteration.

## 1. When to use / not use

Use: complete applications from a one-line prompt; frontend design needing
high visual quality; full-stack projects needing working features, not just
code; anywhere "AI slop" aesthetics are unacceptable; projects worth
investing roughly $50–200 for production-quality output.
Not: quick single-file fixes (standard one-shot agent run); tight budgets
(under ~$10); simple refactoring (de-sloppify instead); already
well-specified work with tests (TDD workflow).

## 2. Architecture

```text
PLANNER --(product spec: features, sprints, design direction)--> loop
GENERATOR --build--> live app --test--> EVALUATOR (+ browser automation)
GENERATOR <--structured feedback-- EVALUATOR      (5-15 iterations)
```

## 3. The three agents

**Planner** (product manager): expands a brief into a full specification —
in the reference design a 16-feature, multi-sprint spec with user stories,
technical requirements, visual design direction, and the evaluation
criteria the evaluator will later use. Deliberately ambitious: conservative
planning yields underwhelming results. Ambiguity is cheapest to kill here.
**Generator** (developer): implements to spec in structured sprints (or
continuous mode with newer models); negotiates a "sprint contract" with the
evaluator before writing code; full-stack tooling (React, FastAPI/Express,
databases, CSS); manages git between iterations; reads evaluator feedback
file at the start of each iteration and incorporates it. Never grades
itself.
**Evaluator** (QA engineer): tests the live running application, not just
code — browser automation (Playwright MCP in the reference setup) to click
through features, fill forms, test API endpoints and error states. Scores
four configurable criteria, returns structured feedback with scores and
specific issues, engineered ruthlessly strict: never praises mediocre work,
never edits the work, never suggests fixes it then evaluates.
Models: Sonnet-class by default for all three; raise per role
(`GAN_PLANNER_MODEL`, `GAN_GENERATOR_MODEL`, `GAN_EVALUATOR_MODEL`, e.g. to
opus) for deeper spec expansion, maximum coding capability, or stronger
judgment/tool use respectively. Tool surface for the harness: read, write,
edit, shell, search, subagent dispatch; evaluator additionally gets browser
tools.

## 4. Rubric (default, each criterion 1–10)

Design Quality (weight 0.3): 1–3 generic/template/"AI slop"; 4–6 competent
but unremarkable; 7–8 distinctive cohesive identity; 9–10 could pass for a
professional designer's work.
Originality (0.2): 1–3 default colours, stock layouts, no personality; 4–6
some custom choices, mostly standard; 7–8 clear creative vision; 9–10
surprising, delightful, genuinely novel.
Craft (0.3): 1–3 broken layouts, missing states, no animation; 4–6 works
but rough, inconsistent spacing; 7–8 polished, smooth transitions,
responsive; 9–10 pixel-perfect, delightful micro-interactions.
Functionality (0.2): 1–3 core features broken/missing; 4–6 happy path works,
edge cases fail; 7–8 all features work, good error handling; 9–10
bulletproof. Broken-but-pretty must fail: functionality is exercised, not
imagined.
Scoring: weighted score = Σ criterion × weight; pass threshold 7.0 default;
max iterations 15 default, typically 5–15 sufficient. Every deduction names
location, problem, and expected improvement with evidence (screenshot,
failing flow, measured value) — "make it pop" is not feedback. Track scores
per iteration; keep every iteration's artefact, since the best-scoring
version (not necessarily the last) is the deliverable if budget ends the
loop. A plateau below threshold for ~3 iterations means change spec, rubric,
or approach and flag for human review — not more identical iterations.

## 5. Invocation shapes

Command form: a build command taking the brief, with flags for max
iterations and pass threshold (e.g. `--max-iterations 10
--pass-threshold 7.5`); a design mode runs generator+evaluator only, no
planner, for landing-page-class work. Shell form: a harness script taking
the brief, configured by environment (below). Manual form, four steps:
(1) planner agent reads its prompt file, expands the brief, writes
`spec.md`; (2) generator reads the spec, implements sprint 1, starts the
dev server (port 3000 default); (3) evaluator with browser tools tests the
live app, scores the rubric, writes `feedback-001.md`; (4) generator reads
spec + feedback file, addresses all issues; repeat 3–4 until threshold.
Feedback always travels as a file (`feedback-NNN.md`), never inline —
inline feedback gets truncated, summarised, or lost between contexts.

## 6. Configuration

| Variable | Default | Meaning |
|---|---|---|
| `GAN_MAX_ITERATIONS` | `15` | Max generator–evaluator cycles |
| `GAN_PASS_THRESHOLD` | `7.0` | Weighted score to pass (1–10) |
| `GAN_PLANNER_MODEL` | `sonnet` | Planning model |
| `GAN_GENERATOR_MODEL` | `sonnet` | Generator model |
| `GAN_EVALUATOR_MODEL` | `sonnet` | Evaluator model |
| `GAN_EVAL_CRITERIA` | `design,originality,craft,functionality` | Criteria list |
| `GAN_DEV_SERVER_PORT` | `3000` | Live app port |
| `GAN_DEV_SERVER_CMD` | `npm run dev` | Dev server command |
| `GAN_PROJECT_DIR` | `.` | Working directory |
| `GAN_SKIP_PLANNER` | `false` | Use spec directly |
| `GAN_EVAL_MODE` | `playwright` | `playwright` / `screenshot` / `code-only` |

Evaluation modes: playwright (browser MCP + live interaction; full-stack UI
apps), screenshot (visual analysis; static sites, design-only), code-only
(tests + lint + build; APIs, libraries, CLI tools — criteria typically
become functionality/performance/security). Budget (iterations, spend,
time) is enforced outside the agents; whichever limit hits first ends the
loop, with a human checkpoint before anything irreversible (deploy, send,
publish).

## 7. Scaling the harness to model capability

Every harness component encodes an assumption about what the model cannot
do alone; when models improve, re-test assumptions and strip what is no
longer needed. Stage 1, weaker (Sonnet-class): full sprint decomposition,
context resets between sprints (avoid context anxiety), two-agent minimum
(initializer + coding agent), heavy scaffolding. Stage 2, capable
(Opus 4.5-class): full three-agent harness, sprint contracts before each
phase, ~10-sprint decomposition for complex apps, resets still useful but
less critical. Stage 3, frontier (Opus 4.6-class): single planning pass,
continuous generation, evaluation reduced to one end pass, no sprint
structure, automatic compaction handles context growth. Calibrate
empirically: iteration 1 far off → shrink the unit of work, not raise the
iteration cap; strong generators converge in 2–3 rounds.

## 8. Anti-patterns

1. Evaluator too lenient — passing everything on iteration 1 means the
   rubric is too generous; tighten criteria, add explicit penalties for
   common AI patterns (default gradients, stock hero, template cards).
2. Generator ignoring feedback — feedback as a file it must read first each
   iteration, defects listed in priority order.
3. Infinite loops — always cap iterations; plateau ~3 rounds → stop, human
   review.
4. Superficial evaluation — screenshots only; the evaluator must interact:
   click, fill, submit, break things, test error/empty states.
5. Evaluator praising its own fixes — evaluator critiques only; generator
   fixes; never the same agent for both on the same defect.
6. Context exhaustion — automatic compaction or resets between major phases
   on long sessions; spec/feedback files are the durable memory.

## 9. Expected results and the trade-off

Published reference results: solo agent ~20 minutes / ~$9 / barely
functional with broken core features and generic design, versus harness
4–6 hours / $125–200 / production-ready, all core features working,
distinctive polished design. That is roughly 20× time and cost for a
qualitative leap — spend it only where quality is the bottleneck, and say
the expected cost/time to the user before starting.

## 10. Verification gate

- [ ] Spec + rubric written before iteration; weights sum to 1; threshold
      and budget fixed up front.
- [ ] Roles separated: generator never self-grades, evaluator never edits
      or grades its own suggested fixes.
- [ ] Evaluator exercised the live artefact in the chosen mode; evidence
      attached per criterion; feedback files per iteration.
- [ ] Score history tracked; plateau rule honoured; best-scoring artefact
      delivered if budget ended the loop.
- [ ] Budget compliance shown (iterations/spend/time); remaining defects
      listed, not hidden by the score; human checkpoint before irreversible
      steps.

References: Anthropic harness-design engineering post (Mar 2026) and
secondary analyses of harness engineering (Epsilla's GAN-loop deconstruction,
Martin Fowler, OpenAI) for broader context.
