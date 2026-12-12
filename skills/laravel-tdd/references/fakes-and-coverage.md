# Fakes, coverage, and running the suite

## HTTP fake: success, failure, retry
```php
public function test_it_handles_successful_payment(): void
{
    Http::fake(['payments.example.com/*' =>
        Http::response(['id' => 'pay_1', 'status' => 'succeeded'], 200)]);
    $this->actingAs(User::factory()->create())
        ->postJson('/api/checkout', ['amount_cents' => 5000])
        ->assertOk();
    Http::assertSentCount(1);
}

public function test_it_handles_gateway_failure(): void
{
    Http::fake(['payments.example.com/*' =>
        Http::response(['error' => 'card_declined'], 402)]);
    $this->actingAs(User::factory()->create())
        ->postJson('/api/checkout', ['amount_cents' => 5000])
        ->assertUnprocessable();
    $this->assertDatabaseMissing('orders', ['status' => 'paid']);
}

public function test_it_retries_on_timeout(): void
{
    Http::fakeSequence('payments.example.com/*')
        ->pushStatus(504)
        ->push(['id' => 'pay_2', 'status' => 'succeeded'], 200);
    // exercise the retrying client; assert eventual success + 2 requests
    Http::assertSentCount(2);
}
```
Also `Http::preventStrayRequests()` in the base TestCase so an unfaked
external call fails the test instead of hitting the network.

## Mail, notification, queue, storage, event fakes
```php
Mail::fake();
$order->sendConfirmation();
Mail::assertSent(OrderConfirmation::class,
    fn ($mail) => $mail->hasTo($order->user->email));

Notification::fake();
$user->notify(new WelcomeUser());
Notification::assertSentTo($user, WelcomeUser::class);

Queue::fake();
$product->markAsShipped();
Queue::assertPushed(ProcessImage::class);
Queue::assertNotPushed(SendInvoice::class);   // error/edge path

Storage::fake('public');
$this->actingAs($user)->post('/avatar', [
    'avatar' => UploadedFile::fake()->image('a.jpg')]);
Storage::disk('public')->assertExists('avatars/' . $user->fresh()->avatar);

Event::fake();
$this->post('/register', [...]);
Event::assertDispatched(UserRegistered::class);
```
Order matters: install the fake **before** the action; asserting after
without faking first tests your mail server, not your code. For queued
mail/notifications, `Queue::fake()` + assert pushed, or run sync in tests
and assert sent — decide per test intent and be consistent.

## Mocking your own services (Mockery)
```php
$payments = Mockery::mock(PaymentService::class);
$payments->shouldReceive('charge')->once()
    ->andThrow(new GatewayTimeout());
$this->app->instance(PaymentService::class, $payments);
```
Mock boundaries you own and cannot fake; do not mock Eloquent models or
the class under test. Close Mockery in `tearDown` (Laravel's TestCase
integration handles this when using the framework traits).

## Coverage and CI
```bash
php artisan test                              # whole suite
php artisan test --filter=test_it_stores_a_new_product
php artisan test tests/Feature/ProductTest.php
php artisan test --parallel                   # needs per-process DBs
vendor/bin/phpunit --coverage-clover=coverage.xml   # CI threshold input
vendor/bin/pest --coverage --min=80
XDEBUG_MODE=coverage php artisan test --coverage
```
PCOV is faster than Xdebug for coverage-only runs. In CI: run migrations
against the production DB engine, cache Composer dependencies, fail on
coverage regression for changed packages rather than a brittle global
number alone. Coverage goals by layer are in the main skill; treat a drop
in policy/form-request coverage as a review blocker — those layers are
where authorization and validation bugs hide.

## Time, randomness, and determinism
`$this->travel(2)->days()` / `travelTo(now()->startOfDay())` for
expiry/scheduling logic; `Str::createUuidsUsing` or factory sequences for
deterministic ids where assertions need them; seed Faker in factories
only if a test truly depends on generated values (it usually should not).
Flaky-test rule: a test that fails intermittently is quarantined with an
owner the day it flakes — never re-run-until-green in CI as policy.

## Extra checks worth adding
- N+1 guard: assert query count on list endpoints (`DB::enableQueryLog`
  or a package) for hot paths.
- Mass-assignment: posting `is_admin=1` does not elevate the user.
- Rate limiting: login endpoint throttles after N attempts (429).
- File validation: oversized/wrong-type uploads rejected; stored name is
  hashed (`hashName()`), original name never trusted as a path.
