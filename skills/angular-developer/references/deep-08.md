# angular-developer — detailed reference 8

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Route Data and Providers

_Source area: `references/define-routes.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. For **Route Data and Providers**, write the expected behaviour down first in terms of `data`, `providers`, then implement to that note. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Nested (Child) Routes

_Source area: `references/define-routes.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state. Applied to **Nested (Child) Routes**, the concrete surface is `children`, `<router-outlet />`, `ProductInfo`, `ProductReviews`.

## Defining Dependency Providers

_Source area: `references/defining-providers.md`._

Inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. For **Defining Dependency Providers**, write the expected behaviour down first, then implement to that note. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state.

## Automatic Provision

_Source area: `references/defining-providers.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Automatic Provision**, the concrete surface is `providedIn: 'root'`, `@Injectable()`.

## InjectionToken

_Source area: `references/defining-providers.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **InjectionToken**, the concrete surface is `InjectionToken`, `APP_CONFIG`, `AppConfig`.

## Manual Provision

_Source area: `references/defining-providers.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Manual Provision**, the concrete surface is `providers`, `providedIn`, `API_URL_TOKEN`, `INTERCEPTOR_TOKEN`, `LocalService`, `BetterLogger`, `ApiClient`, `HttpClient`.

## Scopes of Providers

_Source area: `references/defining-providers.md`._

**Scopes of Providers** is where this skill earns its keep: inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state.

## Library Pattern: provide functions

_Source area: `references/defining-providers.md`._

Start **Library Pattern: provide functions** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `ANALYTICS_CONFIG`, `AnalyticsConfig`, `AnalyticsService` must keep their documented meaning.

## Dependency Injection (DI) Fundamentals

_Source area: `references/di-fundamentals.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **Dependency Injection (DI) Fundamentals**, that means naming the exact inputs, outputs and failure modes before touching anything.

## How DI Works in Angular

_Source area: `references/di-fundamentals.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **How DI Works in Angular**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Services

_Source area: `references/di-fundamentals.md`._

Inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state. Applied to **Services**, the concrete surface is `@Injectable()`, `TypeScript`.

## Injecting Dependencies

_Source area: `references/di-fundamentals.md`._

Inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state. Applied to **Injecting Dependencies**, the concrete surface is `inject()`.

## The inject() Function

_Source area: `references/di-fundamentals.md`._

Start **The inject() Function** from the contract, not from habit. Inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state. Concretely, `inject()`, `<a href="#" (click)="navigateToDetail($event)">Detail Page</a>`, `AnalyticsLogger` must keep their documented meaning.

## Where can inject() be used? (Injection Context)

_Source area: `references/di-fundamentals.md`._

Start **Where can inject() be used? (Injection Context)** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `inject()`, `ElementRef`, `HttpClient`, `MyService`, `MyDirective`, `AuthService` must keep their documented meaning.
