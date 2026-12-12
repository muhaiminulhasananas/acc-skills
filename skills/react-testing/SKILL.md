---
name: react-testing
description: Test React components, hooks, and pages with React Testing Library and Vitest/Jest — user-centric queries, realistic interactions, MSW network mocking, provider setup, accessibility checks, and knowing when end-to-end tests are the right tool instead. Use when writing, fixing, or reviewing React tests.
---

# React Testing

## Principle: test what the user can perceive and do
Query by role, label, and visible text; interact as a user would; assert on what appears, disappears, or becomes enabled. Tests tied to implementation (state, class names, component internals) break on every refactor while catching few real bugs.

## Query priority
1. `getByRole` (with accessible name) — also verifies semantics.
2. `getByLabelText` for form fields.
3. `getByPlaceholderText`, `getByText` for non-interactive content.
4. `getByTestId` only when nothing user-visible distinguishes the element — and treat frequent use as an accessibility smell.
Use `queryBy*` for asserting absence, `findBy*` for elements that appear asynchronously. Never `waitFor` with an empty or always-true callback.

## Interactions
Use `userEvent` (awaited) over `fireEvent`: it fires the full event sequence, respects disabled state, and types like a person. Set it up once per test (`const user = userEvent.setup()`).

## Network: mock at the boundary with MSW
Intercept HTTP with Mock Service Worker handlers shared across tests; override per test for error/empty/slow cases (`server.use(...)`). Mocking your own fetch wrapper or hooks tests your mocks, not the integration. Reset handlers after each test; fail on unhandled requests so silent real calls cannot sneak in.

## Providers and setup
Build one `renderWithProviders` helper (router, query client with retries off, theme, i18n) used by every test, with per-test overrides for initial route/state. A fresh query client per test prevents cache bleed. Seed state through props/URL/storage the way the app itself would receive it.

## Hooks
Test hooks through a small component that uses them when possible; use `renderHook` for pure logic hooks. Assert returned values and behavior after `act`-wrapped updates, not internal call counts.

## Accessibility checks
Run axe on key states (initial, error, dialog open) and fix violations rather than allowlisting them. Complement with role-based queries — if a test cannot find it by role, neither can assistive tech.

## Snapshots and coverage
Snapshots only for small, stable, meaningful output (a formatted message), never whole pages. Chase coverage of branches users hit — error, empty, permission-denied — not a percentage for its own sake.

## When to go end-to-end
Playwright/Cypress for cross-page journeys, real browser behavior (downloads, clipboard, focus across navigation), and smoke tests of critical flows. Keep E2E few and stable; push detail down to component tests.

## Example skeleton
```tsx
it('shows a field error and keeps input after a rejected submit', async () => {
  server.use(http.post('/api/login', () =>
    HttpResponse.json({ error: 'Invalid credentials' }, { status: 401 })));
  const user = userEvent.setup();
  renderWithProviders(<LoginForm />);
  await user.type(screen.getByLabelText(/email/i), 'a@example.com');
  await user.type(screen.getByLabelText(/password/i), 'secret');
  await user.click(screen.getByRole('button', { name: /sign in/i }));
  expect(await screen.findByRole('alert')).toHaveTextContent(/invalid/i);
  expect(screen.getByLabelText(/email/i)).toHaveValue('a@example.com');
});
```

## Pitfalls
- Asserting immediately after an async action instead of `findBy*`/`waitFor` on the observable result.
- Fake timers left on, leaking into the next test; restore in teardown.
- Testing third-party library behavior instead of your usage of it.

## Verification gate
- Suite passes repeatedly (no order dependence, no flaky retries masking races).
- Each new test fails when the behavior it covers is deliberately broken once.
- No `act` warnings, no unhandled-request warnings, axe clean on covered states.
