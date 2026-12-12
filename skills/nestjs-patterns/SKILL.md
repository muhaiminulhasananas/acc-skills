---
name: nestjs-patterns
description: Design and review NestJS backends — feature modules, thin controllers, injectable services, DTO validation, guards versus resource authorization, exception shape, typed config, transactions, and tests that mirror production wiring. Use when building or reviewing a NestJS API, adding auth/validation, or untangling module boundaries.
---

# NestJS architecture that stays maintainable

Nest gives you decorators and dependency injection; it does not give you
boundaries. Most Nest codebases rot in predictable places: controllers that
own business rules, ORM entities leaked as API responses, env vars read ad hoc
deep in services, and tests wired differently from production. This skill is
about preventing those four failures.

## Decide the boundaries first

Organize by feature, not by technical layer. A `users/` module owns its
controller, service, DTOs, and entities; genuinely cross-cutting pieces
(filters, interceptors, shared guards, pipes) live in `common/`. Export from a
module only what another module truly consumes — every export is a coupling
you will have to maintain. If two modules keep importing each other, the
boundary is wrong: extract the shared concept into its own module instead of
reaching for `forwardRef` as a first resort.

## Controllers translate, services decide

A controller's job ends at the HTTP edge: parse params/body, hand a DTO to a
service, return a response shape. Anything that would still matter if the
transport changed to a queue or CLI belongs in an injectable provider.

```ts
@Controller('invoices')
export class InvoicesController {
  constructor(private readonly invoices: InvoicesService) {}

  @Post(':id/pay')
  pay(@Param('id', ParseUUIDPipe) id: string, @Body() dto: PayInvoiceDto) {
    return this.invoices.pay(id, dto);
  }
}
```

Use built-in param pipes (`ParseUUIDPipe`, `ParseIntPipe`) so malformed ids
fail as 400s before your code runs.

## Validation is a global posture, not per-route decoration

Register one `ValidationPipe` at bootstrap with `whitelist: true` and
`forbidNonWhitelisted: true`, so unknown fields are rejected rather than
silently persisted (the classic mass-assignment hole: a client sending
`role: "admin"`). Enable `transform` so DTOs arrive as class instances with
coerced types, and be deliberate about implicit conversion — it can turn
`"false"` into `true` in surprising places.

DTOs are contracts in both directions:

- Request DTOs validate with `class-validator` decorators and explicit length
  / range bounds, not just types.
- Response DTOs (or `ClassSerializerInterceptor` with `@Exclude()`) ensure
  password hashes, internal flags, and audit columns never serialize. Never
  return an ORM entity directly and hope.

## Guards answer "may enter", services answer "may touch this row"

Authentication and coarse role checks belong in guards, composed in order
(auth first, then roles). Resource-level authorization — "this user may edit
*this* invoice" — belongs in the service where the resource is loaded, because
a guard would have to duplicate the query. Type the authenticated request
explicitly instead of sprinkling `any` through handlers.

## One error envelope

A single global exception filter maps `HttpException`s to your API's error
shape and turns everything else into a logged 500 with no internals leaked.
Throw Nest's HTTP exceptions for expected client errors; let unexpected
failures bubble to the filter rather than catching and re-wrapping them in
every service (which destroys stack traces and status codes).

## Config fails at boot or not at all

Validate the environment once at startup (`ConfigModule` with a `validate`
function) and crash loudly on missing/invalid values. A service that boots
happily and dies on the first request needing a missing key is strictly worse.
Expose config through typed accessors; feature code should never read
`process.env` directly, and environment differences belong in config
factories, not `if (process.env.NODE_ENV === ...)` branches scattered through
business logic.

## Transactions have an owner

Multi-step writes get one service method that owns the unit of work
(Prisma `$transaction`, TypeORM query runner, etc.). Controllers never
coordinate writes, and repositories speak domain language
(`findOverdueForCustomer`) rather than leaking query-builder fragments upward.

## Testing mirrors production wiring

- Unit-test providers with mocked dependencies for business rules.
- Add request-level tests (supertest against a test app) for the things unit
  tests cannot see: guards, the global validation pipe, exception shape.
- The test app must register the same global pipes/filters/interceptors as
  `main.ts` — extract that setup into a shared function both call, or your
  tests will pass against an app that does not exist in production.

## Production defaults worth setting on day one

Structured logging with a request correlation id; health checks that actually
probe DB/cache; rate limiting and audit logging on public endpoints; queues
and event consumers in their own modules, never inside HTTP controllers;
graceful shutdown hooks so deploys drain instead of dropping requests.

## Pitfalls

- `forwardRef` everywhere: symptom of circular module design, not a fix.
- Returning entities and relying on `@Exclude` you forgot on one field.
- Validation only on create, not on update DTOs (use `PartialType` carefully —
  it also makes required-on-create fields optional, which may not be intended).
- Guards doing database lookups per request with no caching on hot paths.
- `enableImplicitConversion` quietly coercing query strings into wrong types.

## Verification gate

Before calling a change done: unknown-field request is rejected; a response
contains no internal fields (check the raw JSON); an unauthorized role and a
wrong-owner request both fail with the right status; the app refuses to boot
with a required env var missing; request-level tests run with production
globals.
