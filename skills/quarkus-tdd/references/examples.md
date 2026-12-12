# Worked examples (original code, adapt names)

## Unit test with @Nested, AAA, AssertJ, Mockito
```java
@ExtendWith(MockitoExtension.class)
class PricingServiceTest {
    @Mock PriceRepository prices;
    @InjectMocks PricingService service;

    @Nested @DisplayName("quote()")
    class Quote {
        @BeforeEach void setUp() {
            when(prices.findBySku("SKU-1")).thenReturn(Optional.of(new Money(1000)));
        }

        @Test @DisplayName("applies bulk discount at 10+ units")
        void givenTenUnits_whenQuote_thenDiscountApplied() {
            // ARRANGE
            var request = new QuoteRequest("SKU-1", 10);
            // ACT
            var quote = service.quote(request);
            // ASSERT
            assertThat(quote.total().cents()).isEqualTo(9000);
            verify(prices).findBySku("SKU-1");
        }

        @Test
        void givenUnknownSku_whenQuote_thenThrowsAndNeverSaves() {
            when(prices.findBySku("NOPE")).thenReturn(Optional.empty());
            var ex = assertThrows(UnknownSkuException.class,
                    () -> service.quote(new QuoteRequest("NOPE", 1)));
            assertThat(ex.getMessage()).contains("NOPE");
            verify(prices, never()).save(any());
        }

        @ParameterizedTest
        @CsvSource({"0", "-1"})
        void givenNonPositiveQuantity_whenQuote_thenRejected(int qty) {
            assertThrows(IllegalArgumentException.class,
                    () -> service.quote(new QuoteRequest("SKU-1", qty)));
        }
    }
}
```

## Resource test with REST Assured and @InjectMock
```java
@QuarkusTest
class OrderResourceTest {
    @InjectMock OrderService orders;

    @Test void createsOrder() {
        when(orders.create(any())).thenReturn(new OrderView(42L, "NEW"));
        given().contentType(ContentType.JSON)
               .body(Map.of("sku", "SKU-1", "quantity", 2))
        .when().post("/orders")
        .then().statusCode(201)
               .body("id", equalTo(42))
               .body("status", equalTo("NEW"));
    }

    @Test void rejectsInvalidQuantity() {
        given().contentType(ContentType.JSON)
               .body(Map.of("sku", "SKU-1", "quantity", 0))
        .when().post("/orders")
        .then().statusCode(400)
               .body("violations[0].field", containsString("quantity"));
        verify(orders, never()).create(any());
    }
}
```
Add auth cases with `@TestSecurity(user = "alice", roles = "buyer")` and an
unauthenticated case expecting 401, wrong-role expecting 403.

## Camel route test with AdviceWith + MockEndpoint
```java
@QuarkusTest
class InvoiceRouteTest {
    @Inject CamelContext context;
    @Inject ProducerTemplate producer;

    @Test void routesHighValueInvoicesForReview() throws Exception {
        AdviceWith.adviceWith(context, "invoice-intake", a -> {
            a.replaceFromWith("direct:test-in");
            a.weaveByToUri("kafka:approved").replace().to("mock:approved");
            a.weaveByToUri("kafka:review").replace().to("mock:review");
        });
        var review = context.getEndpoint("mock:review", MockEndpoint.class);
        review.expectedMessageCount(1);
        review.expectedHeaderReceived("invoiceId", "INV-9");

        producer.sendBodyAndHeader("direct:test-in",
                "{\"id\":\"INV-9\",\"total\":15000}", "invoiceId", "INV-9");

        MockEndpoint.assertIsSatisfied(context);
    }
}
```
Test the error path separately: malformed JSON in → dead-letter endpoint
receives it, main route does not throw, error headers carry the cause.

## Event handler and CompletableFuture
```java
@Test void duplicateEventIsIgnored() {
    var event = new PaymentCaptured("evt-1", "order-7", 5000);
    handler.on(event);
    handler.on(event);                       // redelivery
    assertThat(orders.find("order-7").payments()).hasSize(1);
}

@Test void asyncFailurePropagatesCause() {
    when(gateway.charge(any()))
        .thenReturn(CompletableFuture.failedFuture(new GatewayTimeout()));
    var future = service.payAsync(new Payment("order-7", 5000));
    var ex = assertThrows(CompletionException.class, future::join);
    assertThat(ex.getCause()).isInstanceOf(GatewayTimeout.class);
}

@Test void logContextPropagatesToAsyncStage() throws Exception {
    LogContext.put("correlationId", "corr-123");
    try {
        var seen = service.captureContextAsync()
                          .get(2, TimeUnit.SECONDS);
        assertThat(seen).isEqualTo("corr-123");
    } finally { LogContext.clear(); }
}
```

## Integration test against a real database
```java
@QuarkusTest
@TestProfile(RealDbProfile.class)   // Dev Services Postgres, migrations on
class OrderRepositoryIT {
    @Inject OrderRepository repo;
    @Inject UserTransaction tx;

    @Test void optimisticLockRejectsStaleUpdate() throws Exception {
        var saved = repo.save(new Order("SKU-1", 1));
        var copyA = repo.findById(saved.id());
        var copyB = repo.findById(saved.id());
        copyA.setQuantity(2); repo.save(copyA);
        copyB.setQuantity(3);
        assertThrows(OptimisticLockException.class, () -> repo.save(copyB));
    }
}
```
Clean tables in `@BeforeEach` (or roll back a test transaction where the
code under test does not manage its own). Verify migrations from an empty
schema in CI at least once per release.
