# React Testing Playbook — detail expansion

Companion to the main skill. Scope: behaviour-focused component tests,
custom-hook tests, accessibility assertions, network-level mocking, and the
boundary with browser end-to-end tests. Activate for writing tests for
components/hooks/pages, adding coverage to legacy untested components,
migrating from Enzyme/class-era patterns, setting up Vitest/Jest, mocking
HTTP, asserting accessibility, or deciding RTL vs component-testing-in-browser
vs full E2E.

## 1. Core principle, operationalised

Test what the user sees and does, not implementation details. A test renders
with the same providers as production, interacts via accessible queries and
`userEvent`, and asserts visible output plus observable side effects
(callback fired, request sent, navigation happened). A test must not inspect
component state, props passed to children, or which hooks were called; must
not mock React or framework hooks; must not assert render counts or DOM
structure beyond what affects users. Litmus test: a behaviour-preserving
refactor should leave the suite green; if it does not, the tests were
testing the implementation.

## 2. Runner choice

| Runner | When | Note |
|---|---|---|
| Vitest | Vite, Remix, modern setups | Fast, native ESM, Jest-compatible API |
| Jest | Next.js, CRA, established repos | Default in many React projects |
| Playwright Component Testing | Real browser engine needed | When JSDOM lacks the feature |
| Cypress Component Testing | Real browser, Cypress already in use | Alternative to Playwright CT |

Pick one lane. Do not run RTL+Vitest *and* Playwright CT in the same repo
without a clear lane separation (which components go where, and why).

## 3. Query priority and variants

Three tiers, top-down: (1) accessible to everyone — `getByRole`,
`getByLabelText`, `getByPlaceholderText`, `getByText`, `getByDisplayValue`;
(2) semantic — `getByAltText`, `getByTitle`; (3) escape hatch —
`getByTestId`. `screen.getByRole("button", { name: /save/i })` beats
`getByLabelText("Email")` beats `getByTestId("save-btn")` — in that order of
preference, because each step down verifies less of what a user (including
assistive-tech users) actually perceives. Variants: `getBy*` throws when
absent (assert presence), `queryBy*` returns `null` (assert absence),
`findBy*` is async (element appears after async work). Use `within()` to
scope queries to a region/row/dialog instead of inventing test ids.

## 4. Interaction with userEvent

```tsx
const user = userEvent.setup();          // once per test, reuse
render(<UserForm onSubmit={onSubmit} />);
await user.type(screen.getByLabelText("Email"), "user@example.com");
await user.click(screen.getByRole("button", { name: /save/i }));
expect(onSubmit).toHaveBeenCalledWith({ email: "user@example.com" });
```

Always `await` userEvent calls. It simulates the real browser sequence
(pointer/keyboard/focus events, disabled-state respect); `fireEvent`
dispatches one synthetic event — reserve it for events userEvent cannot
produce. Keyboard flows (`user.keyboard("{Enter}")`, tab order assertions)
belong here too: if a dialog cannot be driven by keyboard in the test, it
cannot be driven by keyboard in production.

## 5. Async patterns

- Appears later: `expect(await screen.findByText("Loaded")).toBeInTheDocument()`.
- Side effect: `await waitFor(() => expect(saveSpy).toHaveBeenCalled())`.
- Disappears: `await waitForElementToBeRemoved(() => screen.queryByText("Loading"))`.
Never `setTimeout` + assertion — that is a flake with a delay. Never
`waitFor` with an empty/always-true callback. Fake timers: only when the
component's behaviour is time-based, advanced inside `act`, and always
restored in teardown so they cannot leak into the next test.

## 6. Network mocking with MSW

Mock at the network layer so component, hooks, and fetch library behave as
in production; mocking your own hooks/fetch wrapper tests your mocks.

```ts
// test/setup.ts
import { setupServer } from "msw/node";
import { http, HttpResponse } from "msw";

export const handlers = [
  http.get("/api/users/:id", ({ params }) =>
    HttpResponse.json({ id: params.id, name: "Alice" })),
  http.post("/api/users", async ({ request }) => {
    const body = await request.json();
    return HttpResponse.json({ id: "new-id", ...body }, { status: 201 });
  }),
];
export const server = setupServer(...handlers);
beforeAll(() => server.listen({ onUnhandledRequest: "error" }));
afterEach(() => server.resetHandlers());
afterAll(() => server.close());
```

`onUnhandledRequest: "error"` makes unmocked requests fail loudly — silent
passes are worse than red. Per-test overrides with `server.use(...)` cover
500s, empty lists, slow responses, and validation errors; `resetHandlers`
in `afterEach` stops overrides leaking. Assert request payloads by capturing
them in the handler, not by mocking the client.

## 7. Provider wrapping

Wrap once in `test-utils.tsx` and import render/screen from there everywhere:

```tsx
export function renderWithProviders(ui, options?) {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },   // no retry delays in tests
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <ThemeProvider theme={lightTheme}>
        <MemoryRouter>{ui}</MemoryRouter>
      </ThemeProvider>
    </QueryClientProvider>, options);
}
export * from "@testing-library/react";
```

Fresh query client per test prevents cache bleed; retries off prevents
multi-second waits on error cases. Seed state the way the app receives it —
props, initial route, storage — not by reaching into stores.

## 8. Custom hooks

```tsx
const { result } = renderHook(() => useCounter(0));
act(() => result.current.increment());
expect(result.current.count).toBe(1);
```

Wrap state-changing calls in `act`; test only the hook's public API; pass a
`wrapper` for context. Async/data hooks: instantiate the `QueryClient` once
per test *outside* the wrapper — creating it inside the wrapper closure
resets cache state on every render and produces flaky tests — then
`await waitFor(() => expect(result.current.isSuccess).toBe(true))` and
assert `result.current.data`. Prefer testing hooks through a small host
component when the hook's value is mostly rendering behaviour.

## 9. Accessibility assertions

```tsx
import { axe, toHaveNoViolations } from "jest-axe"; // or vitest-axe
expect.extend(toHaveNoViolations);
const { container } = render(<UserCard user={mockUser} />);
expect(await axe(container)).toHaveNoViolations();
```

Run axe on every interactive component and on key states (initial, error,
dialog open). It catches missing input labels, invalid ARIA, missing alt
text, heading-order violations. Colour contrast is limited in JSDOM (no real
CSS engine; inline styles only) — visual contrast belongs in Playwright.
Fix violations rather than allowlisting; an allowlist entry needs a reason
and an expiry. Role-based queries are the other half: if the test cannot
find it by role, neither can assistive tech.

## 10. Snapshots: mostly no

Rendered-output snapshots break on every styling change, get rubber-stamped
in review, and assert DOM structure instead of behaviour. Acceptable:
pure data serialisation (`formatInvoice(invoice)` → stable string) and
generated config output. Visual regression belongs to screenshot tooling
(Playwright/Cypress screenshots, Percy, Chromatic) — real visual diffs, not
DOM strings.

## 11. When to leave JSDOM

JSDOM cannot do real layout (flex/grid/viewport queries), native animation
or CSS transitions, scrolling, drag-and-drop, clipboard paste, iframes,
popups, downloads, or cross-origin flows. Decision boundary: hook,
presentational component, form with logic → RTL; layout matters or browser
APIs missing from JSDOM → Playwright/Cypress Component Testing; full
multi-page user flow → E2E. Keep E2E few, stable, and focused on critical
journeys; push detail down to component tests where it runs in milliseconds.

## 12. Coverage targets

| Layer | Target |
|---|---|
| Pure utilities | ≥ 90% |
| Custom hooks | ≥ 85% |
| Presentational components | ≥ 80% — behaviour, not lines |
| Container components | ≥ 70% — golden paths + error states |
| Pages | E2E covered separately; smoke test minimum |

Configure thresholds in the runner (Vitest example: v8 provider, text/html/
lcov reporters, lines/functions/statements 80, branches 70). Coverage is a
floor-finding tool: chase uncovered branches users hit (error, empty,
permission-denied), not percentage for its own sake, and never write
assertion-free tests to move the number.

## 13. Anti-patterns

- `container.querySelector(...)` — bypasses accessibility queries; tests
  pass while real users fail.
- Asserting render counts; mocking React itself (`jest.mock("react")`) —
  refactor the component instead.
- Mocking child components by default — you stop testing the integration;
  mock only children with heavy side effects.
- Ignoring `act()` warnings — they signal real bugs (updates after unmount,
  missing async wrapping).
- Shared mutable state across tests — order-dependent flakes.
- Tests that still pass with the assertion removed/`it.skip` lifted — verify
  each new test fails when the behaviour is deliberately broken once.

## 14. TDD workflow and commands

RED (failing test for the next requirement) → GREEN (minimal code) →
REFACTOR (tests stay green) → repeat. For a new component: define props/
signature, write the simplest test, verify it fails for the right reason,
implement just enough, add the next case, refactor when the third similar
test reveals the pattern.
Commands: `vitest` watch, `vitest run`, `vitest run --coverage`,
`vitest run path/to/file.test.tsx`; Jest equivalents `jest --watch`,
`jest --coverage`, `jest path`; CI: `CI=true vitest run --coverage`.

## 15. Worked examples

Form + MSW + userEvent: override the POST handler to return 201, render with
providers, type name/email by label, click Save by role, then
`findByText(/saved successfully/i)`.
Error boundary: render a throwing child inside the boundary, assert the
fallback text; suppress React's expected `console.error` with a spy inside
try/finally and restore it so real errors elsewhere are not hidden.
Suspense: assert the loading fallback synchronously, then
`findByText("Alice")` after the data resolves — both states are behaviour.
Login failure (main skill): 401 from MSW, `findByRole("alert")`, and the
typed email survives the rejected submit.

## 16. Verification gate

- [ ] Queries by role/label/text; test ids rare and justified; absence via
      `queryBy*`, async via `findBy*`.
- [ ] userEvent awaited, setup once; no sleep-based assertions.
- [ ] MSW at the network layer, unhandled requests error, handlers reset.
- [ ] One provider wrapper; fresh query client, retries off.
- [ ] Hooks via public API + `act`; client created outside the wrapper.
- [ ] axe clean on interactive components and key states.
- [ ] No DOM snapshots; coverage targets met by behaviour tests.
- [ ] JSDOM limits respected — layout/browser-API cases moved to CT/E2E.
- [ ] Suite passes repeatedly in any order; no act/unhandled warnings; each
      new test proven to fail when its behaviour breaks.
