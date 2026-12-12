# angular-developer — detailed reference 5

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## View Encapsulation

_Source area: `references/component-styling.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **View Encapsulation**, the concrete surface is `Emulated`, `ShadowDom`, `None`, `ExperimentalIsolatedShadowDom`.

## Usage

_Source area: `references/component-styling.md`._

**Usage** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `ViewEncapsulation`, `GlobalStyled`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Special Selectors

_Source area: `references/component-styling.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Special Selectors**, write the expected behaviour down first, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## :host

_Source area: `references/component-styling.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **:host**, write the expected behaviour down first in terms of `1px`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## :host-context()

_Source area: `references/component-styling.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **:host-context()**, write the expected behaviour down first, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## ::ng-deep

_Source area: `references/component-styling.md`._

**::ng-deep** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `::ng-deep`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Styles in Templates

_Source area: `references/component-styling.md`._

**Styles in Templates** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `<style>`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## External Styles

_Source area: `references/component-styling.md`._

**External Styles** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `<link>`, `@import`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Component Definition

_Source area: `references/components.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Component Definition**, write the expected behaviour down first in terms of `@Component`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Metadata Options

_Source area: `references/components.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. For **Metadata Options**, write the expected behaviour down first in terms of `selector`, `template`, `templateUrl`, `styles`, `styleUrl`, `styleUrls`, `imports`, then implement to that note. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Using Components

_Source area: `references/components.md`._

Start **Using Components** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `imports`, `<app-profile />` must keep their documented meaning.

## Template Control Flow

_Source area: `references/components.md`._

**Template Control Flow** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Conditional Rendering (@if)

_Source area: `references/components.md`._

Start **Conditional Rendering (@if)** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `@if`, `@else if`, `@else` must keep their documented meaning.

## Loops (@for)

_Source area: `references/components.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Loops (@for)**, write the expected behaviour down first in terms of `@for`, `track`, `$index`, `$count`, `$first`, `$last`, `$even`, `$odd`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.
