# angular-developer — detailed reference 6

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Switching Content (@switch)

_Source area: `references/components.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Switching Content (@switch)**, the concrete surface is `@switch`, `===`, `@default never;`.

## Core Concepts

_Source area: `references/components.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Core Concepts**, the concrete surface is `standalone: true`, `NgModule`, `Component`, `AppComponent`.

## Creating and Using Services

_Source area: `references/creating-services.md`._

Inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. For **Creating and Using Services**, write the expected behaviour down first, then implement to that note. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state.

## Creating a Service

_Source area: `references/creating-services.md`._

**Creating a Service** is where this skill earns its keep: inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. The identifiers that pin it down are `@Injectable()`, `TypeScript`, `BasicDataStore`, `ng generate`. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state.

## The providedIn: 'root' Option

_Source area: `references/creating-services.md`._

**The providedIn: 'root' Option** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `providedIn: 'root'`, `providers`, `JavaScript`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Injecting a Service

_Source area: `references/creating-services.md`._

**Injecting a Service** is where this skill earns its keep: inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. The identifiers that pin it down are `inject()`. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state.

## Injecting into a Component

_Source area: `references/creating-services.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Injecting into a Component**, the concrete surface is `BasicDataStore`.

## Injecting into Another Service

_Source area: `references/creating-services.md`._

**Injecting into Another Service** is where this skill earns its keep: inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. The identifiers that pin it down are `AdvancedDataStore`, `BasicDataStore`. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state.

## Advanced Service Patterns

_Source area: `references/creating-services.md`._

Inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state. Applied to **Advanced Service Patterns**, the concrete surface is `providedIn: 'root'`, `@Component({ providers: [MyService] })`, `MyService`.

## Data Resolvers

_Source area: `references/data-resolvers.md`._

Start **Data Resolvers** from the contract, not from habit. Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Creating a Resolver

_Source area: `references/data-resolvers.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. For **Creating a Resolver**, write the expected behaviour down first in terms of `ResolveFn`, `UserService`, then implement to that note. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Configuring the Route

_Source area: `references/data-resolvers.md`._

**Configuring the Route** is where this skill earns its keep: configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. The identifiers that pin it down are `resolve`, `UserProfile`. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Accessing Resolved Data

_Source area: `references/data-resolvers.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Applied to **Accessing Resolved Data**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Via ActivatedRoute (Traditional)

_Source area: `references/data-resolvers.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. For **Via ActivatedRoute (Traditional)**, write the expected behaviour down first in terms of `ActivatedRoute`, then implement to that note. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.
