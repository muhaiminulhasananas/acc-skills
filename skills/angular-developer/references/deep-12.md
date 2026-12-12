# angular-developer — detailed reference 12

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Lazy Loading Child Routes

_Source area: `references/loading-strategies.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. For **Lazy Loading Child Routes**, write the expected behaviour down first in terms of `loadChildren`, then implement to that note. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Injection Context and Lazy Loading

_Source area: `references/loading-strategies.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Injection Context and Lazy Loading**, write the expected behaviour down first in terms of `inject()`, `FeatureFlags`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Recommendation

_Source area: `references/loading-strategies.md`._

**Recommendation** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Angular CLI MCP Server

_Source area: `references/mcp.md`._

Start **Angular CLI MCP Server** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `JetBrains` must keep their documented meaning.

## Available Tools (Default)

_Source area: `references/mcp.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Available Tools (Default)**, write the expected behaviour down first in terms of `ai_tutor`, `find_examples`, `get_best_practices`, `list_projects`, `angular.json`, `onpush_zoneless_migration`, `OnPush`, `search_documentation`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Experimental Tools

_Source area: `references/mcp.md`._

**Experimental Tools** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `--experimental-tool`, `-E`, `build`, `ng build`, `devserver.start`, `ng serve`, `devserver.stop`, `devserver.wait_for_build`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Configuration

_Source area: `references/mcp.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Configuration**, write the expected behaviour down first in terms of `npx @angular/cli mcp`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Antigravity IDE

_Source area: `references/mcp.md`._

**Antigravity IDE** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `.antigravity/mcp.json`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Gemini CLI

_Source area: `references/mcp.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Gemini CLI**, the concrete surface is `.gemini/settings.json`.

## Cursor

_Source area: `references/mcp.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Cursor**, write the expected behaviour down first in terms of `.cursor/mcp.json`, `~/.cursor/mcp.json`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## VS Code

_Source area: `references/mcp.md`._

**VS Code** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `.vscode/mcp.json`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Command Options

_Source area: `references/mcp.md`._

Start **Command Options** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `args`, `--read-only`, `--local-only`, `--experimental-tool`, `-E`, `-E build`, `-E devserver` must keep their documented meaning.

## Navigate to Routes

_Source area: `references/navigate-to-routes.md`._

**Navigate to Routes** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Declarative Navigation (RouterLink)

_Source area: `references/navigate-to-routes.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state. Applied to **Declarative Navigation (RouterLink)**, the concrete surface is `RouterLink`, `. Use`, `RouterLinkActive`.
