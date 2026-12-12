---
name: springboot-tdd
description: Test-driven development for Spring Boot with JUnit 5, Mockito, MockMvc slice tests, Testcontainers integration tests, and meaningful JaCoCo coverage. Use when adding features, fixing bugs, or refactoring a Spring service test-first.
---

# Spring Boot TDD

The point of test-first in Spring is choosing the cheapest test that can fail
for the right reason. A full-context test for pure business logic is slow and
brittle; a mock-heavy unit test for a query is fiction. Match the slice to
the risk, watch the test fail, then write the smallest code that passes.

## The loop

1. **Red:** write one test for the next behavior; run it; confirm it fails
   for the expected reason (assertion, not context-load error).
2. **Green:** minimal implementation; no speculative generality.
3. **Refactor:** clean up with the suite green; re-run.
4. For bug fixes, the red test is a reproduction first — a fix without a
   failing-then-passing test is a guess.

## Choosing the slice

| Risk being tested | Test type | Spring context |
| --- | --- | --- |
| Business rules, calculations, branching | Plain unit test, Mockito for collaborators | None |
| HTTP mapping, validation, status codes, JSON shape | `@WebMvcTest` + MockMvc | Web layer only |
| Queries, mappings, migrations | `@DataJpaTest` + Testcontainers database | JPA slice |
| Security rules | `@WebMvcTest` with mock users, plus full-context checks for the real chain | Web / full |
| Wiring, transactions, end-to-end flow | `@SpringBootTest` | Full — use sparingly |

Full-context tests are the slowest and most fragile; reserve them for what
only they can prove. A suite of hundreds of `@SpringBootTest` cases usually
means the slices were never learned.

## Unit tests

```java
@ExtendWith(MockitoExtension.class)
class PricingServiceTest {
  @Mock DiscountRepository discounts;
  @InjectMocks PricingService pricing;

  @Test
  void appliesLoyaltyDiscountOverThreshold() {
    when(discounts.rateFor("gold")).thenReturn(new BigDecimal("0.10"));
    var total = pricing.total(new Cart("gold", new BigDecimal("200.00")));
    assertThat(total).isEqualByComparingTo("180.00");
  }
}
```

Arrange–act–assert; stub only what the path uses (strict stubs catch dead
stubbing); prefer AssertJ for readable failures; parameterize variants with
`@ParameterizedTest` instead of copy-pasted tests. Do not mock value objects
or the class under test, and avoid verifying interactions when asserting the
result proves the behavior — interaction-heavy tests break on every refactor.

## Web slice tests

```java
@WebMvcTest(OrderController.class)
class OrderControllerTest {
  @Autowired MockMvc mvc;
  @MockBean OrderService orders;

  @Test
  void rejectsEmptyLines() throws Exception {
    mvc.perform(post("/api/orders").contentType(APPLICATION_JSON)
            .content("{\"customerRef\":\"c-1\",\"lines\":[]}"))
        .andExpect(status().isBadRequest())
        .andExpect(jsonPath("$.title").exists());
  }
}
```

Cover validation failures, error shape, and authorization denials here —
they are cheap. Remember `@MockBean` replaces the bean in the slice context;
security filters may need explicit import or mock-user annotations to behave
as they do in production.

## Persistence and integration tests

Use Testcontainers with the real database engine; H2 in compatibility mode
hides dialect, constraint, and locking bugs that production will find for you.

```java
@DataJpaTest
@AutoConfigureTestDatabase(replace = NONE)
@Testcontainers
class OrderRepositoryTest {
  @Container
  static PostgreSQLContainer<?> db = new PostgreSQLContainer<>("postgres:16");

  @DynamicPropertySource
  static void props(DynamicPropertyRegistry r) {
    r.add("spring.datasource.url", db::getJdbcUrl);
    r.add("spring.datasource.username", db::getUsername);
    r.add("spring.datasource.password", db::getPassword);
  }
}
```

Reuse containers across test classes where the setup allows, seed data per
test (builders beat shared SQL dumps), and keep tests independent of order
and of each other's rows.

## Coverage that means something

JaCoCo line coverage is a floor, not a goal: 80% with assertions on behavior
beats 95% of getter-touching tests. Watch branch coverage on money, auth, and
state-machine code specifically. Exclude generated code and DTOs from the
metric so the number stays honest. A coverage gate in CI prevents erosion;
it does not certify quality.

## Pitfalls

- Writing the implementation first and tests that merely describe it.
- Mocking the repository to test a query — the query never runs.
- Shared mutable fixtures and test-order dependence; flaky suites get ignored,
  then deleted.
- Sleeping in tests for async behavior instead of awaiting conditions.
- Asserting on log output or internal calls rather than observable results.

## Verification gate

- [ ] Each new behavior had a red test first, failing for the right reason
- [ ] Slice chosen by risk; full-context tests are the minority
- [ ] Real database via Testcontainers for persistence claims
- [ ] Negative paths tested: validation, authorization, not-found
- [ ] Suite deterministic, order-independent, and fast enough to run often
- [ ] Coverage reviewed by branch on critical code, not just the headline %

## Reference

Detailed material: `references/test-recipes.md` — read it when implementing or reviewing in depth.
