# angular-developer — detailed reference 18

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Using Tailwind CSS with Angular

_Source area: `references/tailwind-css.md`._

Start **Using Tailwind CSS with Angular** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `tailwind.config.js`, `@tailwind`, `CRITICAL`, `AGENT`, `GUIDANCE`, `ALWAYS` must keep their documented meaning.

## Automated Setup (Recommended)

_Source area: `references/tailwind-css.md`._

**Automated Setup (Recommended)** is where this skill earns its keep: configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. The identifiers that pin it down are `tailwindcss`, `ng add`. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Manual Setup (Tailwind v4)

_Source area: `references/tailwind-css.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Applied to **Manual Setup (Tailwind v4)**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Install Dependencies

_Source area: `references/tailwind-css.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Install Dependencies**, write the expected behaviour down first in terms of `npm install`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Configure PostCSS

_Source area: `references/tailwind-css.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Configure PostCSS**, write the expected behaviour down first in terms of `.postcssrc.json`, `tailwind.config.js`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Import Tailwind CSS

_Source area: `references/tailwind-css.md`._

**Import Tailwind CSS** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `src/styles.css`, `@use 'tailwindcss';`, `SCSS`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Use Utility Classes

_Source area: `references/tailwind-css.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Use Utility Classes**, write the expected behaviour down first, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Summary for AI Agents

_Source area: `references/tailwind-css.md`._

**Summary for AI Agents** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `@tailwind base; @tailwind components; @tailwind utilities;`, `@import 'tailwindcss';`, `tailwind.config.js`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Template-Driven Forms

_Source area: `references/template-driven-forms.md`._

Start **Template-Driven Forms** from the contract, not from habit. Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Concretely, `[(ngModel)]` must keep their documented meaning.

## Core Directives

_Source area: `references/template-driven-forms.md`._

Start **Core Directives** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `FormsModule`, `NgModel`, `[(ngModel)]`, `NgForm`, `FormGroup`, `<form>`, `NgModelGroup` must keep their documented meaning.

## Building the Form Template

_Source area: `references/template-driven-forms.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. For **Building the Form Template**, write the expected behaviour down first, then implement to that note. Validate on the client for speed of feedback and again on the server for truth.

## Two-Way Binding with [(ngModel)]

_Source area: `references/template-driven-forms.md`._

Separate gathering evidence from judging it. For **Two-Way Binding with [(ngModel)]**, write the expected behaviour down first in terms of `[(ngModel)]`, `name`, `NgForm`, `MUST`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Form and Control State

_Source area: `references/template-driven-forms.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. For **Form and Control State**, write the expected behaviour down first in terms of `ng-touched`, `ng-untouched`, `ng-dirty`, `ng-pristine`, `ng-valid`, `ng-invalid`, `ng-submitted`, `<form>`, then implement to that note. Validate on the client for speed of feedback and again on the server for truth.

## Validation and Error Messages

_Source area: `references/template-driven-forms.md`._

**Validation and Error Messages** is where this skill earns its keep: forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. The identifiers that pin it down are `ngModel`, `#nameCtrl="ngModel"`. Validate on the client for speed of feedback and again on the server for truth.
