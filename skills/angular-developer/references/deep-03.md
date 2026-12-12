# angular-developer — detailed reference 3

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Accessing Controls

_Source area: `references/reactive-forms.md`._

Start **Accessing Controls** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `FormArray` must keep their documented meaning.

## Updating Values

_Source area: `references/reactive-forms.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Updating Values**, write the expected behaviour down first in terms of `patchValue()`, `setValue()`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Unified Change Events

_Source area: `references/reactive-forms.md`._

Start **Unified Change Events** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `events`, `ValueChangeEvent`, `StatusChangeEvent` must keep their documented meaning.

## Manual State Management

_Source area: `references/reactive-forms.md`._

Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Applied to **Manual State Management**, the concrete surface is `markAsTouched()`, `markAllAsTouched()`, `markAsDirty()`, `markAsPristine()`, `updateValueAndValidity()`, `{ emitEvent: false }`, `{ onlySelf: true }`.

## Styling Headless Components

_Source area: `references/angular-aria.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Styling Headless Components**, the concrete surface is `[aria-expanded="true"]`, `[aria-expanded="false"]`, `[aria-selected="true"]`, `[aria-disabled="true"]`, `[aria-current="page"]`, `npm install @angular/aria`, `ARIA`, `CRITICAL`.

## Accordion

_Source area: `references/angular-aria.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Accordion**, write the expected behaviour down first in terms of `ngAccordionGroup`, `ngAccordionTrigger`, `ngAccordionPanel`, `ngAccordionContent`, `...`, `[aria-expanded]`, `1rem`, `1px`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Listbox

_Source area: `references/angular-aria.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Listbox**, write the expected behaviour down first in terms of `import {Listbox, Option} from '@angular/aria/listbox';`, `ngListbox`, `ngOption`, `...`, `[aria-selected="true"]`, `:focus-visible`, `[data-active]`, `8px`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Combobox, Select, and Multiselect

_Source area: `references/angular-aria.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Combobox, Select, and Multiselect**, the concrete surface is `ngCombobox`, `ngListbox`, `ngComboboxInput`, `ngComboboxPopupContainer`, `ngOption`, `200px`, `8px`, `1px`.

## Menu and Menubar

_Source area: `references/angular-aria.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Menu and Menubar**, write the expected behaviour down first in terms of `ngMenuBar`, `ngMenu`, `ngMenuItem`, `ngMenuTrigger`, `10px`, `1px`, `5px`, `15px`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Tabs

_Source area: `references/angular-aria.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Tabs**, the concrete surface is `ngTabs`, `ngTabList`, `ngTab`, `ngTabPanel`, `ngTabContent`, `[aria-selected="true"]`, `2px`, `10px`.

## Toolbar

_Source area: `references/angular-aria.md`._

Start **Toolbar** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `ngToolbar`, `ngToolbarWidget`, `ngToolbarWidgetGroup`, `[aria-pressed="true"]`, `[aria-checked="true"]`, `5px`, `8px`, `10px` must keep their documented meaning.

## Tree

_Source area: `references/angular-aria.md`._

Start **Tree** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `import {Tree, TreeItem, TreeItemGroup} from '@angular/aria/tree';`, `ngTree`, `ngTreeItem`, `ngTreeGroup`, `[aria-expanded]`, `padding-left`, `20px`, `TreeItem` must keep their documented meaning.

## Grid

_Source area: `references/angular-aria.md`._

Start **Grid** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `ngGrid`, `ngGridRow`, `ngGridCell`, `ngGridCellWidget`, `[aria-selected="true"]`, `:focus-visible`, `[aria-activedescendant]`, `8px` must keep their documented meaning.

## General Rules for Agents

_Source area: `references/angular-aria.md`._

Start **General Rules for Agents** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `<select>`, `ng*`, `Angular Aria`, `aria-expanded`, `aria-selected`, `ngAccordionContent`, `ngTabContent`, `ng-template` must keep their documented meaning.
