---
name: windows-desktop-e2e
description: "End-to-end testing for Windows native desktop apps (WPF, WinForms, Win32/MFC, Qt) with pywinauto over UI Automation: stable AutomationId locators, condition waits, page objects, screenshot/recording artifacts, isolation tiers, flake handling, and CI. Use when writing or debugging desktop GUI tests on Windows."
---

# Windows Desktop E2E Testing

Desktop GUI tests fail for desktop reasons: focus races, DPI scaling, modal dialogs, controls that exist but aren't ready. pywinauto over Windows UI Automation (UIA) is the right layer — it drives the accessibility tree, so tests survive visual redesigns that break pixel-based tools. Screenshot matching is a fallback, never the strategy.

## Setup

Windows only; Python 3.8+; `pip install pywinauto pytest`. Use the UIA backend (`Application(backend="uia")`) for WPF/WinForms/modern Qt; the older `win32` backend suits some legacy Win32/MFC apps. Optional: ffmpeg on PATH for screen recording of failures.

## Testability: give controls identities

The highest-leverage work is in the app, not the tests. Every interactive control gets a stable automation identifier:

- **WPF:** `AutomationProperties.AutomationId="SaveButton"` in XAML.
- **WinForms:** control `Name` surfaces to UIA; name controls meaningfully.
- **Win32/MFC:** dialog control IDs; ensure captions are unique where IDs can't be.
- **Qt 5/6:** enable UIA accessibility (Qt 5 needs the accessibility plugin/env setup; Qt 6 has better default support) and set `objectName`/accessible names on widgets. Qt quirks to expect: some custom-painted widgets expose no UIA children, combo boxes and item views need extra care, and `accessibleName` is what UIA sees — set it deliberately.

Locator priority: AutomationId → control type + name → name alone → class + index (last resort, brittle). If you find yourself locating by index, file the missing AutomationId as an app bug.

## Page objects

One class per window/dialog, exposing actions and state queries, hiding locators:

```python
class LoginPage:
    def __init__(self, window):
        self.window = window
    def login(self, user, password):
        self.window.child_window(auto_id="UsernameBox").set_edit_text(user)
        self.window.child_window(auto_id="PasswordBox").set_edit_text(password)
        self.window.child_window(auto_id="LoginButton").click_input()
    def error_text(self):
        return self.window.child_window(auto_id="ErrorLabel").window_text()
```

Tests read as user journeys; locator churn stays in page objects. A `conftest.py` fixture launches the app, waits for the main window, yields page objects, and guarantees teardown (close/kill the process even on failure — orphaned app instances poison later tests).

## Waits: conditions, never sleeps

```python
from pywinauto.timings import wait_until
wait_until(10, 0.5, lambda: page.save_button().is_enabled())
```

Wait for existence, visibility, enabled state, dialog appearance, text change — with timeouts and useful failure messages. Fixed `time.sleep` is banned: it makes suites slow *and* flaky, because the sleep is simultaneously too long for fast machines and too short for loaded CI. The one exception is a deliberate pause for human observation while debugging locally, removed before commit.

## Artifacts on failure

Every failure should leave evidence: screenshot of the app window (full-screen if the window might be off-screen/minimized), the UIA tree dump around the failing control, and optionally an ffmpeg screen recording for the test. Per-step JSONL tracing (action, locator, timestamp) helps reconstruct sequences — but never log typed text in tests that enter credentials or personal data; make text logging opt-in per test and off by default.

## Isolation

- **Tier 1 (default):** per-test temp profile/data directory via app config/env, so tests don't share settings, recent-files, or databases. Fresh state per test or per class, depending on launch cost.
- **Tier 2:** Windows Job Objects to contain the process tree — children die with the test, no orphans.
- **Tier 3:** Windows Sandbox / disposable VM for full-OS isolation in CI, when installers, registry, or shell integration are under test.

Also: single-instance apps need the previous instance dead before relaunch; modal system dialogs (UAC, crash reporters) must be disabled or handled in the test environment, not clicked through hopefully. Set a global test timeout so a hung app fails one test instead of the suite.

## Flake handling

Quarantine mechanism (marker like Playwright's `fixme`) with an owner and expiry date; skipping in CI only is a smell to investigate, not a solution. Common root causes in order: missing condition waits, focus-dependent input (`click_input` vs `invoke` — prefer UIA patterns like `invoke()`/`select()` where available; they don't need focus or cursor movement), animations/transitions, DPI scaling differences between dev and CI (pin scaling to 100% in CI; screenshot-mode tests are DPI-sensitive), and shared state between tests.

## CI

Run on a Windows runner with an interactive desktop session (UIA needs one; session-0 services can't drive GUI). Upload screenshots/recordings/tree dumps as artifacts on failure. Keep the suite's runtime visible; desktop suites creep slow, and sharding by test file is the usual relief.

## Screenshot fallback

Only for controls UIA genuinely cannot see (custom-drawn canvases, embedded web views without accessibility). Then: fixed DPI, fixed window size/position, match-confidence thresholds with debug output, and assertions on outcomes (state change) rather than pixels wherever possible.

## Verification gate

- Suite passes locally and in CI from a clean state; no orphaned processes after the run.
- Failures produce screenshot + tree dump artifacts (verify by breaking a test deliberately once).
- No fixed sleeps, no index-based primary locators, no credential text in logs.
- Quarantined tests listed with owners/expiry.

## Pitfalls

- Testing through the UI what a unit/API test could prove faster; E2E is for journeys, not every validation rule.
- `click_input` everywhere when UIA patterns would be focus-independent and reliable.
- Assuming the dev machine's DPI/theme/fonts match CI.
- Letting one hung modal dialog cascade-fail the whole suite instead of timing out one test.

## Deep reference

### pywinauto essentials

```python
from pywinauto import Application, Desktop

app = Application(backend="uia").start(r"C:\path\MyApp.exe")
main = app.window(title_re=".*MyApp.*")          # or app.top_window()
main.wait("visible enabled ready", timeout=30)

dlg = Desktop(backend="uia").window(title="Settings")   # dialogs owned by other processes
tree = main.print_control_identifiers()          # dump the UIA tree while developing locators
```

`child_window(auto_id=..., control_type=..., title=...)` narrows search; scope searches to the smallest containing window — searching from Desktop root is slow and matches other apps' controls. `exists(timeout)`, `is_visible()`, `is_enabled()`, `window_text()`, `rectangle()` are the state queries. Control wrappers expose UIA patterns: `invoke()` (buttons), `select()` (tabs/list items), `set_edit_text()`/`get_value()` (edits), `toggle()` (checkboxes), `expand()/collapse()` (trees/combos), `scroll()` where supported. Prefer patterns over `click_input()`/`type_keys()`; fall back to input simulation only when the pattern is missing, and then ensure focus + foreground first (`set_focus()`, `restore()` if minimized).

Connecting instead of launching: `Application(backend="uia").connect(path=...)` or `connect(process=pid)` — for apps started by an installer or service. Kill cleanly: `app.kill()` in teardown; `app.process` gives the PID for Job Object containment.

### Locator strategy in detail

Priority: (1) `auto_id` (AutomationId / objectName / control Name); (2) `control_type` + `title`; (3) `title` alone; (4) `class_name` + index — brittle, last resort. `title_re` for dynamic titles (document name in window title). Beware localized builds: titles change with UI language — auto_id doesn't. If tests must run on localized Windows, locators by title need resource-driven strings; auto_id avoids the whole problem, which is another argument for adding IDs in the app.

Inspecting: `print_control_identifiers(depth=...)` in a REPL against the running app; Accessibility Insights / Inspect.exe for a GUI tree view. When a control isn't found, dump the tree at failure time — the dump usually shows the control exists under a different parent (popup, separate top-level window) or with a different type than assumed.

### Framework testability details

- **WPF:** `AutomationProperties.AutomationId`, `AutomationProperties.Name` for icon-only buttons; custom controls need an `AutomationPeer` to expose patterns (invoke/selection/value). Virtualized lists (ListView/DataGrid with virtualization) only realize visible items in UIA — scroll or use `SelectionItemPattern` via realized containers; searching for an off-screen row fails by design.
- **WinForms:** `Name` → AutomationId in most cases; `AccessibleName`/`AccessibleRole` for custom-drawn controls. Owner-drawn list items may expose no text — check early.
- **Win32/MFC:** control IDs from resource.h; dialog templates; some legacy controls only work well with the `win32` backend. MDI child windows need explicit window selection.
- **Qt:** Qt 5: ensure accessibility is enabled (`QT_ACCESSIBILITY=1` historically, platform plugin support) — without it UIA sees a single opaque window. Qt 6: UIA support improved but custom QML items still need `Accessible.name`/`Accessible.role`. Set `objectName` on widgets → surfaces as AutomationId in many cases. Known quirks: QComboBox popup is a separate window; QTableView cells need model-index navigation; tooltips/menus are top-level windows — search from Desktop, not the main window.

### Wait patterns catalog

```python
from pywinauto.timings import wait_until, TimeoutError

# appear / disappear
main.child_window(auto_id="Spinner").wait("exists visible", timeout=5)
main.child_window(auto_id="Spinner").wait_not("visible", timeout=30)
# dialog
wait_until(10, 0.5, lambda: Desktop(backend="uia").window(title="Confirm").exists())
# text/state change
wait_until(10, 0.5, lambda: page.status_text() == "Saved")
# enabled after async load
wait_until(15, 0.5, lambda: page.save_button().is_enabled())
```

Every wait gets a timeout and, on failure, an artifact dump. Global timing tweaks (`pywinauto.timings.Timings`) exist but per-wait explicitness beats global magic. Never `sleep` for synchronization; a sleep is a bet about machine speed.

### Page object structure

```text
tests/
  conftest.py        # app fixture, isolation, artifact hooks
  config.py          # exe path, timeouts, env overrides
  pages/
    base_page.py     # common waits, screenshot, tree dump
    login_page.py
    main_page.py
  test_login.py
  pytest.ini         # markers, timeout, log settings
```

Base page provides `find(auto_id)`, `click(auto_id)`, `type(auto_id, text)`, `wait_text(...)`, each with built-in condition waits and failure artifacts. Tests call page actions and assert on page state queries — no locators in test files.

### Artifacts in detail

- Screenshot: `window.capture_as_image().save(path)`; full-screen via PIL `ImageGrab` when the window may be minimized/off-screen.
- Recording: ffmpeg `gdigrab` desktop capture started before the test, stopped after; keep only on failure to save disk.
- Tree dump: `print_control_identifiers` output to a text file on failure.
- Per-step trace (opt-in): JSONL of action/locator/timestamp/result patched into BasePage methods. Typed-text logging is a separate explicit opt-in — never enable on credential/PII tests. Caveat: tracing adds overhead and can mask timing flakes; use it to diagnose, not as default.
- pytest hook: `pytest_runtest_makereport` to capture artifacts on failure and attach paths to the report/CI upload.

### Isolation tiers in detail

Tier 1 filesystem: launch with `--profile-dir <tmp>` / env var pointing app data to a per-test temp dir; seed fixtures by copying a golden profile. Tier 2 Job Objects: assign the app process to a job with kill-on-close so children (helpers, updaters) die with the test:

```python
# sketch: create job via ctypes, SetInformationJobObject(KILL_ON_JOB_CLOSE),
# AssignProcessToJobObject(job, proc_handle); keep job handle open for test duration
```

Tier 3 Windows Sandbox: `.wsb` config mapping the test folder, running the suite inside a disposable OS — for installer/registry/shell-integration tests. Costs minutes per run; reserve for what needs it. Comparison: Tier 1 = fast, default; Tier 2 = process hygiene; Tier 3 = full fidelity, slow. Combine 1+2 normally.

Preventing hangs: per-test timeout (pytest-timeout), app-level watchdog in fixture teardown (kill if still running), dialog watchdog thread that screenshots and dismisses unexpected modal dialogs with a loud log — a silent auto-dismiss hides bugs; log every intervention.

### CI specifics

Windows runner with interactive session (GitHub `windows-latest` works for many GUI suites; self-hosted for GPU/heavy apps). Pin display scaling 100%, resolution fixed, disable screensaver/lock, disable Windows Update restarts during runs. Install app build as artifact; upload screenshots/recordings/logs on failure. Matrix across Windows versions only if the app supports several. Runtime budget: shard by file, parallelize across runners — GUI tests on one desktop can't truly parallelize (focus/cursor are global), so parallelism means more machines/VMs, not more threads.

### Qt-specific checklist

Accessibility enabled and verified by tree dump showing real controls (not one big pane) · `objectName`/`Accessible.name` on interactive widgets · combo/tree/table interactions prototyped in REPL before writing tests · QML: `Accessible.role` set, items realized (ListView delegates virtualize like WPF) · high-DPI: `QT_AUTO_SCREEN_SCALE_FACTOR` consistent between dev and CI.

### Screenshot-mode fallback details

When UIA truly can't see the control: template matching (OpenCV) at fixed DPI/resolution/theme, confidence threshold ~0.9 with debug images showing best match score/location, click center of match, then assert on UIA-visible outcome. Rules: templates cropped tight, re-captured when UI theme changes, never assert pixel equality of whole windows. Match-confidence debugging output is mandatory — a silent miss looks like an app hang.

### Anti-patterns

Fixed sleeps · index locators as primary strategy · pixel-coordinate assertions · tests depending on execution order/shared profile · `click_input` where `invoke()` works · searching from Desktop root · ignoring modal dialogs until timeout · committing recordings/screenshots of real user data · one mega-test covering the whole app (failure tells you nothing).

## Worked examples and edge cases

### Example: full login journey test

```python
def test_login_with_valid_credentials(app, login_page, main_page):
    login_page.login("alice@example.com", "correct horse battery staple")
    assert main_page.is_loaded(timeout=15)
    assert main_page.current_user() == "alice@example.com"

def test_login_rejects_wrong_password(login_page):
    login_page.login("alice@example.com", "wrong")
    assert "Invalid credentials" in login_page.error_text()
    assert login_page.is_loaded()  # still on login, no partial session
```

Credentials from test fixtures/env, never real accounts; typed-text tracing off for these tests. Each test launches fresh (Tier 1 profile) or resets to login state explicitly — state assumptions stated in fixture docstrings.

### Example: modal dialog handling

```python
def test_delete_requires_confirmation(main_page, confirm_dialog):
    main_page.select_first_item()
    main_page.click_delete()
    assert confirm_dialog.is_loaded(timeout=5)
    confirm_dialog.cancel()
    assert main_page.item_count() == initial_count
    main_page.click_delete()
    confirm_dialog.confirm()
    assert main_page.item_count() == initial_count - 1
```

Dialogs may be separate top-level windows: locate from Desktop by title/auto_id, not as children of main window. Unexpected dialogs (update prompts, crash reporters) handled by watchdog fixture that screenshots + logs + dismisses — with the log reviewed, not ignored.

### Example: data grid interaction

Virtualized grids realize only visible rows. Strategy: search/filter to narrow to the target row (using app's own search), then locate realized row by AutomationId/text; or scroll programmatically (`scroll` pattern / PageDown keys with condition waits) until row realizes. Assert on cell values via grid pattern where available. Editing cells: invoke edit, type, commit with Enter, wait for value + dirty indicator cleared. Sorting: click header, wait for first-row value change, assert order of visible rows.

### conftest fixture sketch

```python
@pytest.fixture
def app(tmp_path):
    profile = tmp_path / "profile"; profile.mkdir()
    proc = subprocess.Popen([EXE, f"--profile-dir={profile}"])
    application = Application(backend="uia").connect(process=proc.pid)
    main = application.window(title_re=".*MyApp.*")
    main.wait("visible enabled ready", timeout=30)
    yield application
    try: application.kill()
    except Exception: pass
    proc.wait(timeout=10)
```

Plus: failure artifact hook (screenshot + tree dump), per-test timeout, marker registration (`smoke`, `slow`, `quarantine`), config via env (`APP_EXE`, `E2E_TIMEOUT`) with sane defaults.

### pytest.ini shape

```ini
[pytest]
testpaths = tests
markers =
    smoke: critical journeys, run on every PR
    quarantine: known-flaky, owner+expiry in test docstring
timeout = 180
log_cli = false
```

### Flake diagnosis workflow

1. Reproduce: run the single test 10× locally / in CI loop; get failure rate.
2. Artifacts: screenshot + tree dump at failure — control missing, wrong window foreground, dialog present, app still loading?
3. Classify: timing (missing wait), focus (click_input without foreground), data (shared profile/order dependence), environment (DPI, resolution, theme, locale), app bug (real intermittent defect — file it, don't quarantine silently).
4. Fix root cause; quarantine only with owner + expiry + issue while fixing.
5. Verify: 20× loop green before unquarantining.

### DPI, resolution, theme, locale matrix

Pin CI: 100% scaling, fixed resolution (e.g. 1920×1080), light theme unless app is theme-sensitive, en-US locale unless localization is under test. Dev machines differ — tests must not depend on pixel positions, exact window sizes, or localized strings (auto_id locators again). Screenshot-mode tests additionally pin font smoothing/theme. Multi-monitor: app may open on secondary display; move/ensure window on primary in fixture (`window.move_window` / restore + set focus).

### Performance of the suite

App launch dominates: reuse one app instance per class/module where isolation allows (reset state via profile wipe + restart only when needed), parallelize across CI machines/VMs (not threads on one desktop), smoke subset on PR + full nightly, measure per-test duration and prune/merge slow low-value tests. UIA searches scoped narrowly (child_window from page root, not Desktop) — broad searches are a hidden tax on every step.

### Accessibility tree as contract

Treat the UIA tree as a public API: AutomationIds stable across releases, names meaningful for screen readers (tests and blind users need the same thing), patterns implemented for custom controls. Add a smoke test asserting key controls expose expected ids/patterns — catches accessibility regressions that break both tests and assistive tech.

### Edge cases catalog

Single-instance app already running · app auto-updates mid-test (disable in test profile) · first-run wizard (pre-seed profile past it) · file dialogs (drive via UIA filename edit + Open button, or app test hooks) · drag-and-drop (mouse down, stepped move, up; verify drop target state) · keyboard shortcuts (send_keys with focus verified) · clipboard assertions (read via pywin32, isolate from user clipboard in CI) · printing/PDF export (assert file output, not print dialog) · system tray/minimize-to-tray (restore via tray icon UIA or app command) · high-contrast mode rendering for screenshot tests.

## More patterns

### BasePage implementation sketch

```python
class BasePage:
    def __init__(self, window):
        self.window = window
    def find(self, auto_id, timeout=10):
        ctrl = self.window.child_window(auto_id=auto_id)
        ctrl.wait("exists visible enabled", timeout=timeout)
        return ctrl
    def click(self, auto_id):
        ctrl = self.find(auto_id)
        try:
            ctrl.invoke()                 # UIA pattern, focus-independent
        except Exception:
            ctrl.set_focus(); ctrl.click_input()
    def type_text(self, auto_id, text):
        ctrl = self.find(auto_id)
        ctrl.set_edit_text(text)
    def text_of(self, auto_id):
        return self.find(auto_id).window_text()
    def screenshot(self, path):
        self.window.capture_as_image().save(path)
```

Every action waits on condition, tries pattern before input simulation, and failure paths attach screenshot + tree dump via pytest hook. Trace logging hooks into these methods (opt-in, no typed text by default).

### Config management

`config.py` reads env with defaults: `APP_EXE`, `APP_ARGS`, `E2E_TIMEOUT`, `ARTIFACT_DIR`, backend choice. CI sets exe path to build artifact; local dev defaults to Debug build. Never hard-code user-profile paths. Test data (users, files) from fixtures directory, copied into per-test profile.

### Reporting and artifacts layout

```text
artifacts/<test-name>/
  screenshot.png
  uia-tree.txt
  recording.mp4      (if enabled)
  trace.jsonl        (if enabled)
  app.log            (copied from profile)
```

CI uploads artifacts on failure only; retention short. Report (JUnit XML / HTML) links artifact paths. Trend: duration + flake rate per test from CI history; quarantine list reviewed weekly.

### Decision tables

**Backend:** UIA default (WPF/WinForms/Qt/modern Win32); win32 backend for legacy controls UIA can't see; mixed per-window if needed.
**Click method:** invoke/select/toggle patterns → click_input with focus → screenshot match (last resort).
**Isolation:** Tier1 profile always; +Tier2 job objects when child processes leak; Tier3 sandbox for installer/registry/shell tests.
**Wait:** condition waits always; sleep never (except local debugging, removed before commit).

### Maintenance discipline

AutomationIds reviewed in app PRs like API changes; page objects updated in same PR as UI changes; suite owner rotates flake/quarantine review; new features ship with at least smoke-journey coverage; deleted features delete their tests. A desktop E2E suite is a product: budget maintenance or it becomes a red-noise generator everyone ignores.

## CI workflow example

```yaml
# .github/workflows/e2e-desktop.yml (shape)
jobs:
  e2e:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install pywinauto pytest pytest-timeout
      - name: Download app build
        uses: actions/download-artifact@v4
        with: { name: app-build, path: build }
      - run: pytest tests -m smoke --junitxml=results.xml
        env: { APP_EXE: build/MyApp.exe, ARTIFACT_DIR: artifacts }
      - uses: actions/upload-artifact@v4
        if: failure()
        with: { name: e2e-artifacts, path: artifacts }
```

Interactive desktop session required; pin scaling/resolution on self-hosted runners; smoke on PR, full suite nightly; shard across runners for parallelism.

## Troubleshooting catalog

Control not found → dump UIA tree (wrong parent/popup window, virtualization, missing AutomationId, Qt accessibility off). Click does nothing → pattern vs input, focus/foreground, overlay intercepting. Works locally fails CI → DPI/resolution/locale, timing on loaded runner, session-0 vs interactive, missing VC++ runtime/deps. App won't start → single-instance already running, profile lock, AV interference. Test hangs → modal dialog, watchdog + timeout. Orphan processes → Job Object/kill teardown.

## Framework deep dives

### WPF specifics

AutomationPeer for custom controls: implement patterns the control conceptually supports (IInvokeProvider for button-like, ISelectionItemProvider for selectable, IValueProvider for editable, IExpandCollapseProvider for expandable). DataGrid/ListView virtualization: `VirtualizingStackPanel` realizes visible rows only; tests scroll or filter. ItemsControl item containers may not exist until scrolled into view. MVVM commands: invoke pattern triggers command binding — assert ViewModel state via UI outcome. Popup/Menu/ContextMenu are separate visual trees/windows in UIA — search from Desktop or popup root. Adorners/tooltips transient — wait conditions, don't assert tooltip text as primary evidence.

### WinForms specifics

Control.Name → AutomationId commonly; AccessibleName/AccessibleDescription for screen readers + tests. Owner-drawn controls (custom ListBox items, TreeView nodes) may expose text inconsistently — prototype locators in REPL early. MDI children: select child window explicitly. NotifyIcon/tray interactions unreliable in CI — test the underlying command instead. DataGridView cells: grid pattern support varies; row/column header text helps locate.

### Win32/MFC specifics

Dialog control IDs stable across builds (resource.h) — best locators. Class names (Button, Edit, SysListView32) + caption fallback. Legacy common controls (list view, tree view, tab) expose via MSAA/UIA bridge with quirks; win32 backend sometimes more reliable. Ribbon UI: UIA tree deep; scope searches to ribbon pane. Property sheets/wizards: page navigation buttons by ID (ID_WIZNEXT etc.).

### Qt specifics (expanded)

Qt Widgets: objectName → AutomationId in many builds; accessibleName for icon buttons; QAbstractItemView models — cells realized per viewport. QML: Accessible.role/name mandatory on interactive items; ListView delegates virtualize; Loader-created items appear async — wait conditions. WebEngine views: accessibility tree separate; treat as embedded web, test via web tooling where possible. Platform plugin: ensure `windows` QPA with accessibility; headless/offscreen breaks UIA — CI needs real desktop session. High-DPI: `QT_ENABLE_HIGHDPI_SCALING` consistency dev vs CI.

### Input simulation details

`click_input` moves real cursor (visible, focus-dependent, affected by overlays/UAC secure desktop). `type_keys` with special keys syntax (`{ENTER}`, `^a`); `set_edit_text` bypasses keystrokes (faster, but doesn't trigger key handlers — validation-on-keypress won't fire; use type_keys when testing input handling itself). Drag: mouse press/move steps/release with intermediate waits. Scroll: wheel events at coordinates vs scroll pattern. Keyboard shortcuts: focus first, verify foreground window title before sending keys — keys to wrong window is a classic CI flake with destructive potential.

### Multi-window and dialogs

File open/save dialogs: UIA filename edit + button by ID; or bypass via app test hooks/CLI args where available. MessageBox: locate by title, buttons by ID/text. Child dialogs modal to parent: parent disabled until dismissed — waits must target dialog, not parent. Splash screens: wait for main window enabled, not just exists. Login→main transitions: window handle changes; re-resolve page objects per window.

### Test data and app state seeding

Seed via profile directory fixtures (settings, DB file, documents) copied per test; or via app's own import/CLI; never via UI clicking through setup for every test (slow, brittle). Golden profile versioned with app schema; migration tests seed old-version profiles deliberately. Cleanup: temp profile deletion after app kill (file locks — wait for process exit).

### Security/privacy in tests

Test accounts only; secrets from CI secret store into env, never in repo; typed-text tracing off for credential tests; screenshots may contain test data only; artifacts retention limited; clipboard tests isolated (CI machine clipboard is shared state).

## Suite architecture at scale

Smoke (PR, <10 min): critical journeys. Regression (nightly): full coverage. Area suites mapped to app modules with owners. Shared page-object library versioned with app AutomationIds; breaking ID changes update page objects in same PR. Test impact analysis: run suites for changed modules on PR where mapping is reliable, full nightly regardless. Reporting trends: duration, flake rate, quarantine age reviewed weekly by suite owner.

### Accessibility verification bonus

UIA tree assertions double as accessibility checks: every interactive control has name + pattern, tab order sane, focus visible. Screen-reader smoke pass (Narrator) on critical journeys per release. Desktop accessibility regressions break tests and users identically — fix at the control, not the locator.

### Release-gate integration

Smoke suite as release gate with artifact retention; full regression nightly with flake budget (suite must stay >98% first-pass green or quarantine process engages). Desktop E2E results reported alongside unit/integration in release notes; known quarantines listed with owners, not hidden.
