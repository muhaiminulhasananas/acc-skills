---
name: claude-api-setup
description: "Phase 1 of claude-api — detect the project language, install the Anthropic SDK, resolve credentials without ever asking for a key, and pick the model. Use when starting any Claude API task, before any call code is written."
---

# Setup — Language, SDK, Credentials, Model

Nothing else starts until credentials resolve. This phase ends with: the language named, the SDK installed, a credential source confirmed, and a model ID chosen.

## Detect the language

Look at the project files first; ask only when nothing can be inferred:

| Files present | Language | SDK |
|---|---|---|
| `*.py`, `requirements.txt`, `pyproject.toml` | Python | `pip install anthropic` |
| `*.ts`, `*.tsx`, `package.json`, `tsconfig.json` | TypeScript | `npm install @anthropic-ai/sdk` |
| `*.js`, `*.jsx` (no `.ts` files) | TypeScript | Same SDK as TypeScript |
| `*.java`, `pom.xml`, `build.gradle` | Java | Java SDK (`com.anthropic.*`) |
| `*.kt`, `*.kts` | Java | Kotlin uses the Java SDK |
| `*.go`, `go.mod` | Go | Go SDK |
| `*.rb`, `Gemfile` | Ruby | Ruby SDK |
| `*.cs`, `*.csproj` | C# | C# SDK |
| `*.php`, `composer.json` | PHP | PHP SDK |

- **Multiple languages detected:** check which language the user's file or question relates to; if still ambiguous, ask.
- **Nothing detected (empty project):** default to Python examples and say so.
- **Unsupported language (Rust, Swift, C++, Elixir, …):** use raw HTTP from the `curl` patterns below and note that community SDKs may exist.

## Install the SDK

```bash
pip install anthropic          # Python
npm install @anthropic-ai/sdk  # TypeScript
```

For Python 1.x: the SDK is built on `httpx2`, not `httpx` — if the code imports the HTTP library itself, it must be `import httpx2 as httpx`. A high-concurrency async workload uses `anthropic[aiohttp]` with `DefaultAioHttpClient`.

## Resolve credentials — never ask for a key

Credential resolution order (first match wins): `ANTHROPIC_API_KEY` → `ANTHROPIC_AUTH_TOKEN` → the `ANTHROPIC_PROFILE`-selected or active OAuth profile from `ant auth login` → workload identity env vars → the default profile on disk.

1. If `ANTHROPIC_API_KEY` is set, use the zero-arg client — do not print or echo the key.
2. If it is unset, run `ant auth status` before doing anything else:
   - **Active profile reported:** run the code as-is. The zero-arg client and every `ant` subcommand pick the profile up automatically.
   - **No active credential source (or `ant` is not installed):** suggest `ant auth login` first (stores a profile under `~/.config/anthropic/`), with an exported `ANTHROPIC_API_KEY` as the alternative.
3. **Raw `curl` / HTTP with an OAuth token:** get a short-lived token with `ant auth print-credentials --access-token` and send `Authorization: Bearer <token>` **plus** the header `anthropic-beta: oauth-2025-04-20`. OAuth tokens go on `Authorization: Bearer`, never on `x-api-key:`.
4. **Never** put a key in code, in a file, or in chat. Never ask the user to paste a key. A key the user wants stored goes through the Secure Vault flow only. Never set both `ANTHROPIC_API_KEY` and `ANTHROPIC_AUTH_TOKEN` — the API rejects a request carrying both headers (401).

```python
import anthropic
client = anthropic.Anthropic()  # default — resolves credentials from the environment
```

## Pick the model — exact IDs only

Default: `claude-opus-5-5`. Never append date suffixes; never construct an ID from memory.

| User says | Use |
|---|---|
| (nothing — default) | `claude-opus-5-5` |
| "opus" | `claude-opus-5-5` |
| "sonnet", "balanced" | `claude-sonnet-5-5` |
| "cheapest sonnet", "newest sonnet" | `claude-sonnet-5-5` |
| "haiku", "fast", "cheap" | `claude-haiku-5-5` |
| "most capable", "fable" | `claude-fable-5-1` |
| an older model (e.g. "opus 4.5") | look the exact ID up — do not guess it |

Quick reference (cached October 2026 — verify against the Models API when the user asks about capabilities or pricing):

| Model | ID | Context | Input / Output $/1M tokens |
|---|---|---|---|
| Claude Opus 5.5 | `claude-opus-5-5` | 1M | $4.00 / $20.00 |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | 1M | $2.00 / $10.00 |
| Claude Haiku 5.5 | `claude-haiku-5-5` | 1M | $0.10 / $0.50 (≤100K-token prompts) |
| Claude Fable 5.1 | `claude-fable-5-1` | 1M | $10.00 / $50.00 |

For live capability data (context window, max output, feature support), query the Models API — `client.models.retrieve(id)` / `client.models.list()` — instead of quoting this table from memory.

## Return contract

Report back: language + SDK install result, credential source found (env var / OAuth profile / workload identity — never the key itself), model ID chosen, and any blocker (e.g. `ant` not installed, no credential source — with the `ant auth login` suggestion). Do not write call code in this phase.
