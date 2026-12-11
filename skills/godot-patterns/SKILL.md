---
name: godot-patterns
description: Write idiomatic Godot 4 GDScript — typed code, scene composition, signals, Resources for data, disciplined autoloads, and lifecycle-safe async. Use when writing or reviewing .gd files, designing a scene tree, or deciding where game state belongs.
---

# Godot 4 Patterns

A Godot project stays pleasant when scenes are small, data is separate from
behavior, and communication flows in one direction. These patterns enforce
that; they apply across Godot 4.x.

## The five habits

1. **Annotate types everywhere** — parameters, returns (`-> void` counts),
   typed arrays `Array[Enemy]`, typed dictionaries on 4.4+. The parser then
   catches mistakes the editor would otherwise surface mid-game, and
   autocomplete actually knows what you are holding.
2. **Parents call down, children signal up.** A parent may invoke methods on
   nodes it owns. A child never reaches for `get_parent()`; it emits a signal
   and lets whoever cares react. This is what makes a scene reusable in a
   different tree.
3. **Rules live outside Nodes.** Inventory math, damage formulas, crafting —
   put them in `RefCounted` or `Resource` classes. They can be unit-tested
   headlessly and reused by UI, AI, and save code alike. Nodes handle
   presentation and input forwarding.
4. **Tunable data lives in Resources** (`.tres`), not constants buried in
   scripts, so designers edit values in the inspector without touching code.
5. **Autoloads are global mutable state.** Keep the count tiny (settings,
   scene transitions, a narrow event bus) and treat each as a public API
   with documented signals. Per-level state in an autoload survives scene
   reloads and causes "works first run, broken on restart" bugs.

## A logic class done right

```gdscript
class_name Wallet
extends RefCounted
## Coin balance with a cap. No Node, so tests need no scene tree.

signal changed(balance: int)

const MAX_COINS: int = 9999

var _coins: int = 0


## Adds coins up to the cap; returns how many were actually accepted.
func deposit(amount: int) -> int:
	var accepted: int = mini(amount, MAX_COINS - _coins)
	if accepted <= 0:
		return 0
	_coins += accepted
	changed.emit(_coins)
	return accepted
```

Note `StringName` literals (`&"coins"`) for frequently compared ids, `:=`
only when the type is obvious from the right-hand side, and `as` casts
followed by a null check before use.

## Scene composition

```gdscript
# health.gd — a component that knows nothing about its owner
class_name Health
extends Node

signal depleted
signal changed(current: int, maximum: int)

@export var maximum: int = 10

var current: int = maximum


func apply_damage(amount: int) -> void:
	current = maxi(current - amount, 0)
	changed.emit(current, maximum)
	if current == 0:
		depleted.emit()
```

The owner connects in `_ready()` (`_health.depleted.connect(_on_depleted)`)
and decides what death means. To reference nodes without brittle paths,
prefer in order: `%UniqueName` inside the same scene, an `@export` node
reference assigned in the inspector, a signal wired by a common ancestor,
and groups (`get_tree().get_nodes_in_group(&"enemies")`) for "all of a kind"
queries. `get_node("../../UI/Label")` breaks the first time someone
re-parents a node.

Signals: connect with Callables, use `CONNECT_ONE_SHOT` for one-off
reactions, `.bind(index)` to pass context, and never use a signal for
per-frame data — read the value directly instead.

## Resources for data

```gdscript
class_name WeaponData
extends Resource

@export var display_name: String = ""
@export var damage: int = 1
@export var cooldown: float = 0.5


func dps() -> float:  # derived, never stored, so it cannot drift
	return damage / cooldown
```

Two traps: a shared `.tres` mutated at runtime changes for every user —
`duplicate()` before per-instance changes; and Resources can embed scripts,
so never load `.tres`/`.res` from untrusted paths. Player saves from disk
belong in JSON or `ConfigFile`.

## Timing, input, lifecycle

- Movement and physics in `_physics_process(delta)`; visuals and UI in
  `_process(delta)`; discrete input in `_unhandled_input` so UI gets first
  claim on clicks.
- Define InputMap actions (`move_left`, `jump`) and read them with
  `Input.get_vector(...)`. Hard-coded `KEY_*` checks kill rebinding and
  gamepad support.
- `move_and_slide()` already applies delta; manual position changes must
  multiply by delta themselves.
- After every `await`, the thing you were waiting on may be gone:

```gdscript
await get_tree().create_timer(1.5).timeout
if is_instance_valid(target):
	target.apply_damage(5)
```

- `queue_free()` over `free()`; `@onready` vars are invalid in `_init()`;
  `remove_child()` does not free — you own that node until you free it;
  `get_node_or_null()` when absence is legitimate.
- Idle nodes should `set_process(false)` rather than burning frames.

## Naming and layout

Files `snake_case.gd`, classes `PascalCase`, functions/variables
`snake_case`, private members `_leading_underscore`, constants and enum
values `CONSTANT_CASE`, signals past-tense (`health_changed`). Inside a
script: `class_name`, `extends`, doc comment, signals, enums, constants,
exports, public vars, private vars, `@onready` vars, built-in callbacks,
then your methods.

## Verification gate

- [ ] No untyped function signatures in new code; editor shows no warnings
      you introduced
- [ ] No child reaches up the tree; no `../../` node paths
- [ ] Shared Resources are duplicated before mutation
- [ ] Every `await` revalidates captured node references
- [ ] Project boots headless: `godot --headless --path . --quit-after 5`

## Pitfalls

| Smell | Consequence | Fix |
|---|---|---|
| 2,000-line `main.gd` | untestable, merge conflicts | components + logic classes |
| Gameplay state in autoload | leaks across restarts | scene-owned state, reset on load |
| Magic numbers in code | tuning needs a programmer | `@export` or Resource |
| Signal for every frame update | overhead, tangled order | direct reads |
| Mutating a loaded `.tres` | all instances change | `duplicate()` first |

Pair with `godot-testing` for headless verification of the logic layer.
