# angular-developer — detailed reference 4

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Angular CLI Guide for Agents

_Source area: `references/cli.md`._

Start **Angular CLI Guide for Agents** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `ng`, `npm` must keep their documented meaning.

## Managing Dependencies

_Source area: `references/cli.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Managing Dependencies**, write the expected behaviour down first in terms of `ng add`, `npm install`, `angular.json`, `ALWAYS`, `ng update`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Generating Code (ng generate or ng g)

_Source area: `references/cli.md`._

**Generating Code (ng generate or ng g)** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `ng g c path/to/name`, `--inline-style`, `-s`, `--inline-template`, `-t`, `ng g s path/to/name`, `@Injectable({providedIn: 'root'})`, `ng g d path/to/name`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Development Server & Proxying

_Source area: `references/cli.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Development Server & Proxying**, write the expected behaviour down first in terms of `ng serve`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Backend API Proxying

_Source area: `references/cli.md`._

Treat the API contract as versioned and observable: stable field names, explicit error shapes, timeouts, and provenance (source, retrieval time, freshness) on every response you consume or produce.. For **Backend API Proxying**, write the expected behaviour down first in terms of `/api`, `src/proxy.conf.json`, `angular.json`, `serve`, then implement to that note. 

## Building the Application

_Source area: `references/cli.md`._

A release is a reproducible artifact plus evidence it was tested in an environment like the user's. Pin versions, record sizes and checksums, and test install, upgrade and removal — not just first run. Applied to **Building the Application**, the concrete surface is `dist/<project-name>/browser`, `@angular/build:application`, `ng build`, `angular.json`, `--configuration`, `ng build --configuration=staging`.

## Deployment

_Source area: `references/cli.md`._

**Deployment** is where this skill earns its keep: a release is a reproducible artifact plus evidence it was tested in an environment like the user's. The identifiers that pin it down are `ng add`, `ng deploy`. Pin versions, record sizes and checksums, and test install, upgrade and removal — not just first run.

## Testing with Component Harnesses

_Source area: `references/component-harnesses.md`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Testing with Component Harnesses**, write the expected behaviour down first, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Why Use Harnesses?

_Source area: `references/component-harnesses.md`._

Start **Why Use Harnesses?** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `button.click()`, `slider.getValue()`, `fixture.nativeElement.querySelector(...)` must keep their documented meaning.

## Using a Harness in a Unit Test

_Source area: `references/component-harnesses.md`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Using a Harness in a Unit Test**, the concrete surface is `TestbedHarnessEnvironment`.

## Example: Testing with a MatButtonHarness

_Source area: `references/component-harnesses.md`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **Example: Testing with a MatButtonHarness**, the concrete surface is `TestbedHarnessEnvironment`, `MatButtonHarness`, `MyButtonContainerComponent`, `ComponentFixture`, `HarnessLoader`, `TestBed`, `MatButtonModule`, `MatButton`.

## Key Concepts

_Source area: `references/component-harnesses.md`._

Start **Key Concepts** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `HarnessLoader`, `TestbedHarnessEnvironment.loader(fixture)`, `loader.getHarness(HarnessClass)`, `HarnessClass.with({ ... })`, `with`, `HarnessPredicate`, `.click()`, `.getText()` must keep their documented meaning.

## Component Styling

_Source area: `references/component-styling.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Component Styling**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Defining Styles

_Source area: `references/component-styling.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Defining Styles**, write the expected behaviour down first, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.
