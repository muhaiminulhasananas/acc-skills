# angular-developer — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Angular Animations

_Source area: `references/angular-animations.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Angular Animations**, write the expected behaviour down first in terms of `package.json`, `animate.enter`, `animate.leave`, `@angular/animations`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Native CSS Animations (v20.2+ Recommended)

_Source area: `references/angular-animations.md`._

Start **Native CSS Animations (v20.2+ Recommended)** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Concretely, `animate.enter`, `animate.leave` must keep their documented meaning.

## animate.enter and animate.leave

_Source area: `references/angular-animations.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **animate.enter and animate.leave**, write the expected behaviour down first in terms of `animate.leave`, `animate.enter`, `1px`, `20px`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Event Bindings and Third-party Libraries

_Source area: `references/angular-animations.md`._

**Event Bindings and Third-party Libraries** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `(animate.enter)`, `(animate.leave)`, `GSAP`, `CRITICAL`, `MUST`, `AnimationCallbackEvent`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Advanced CSS Animations

_Source area: `references/angular-animations.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Advanced CSS Animations**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Animating State and Styles

_Source area: `references/angular-animations.md`._

Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Applied to **Animating State and Styles**, the concrete surface is `100px`, `200px`.

## Animating Auto Height

_Source area: `references/angular-animations.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Animating Auto Height**, write the expected behaviour down first in terms of `css-grid`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Staggering and Parallel Animations

_Source area: `references/angular-animations.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Staggering and Parallel Animations**, the concrete surface is `animation-delay`, `transition-delay`, `animation`, `animation: rotate 3s, fade-in 2s;`.

## Programmatic Control

_Source area: `references/angular-animations.md`._

Start **Programmatic Control** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Legacy Animations DSL (Deprecated)

_Source area: `references/angular-animations.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Legacy Animations DSL (Deprecated)**, write the expected behaviour down first in terms of `@angular/animations`, `animate.enter`, `leave`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Defining Transitions

_Source area: `references/angular-animations.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Defining Transitions**, the concrete surface is `<div [@openClose]="isOpen() ? 'open' : 'closed'">...</div>`, `OpenClose`.

## Setup

_Source area: `references/reactive-forms.md`._

Start **Setup** from the contract, not from habit. Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Concretely, `ReactiveFormsModule`, `FormGroup`, `FormControl`, `FormBuilder`, `ProfileEditor`, `./profile-editor.component.html` must keep their documented meaning.

## Core Classes

_Source area: `references/reactive-forms.md`._

Start **Core Classes** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `@angular/forms`, `FormControl`, `FormGroup`, `FormArray`, `FormBuilder` must keep their documented meaning.

## Template Binding

_Source area: `references/reactive-forms.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Template Binding**, write the expected behaviour down first in terms of `[formGroup]`, `FormGroup`, `<form>`, `<div>`, `formControlName`, `formGroupName`, `formArrayName`, `FormArray`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.
