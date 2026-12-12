# Extra depth: property tests, snapshots, mutation, factories

## Property-based testing with Hypothesis
Invariants over examples for pure logic: round-trips
(`decode(encode(x)) == x`), idempotence (`normalise(normalise(x)) ==
normalise(x)`), ordering (`sorted` output is sorted and a permutation),
conservation (split parts sum to total). Strategies compose
(`st.lists(st.integers())`, `st.builds(User, ...)`, `@composite` for
dependent data); shrinking minimises failures; `@example` pins regressions;
`@settings(max_examples=..., deadline=...)` tunes CI cost. Stateful
testing (`RuleBasedStateMachine`) models stateful systems (cart, account)
against a simple model — powerful for exactly the code example tests
under-cover. Record failing seeds; a shrunk counterexample becomes a
regular regression test.

## Snapshot / approval testing
Snapshot tests (syrupy) suit serialised outputs, rendered templates,
CLI output, and API response shapes: first run records, later diffs are
reviewed like code changes (`--snapshot-update` only with diff review).
Danger: blindly updating snapshots converts the test into a change
recorder. Keep snapshots small and stable (normalise ids/timestamps),
name them meaningfully, and prefer explicit assertions for the fields
that carry behaviour.

## Mutation testing and assertion quality
Coverage proves lines ran; mutation testing (mutmut, cosmic-ray) proves
assertions notice wrong behaviour: flip operators/constants, run suite,
surviving mutants mark weak tests. Run on critical modules periodically,
not every PR (cost). Typical survivors: boundary conditions (`>` vs `>=`
untested at equality), error messages, side-effect counts. Fix by adding
the missing assertion/case, not by chasing a mutation score globally.

## Factories and test data builders
factory_boy outside Django too: `Factory` with `Faker` attributes, traits,
`build()` vs `create()` strategies, sequences for uniqueness. Builders
with defaults + overrides keep the relevant field visible in each test.
Avoid shared mutable fixture objects: function-scoped fresh instances, or
copy-on-write. Realistic data matters where validation/formatting is
under test; minimal data matters everywhere else — a test needing a full
production-shaped object to test one field is coupled to everything.

## Testing time, randomness, and environment
Inject clocks or freeze (`freezegun`); assert on relative behaviour
(expiry after TTL) not wall-clock instants. Seed randomness or inject
RNG; property tests record seeds. `monkeypatch.setenv` for environment,
with the code reading env at call time (module-level env reads at import
make tests order-dependent — refactor to a settings function). Timezone/
locale explicit in formatting tests or assert parsed values.

## Contract and integration boundaries
HTTP clients tested against recorded responses (VCR/responses) with
cassettes reviewed and scrubbed of secrets; schema/contract tests where
consumers exist. Database tests on the production engine in CI
(testcontainers) even if local uses SQLite. Queue/message consumers:
publish recorded events including old schema versions; assert idempotent
handling of redelivery. Each boundary gets one real-integration test;
the rest run against fakes for speed.

## Worked example: stateful cart model
```python
from hypothesis.stateful import RuleBasedStateMachine, rule, invariant
from hypothesis import strategies as st

class CartMachine(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.cart = Cart()
        self.model = {}          # sku -> quantity

    @rule(sku=st.sampled_from(["a", "b"]), qty=st.integers(1, 5))
    def add(self, sku, qty):
        self.cart.add(sku, qty)
        self.model[sku] = self.model.get(sku, 0) + qty

    @rule(sku=st.sampled_from(["a", "b"]))
    def remove(self, sku):
        self.cart.remove(sku)
        self.model.pop(sku, None)

    @invariant()
    def totals_match(self):
        assert self.cart.total_quantity == sum(self.model.values())

TestCart = CartMachine.TestCase
```
