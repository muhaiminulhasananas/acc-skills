# angular-developer — detailed reference 13

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Programmatic Navigation (Router)

_Source area: `references/navigate-to-routes.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state. Applied to **Programmatic Navigation (Router)**, the concrete surface is `Router`, `TypeScript`.

## router.navigate()

_Source area: `references/navigate-to-routes.md`._

**router.navigate()** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `ActivatedRoute`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## router.navigateByUrl()

_Source area: `references/navigate-to-routes.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **router.navigateByUrl()**, that means naming the exact inputs, outputs and failure modes before touching anything.

## URL Parameters

_Source area: `references/navigate-to-routes.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **URL Parameters**, write the expected behaviour down first in terms of `/user/123`, `/products;category=books`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Reactive Forms

_Source area: `references/signal-forms.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. For **Reactive Forms**, write the expected behaviour down first in terms of `FormControl`, `FormGroup`, `FormArray`, `FormBuilder`, `@angular/forms`, then implement to that note. Validate on the client for speed of feedback and again on the server for truth.

## Signal Forms

_Source area: `references/signal-forms.md`._

Start **Signal Forms** from the contract, not from habit. Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Concretely, `null` must keep their documented meaning.

## Imports

_Source area: `references/signal-forms.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Imports**, write the expected behaviour down first in terms of `@angular/forms/signals`, `FormField`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Creating a Form

_Source area: `references/signal-forms.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Applied to **Creating a Form**, the concrete surface is `form()`, `CRITICAL`, `NEVER`, `WRONG`, `THIS`, `ERROR`, `FormField`.

## Validation

_Source area: `references/signal-forms.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. For **Validation**, write the expected behaviour down first in terms of `@angular/forms/signals`, `form()`, `ERROR`, `MinLength`, `MaxLength`, then implement to that note. Validate on the client for speed of feedback and again on the server for truth.

## FieldState vs FormField: The Parental Requirement

_Source area: `references/signal-forms.md`._

Start **FieldState vs FormField: The Parental Requirement** from the contract, not from habit. Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Concretely, `RULE`, `CALL`, `ERROR`, `VALID`, `WRONG`, `RIGHT`, `FormField`, `FieldState` must keep their documented meaning.

## Disabled / Readonly / Hidden

_Source area: `references/signal-forms.md`._

**Disabled / Readonly / Hidden** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Binding

_Source area: `references/signal-forms.md`._

Start **Binding** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `FormField`, `[formField]`, `disabled`, `hidden`, `readonly`, `name`, `min`, `max` must keep their documented meaning.

**Key specifics to preserve**

- `FormField` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `[formField]` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `disabled` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `hidden` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `readonly` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `name` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `min` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `max` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `value` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `[value]` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Accessing State

_Source area: `references/signal-forms.md`._

Derived state should be computed, not stored and synchronised by hand. For **Accessing State**, write the expected behaviour down first in terms of `IMPORTANT`, `NOTE`, `WritableSignal`, then implement to that note. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

## Submitting

_Source area: `references/signal-forms.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Submitting**, write the expected behaviour down first in terms of `submit()`, `async`, `CRITICAL`, `MUST`, `CORRECT`, `WRONG`, `ERROR`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.
