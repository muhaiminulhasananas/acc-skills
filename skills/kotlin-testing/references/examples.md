# Kotlin testing examples (original code)

## TDD walkthrough: email validation
```kotlin
// RED — spec first
class EmailValidatorTest : StringSpec({
    "accepts a normal address" {
        EmailValidator.isValid("ada@example.com") shouldBe true
    }
    "rejects blank and malformed input" {
        EmailValidator.isValid("") shouldBe false
        EmailValidator.isValid("not-an-email") shouldBe false
        EmailValidator.isValid("a@b") shouldBe false
    }
})
// GREEN — minimal implementation, then refactor the regex/parser safely
object EmailValidator {
    private val pattern = Regex("""^[^@\s]+@[^@\s]+\.[^@\s]+$""")
    fun isValid(email: String): Boolean =
        email.isNotBlank() && pattern.matches(email.trim())
}
```

## Spec styles at a glance
```kotlin
class FunSpecExample : FunSpec({
    context("registration") {
        test("rejects duplicate email") { /* ... */ }
    }
})

class BehaviorSpecExample : BehaviorSpec({
    given("an existing user") {
        `when`("registering with the same email") {
            then("it is rejected") { /* ... */ }
        }
    }
})

class DescribeSpecExample : DescribeSpec({
    describe("Cart") {
        it("starts empty") { Cart().items.shouldBeEmpty() }
    }
})
```

## Matchers and a custom matcher
```kotlin
name.shouldBeBlank()
list.shouldBeSorted()
result.shouldNotBeNull()
shouldThrow<IllegalArgumentException> { parse("-1") }

fun beActiveUser() = Matcher<User> { user ->
    MatcherResult(user.active && user.deletedAt == null,
        { "expected $user to be active" },
        { "expected $user not to be active" })
}
// usage: user should beActiveUser()
```

## MockK: basic, coroutine, capture, spy
```kotlin
val repo = mockk<UserRepository>()
every { repo.find(1L) } returns User(1L, "Ada")
service.getUser(1L).name shouldBe "Ada"
verify(exactly = 1) { repo.find(1L) }

coEvery { repo.findAsync(any()) } returns User(1L, "Ada")
runTest { service.getUserAsync(1L).name shouldBe "Ada" }
coVerify { repo.findAsync(1L) }

val slot = slot<User>()
every { repo.save(capture(slot)) } answers { firstArg() }
service.register("Ada", "ada@example.com")
slot.captured.id.shouldNotBeNull()
slot.captured.email shouldBe "ada@example.com"

val ids = spyk(IdGenerator())
every { ids.generateId() } returns "fixed-id"
service.create().id shouldBe "fixed-id"
```

## Coroutine and Flow tests
```kotlin
@Test fun fetchesInParallel() = runTest {
    coEvery { api.users() } coAnswers { delay(100); listOf(user) }
    coEvery { api.products() } coAnswers { delay(100); listOf(product) }
    val result = service.fetchAllData()   // async/await both
    result.users.shouldNotBeEmpty()
    result.products.shouldNotBeEmpty()
    // virtual time: completes at t=100, not 200 — assert via currentTime
    currentTime shouldBe 100
}

@Test fun slowOperationTimesOut() = runTest {
    val service = SlowService(StandardTestDispatcher(testScheduler))
    val job = async { service.slowOperation() }
    advanceTimeBy(5_000)
    job.isCompleted shouldBe false
    advanceUntilIdle()
    job.await() shouldBe "done"
}

@Test fun flowEmitsUpdates() = runTest {
    val emissions = service.observeUsers().take(3).toList()
    emissions.last().shouldNotBeEmpty()
}

@Test fun cancellingCollectorStopsSearch() = runTest {
    val job = launch { searchService.search("kotlin").collect {} }
    advanceTimeBy(100)
    job.cancel()
    coVerify { searchService.cleanup() }
}
```

## Property-based and data-driven
```kotlin
class PropertiesTest : StringSpec({
    "reversing twice is identity" {
        checkAll(Arb.string()) { s -> s.reversed().reversed() shouldBe s }
    }
    "sorted list is sorted and same size" {
        checkAll(Arb.list(Arb.int())) { xs ->
            xs.sorted().shouldBeSorted()
            xs.sorted().size shouldBe xs.size
        }
    }
    "generated emails validate" {
        checkAll(Arb.email()) { email ->
            EmailValidator.isValid(email) shouldBe true
        }
    }
})

class DataDrivenTest : FunSpec({
    withData(
        nameFn = { "input '${it.first}' -> ${it.second}" },
        "" to false, "a@b.co" to true, "a@b" to false,
    ) { (input, expected) ->
        EmailValidator.isValid(input) shouldBe expected
    }
})
```
Custom generator sketch: `Arb.user()` via `arbitrary { User(id = Arb.long(1..9999).bind(), email = Arb.email().bind()) }`.

## Lifecycle and extension
```kotlin
class DatabaseExtension : BeforeTestListener {
    override suspend fun beforeTest(testCase: TestCase) {
        UsersTable.deleteAll()
    }
}

class UserRepoTest : FunSpec({
    extension(DatabaseExtension())
    beforeTest { /* seed */ }
    afterTest { /* assert no leaked state */ }
    test("inserts and reads back") {
        UsersTable.insert(User(1L, "Ada"))
        UsersTable.selectAll() shouldHaveSize 1
    }
})
```
