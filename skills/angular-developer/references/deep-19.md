# angular-developer — detailed reference 19

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Submitting the Form

_Source area: `references/template-driven-forms.md`._

Start **Submitting the Form** from the contract, not from habit. Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Concretely, `(ngSubmit)`, `<form>`, `NgForm`, `[disabled]="!userForm.form.valid"` must keep their documented meaning.

## Resetting the Form

_Source area: `references/template-driven-forms.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Resetting the Form**, write the expected behaviour down first in terms of `reset()`, `NgForm`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Testing Fundamentals

_Source area: `references/testing-fundamentals.md`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Testing Fundamentals**, write the expected behaviour down first, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Core Philosophy: Async-First

_Source area: `references/testing-fundamentals.md`._

Start **Core Philosophy: Async-First** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `await fixture.whenStable()` must keep their documented meaning.

## Basic Test Structure Example

_Source area: `references/testing-fundamentals.md`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Basic Test Structure Example**, the concrete surface is `WAIT`, `ASSERT`, `ComponentFixture`, `TestBed`, `MyComponent`.

## TestBed and ComponentFixture

_Source area: `references/testing-fundamentals.md`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **TestBed and ComponentFixture**, the concrete surface is `TestBed`, `TestBed.configureTestingModule({...})`, `beforeEach`, `ComponentFixture`, `fixture.componentInstance`, `fixture.nativeElement`, `fixture.debugElement`, `nativeElement`.
