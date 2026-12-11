---
name: godot-testing
description: Test Godot 4 GDScript projects headlessly — a dependency-free check scene, gdUnit4 or GUT suites, scene-runner tests, signal assertions, and CI wiring. Use when adding tests, setting up CI, or proving a change did not break the game.
---

# Godot Testing

Most of a game can be verified without a window, a GPU, or a human. The
trick is testing at the right layer and keeping the fast layers dominant.

## Pick the layer first

| Layer | Covers | Display? | Cost |
|---|---|---|---|
| Logic | rules in `RefCounted`/`Resource` classes — damage, inventory, economy | no | milliseconds |
| Scene | scene loads, wiring correct, signals fire, a few frames run | usually no | seconds |
| Playtest | feel, balance, fun | yes, human | minutes |

If everything you want to test needs a running scene, the design is the
problem: move rules out of Nodes first (see `godot-patterns`). Aim for most
tests at the logic layer, a handful of scene smoke tests, playtests for
judgment calls only.

## Start with zero dependencies

Before installing any framework, a check scene proves the concept: a Node
script runs assertions in `_ready()`, prints a summary, and quits with a
non-zero exit code on failure so shells and CI notice.

```gdscript
# tests/verify_logic.gd on the root of tests/verify_logic.tscn
extends Node

var _passed: int = 0
var _failed: int = 0


func _ready() -> void:
	_test_wallet_caps_at_max()
	_test_health_floors_at_zero()
	print("%d passed, %d failed" % [_passed, _failed])
	get_tree().quit(1 if _failed > 0 else 0)


func _check(ok: bool, label: String) -> void:
	if ok:
		_passed += 1
	else:
		_failed += 1
		push_error("FAIL: " + label)


func _test_wallet_caps_at_max() -> void:
	var wallet := Wallet.new()
	_check(wallet.deposit(99999) == Wallet.MAX_COINS, "deposit clamps to cap")
	_check(wallet.deposit(1) == 0, "full wallet accepts nothing")
```

Run it with `godot --headless --path . res://tests/verify_logic.tscn`.
Use a scene rather than `--script`: scene runs load autoloads normally,
while script-as-main-loop runs can fail to resolve autoload names. Graduate
to a framework when you need discovery, mocks, or readable reports — not
before.

## gdUnit4 when you outgrow the check scene

Install into `addons/gdUnit4`, enable the plugin, name test methods
`test_*`:

```gdscript
extends GdUnitTestSuite


func test_deposit_emits_changed() -> void:
	var wallet := Wallet.new()
	var monitor := monitor_signals(wallet)
	wallet.deposit(25)
	await assert_signal(wallet).is_emitted("changed", 25)


func test_player_moves_right() -> void:
	var runner := scene_runner("res://scenes/main.tscn")
	runner.simulate_action_pressed(&"move_right")
	await runner.simulate_frames(30)
	var player := runner.find_child("Player") as Node2D
	assert_float(player.position.x).is_greater(0.0)
```

Habits that keep suites healthy: wrap created nodes in `auto_free(...)`
(and `add_child(auto_free(node))` when they must enter the tree); reset any
autoload state in `before_test()`; mock collaborators you do not own (save
system, network), never the class under test. Command line:

```bash
godot --path . -s -d --remote-debug tcp://127.0.0.1:0 \
  res://addons/gdUnit4/bin/GdUnitCmdTool.gd -a res://tests
```

Caveat: simulated input does not work headless, so suites using
`simulate_*` need a real or virtual display (xvfb on Linux CI), or
`--ignoreHeadlessMode` when no suite depends on input.

## GUT if the project already uses it

```gdscript
extends GutTest


func test_health_floors_at_zero() -> void:
	var health := autofree(Health.new())
	health.apply_damage(999)
	assert_eq(health.current, 0, "health floors at zero")
```

`godot --headless --path . -s addons/gut/gut_cmdln.gd -gdir=res://test -gexit`
— check `-gh` for your version's flags. Pick one framework; running two
doubles maintenance for no coverage gain.

## Cheap checks before the suite

```bash
godot --headless --path . --import              # fresh checkouts need this first
godot --headless --path . --quit-after 5        # boot smoke test: catches load errors
godot --headless --path . --check-only --script res://scripts/player.gd
```

The script check is advisory only: autoloads are not registered there, so
scripts referencing them report false "identifier not found" errors. The
boot test is the authoritative compile check.

## CI shape

Pin a Godot version, import assets, run tests, cache `.godot/` between
runs. The job must fail on a non-zero exit code — verify that once by
deliberately breaking a test and watching CI go red; a green pipeline that
cannot fail is decoration.

## Verification gate

- [ ] Test command exits non-zero when an assertion fails (proven, not assumed)
- [ ] New behavior has a logic-layer test; scene tests cover wiring only
- [ ] No orphan/leak warnings in test output
- [ ] CI runs the same command that passes locally, with `--import` first
- [ ] Tests are deterministic: seeded RNG injected, no wall-clock sleeps

## Pitfalls

- **Passes locally, fails in CI** — almost always the missing `--import`.
- **Input simulation silently does nothing** — headless drops input events;
  test the logic the input drives, or give CI a virtual display.
- **Flaky timing** — `await` a signal or simulate frames; never sleep a
  fixed duration and hope.
- **Shared autoload state** — tests pass alone, fail together. Reset in
  setup or inject the dependency.
- **One giant test** — one behavior per test, named for the behavior, so a
  failure tells you what broke without opening the file.
