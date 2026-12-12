# angular-developer — detailed reference 14

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Handling Errors

_Source area: `references/signal-forms.md`._

Start **Handling Errors** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `field().errors()`, `ValidationError` must keep their documented meaning.

## Context

_Source area: `references/signal-forms.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Context**, write the expected behaviour down first in terms of `validate()`, `disabled()`, `applyWhen`, `CRITICAL`, `OTHER`, `WRONG`, `RIGHT`, `FieldTree`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## IMPORTANT: Paths are NOT Signals

_Source area: `references/signal-forms.md`._

Start **IMPORTANT: Paths are NOT Signals** from the contract, not from habit. Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Concretely, `form()`, `schemaPath`, `schemaPath.user.name`, `WRONG`, `RIGHT` must keep their documented meaning.

## Multiple Items

_Source area: `references/signal-forms.md`._

**Multiple Items** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `applyEach`, `@for`, `select`, `<select [formField]="form.country">`, `value`, `CRITICAL`, `ONLY`, `CORRECT`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Nested @for Loops

_Source area: `references/signal-forms.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Nested @for Loops**, the concrete surface is `$parent`, `CRITICAL`, `WRONG`, `ERROR`, `CORRECT`.

## Disabling Form Button

_Source area: `references/signal-forms.md`._

**Disabling Form Button** is where this skill earns its keep: forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. The identifiers that pin it down are `[disabled]`, `[formField]`, `[readonly]`, `disabled()`, `readonly()`. Validate on the client for speed of feedback and again on the server for truth.

## Async Validation

_Source area: `references/signal-forms.md`._

Start **Async Validation** from the contract, not from habit. Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Concretely, `validate()`, `validateAsync()`, `params`, `onError`, `CRITICAL`, `MUST`, `REQUIRED`, `THIS` must keep their documented meaning.

## Using Resource

_Source area: `references/signal-forms.md`._

**Using Resource** is where this skill earns its keep: derived state should be computed, not stored and synchronised by hand. The identifiers that pin it down are `resource()`, `params`, `debounce()`, `CRITICAL`, `CORRECT`, `WRONG`, `ERROR`, `300ms`. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

## Conditional Validation

_Source area: `references/signal-forms.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. For **Conditional Validation**, write the expected behaviour down first in terms of `applyWhen`, `TestBed`, then implement to that note. Validate on the client for speed of feedback and again on the server for truth.

## Common Pitfalls (DO NOT DO THESE)

_Source area: `references/signal-forms.md`._

**Common Pitfalls (DO NOT DO THESE)** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `form.field.valid()`, `form.field().valid()`, `form.field.value()`, `form.field().value()`, `form.field.set(x)`, `this.model.update(...)`, `form.invalid()`, `form().invalid()`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Big Form Example

_Source area: `references/signal-forms.md`._

**Big Form Example** is where this skill earns its keep: forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth.

## src/app/app.ts

_Source area: `references/signal-forms.md`._

Start **src/app/app.ts** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `CRITICAL`, `MUST`, `ChangeDetectionStrategy`, `FormField`, `OnPush`, `./app.html` must keep their documented meaning.

## src/app/app.html

_Source area: `references/signal-forms.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **src/app/app.html**, the concrete surface is `WiFi`.

## Recovering from Build Errors

_Source area: `references/signal-forms.md`._

**Recovering from Build Errors** is where this skill earns its keep: a release is a reproducible artifact plus evidence it was tested in an environment like the user's. Pin versions, record sizes and checksums, and test install, upgrade and removal — not just first run.
