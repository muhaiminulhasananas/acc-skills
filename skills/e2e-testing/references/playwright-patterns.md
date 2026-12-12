# Playwright patterns in detail

## Layout that scales

```text
tests/
  e2e/
    auth/        login.spec.ts  logout.spec.ts  register.spec.ts
    features/    browse.spec.ts search.spec.ts  create.spec.ts
    api/         endpoints.spec.ts
  fixtures/      auth.ts  data.ts
  pages/         (page objects, one per screen or component cluster)
playwright.config.ts
```

Group by journey, not by page: a spec named after the outcome survives a
redesign; one named after a component does not. API specs sit beside UI specs
so a contract break is caught by the same run, but keep them labelled — they
have different failure modes and much lower cost.

## Page object, worked

Locators are fields built once in the constructor; actions wait on the
condition that proves the action landed, not on a timer.

```ts
import { type Page, type Locator } from '@playwright/test';

export class CataloguePage {
  readonly searchBox: Locator;
  readonly cards: Locator;
  readonly addButton: Locator;
  constructor(private page: Page) {
    this.searchBox = page.getByTestId('search-input');
    this.cards = page.getByTestId('item-card');
    this.addButton = page.getByTestId('create-btn');
  }
  async open() { await this.page.goto('/items'); }
  async search(term: string) {
    const reply = this.page.waitForResponse(r => r.url().includes('/api/search'));
    await this.searchBox.fill(term);
    await reply;                       // register the waiter BEFORE acting
  }
  count() { return this.cards.count(); }
}
```

Registering `waitForResponse` after the click/fill is the classic race: a fast
backend answers before the waiter exists and the test hangs until timeout.
The same ordering rule applies to `waitForEvent('popup'|'download'|'dialog')`.

Prefer `getByRole('button', { name: 'Save' })`, `getByLabel`, `getByText`
first; `data-testid` is the fallback for icon-only or text-unstable elements.
Avoid `waitForLoadState('networkidle')` as a general synchroniser — polling,
websockets, and analytics beacons mean it may never fire, or fire before the
UI updates. Wait for the specific response or the specific element state.

## Spec structure

```ts
import { test, expect } from '@playwright/test';
import { CataloguePage } from '../../pages/CataloguePage';

test.describe('catalogue search', () => {
  let catalogue: CataloguePage;
  test.beforeEach(async ({ page }) => {
    catalogue = new CataloguePage(page);
    await catalogue.open();
  });

  test('keyword search returns matching cards', async ({ page }) => {
    await catalogue.search('lamp');
    expect(await catalogue.count()).toBeGreaterThan(0);
    await expect(catalogue.cards.first()).toContainText(/lamp/i);
    await page.screenshot({ path: 'artifacts/search-results.png' });
  });

  test('empty state is explicit, not a blank page', async ({ page }) => {
    await catalogue.search('zz-no-such-item-zz');
    await expect(page.getByTestId('no-results')).toBeVisible();
    expect(await catalogue.count()).toBe(0);
  });
});
```

Assert both the positive signal (first card matches) and the negative shape
(empty state visible *and* zero cards); either alone passes on a broken page.

## Configuration, annotated

```ts
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,          // a stray test.only must fail CI
  retries: process.env.CI ? 2 : 0,       // local retries hide flakes from you
  workers: process.env.CI ? 1 : undefined,
  reporter: [
    ['html', { outputFolder: 'playwright-report' }],
    ['junit', { outputFile: 'playwright-results.xml' }],   // CI test tab
    ['json', { outputFile: 'playwright-results.json' }],   // flake tracking
  ],
  use: {
    baseURL: process.env.BASE_URL ?? 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    actionTimeout: 10_000,
    navigationTimeout: 30_000,
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    { name: 'webkit', use: { ...devices['Desktop Safari'] } },
    { name: 'mobile-chrome', use: { ...devices['Pixel 5'] } },
  ],
  webServer: {
    command: 'npm run dev',
    url: 'http://localhost:3000',
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
  },
});
```

Decision points: `workers: 1` in CI trades speed for determinism on small
runners — raise it only with sharding and isolated data. Every extra project
multiplies runtime; run the full matrix nightly and chromium-only on PRs if
the budget demands it. `trace: 'on-first-retry'` means a first-attempt failure
that passes on retry still leaves a trace — that trace is the flake evidence.

## Flakiness: reproduce, quarantine, fix

```bash
npx playwright test tests/search.spec.ts --repeat-each=10   # rate estimate
npx playwright test tests/search.spec.ts --retries=3        # does retry mask it?
npx playwright test --workers=1                             # order/parallel dependence?
```

| Symptom | Likely cause | Fix |
|---|---|---|
| Passes alone, fails in suite | shared data/account, order dependence | unique fixtures per test |
| Fails under parallel load | backend saturation, shared rate limit | seed via API, raise limits for test tenant |
| Element "not stable"/intercepted | animation, sticky header, toast overlay | wait for state, scroll, dismiss toast in fixture |
| Intermittent timeout on navigation | slow cold start, `networkidle` never settles | wait on element/response, warm the server |
| Passes on retry in CI only | timing vs slower runner | web-first assertion instead of one-shot check |

Quarantine mechanics, always with an issue reference and owner:

```ts
test('complex search', async () => {
  test.fixme(true, 'Flaky — issue #123, owner: sam, review by 2026-02-01');
});
test('ci-only flake', async () => {
  test.skip(!!process.env.CI, 'Flaky in CI — issue #123');
});
```

Anti-patterns and their replacements: `page.click(selector)` one-shot →
locator `.click()` (auto-waits for actionability); `waitForTimeout(5000)` →
`waitForResponse`/web-first `expect`; clicking mid-animation →
`locator.waitFor({ state: 'visible' })` plus asserting the settled state.
Extra edge cases worth a test each: double-submit, back-button mid-flow,
session expiry mid-checkout, very long input, RTL/zoomed viewport for the
critical journey, and clock-dependent UI pinned with `page.clock`.

## Artifacts

```ts
await page.screenshot({ path: 'artifacts/after-login.png' });
await page.screenshot({ path: 'artifacts/full.png', fullPage: true });
await page.getByTestId('chart').screenshot({ path: 'artifacts/chart.png' });
```

Traces (`.zip`, opened with `npx playwright show-trace`) beat screenshots for
diagnosis: DOM snapshots, network, console, and timing in one file. Manual
Chromium tracing (`browser.startTracing(page, { path, screenshots, snapshots })`
/ `stopTracing()`) exists but config-driven `trace:` is the maintainable path.
Video via `use: { video: 'retain-on-failure' }`; keep retention short in CI
(artifacts are large) — 30 days for the HTML report is a sane ceiling.

## CI workflow

```yaml
name: E2E Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 20 }
      - run: npm ci
      - run: npx playwright install --with-deps
      - run: npx playwright test
        env:
          BASE_URL: ${{ vars.STAGING_URL }}
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: playwright-report
          path: playwright-report/
          retention-days: 30
```

Cache `~/.cache/ms-playwright` keyed on the Playwright version to skip the
browser download; pin Node and Playwright together so local and CI agree.

## Report template

```markdown
# E2E Test Report — YYYY-MM-DD HH:MM, duration Xm Ys, PASSING/FAILING
Total X | Passed Y (Z%) | Failed A | Flaky B | Skipped C
## Failed
### <test name>  (`tests/e2e/feature.spec.ts:45`)
Error / screenshot / trace path / recommended fix / owner
## Artifacts
HTML report · screenshots · videos (.webm) · traces (.zip)
```

## Wallet / Web3 and money flows

Inject a fake provider before page scripts run; never drive a real wallet
extension in CI:

```ts
test('wallet connect shows truncated address', async ({ page, context }) => {
  await context.addInitScript(() => {
    (window as any).ethereum = {
      isMetaMask: true,
      request: async ({ method }: { method: string }) => {
        if (method === 'eth_requestAccounts')
          return ['0x1234567890123456789012345678901234567890'];
        if (method === 'eth_chainId') return '0x1';
        throw new Error(`unmocked method ${method}`);  // fail loud, not silent
      },
    };
  });
  await page.goto('/');
  await page.getByTestId('connect-wallet').click();
  await expect(page.getByTestId('wallet-address')).toContainText('0x1234');
});
```

Throwing on unmocked methods is deliberate: a mock that returns `undefined`
for a new call produces a confusing UI failure instead of a clear test error.
Also cover: user rejects the connection (error 4001), wrong chain, account
switch mid-session.

For trades/payments: skip outright on production
(`test.skip(process.env.NODE_ENV === 'production', …)`), use testnet/sandbox,
assert the preview amount before confirming, wait for the settlement response
with an explicit generous timeout (e.g. 30s for chain confirmation), then
assert the success state *and* the resulting balance/position — a success
toast alone does not prove the money moved correctly. Verify with the
repeat-each run and a clean-CI run before calling the suite stable.
