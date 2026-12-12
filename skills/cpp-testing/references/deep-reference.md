# C++ Testing — Deep Reference

GoogleTest/GoogleMock + CMake/CTest detail for modern C++ (17/20):
examples, coverage toolchains, sanitizer wiring, flake guardrails, and
alternatives. Use only for writing/updating/fixing C++ tests,
configuring GoogleTest/CTest, diagnosing failing/flaky tests, or
adding coverage/sanitizers — not for feature work without test
changes, unrelated refactors, perf tuning without regressions to
validate, or non-C++ projects.

## 1. Core concepts

TDD loop red → green → refactor. Isolation via dependency injection
and fakes over global state. Layout: `tests/unit`,
`tests/integration`, `tests/testdata`. Mocks verify interactions;
fakes provide stateful behaviour — choose accordingly. CTest discovery
via `gtest_discover_tests()` for stable, per-test reporting. CI signal:
run a subset first, then the full suite with `--output-on-failure`.

## 2. TDD workflow and basic tests

RED: failing test capturing new behaviour (confirm it fails for the
right reason). GREEN: smallest change that passes. REFACTOR: clean up
while green.

```cpp
// tests/calculator_test.cpp
#include <gtest/gtest.h>
int Add(int a, int b);  // production code
TEST(CalculatorTest, AddsTwoNumbers) { EXPECT_EQ(Add(2, 3), 5); }
```

One behaviour per test, name states it. `ASSERT_*` for preconditions
whose failure makes later checks meaningless, `EXPECT_*` for multiple
independent checks. Parameterize input tables (`TEST_P` /
`INSTANTIATE_TEST_SUITE_P`) instead of copy-pasting. Death tests
(`EXPECT_DEATH`) sparingly, for contract violations that must abort.

## 3. Fixtures

```cpp
#include <gtest/gtest.h>
#include <memory>
#include <optional>
#include <string>

struct User { std::string name; };
// Pseudocode stub — replace with project types.
class UserStore {
 public:
  explicit UserStore(std::string /*path*/) {}
  void Seed(std::initializer_list<User> /*users*/) {}
  std::optional<User> Find(const std::string& /*name*/) {
    return User{"alice"};
  }
};

class UserStoreTest : public ::testing::Test {
 protected:
  void SetUp() override {
    store = std::make_unique<UserStore>(":memory:");
    store->Seed({{"alice"}, {"bob"}});
  }
  std::unique_ptr<UserStore> store;
};

TEST_F(UserStoreTest, FindsExistingUser) {
  auto user = store->Find("alice");
  ASSERT_TRUE(user.has_value());
  EXPECT_EQ(user->name, "alice");
}
```

Share setup via fixtures only when genuinely common; over-fixtured
tests hide preconditions. Reset any global state in fixtures — or
better, remove the globals.

## 4. Mocks with gmock

```cpp
#include <gmock/gmock.h>
#include <gtest/gtest.h>
#include <string>

class Notifier {
 public:
  virtual ~Notifier() = default;
  virtual void Send(const std::string& message) = 0;
};
class MockNotifier : public Notifier {
 public:
  MOCK_METHOD(void, Send, (const std::string& message), (override));
};
class Service {
 public:
  explicit Service(Notifier& notifier) : notifier_(notifier) {}
  void Publish(const std::string& message) { notifier_.Send(message); }
 private:
  Notifier& notifier_;
};

TEST(ServiceTest, SendsNotifications) {
  MockNotifier notifier;
  Service service(notifier);
  EXPECT_CALL(notifier, Send("hello")).Times(1);
  service.Publish("hello");
}
```

Mock collaborators at boundaries (network, clock, filesystem), not the
class under test or simple value objects. Over-mocking produces tests
that mirror implementation and catch nothing; prefer fakes for
stateful behaviour, `NiceMock` where incidental calls should not fail
the test, strict expectations only on interactions that matter.

## 5. CMake/CTest quickstart and running tests

```cmake
cmake_minimum_required(VERSION 3.20)
project(example LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

include(FetchContent)
set(GTEST_VERSION v1.17.0)  # pinned per project policy, never floating
FetchContent_Declare(googletest
  URL https://github.com/google/googletest/archive/refs/tags/${GTEST_VERSION}.zip)
FetchContent_MakeAvailable(googletest)

add_executable(example_tests tests/calculator_test.cpp src/calculator.cpp)
target_link_libraries(example_tests
  GTest::gtest GTest::gmock GTest::gtest_main)

enable_testing()
include(GoogleTest)
gtest_discover_tests(example_tests)
```

Prefer project-locked versions (FetchContent pinned tag or system
package). Test targets link production libraries, never the reverse.
Build/run: `cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug`,
`cmake --build build -j`, `ctest --test-dir build
--output-on-failure`. Narrow runs: `ctest --test-dir build -R
ClampTest`, `ctest --test-dir build -R "UserStoreTest.*"
--output-on-failure`, or directly `./build/example_tests
--gtest_filter=ClampTest.*` / `--gtest_filter=UserStoreTest.FindsExistingUser`.
Separate unit vs integration via CTest labels or directories so the
fast loop stays fast; `--parallel` only once tests are isolation-safe.

## 6. Debugging failures

Re-run the single failing test with a gtest filter; add scoped logging
(`SCOPED_TRACE`, printed inputs for parameterized cases) around the
failing assertion; re-run with sanitizers; expand to the full suite
once root cause is fixed. Read the first failure, not the cascade.
Decide whether test or code is wrong before changing either — fixing a
correct test to match buggy code is the worst outcome. Crashes:
sanitizer output first, debugger second.

## 7. Coverage: GCC/lcov and Clang/llvm-cov

Target-level flags, not global:

```cmake
option(ENABLE_COVERAGE "Enable coverage flags" OFF)
if(ENABLE_COVERAGE)
  if(CMAKE_CXX_COMPILER_ID MATCHES "GNU")
    target_compile_options(example_tests PRIVATE --coverage)
    target_link_options(example_tests PRIVATE --coverage)
  elseif(CMAKE_CXX_COMPILER_ID MATCHES "Clang")
    target_compile_options(example_tests PRIVATE
      -fprofile-instr-generate -fcoverage-mapping)
    target_link_options(example_tests PRIVATE -fprofile-instr-generate)
  endif()
endif()
```

GCC flow: configure `build-cov` with `-DENABLE_COVERAGE=ON`, build,
`ctest --test-dir build-cov`, `lcov --capture --directory build-cov
--output-file coverage.info`, `lcov --remove coverage.info '/usr/*'
--output-file coverage.info`, `genhtml coverage.info --output-directory
coverage`. Clang flow: configure `build-llvm` with coverage on and
`CMAKE_CXX_COMPILER=clang++`, build,
`LLVM_PROFILE_FILE="build-llvm/default.profraw" ctest --test-dir
build-llvm`, `llvm-profdata merge -sparse …/default.profraw -o
…/default.profdata`, `llvm-cov report build-llvm/example_tests
-instr-profile=build-llvm/default.profdata`. Ensure coverage targets
use consistent flags (not debug-only accidents). Use coverage to find
untested behaviour — error paths, boundaries, changed code; branch
coverage beats line coverage for logic. Gates should ratchet, not
demand instant perfection from legacy code; 100% lines with weak
assertions is theatre.

## 8. Sanitizers

```cmake
option(ENABLE_ASAN "AddressSanitizer" OFF)
option(ENABLE_UBSAN "UndefinedBehaviorSanitizer" OFF)
option(ENABLE_TSAN "ThreadSanitizer" OFF)
if(ENABLE_ASAN)
  add_compile_options(-fsanitize=address -fno-omit-frame-pointer)
  add_link_options(-fsanitize=address)
endif()
if(ENABLE_UBSAN)
  add_compile_options(-fsanitize=undefined -fno-omit-frame-pointer)
  add_link_options(-fsanitize=undefined)
endif()
if(ENABLE_TSAN)
  add_compile_options(-fsanitize=thread)
  add_link_options(-fsanitize=thread)
endif()
```

Run ASan+UBSan together in CI (use-after-free, overflows, signed
overflow, invalid casts), TSan separately for concurrent code (data
races assertions never catch), MSan where feasible for uninitialized
reads (needs instrumented dependencies; note if skipped). A suite
green without sanitizers proves less than it appears. Report
pre-existing sanitizer findings; never silently suppress.

## 9. Flaky-test guardrails and pitfalls

Never `sleep` for synchronization — condition variables or latches
with bounded waits. Unique temp directories per test, always cleaned.
No real time, network, or filesystem dependence in unit tests; inject
clocks/seeds; deterministic seeds for randomized inputs. Reproduce
flakes with `ctest --repeat until-fail:20`, `--gtest_shuffle`, and
parallel runs; usual causes are shared mutable state, timing
dependence, unseeded randomness, order dependence, data races (TSan
it). Quarantine only temporarily, tracked, with an owner. Pitfalls:
fixed temp paths; wall-clock reliance; hidden global state;
over-mocking; missing sanitizer runs; brittle string matching on
non-critical logs; `FRIEND_TEST` sprawl instead of fixing interfaces;
one giant test binary where a crash hides all other results.

## 10. Fuzzing, property tests, alternatives

Only where the project already supports them: libFuzzer for pure
functions with minimal I/O (parsers, untrusted input) — harness shape
`extern "C" int LLVMFuzzerTestOneInput(const uint8_t* data, size_t
size)` constructing a string and calling the parser, seeded with valid
samples, run briefly in CI and longer offline. RapidCheck-style
property tests validate invariants (round-trip encode/decode,
idempotence) that example tests undersample. Alternatives to
GoogleTest where a project already uses them: Catch2 (expressive
matchers) and doctest (lightweight, minimal compile overhead) — match
the project's existing framework rather than introducing a second.
