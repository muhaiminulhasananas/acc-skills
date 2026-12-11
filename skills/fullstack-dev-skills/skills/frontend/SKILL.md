---
name: frontend
description: "Use when a fullstack-dev-skills run has a frozen API contract: build the UI components, data fetching, forms, and loading and error states exactly against that contract, with accessibility checks on every interactive element."
---

# Frontend (Fullstack Dev Skills, Phase 4)

Your job: implement the frontend half of the frozen API contract. You touch no backend file. You return working UI with tests run.

## What you receive

The design return: design doc path, frozen API contract (endpoints, schemas, error codes, auth rules), frontend section of the design (components, states, accessibility notes).

## Steps

### 1. Read the contract — then build only the contract

- Read `specs/{feature}_design.md` and the frozen API contract. Build exactly the routes and components listed, calling exactly the endpoints listed with exactly the request shapes listed.
- If the contract cannot be built as written (an endpoint the UI needs is missing, a response field the design promised is absent), stop and file a contract-change request with the reason — do not silently change the contract or invent an endpoint.
- Cap: at most 12 frontend files per feature. More means the scope was wrong — return to scoping with the file list.

### 2. Build the data layer (client side)

- Fetch server state with TanStack Query (the stack default). Server state stays out of global client state; Zustand holds only client state.
- Use the shared types and shared Zod schemas from `packages/shared/` — never re-declare the API's types in the frontend.
- Attach the auth header through one API client module. The header is a convenience; the server enforces auth, never the client.
- Map the contract's error codes to UI behavior: 401 redirects to login, 403 shows "not authorized", 422 shows field-level validation messages, 429 shows a retry message, 500 shows a generic error and reports the failure to error tracking.

### 3. Build the components

- One route at a time, in design order. Each form uses React Hook Form with the shared Zod schema as its resolver, so client-side validation matches server-side validation exactly.
- Cover all four states on every data view: loading, empty, error, success. A view with no empty state or no error state is incomplete — list it in `not_done` if it ships that way.
- Optimistic updates only where the design calls for them, with rollback on error and a refetch on success. Never leave the UI showing data the server rejected.
- Keep the bundle lean: lazy-load route components and heavy components, lazy-load images below the fold. Report the bundle size in your return.

### 4. Check accessibility on every interactive element

- Every input has a label; every dialog has `role="dialog"`, `aria-modal="true"`, and a labelled title; focus is trapped inside open modals and returned on close.
- Keyboard navigation works for every control the mouse can use (arrow keys in dropdowns, Enter to select, Escape to close).
- Check the four items and report each as pass or fail: keyboard operability, labels, focus management, contrast. A fail is listed in `not_done` with the element named.

### 5. Test each component as it is built

- Write the component test with the component, not after the whole frontend is done. Cover validation messages, the four states, and the error-code mapping.
- Run the typecheck and the frontend test suite before returning. Record the command, the pass count, and the fail count. A test that was not executed is reported as not executed, never as passed.

## Return contract

Return exactly this, nothing else (run-contract.md frontend schema):

- **files[]:** each with path and what it does.
- **routes[]:** each route built.
- **states_covered:** loading, empty, error, success — each: covered or missing.
- **a11y_checks:** keyboard, labels, focus, contrast — each: pass or fail.
- **tests_run:** command, pass count, fail count.
- **not_done[]:** anything from the contract left unbuilt, each with the reason.

## Rules

- Client-side validation is a convenience for the user, never the gate. The server validates every request.
- Never call an endpoint outside the frozen contract. Never invent a field the contract does not define.
- Never store a token in a place JavaScript can read without the design saying so; follow the auth pattern in the design doc.
- Never claim a test passed that was not run. Never ship a view with a missing error state without listing it.
