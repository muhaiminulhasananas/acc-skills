# Worked Laravel tests (original examples)

## Factories with states
```php
class ProductFactory extends Factory
{
    public function definition(): array
    {
        return [
            'name' => fake()->words(3, true),
            'sku' => fake()->unique()->bothify('SKU-####'),
            'price_cents' => fake()->numberBetween(500, 50000),
            'stock' => fake()->numberBetween(0, 100),
            'user_id' => User::factory(),
        ];
    }

    public function outOfStock(): static
    {
        return $this->state(fn () => ['stock' => 0]);
    }
}
```
User factory similarly: `unverified()` state sets `email_verified_at` null;
`admin()` sets the role flag. Tests then read as intent:
`Product::factory()->outOfStock()->create()`.

## Model tests
```php
public function test_it_hides_sensitive_attributes(): void
{
    $user = User::factory()->create();
    $this->assertArrayNotHasKey('password', $user->toArray());
    $this->assertArrayNotHasKey('remember_token', $user->toArray());
}

public function test_active_scope_filters_correctly(): void
{
    Product::factory()->create(['stock' => 5]);
    Product::factory()->outOfStock()->create();
    $this->assertCount(1, Product::active()->get());
}

public function test_it_belongs_to_a_user(): void
{
    $product = Product::factory()->create();
    $this->assertInstanceOf(User::class, $product->user);
}
```

## Feature and JSON API tests
```php
public function test_guests_are_redirected_to_login(): void
{
    $this->get('/products/create')->assertRedirect('/login');
}

public function test_it_stores_a_new_product(): void
{
    $user = User::factory()->create();
    $this->actingAs($user)
        ->post('/products', ['name' => 'Widget', 'price_cents' => 1999])
        ->assertRedirect();
    $this->assertDatabaseHas('products', ['name' => 'Widget',
                                          'user_id' => $user->id]);
}

public function test_it_validates_required_fields(): void
{
    $this->actingAs(User::factory()->create())
        ->post('/products', [])
        ->assertSessionHasErrors(['name', 'price_cents']);
}

public function test_users_cannot_modify_others_products(): void
{
    $product = Product::factory()->create();
    $this->actingAs(User::factory()->create())
        ->put("/products/{$product->id}", ['name' => 'Hijacked'])
        ->assertForbidden();
    $this->assertDatabaseHas('products',
        ['id' => $product->id, 'name' => $product->name]);
}

public function test_it_lists_paginated_products(): void
{
    Product::factory()->count(30)->create();
    $this->getJson('/api/products')
        ->assertOk()
        ->assertJsonStructure(['data' => [['id', 'name']],
                               'meta' => ['current_page', 'total']])
        ->assertJsonCount(15, 'data');
}
```

## Sanctum auth tests
```php
public function test_users_can_register_and_receive_token(): void
{
    $this->postJson('/api/register', [
        'name' => 'Ada', 'email' => 'ada@example.com',
        'password' => 'secret-password',
        'password_confirmation' => 'secret-password',
    ])->assertCreated()->assertJsonStructure(['token']);
    $this->assertDatabaseHas('users', ['email' => 'ada@example.com']);
}

public function test_users_cannot_login_with_wrong_password(): void
{
    User::factory()->create(['email' => 'ada@example.com']);
    $this->postJson('/api/login', ['email' => 'ada@example.com',
                                   'password' => 'wrong'])
        ->assertUnprocessable();
}

public function test_bearer_token_authenticates_requests(): void
{
    $user = User::factory()->create();
    $token = $user->createToken('test')->plainTextToken;
    $this->withToken($token)->getJson('/api/me')
        ->assertOk()->assertJsonFragment(['id' => $user->id]);
    $this->getJson('/api/me')->assertUnauthorized();
}
```

## Authorization and command tests
```php
public function test_gate_before_grants_super_admin_full_access(): void
{
    $admin = User::factory()->superAdmin()->create();
    $post = Post::factory()->create();
    $this->actingAs($admin)
        ->put("/posts/{$post->id}", ['title' => 'Edited'])
        ->assertRedirect();
}

public function test_it_sends_newsletters(): void
{
    Mail::fake();
    User::factory()->count(3)->subscribed()->create();
    $this->artisan('newsletter:send')
        ->expectsOutputToContain('Sent to 3 subscribers')
        ->assertExitCode(0);
    Mail::assertSentCount(3);
}

public function test_it_handles_no_subscribers(): void
{
    Mail::fake();
    $this->artisan('newsletter:send')->assertExitCode(0);
    Mail::assertNothingSent();
}
```

## Pest equivalent
```php
it('stores a product for the owner', function () {
    $user = User::factory()->create();
    $this->actingAs($user)
        ->post('/products', ['name' => 'Widget', 'price_cents' => 1999])
        ->assertRedirect();
    expect(Product::where('name', 'Widget')->exists())->toBeTrue();
});

it('rejects invalid prices', function ($price) {
    $this->actingAs(User::factory()->create())
        ->post('/products', ['name' => 'W', 'price_cents' => $price])
        ->assertSessionHasErrors('price_cents');
})->with([0, -100, 'free', null]);
```
