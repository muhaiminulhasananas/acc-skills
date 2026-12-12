# Matching Tables: Intent, Scope, Stack, Workflow

Use these tables during diagnosis. They are heuristics, not a catalogue to
recite: only recommend a command, skill, or agent that actually exists in the
user's installed setup. When availability is unknown, phrase the step by its
function ("run your planning step") rather than inventing a slash command.

## Intent signals (including Chinese triggers)

| Intent | English signals | Chinese signals | Typical first move |
|---|---|---|---|
| New feature | build, create, add, implement | 创建, 实现, 添加 | Plan, then test-first build |
| Bug fix | fix, broken, error, regression | 修复, 报错 | Reproduce with a failing test |
| Refactor | clean up, restructure, extract | 重构, 整理 | Characterisation tests, then move code |
| Research | how to, explore, compare | 怎么, 如何 | Search/read first, decide second |
| Testing | coverage, verify, e2e | 测试, 覆盖率 | Map risk areas, then write tests |
| Review | audit, check, review PR | 审查, 检查 | Diff-first review, security pass |
| Documentation | document, update docs | 文档 | Source-of-truth files first |
| Infrastructure | deploy, CI, docker, database | 部署, 数据库 | Plan + dry-run + rollback note |
| Design | architecture, data model | 设计, 架构 | Options with trade-offs, then decide |

Trigger phrases for this skill itself: "optimize/improve/rewrite my prompt",
"help me prompt", "how should I ask the agent to…", 优化prompt, 改进prompt,
怎么写prompt, 帮我优化这个指令, or an explicit `/prompt-optimize` invocation.
Non-triggers: 优化代码 / 优化性能 / "optimize this code/performance" (engineering
work), configuration questions (route to the setup skill), skill-inventory
questions (route to the stocktake/audit skill), and "just do it" / 直接做
(execution request — decline politely inside this skill).

## Scope sizing

| Scope | Heuristic | Orchestration written into the prompt |
|---|---|---|
| Trivial | One file, roughly <50 lines | Direct ask; no planning ceremony |
| Low | One component/module | Single workflow pass + verify |
| Medium | Several components, one domain | Plan → implement → review → verify |
| High | Cross-domain, 5+ files | Plan first, phased execution, gate per phase |
| Epic | Multi-session, multi-PR, architectural shift | Blueprint-style multi-session plan; one phase per prompt; save/resume context between sessions; worktrees for parallelisable phases |

Uncertainty rule: if no project is detectable, mark scope "estimated from the
draft alone" in the diagnosis instead of presenting it as measured.

## Stack detection signals

Read project instructions first (`CLAUDE.md` or equivalent), then manifests:

| File | Inference |
|---|---|
| `package.json` | Node/TypeScript; check deps for React/Next/Vue |
| `go.mod` | Go; note version and router if visible |
| `pyproject.toml`, `requirements.txt` | Python; check for Django/FastAPI |
| `Cargo.toml` | Rust |
| `build.gradle`, `pom.xml` | Java/Kotlin; `quarkus` vs `spring-boot` decides framework |
| `Package.swift` | Swift/iOS |
| `Gemfile` | Ruby/Rails |
| `composer.json` | PHP/Laravel |
| `*.csproj`, `*.sln` | .NET |
| `Makefile`, `CMakeLists.txt` | C/C++ |
| `cpanfile`, `Makefile.PL` | Perl |

Detected facts go into the optimized prompt as statements ("Go 1.22 + Chi,
detected from go.mod"), never as questions. Undetected stack is flagged
"stack unknown" and becomes a clarification question only if it changes the
work materially.

## Intent → workflow mapping

| Intent | Workflow spine to write into the prompt |
|---|---|
| Feature | plan → tests first → implement → code review → verify |
| Bug fix | failing reproduction test → fix to green → regression check → verify |
| Refactor | characterisation tests → refactor → review → verify behaviour unchanged |
| Research | search-first exploration → findings → plan based on findings |
| Testing | risk map → unit tests → e2e for critical flows → coverage report |
| Review | code review → security-focused second pass |
| Docs | update docs → update codemaps/indexes → check links |
| Infrastructure | plan → dry-run/staging → apply → verify → rollback note |
| Design (medium/high) | plan with options and trade-offs |
| Design (epic) | blueprint skill invocation (a skill, not a `/blueprint` command) |

## Stack → specialist guidance to name

Name only specialists that exist in the setup; the pattern is: framework
patterns + framework testing + framework security + framework verification +
language standards + a language reviewer. Examples of the shape: Django →
django-patterns/tdd/security/verification + python-patterns/testing; Go →
golang-patterns/testing + go reviewer/build-resolver; Spring Boot and Quarkus
each have their own quartet plus java-coding-standards and jpa-patterns;
Kotlin/Android → coroutines/flows, compose patterns, clean architecture;
TypeScript/React → frontend + backend + coding standards; Swift →
swiftui-patterns, concurrency, actor persistence, protocol DI testing;
PostgreSQL → postgres-patterns + database-migrations; Perl →
perl-patterns/testing/security; C++ → cpp-coding-standards + cpp-testing.
Anything unlisted falls back to universal coding standards + a general
reviewer. Verify names against the installed inventory before printing them.

## Model/effort guidance by scope

| Scope | Suggestion shape |
|---|---|
| Trivial–medium | Fast/standard coding model; effort spent on clarity, not depth |
| High | Stronger reasoning model for the planning prompt, standard model for implementation prompts |
| Epic | Strongest model for blueprint/architecture, standard model per execution phase |

Phrase as a recommendation with rationale (cost vs. reasoning depth), never as
a requirement, and adapt names to whatever models the user actually has.

## Multi-prompt splitting template (high/epic)

1. Prompt 1: research + plan only; output is a reviewed plan, no code.
2. Prompts 2..N: one phase each; each ends with its own verification gate and
   a short handoff note (what changed, what remains, open risks).
3. Final prompt: integration test + whole-change review across phases.
4. Between sessions: save/resume mechanisms if available; otherwise the
   handoff note is pasted at the top of the next prompt.

## Quick-version patterns by intent

- Feature: plan the feature; test-first implement; review; verify.
- Bug fix: write the failing test for the bug; fix to green; verify.
- Refactor: refactor-clean the scope; review; verify.
- Research: search-first on the topic; plan from findings.
- Testing: test the module; e2e the critical flows; coverage report.
- Review: code review, then a security-reviewer pass.
- Docs: update docs; update codemaps.
- Epic: blueprint skill for the objective; execute phases behind verify gates.
