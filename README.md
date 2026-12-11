# Awesome Claude Agent Skills — 183 Free AI Agent Skills (SKILL.md) for Claude Code & AI Coding Agents

> **Install 183 production-ready AI agent skills with one command.** A free, open-source library of `SKILL.md` skills for Claude Code, Claude AI, Cursor, Codex, Gemini CLI and other AI coding agents — coding, debugging, code review, deep research, prompt engineering, video editing, YouTube automation, SEO, marketing, documents, data analysis, business, design and exam preparation.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Skills](https://img.shields.io/badge/skills-183-blue) ![Claude Code](https://img.shields.io/badge/Claude_Code-compatible-orange)

## Installation

Install all 183 skills on **macOS**, **Linux** or **Windows** — pick your operating system below.

### macOS

**Option 1 — one command** (requires [Node.js](https://nodejs.org)):

```bash
npx skills add muhaiminulhasananas-cloud/awesome-claude-code-skills
```

**Option 2 — clone and install:**

```bash
git clone https://github.com/muhaiminulhasananas-cloud/awesome-claude-code-skills.git
cd awesome-claude-code-skills
./install.sh
```

Or copy manually:

```bash
mkdir -p ~/.claude/skills
cp -r skills/* ~/.claude/skills/
```

### Linux

**Option 1 — one command** (requires [Node.js](https://nodejs.org)):

```bash
npx skills add muhaiminulhasananas-cloud/awesome-claude-code-skills
```

**Option 2 — clone and install:**

```bash
git clone https://github.com/muhaiminulhasananas-cloud/awesome-claude-code-skills.git
cd awesome-claude-code-skills
./install.sh
```

Or copy manually:

```bash
mkdir -p ~/.claude/skills
cp -r skills/* ~/.claude/skills/
```

### Windows

**Option 1 — one command** (requires [Node.js](https://nodejs.org); run in PowerShell or Command Prompt):

```powershell
npx skills add muhaiminulhasananas-cloud/awesome-claude-code-skills
```

**Option 2 — clone and copy** (PowerShell):

```powershell
git clone https://github.com/muhaiminulhasananas-cloud/awesome-claude-code-skills.git
cd awesome-claude-code-skills
New-Item -ItemType Directory -Force $HOME\.claude\skills
Copy-Item -Recurse skills\* $HOME\.claude\skills\
```

> Note: `./install.sh` is a Unix shell script — on Windows it only runs inside **Git Bash** or **WSL**. In plain PowerShell, use the `Copy-Item` commands above instead.

### Install a single skill

Copy just that skill's folder into your skills directory:

- macOS / Linux: `cp -r skills/<skill-name> ~/.claude/skills/`
- Windows (PowerShell): `Copy-Item -Recurse skills\<skill-name> $HOME\.claude\skills\`

### Verify the installation

Restart Claude Code (or your AI coding agent), then ask it to list its available skills — you should see the 183 skills from this library. If a skill does not appear, check that its folder (containing `SKILL.md`) sits directly inside `~/.claude/skills/` on macOS/Linux, or `$HOME\.claude\skills\` on Windows.

## What are Agent Skills?

Agent Skills are reusable instruction packs (`SKILL.md` files) that teach an AI agent how to do a job properly — the workflow, the quality bar, the pitfalls and the verification steps. Drop a skill folder into your agent's skills directory and the agent loads it when a matching task arrives. Each skill here is self-contained: a main `SKILL.md`, focused sub-skills for each phase, and reference files where needed.

## Skill catalogue

### Coding & Software Engineering (98)

| Skill | What it does |
|---|---|
| [academic_attribution](skills/academic_attribution/SKILL.md) | Keep authorship and citation intact in academic work; refuse requests to strip author names, citations or credits from material that stays. |
| [agent-browser](skills/agent-browser/SKILL.md) | Drive the web for the user — read pages, navigate sites, click and fill forms, extract data, and test web apps in a real browser. |
| [agents-sdk](skills/agents-sdk/SKILL.md) | Use when building, debugging, or reviewing stateful AI agents with the Cloudflare Agents SDK — Agent, AIChatAgent and McpAgent classes on Durable Objects, wi… |
| [agnix](skills/agnix/SKILL.md) | Use when the user asks to lint agent configs, validate skills, check CLAUDE.md or AGENTS.md, validate hooks or MCP configs, audit a SKILL.md, or fix broken s… |
| [ai-studio-workflow](skills/ai-studio-workflow/SKILL.md) | Use when the user returns to ExampleApp work in Google AI Studio — writing a fix or feature prompt for AI Studio, verifying the push landed on GitHub, downlo… |
| [algorithmic-art](skills/algorithmic-art/SKILL.md) | Use when the user wants generative or algorithmic art made with code — a flow field, particle system, recursive pattern, circle packing, interference pattern… |
| [android-development](skills/android-development/SKILL.md) | Build, fix, review and test Kotlin Android apps — Clean Architecture with Hilt, ViewModel + StateFlow, Repository with Room/Retrofit offline-first, coroutine… |
| [audit-context-building](skills/audit-context-building/SKILL.md) | Use when an agent task went wrong, stalled, or wasted tokens and the cause may be its context — or before a long multi-agent run, when the context pipeline i… |
| [auth-implementation-patterns](skills/auth-implementation-patterns/SKILL.md) | Implement authentication and authorization correctly — sessions, JWT with rotation, OAuth2/OIDC, RBAC roles and permissions, password handling — with a threa… |
| [aws-skills](skills/aws-skills/SKILL.md) | Use when the user asks about AWS — designing cloud architecture, choosing AWS services, writing CDK or SST infrastructure as code, estimating AWS costs, revi… |
| [azure-devops](skills/azure-devops/SKILL.md) | Use when the user asks about Azure DevOps — boards, sprints, work items, repos, pull requests, pipelines, wikis, test plans, branch policies, or moving a pro… |
| [bengali-exam-prep](skills/bengali-exam-prep/SKILL.md) | Use when the user asks for the next day's HSC Chemistry study pack, a revision pack, board-style creative questions (সৃজনশীল), or 'আজকের পড়া' / 'কালকের প্যা… |
| [claude-api](skills/claude-api/SKILL.md) | Use when the user explicitly asks for the Claude API or Anthropic SDK — calling Claude from code, tool use, streaming, error handling, model choice, or cost … |
| [claude-code-video-toolkit](skills/claude-code-video-toolkit/SKILL.md) | Use when the user wants a video made or edited with AI tools — a promo, explainer, product demo, sprint review, talking-head video, social short, or parody s… |
| [code-review](skills/code-review/SKILL.md) | Review the changes since a fixed point (commit, branch, tag, or PR) along two axes: Standards (does the code follow this repo's documented coding standards?)… |
| [coinpaprika-api](skills/coinpaprika-api/SKILL.md) | Use when the user asks about cryptocurrency market data — a coin's price (for example, the Bitcoin price), market cap, 24h change, trading volume, historical… |
| [connect-apps](skills/connect-apps/SKILL.md) | Connect Muse to third-party apps through Composio integrations — Gmail, Slack, GitHub, Notion and 1000+ more — so the agent can take real actions in them. |
| [context7](skills/context7/SKILL.md) | Use when the user asks how to use a library or framework, wants current API documentation, a version-specific code example, or a framework pattern before wri… |
| [create-pr](skills/create-pr/SKILL.md) | Use when the user asks to open a pull request, raise a PR, put a branch up for review, or merge a change on GitHub — for example 'open a PR for this branch',… |
| [database-migration](skills/database-migration/SKILL.md) | Use when changing a database schema or moving data in an app — adding, renaming, or removing a column, changing a column type, splitting a table, switching O… |
| [debug-skill](skills/debug-skill/SKILL.md) | Use when a program crashes, produces wrong output, hangs, or you need to see exactly what happens inside it while it runs — set breakpoints, step through exe… |
| [deploy-to-vercel](skills/deploy-to-vercel/SKILL.md) | Use when the user asks to deploy, push live, ship a preview, or get a deployment link for an app or website on Vercel: runs a pre-deploy checklist, deploys t… |
| [devcontainer-setup](skills/devcontainer-setup/SKILL.md) | Use when the user asks to set up a VS Code devcontainer, add devcontainer support to a project, or get an isolated reproducible development environment or a … |
| [dexpaprika-api](skills/dexpaprika-api/SKILL.md) | Research and analyse decentralised-exchange (DEX) data with the DexPaprika API — token prices by contract address, pool liquidity and volume, OHLCV charts, t… |
| [differential-review](skills/differential-review/SKILL.md) | Use when reviewing a pull request, commit, or diff for security vulnerabilities — checking whether a change re-introduces a previously fixed bug, asking what… |
| [dispatching-parallel-agents](skills/dispatching-parallel-agents/SKILL.md) | Use when a task splits into 2+ independent subtasks that can run at the same time — parallel research angles, independent bug fixes in different files, separ… |
| [doc-coauthoring](skills/doc-coauthoring/SKILL.md) | Use when the user wants to write a document together with the assistant — a proposal, technical spec, decision doc, PRD, RFC, business plan section, applicat… |
| [docker-compose-patterns](skills/docker-compose-patterns/SKILL.md) | Use when creating, modifying, debugging, or tearing down a Docker Compose multi-container stack in compose.yaml — wiring services together, adding a database… |
| [evaluation](skills/evaluation/SKILL.md) | Use when you need to measure how good an agent or skill output is — designing a scoring rubric, building a golden test set, running a blind comparison betwee… |
| [executing-plans](skills/executing-plans/SKILL.md) | Execute a written plan inline, step by step, in this session when subagents are not available — the implementer yourself, with a verification gate after ever… |
| [fastapi-templates](skills/fastapi-templates/SKILL.md) | Use when starting a new FastAPI backend, adding a structured API to an existing project, or turning prototype endpoints into a production-ready service — asy… |
| [ffuf-claude-skill](skills/ffuf-claude-skill/SKILL.md) | Fuzz the user's OWN web apps with ffuf to discover hidden paths, parameters, and files — scope gate, planned wordlists, safe rate limits, and triaged findings. |
| [find-bugs](skills/find-bugs/SKILL.md) | Use when the user asks to hunt bugs in a branch, a diff, or a pull request — 'find bugs in this branch', 'check my changes for bugs', 'is this code safe to m… |
| [firecrawl-research-index](skills/firecrawl-research-index/SKILL.md) | Build and query a research index from Firecrawl-crawled content — crawl docs or code, index it on disk, and answer questions from the index with citations. |
| [frontend-design](skills/frontend-design/SKILL.md) | Design distinctive interfaces that do not look like generic AI output — aesthetic direction, color and type systems, page layout, components, interface copy,… |
| [fullstack-dev-skills](skills/fullstack-dev-skills/SKILL.md) | Use when the user asks to build a web app end to end or a full-stack feature spanning frontend and backend, build a REST API with its UI, wire a frontend to … |
| [gh-address-comments](skills/gh-address-comments/SKILL.md) | Use when the user asks to address review comments on an open pull request — 'address the PR comments', 'fix the review feedback', or 'work through the commen… |
| [gh-fix-ci](skills/gh-fix-ci/SKILL.md) | Use when a user asks to debug or fix failing GitHub Actions checks on a PR or branch — inspect the checks and logs, classify the failure, draft a fix plan fo… |
| [git-advanced-workflows](skills/git-advanced-workflows/SKILL.md) | Use when cleaning commit history before a PR, porting a fix across branches, hunting the commit that broke something, recovering lost work, juggling several … |
| [git-pushing](skills/git-pushing/SKILL.md) | Use when the user asks to push, commit and push, push to GitHub, or open a PR, or when a push was rejected or diverged: branch and safety checks, pre-push ve… |
| [github-actions-templates](skills/github-actions-templates/SKILL.md) | Use when the user asks for a GitHub Actions workflow, a CI/CD pipeline, automated testing, building or deploying, a reusable workflow template, or a GitLab C… |
| [grill-me](skills/grill-me/SKILL.md) | Pressure-test a plan or sharpen a loose idea with a relentless interview in rounds — find the holes before you commit. |
| [handoff](skills/handoff/SKILL.md) | Use when a long session is ending, context is about to compact, or work must travel to a new session, a subagent, a side chat, a colleague, or a different ha… |
| [harness-engineering](skills/harness-engineering/SKILL.md) | Use when designing or fixing the control system around an agent — an autonomous loop, a long-running multi-agent job, a research-to-skill pipeline, or any wo… |
| [hashicorp-agent-skills](skills/hashicorp-agent-skills/SKILL.md) | Use when the user asks for HashiCorp infrastructure work — writing, reviewing, testing or applying Terraform HCL or a Terraform module, building a machine im… |
| [implement-spec](skills/implement-spec/SKILL.md) | Use when the user hands you a written spec, plan, or ticket list and asks you to build it step by step — 'implement this spec', 'build this to spec', 'execut… |
| [improve-codebase-architecture](skills/improve-codebase-architecture/SKILL.md) | Scan a codebase for deepening opportunities — shallow modules that could become deep ones — and present them as a visual report, then walk the user through w… |
| [iterate-pr](skills/iterate-pr/SKILL.md) | Use when the user says fix CI on this PR, iterate on this PR until checks pass, address PR feedback, or keep pushing fixes until green: loop fix, push and wa… |
| [jules](skills/jules/SKILL.md) | Use when the user wants a coding task handed to Google Jules, Google's async coding agent — 'have Jules fix it', 'delegate to Jules', 'send to Jules', 'ask J… |
| [kaizen](skills/kaizen/SKILL.md) | Use when improving how work is done — a workflow, a recurring task, a skill, or a process that feels slow, wasteful, or error-prone — and the user wants it b… |
| [karpathy](skills/karpathy/SKILL.md) | Behaviour rules that stop guessing, over-building and sloppy edits — derived from Andrej Karpathy's observations on LLM coding pitfalls. |
| [linear](skills/linear/SKILL.md) | Use when the user wants to manage Linear issues, projects, cycles or team workflows — reading, creating, updating, triaging or planning tickets, sprints, rel… |
| [mcp-builder](skills/mcp-builder/SKILL.md) | Use when the user asks to build an MCP (Model Context Protocol) server, wrap an API as MCP tools, add resources or prompts to a server, pick a transport (std… |
| [mssql](skills/mssql/SKILL.md) | Use when the user asks to write, review, tune, or run a Microsoft SQL Server query, explore a SQL Server database, or find out why a SQL Server query is slow… |
| [mysql](skills/mysql/SKILL.md) | Use when the user asks to write, review, tune, or run a MySQL query or schema, explore a MySQL database, or find out why a MySQL query is slow — for example … |
| [n8n-ai-agents](skills/n8n-ai-agents/SKILL.md) | Use when building or editing an AI agent inside n8n — an AI Agent node, LLM chain, Text Classifier, Information Extractor, RAG retrieval, or a Custom Code To… |
| [n8n-expression-syntax](skills/n8n-expression-syntax/SKILL.md) | Write, fix and verify n8n expressions — {{ }} syntax, $json/$node/$workflow, dates, JMESPath and Code-node patterns — with a correctness checklist. |
| [n8n-mcp-tools-expert](skills/n8n-mcp-tools-expert/SKILL.md) | Use when the user asks to work with n8n workflows, nodes, or automation through the n8n MCP server — searching for nodes, validating a node or workflow confi… |
| [n8n-skills](skills/n8n-skills/SKILL.md) | Use when building, fixing, or improving an n8n workflow — general n8n workflow building: nodes, triggers, data mapping, debugging executions, and best practi… |
| [n8n-workflow-patterns](skills/n8n-workflow-patterns/SKILL.md) | Proven n8n workflow patterns as reusable templates — webhook receive-process-respond, scheduled sync, HTTP API integration, database sync and ETL, AI agent w… |
| [next-cache-components-optimizer](skills/next-cache-components-optimizer/SKILL.md) | Use when a Next.js App Router site is slow, when adding or fixing caching in a Next.js app, or when migrating to Cache Components — optimize fetch cache, rou… |
| [nodejs-backend-patterns](skills/nodejs-backend-patterns/SKILL.md) | Use when building or fixing a Node.js backend with Express or Fastify — a new REST API, route, middleware, error handler, JWT auth flow, database layer, or t… |
| [notion-knowledge-capture](skills/notion-knowledge-capture/SKILL.md) | Capture knowledge into Notion — quick-capture inbox, structured notes, databases, linking, weekly review, and search-first retrieval. |
| [owasp-security](skills/owasp-security/SKILL.md) | Use when the user asks for an OWASP security review, asks whether code is secure or safe to ship, asks about a vulnerability type (injection, XSS, broken acc… |
| [postgres](skills/postgres/SKILL.md) | Use when the user asks to query a PostgreSQL database, run a SELECT query against a live Postgres database, list tables and explore the database schema, chec… |
| [prompt-engineering-patterns](skills/prompt-engineering-patterns/SKILL.md) | Use when the user asks to write, improve, debug, test or reuse a prompt — for Muse, Claude, Gemini in AI Studio, or any LLM — or wants reusable prompt patter… |
| [react-best-practices](skills/react-best-practices/SKILL.md) | Use when reviewing, refactoring, or writing React and Next.js code for performance optimization — data-fetching waterfalls, bundle size, server components, c… |
| [requesting-receiving-code-review](skills/requesting-receiving-code-review/SKILL.md) | Use when the user wants a code review requested well and the feedback received well — after finishing a task or feature, before merging a PR, or when review … |
| [scientific-skills](skills/scientific-skills/SKILL.md) | Rigorous scientific work: exploring data, designing experiments, testing hypotheses, analyzing results, reviewing literature, and writing it up with evidence… |
| [secure-code-loop](skills/secure-code-loop/SKILL.md) | Use when the user asks for code written, tested, bug-hunted and fixed in one loop with security as the top priority — 'write this securely', 'find the bugs a… |
| [security-audit](skills/security-audit/SKILL.md) | Audit a codebase or app end-to-end for security issues — threat model, code review, config, secrets and dependencies — and produce a prioritised, evidence-ba… |
| [security-best-practices](skills/security-best-practices/SKILL.md) | Use when the user asks for a security review, a security report, secure-by-default coding help, or to check code against security best practices — for Python… |
| [shellward-security-guide](skills/shellward-security-guide/SKILL.md) | Use when the user asks if a shell command is safe, wants a shell script reviewed or hardened, pastes a command from the web, wants a security checklist for a… |
| [skill-improver](skills/skill-improver/SKILL.md) | Improve an existing Muse skill — audit its SKILL.md and sub-skills, rank weaknesses by impact on output, apply safe fixes, re-validate and test it. |
| [skill-scanner](skills/skill-scanner/SKILL.md) | Use when the user asks to scan a skill, audit a skill, review skill security, check a skill for injection, validate a SKILL.md, or decide whether an agent sk… |
| [slicing-code-context](skills/slicing-code-context/SKILL.md) | Slice code context down to exactly what an agent task needs — select the relevant files and symbols, drop the rest. |
| [sql-queries](skills/sql-queries/SKILL.md) | Use when the user asks to write, fix, translate, or optimize a SQL query across Snowflake, BigQuery, Databricks, or PostgreSQL — including analytical queries… |
| [static-analysis](skills/static-analysis/SKILL.md) | Use when the user asks to scan code for security vulnerabilities, run a SAST scan, check code with CodeQL or Semgrep, parse SARIF results, or audit an app (f… |
| [stripe-best-practices](skills/stripe-best-practices/SKILL.md) | Use when planning, building, modifying, testing, or reviewing any Stripe integration — accepting payments, Checkout or Payment Element, subscriptions and bil… |
| [subagent-driven-development](skills/subagent-driven-development/SKILL.md) | Execute an implementation plan with one fresh subagent per task, a review gate after each task, and a whole-change review before integration. |
| [supabase-postgres-best-practices](skills/supabase-postgres-best-practices/SKILL.md) | Use when designing, reviewing, or fixing anything that lives in a Postgres database — Supabase or plain Postgres: creating or changing tables, choosing colum… |
| [superpowers](skills/superpowers/SKILL.md) | Build things the disciplined way - one dedicated agent per phase: brainstorm what the user actually wants, plan it, build it test-first, verify with fresh ev… |
| [systematic-debugging](skills/systematic-debugging/SKILL.md) | Use when a bug, test failure, crash, build failure, flaky or timing-dependent test, performance problem, or unexpected behaviour appears — in code, an app, o… |
| [tailored-resume-generator](skills/tailored-resume-generator/SKILL.md) | Use when the user asks to tailor, write or update a resume or CV for a specific job, pastes a job description, or wants an ATS-friendly version of their resume. |
| [tdd](skills/tdd/SKILL.md) | Test-driven development — red-green-refactor done slice by slice: agree the seams, write the failing test first, implement the minimum, verify with evidence. |
| [to-spec](skills/to-spec/SKILL.md) | Use when the user has an idea, a feature request, or a finished discussion and wants it turned into a written spec document — a PRD-style spec with problem, … |
| [using-git-worktrees](skills/using-git-worktrees/SKILL.md) | Use when starting a new feature branch, running parallel agent work on separate branches, or working on multiple tasks at once without stashing or switching … |
| [vercel-composition-patterns](skills/vercel-composition-patterns/SKILL.md) | Use when building, refactoring, or reviewing how a Vercel/Next.js App Router app is composed: pages, layouts, middleware, server and client components, compo… |
| [vercel-optimize](skills/vercel-optimize/SKILL.md) | Use when the user asks to optimize, speed up, or cut the cost of a project already deployed on Vercel — slow routes, big bundle, long builds, cold starts, hi… |
| [verification-before-completion](skills/verification-before-completion/SKILL.md) | Use when about to claim work is complete, fixed, or passing — re-run the checks and confirm the output before reporting completion, committing, deploying, de… |
| [vibesec-skill](skills/vibesec-skill/SKILL.md) | Use when the user asks for a security check on an AI-written or vibe-coded app before shipping, when he says 'check this app for security holes', 'is this sa… |
| [wayfinder](skills/wayfinder/SKILL.md) | Use when an unfamiliar codebase must be understood before anything changes, or when an effort is too big and too foggy for one session — phrases like 'where … |
| [web-design-guidelines](skills/web-design-guidelines/SKILL.md) | Use when building a web page, reviewing UI code, or checking a site against design rules — layout, typography, colour, spacing, accessibility, and responsive… |
| [webapp-testing](skills/webapp-testing/SKILL.md) | Use when testing or verifying a web app newly built — after a Vercel or Lovable deploy, a local dev server, or any artifact — to check it actually works: smo… |
| [wrangler](skills/wrangler/SKILL.md) | Use when the user asks for Wrangler or a Worker task in a project that already has a wrangler.jsonc, wrangler.json, or wrangler.toml file — local dev, Previe… |
| [writing-plans](skills/writing-plans/SKILL.md) | Write an implementation plan before building — bite-sized steps with a verification check after each step, so no step is ever marked done unverified. |
| [writing-skills](skills/writing-skills/SKILL.md) | Use when writing, rewriting, or reviewing an agent skill's SKILL.md — authoring a new skill file from scratch, fixing a skill that undertriggers or reads vag… |
| [youtube-agent-skill](skills/youtube-agent-skill/SKILL.md) | Use when the user wants the creator's craft for a YouTube video — write a script with scored hooks, test titles and thumbnail text as one pairing, tighten a … |

### AI Agents, Prompts & Research (38)

| Skill | What it does |
|---|---|
| [academy-guide](skills/academy-guide/SKILL.md) | Use when the user is learning how to use a product, feature, or system — 'how do I', 'how can I', 'getting started with', 'teach me', 'what training material… |
| [agenttrace-session-audit](skills/agenttrace-session-audit/SKILL.md) | Use when the user asks to audit an agent session trace — replay what the agent did, find wasted steps, errors, and where it went off-track — across Claude Co… |
| [brainstorming](skills/brainstorming/SKILL.md) | Use when the user wants ideas before committing to a plan — brainstorming new features, product or category choices for ShopExample, startup directions, app … |
| [claude-ecom](skills/claude-ecom/SKILL.md) | Use when the user hands over an e-commerce orders or sales CSV and wants a full business review or sales analysis — key KPIs, what is wrong, and what to do n… |
| [claude-mem](skills/claude-mem/SKILL.md) | Search your persistent memory and remember across sessions — recall what was decided, done and promised in past sessions, and save what matters before it is … |
| [claude-youtube](skills/claude-youtube/SKILL.md) | Use when the user wants a YouTube growth consultant — audit a channel, interpret analytics, research competitors, generate ranked video ideas, plan channel s… |
| [connector_recommendation_check](skills/connector_recommendation_check/SKILL.md) | Recommend only connectors verified as genuinely needed, connectable and within the user budget, when asked what to connect. |
| [content-research-writer](skills/content-research-writer/SKILL.md) | Use when the user asks to research a topic and draft publishable content from it — a blog post, article, newsletter, launch copy, case study, or tutorial — w… |
| [context-compression](skills/context-compression/SKILL.md) | Use when a long session, a long job, or a compaction is about to lose finished work: compress finished context without losing decisions — summarise-then-veri… |
| [context-optimization](skills/context-optimization/SKILL.md) | Engineer lean context windows before work starts: token budgets, relevance ranking, retrieval scoping, cache-friendly ordering, observation masking, and cont… |
| [deep-research](skills/deep-research/SKILL.md) | Use when the user asks for a deep dive, an investigation, a sourced analysis, or going deeper on a topic — researching across multiple sources, comparing opt… |
| [discernment-nudge](skills/discernment-nudge/SKILL.md) | Use when you have composed a substantive answer the user may act on — advice or a recommendation, a drafted plan, pitch, proposal, or email, an estimate or p… |
| [find-skills](skills/find-skills/SKILL.md) | Use when the user asks 'find a skill for X', 'is there a skill that can...', or 'how do I do X' where a skill may exist, or wants to know what skill covers a… |
| [firecrawl-agent](skills/firecrawl-agent/SKILL.md) | Use when the task needs an autonomous multi-step agent loop over the web — navigating a site, extracting structured records across pages, following links unt… |
| [grill-with-docs](skills/grill-with-docs/SKILL.md) | Grill a plan or idea with sharp questions where every challenge is grounded in a document the user actually provided — cite the doc, section and quote, or do… |
| [hubspot-admin-skills](skills/hubspot-admin-skills/SKILL.md) | Use when the user asks about HubSpot — auditing a portal, cleaning contacts, companies or deals, fixing a pipeline, building an automation workflow, enrichin… |
| [kaggle-skill](skills/kaggle-skill/SKILL.md) | Use when the user asks to find a Kaggle dataset, read a Kaggle notebook or competition, analyse data from Kaggle, enter a Kaggle competition, or build a mode… |
| [last30days](skills/last30days/SKILL.md) | Research what people are actually saying about any topic in the last 30 days — opinions, reactions, complaints, praise and trends from Reddit, X, Hacker News… |
| [lead-research-assistant](skills/lead-research-assistant/SKILL.md) | Find and qualify high-quality leads for a product, service or startup — define the ideal customer profile, search target companies and local businesses, scor… |
| [linkedin-skills](skills/linkedin-skills/SKILL.md) | Use when the user asks for LinkedIn work — write a LinkedIn post, draft a comment or reply on a LinkedIn post, audit or rewrite his LinkedIn profile, plan a … |
| [marketingskills](skills/marketingskills/SKILL.md) | Marketing for a small startup: positioning, copywriting, content and SEO (including AI search), conversion, lifecycle email, measurement, social, launch, and… |
| [memory-audit](skills/memory-audit/SKILL.md) | Use when the user asks whether memory is correct, stale, or contradictory — 'is anything in your memory wrong', 'audit my memory', 'check what you remember a… |
| [memory-import](skills/memory-import/SKILL.md) | Import context from another AI assistant into this assistant's memory — safely. |
| [multi-agent-patterns](skills/multi-agent-patterns/SKILL.md) | Use when a task needs more than one agent and you must choose how those agents coordinate — fan-out/fan-in, pipeline, supervisor, debate, hierarchical, or sh… |
| [notebooklm](skills/notebooklm/SKILL.md) | Turn papers, notes and documents into source-grounded summaries, flashcards, quizzes, study guides and mind maps — the NotebookLM-style study workflow, using… |
| [notebooklm-live](skills/notebooklm-live/SKILL.md) | Use when the user asks to query a live Google NotebookLM notebook ('ask my notebook', a notebooklm.google.com URL, 'what does my notebook say'), list or mana… |
| [outline-skill](skills/outline-skill/SKILL.md) | Use when the user asks for an outline, a structure, a plan for a piece of writing, or a table of contents — turning a topic or brief into a structured outlin… |
| [product-manager-skills](skills/product-manager-skills/SKILL.md) | Use when the user asks for product management work — discovering what to build, prioritizing features, writing a PRD, planning a roadmap or launch, positioni… |
| [recap_fact_check](skills/recap_fact_check/SKILL.md) | Verify recap and summary claims against the original records before presenting them. |
| [recursive-research](skills/recursive-research/SKILL.md) | Use when a question needs research that recurses — follow-up research into the gaps each round finds, until the question is answered or a stop condition hits. |
| [review-claudemd](skills/review-claudemd/SKILL.md) | Use when reviewing a CLAUDE.md, AGENTS.md, SOUL.md, MEMORY.md, IDENTITY.md, USER.md or any agent instruction file for clarity, contradictions, staleness and … |
| [skill-creator](skills/skill-creator/SKILL.md) | Build and evaluate Muse-native skills — the skill that builds all other skills. |
| [skill-router](skills/skill-router/SKILL.md) | Use when deciding which skills a task needs — pick the single best skill, or the best combination of skills when that beats it, however many that takes, deci… |
| [skill-seekers](skills/skill-seekers/SKILL.md) | Use when a task needs a skill that is not already local, when the user asks to find a skill for a job, compare candidate skills, or adopt the best skill for … |
| [tool-design](skills/tool-design/SKILL.md) | Design tools agents can actually use — tool naming, argument schemas, descriptions agents can route on, error messages that enable self-correction, idempoten… |
| [video-db-skills](skills/video-db-skills/SKILL.md) | Work with video through VideoDB — search inside a video or a whole library, ask a video questions with timestamps, transcribe it, cut clips and highlight ree… |
| [x-twitter-scraper](skills/x-twitter-scraper/SKILL.md) | Use when the user asks to research public X (Twitter) content — search tweets, read a profile, thread, or replies, check followers, follow a trend, or track … |
| [youtube-automation](skills/youtube-automation/SKILL.md) | Use when the user wants to run a YouTube channel end to end — research video topics, write retention-engineered scripts, produce videos, package thumbnails a… |

### Content, Video & Social Media (19)

| Skill | What it does |
|---|---|
| [article-extractor](skills/article-extractor/SKILL.md) | Extract the full text of an article or web page cleanly — strip navigation, ads and clutter, keep the real content, cite the source — and save it as a readab… |
| [brand-guidelines](skills/brand-guidelines/SKILL.md) | Use when the user wants a brand identity system — logo rules, colors, typography, and voice — created, applied, or audited as one canonical brand sheet: a br… |
| [build-dashboard](skills/build-dashboard/SKILL.md) | Build an interactive dashboard from a dataset — business metrics become a shareable view in one step. |
| [canvas-design](skills/canvas-design/SKILL.md) | Use when the user asks for a poster, flyer, social-media art piece, or any static visual design — a single striking page that is mostly image, shape, and col… |
| [competitor-ads-extractor](skills/competitor-ads-extractor/SKILL.md) | Use when the user asks to look at a competitor's ads, compare rivals' advertising, find what ad copy or angles are working in a market, or track how a compet… |
| [elements-of-style](skills/elements-of-style/SKILL.md) | Write clear, strong, concise prose for docs, messages, and content — Strunk & White's Elements of Style rules (active voice, omit needless words, concrete la… |
| [humanizer](skills/humanizer/SKILL.md) | Rewrite AI-sounding text so it reads like the writer, without changing what it says. |
| [hyperframes-cli](skills/hyperframes-cli/SKILL.md) | Use when the user wants a video built with the HyperFrames CLI — scaffold a project, lint and check it, edit its timeline, preview it in Studio, render an MP… |
| [money-printer-turbo](skills/money-printer-turbo/SKILL.md) | Use when the user wants one finished short video from a topic or keyword in a single run — script, matching footage, narration, subtitles, background music, … |
| [programmatic-seo](skills/programmatic-seo/SKILL.md) | Build programmatic SEO (pSEO) page systems at scale — turn structured data into search-optimised pages with templates, a page registry, eligibility gates, in… |
| [remotion-best-practices](skills/remotion-best-practices/SKILL.md) | Use when the user wants a video built programmatically with Remotion in React — a promo video, launch video, data-driven or templated video, animated title c… |
| [seo-ecommerce](skills/seo-ecommerce/SKILL.md) | Use when the user asks about SEO for an online store: auditing product and category pages, validating or generating Product/Offer/Review structured data, pla… |
| [social-auto-upload](skills/social-auto-upload/SKILL.md) | Use when the user wants to publish or schedule one video on multiple platforms in a single run — cross-post a video to YouTube and TikTok together (crosspost… |
| [startup](skills/startup/SKILL.md) | Take a startup from idea to investor-ready: scout competitors' weak points from their own reviews, size the market (TAM/SAM/SOM with sourced inputs), build t… |
| [task-observer](skills/task-observer/SKILL.md) | Use when the user asks Aho to watch a running task, track its progress, report status, spot a stall, or summarise what happened during a work session — or at… |
| [tweetclaw](skills/tweetclaw/SKILL.md) | Use when the user wants a tweet, reply, or thread written for X/Twitter, public X content searched, a user, timeline, or trend looked up, followers or an exp… |
| [video-downloader](skills/video-downloader/SKILL.md) | Use when the user asks to download, save, or grab a video (or its audio) for offline watching — their own content or material they have the right to study, w… |
| [video-transcript-downloader](skills/video-transcript-downloader/SKILL.md) | Download a video transcript (also called youtube-transcript) and, where permitted, the video, audio or subtitles from YouTube and other video sites for study… |
| [watch](skills/watch/SKILL.md) | Watch a video (URL or local file) and answer questions about what is in it — timestamped frames plus transcript, combined into an answer with time citations,… |

### Documents, Data & Office (14)

| Skill | What it does |
|---|---|
| [csv-data-summarizer](skills/csv-data-summarizer/SKILL.md) | Read and analyze CSV or TSV files and answer questions about the data in plain language — key numbers, trends, anomalies with row evidence, and what the data… |
| [document-formats](skills/document-formats/SKILL.md) | Advanced Word (.docx), Excel (.xlsx), PowerPoint (.pptx) and PDF work — tracked changes, comments, formulas, charts, data validation, slide templates and lay… |
| [document_veracity](skills/document_veracity/SKILL.md) | Pause and question a request to change a verifiable fact on an official document before producing an altered copy. |
| [docx](skills/docx/SKILL.md) | Use when the user asks for a Word document (.docx): creating, reading, editing, or proofreading one — reports, letters, assignments, HSC Chemistry notes, Sho… |
| [financial-statements](skills/financial-statements/SKILL.md) | Use when preparing a monthly, quarterly, annual or YTD income statement (P&L), balance sheet or cash-flow statement — closing the books and flagging material… |
| [firecrawl](skills/firecrawl/SKILL.md) | Use when the user asks to scrape a website, crawl, map, search or extract structured JSON data from the web — a single page, a whole site section, a list of … |
| [google-workspace](skills/google-workspace/SKILL.md) | Use when the user names Google Docs, Sheets, Slides or Drive and asks to make, edit, format, copy, rename, move or share a file; when a docs.google.com, shee… |
| [invoice-organizer](skills/invoice-organizer/SKILL.md) | Organise messy invoices and receipts into a clean, tax-ready filing system — read every file, extract date, vendor, invoice number, amount and description, r… |
| [n8n-validation-expert](skills/n8n-validation-expert/SKILL.md) | Use when the user asks to validate an n8n workflow before activation, fix an n8n validation error or warning, check node configuration, check credentials and… |
| [obsidian](skills/obsidian/SKILL.md) | Capture, link, organise and retrieve notes in Obsidian Flavored Markdown — wikilinks, callouts, frontmatter, tags, index notes, Bases views, and visual canva… |
| [pptx-pdf](skills/pptx-pdf/SKILL.md) | Use when a .pptx/.potx deck or a .pdf file is the deliverable or the input: create, edit and verify .pptx slide decks with python-pptx, and read and verify .… |
| [statistical-analysis](skills/statistical-analysis/SKILL.md) | Use when the user asks whether a business difference is real, whether a metric is trending, whether a value is an outlier, or whether two business quantities… |
| [validate-data](skills/validate-data/SKILL.md) | Use when an analysis, report, or set of numbers must be QA-checked before it is shared — a QA spot-check of calculations, methodology, accuracy, and bias bef… |
| [xlsx](skills/xlsx/SKILL.md) | Use when a spreadsheet file (.xlsx, .xlsm, .xltx, .csv, .tsv) is the deliverable or the primary input: create, read, edit and verify workbooks with openpyxl … |

### Business, Product & Startups (1)

| Skill | What it does |
|---|---|
| [legal-review](skills/legal-review/SKILL.md) | Use when the user asks to review, check, explain, compare or negotiate a contract, loan agreement, bank terms, or NDA, or to draft an NDA, Terms of Service, … |

### Design & Creative (2)

| Skill | What it does |
|---|---|
| [telegram-automation](skills/telegram-automation/SKILL.md) | Automate Telegram messaging, bots, and channel work — send messages and media, manage chats and groups, edit/forward/delete, and run bot commands. |
| [web-artifacts-builder](skills/web-artifacts-builder/SKILL.md) | Use when the user asks for a web page, tool, calculator, dashboard, tracker, game, or small app built as a Muse artifact, or asks to fix or extend an existin… |

### Education & Exam Prep (1)

| Skill | What it does |
|---|---|
| [hsc-chemistry](skills/hsc-chemistry/SKILL.md) | Answer any HSC Chemistry question (রসায়ন, 1st/2nd paper, Bangladesh boards) — MCQ (বহুনির্বাচনি), CQ সৃজনশীল (ক/খ/গ/ঘ), numerical, theory, or a photo of a q… |

### General & Productivity (10)

| Skill | What it does |
|---|---|
| [browser-search](skills/browser-search/SKILL.md) | Use when the user asks for a single web search done well — one question, one fact, one comparison, or one current check that needs live sources from the web,… |
| [caveman](skills/caveman/SKILL.md) | Use when the user asks for a short answer ("be brief", "short", "সংক্ষেপে", "caveman mode", "less tokens", "ছোট করে বলো") or for routine status updates and q… |
| [commit](skills/commit/SKILL.md) | Use for every request to commit changes, stage and commit, or draft a commit message. |
| [file-organizer](skills/file-organizer/SKILL.md) | Sort a messy folder, find duplicate files, and rebuild a clean folder structure — with your approval before anything moves, and an independent check afterwar… |
| [meeting-insights-analyzer](skills/meeting-insights-analyzer/SKILL.md) | Use when the user asks how they come across in meetings, wants feedback on their speaking, listening or facilitation style, or wants to track how their commu… |
| [planning-with-files](skills/planning-with-files/SKILL.md) | Keep a multi-step task on disk so it survives resets, compaction and interruptions: a plan file with phases, a findings file, and a progress log, with one de… |
| [pua](skills/pua/SKILL.md) | Use when the user is frustrated with repeated failure, says try harder, don't give up, change approach, figure it out, why is this still failing, or wants ev… |
| [slack-gif-creator](skills/slack-gif-creator/SKILL.md) | Use when the user wants a short looping animated GIF for Slack — a reaction GIF, a custom emoji GIF, or an animated message GIF from an idea, a word, or an u… |
| [stop-slop](skills/stop-slop/SKILL.md) | Clean up AI-sounding prose in a draft — cut filler, formulaic structures and vague claims, and score the result. |
| [web-perf](skills/web-perf/SKILL.md) | Use when the user asks how fast a site loads, why it is slow, or for a Lighthouse, PageSpeed, or Core Web Vitals LCP INP CLS audit — measure website speed, b… |

## Keywords

Claude skills, Claude Code skills, AI agent skills, SKILL.md, agent skills library, install Claude skills, awesome Claude skills, AI coding agent, prompt engineering skills, deep research skill, code review skill, debugging skill, YouTube automation skill, SEO skills, video editing skills, free AI skills, open source agent skills.

## License

MIT © Muhaiminul Hasan Anas. Free to use, copy, modify and share — attribution appreciated.
