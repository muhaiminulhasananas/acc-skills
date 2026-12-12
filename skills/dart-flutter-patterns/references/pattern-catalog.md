# Dart/Flutter Pattern Catalog

Depth reference with worked code: null safety, immutable state, async
composition, widget architecture, BLoC/Cubit, Riverpod, GoRouter, Dio, error
handling, testing. Match the project's existing stack where it has one; these
patterns fill gaps and review code — they do not justify rewrites. Library-
agnostic where possible, explicit about the common ecosystem packages.

## 1. Null safety fundamentals

Avoid the bang operator; it converts a compile-time question into a runtime
crash. Prefer fallbacks, pattern matching, or early-return promotion:

```dart
final name = user?.name ?? 'Unknown';                    // fallback
final display = switch (user) {                          // Dart 3 patterns
  User(:final name, :final email) => '$name <$email>',
  null => 'Guest',
};
String getUserName(User? user) {
  if (user == null) return 'Unknown';
  return user.name; // promoted non-null after the guard
}
```

`late` is the same escape hatch in a trench coat: `late String userId;`
defers the null error to first access. Prefer an honest `String?`. Reserve
`late final` for initialize-before-use lifecycles, e.g. an
`AnimationController` assigned in `initState` before any interaction.
Model absence explicitly: nullable where absence is real, `required` named
parameters where it is not.

## 2. Immutable state: sealed classes and Freezed

Sealed hierarchies make impossible states unrepresentable and switches
exhaustive — the compiler, not a reviewer, catches the missing branch:

```dart
sealed class UserState {}
final class UserInitial extends UserState {}
final class UserLoading extends UserState {}
final class UserLoaded extends UserState {
  const UserLoaded(this.user);
  final User user;
}
final class UserError extends UserState {
  const UserError(this.message);
  final String message;
}
Widget buildFrom(UserState state) => switch (state) {
  UserInitial() => const SizedBox.shrink(),
  UserLoading() => const CircularProgressIndicator(),
  UserLoaded(:final user) => UserCard(user: user),
  UserError(:final message) => ErrorText(message),
};
```

The same shape generalises: `sealed class AsyncState<T>` with Loading /
Success(data) / Failure(error) variants. For data classes, Freezed removes
copyWith/equality/JSON boilerplate:

```dart
import 'package:freezed_annotation/freezed_annotation.dart';
part 'user.freezed.dart';
part 'user.g.dart';

@freezed
class User with _$User {
  const factory User({
    required String id,
    required String name,
    required String email,
    @Default(false) bool isAdmin,
  }) = _User;
  factory User.fromJson(Map<String, dynamic> json) => _$UserFromJson(json);
}
final updated = user.copyWith(name: 'Alice Smith'); // new instance, original intact
```

Remember code generation is part of the workflow: changing a model means
re-running build_runner, and generated files belong in version control or CI
regeneration — pick one convention per project.

## 3. Async composition

Run independent futures concurrently; sequential `await`s on independent work
are a latency bug. Dart 3 records + `.wait` destructure cleanly:

```dart
Future<DashboardData> loadDashboard(UserRepository users, OrderRepository orders) async {
  final (userList, orderList) = await (users.getAll(), orders.getRecent()).wait;
  return DashboardData(users: userList, orders: orderList);
}
```

Repositories expose reactive streams for live data
(`watchCartItems()` mapping DB rows to domain objects); widgets consume
declaratively via `StreamBuilder`, switching on the snapshot: waiting →
spinner, error → error view, data → list. No manual subscriptions in widgets.

**BuildContext after await** is the classic crash: always re-check `mounted`
after every `await` in a `StatefulWidget` before touching `context` or
`setState`, including in `catch` and `finally` (guard the `finally` setState
with `if (mounted)`).

## 4. Widget architecture

Extract widget **classes**, not builder methods: a `_buildHeader()` method
defeats const construction and element reuse; a `_PageHeader extends
StatelessWidget` with a const constructor enables both. Propagate `const` as
far as it goes — a const subtree stops rebuild propagation entirely, so
`const Padding(padding: EdgeInsets.all(16), child: Icon(Icons.home))` is free
performance. Scope rebuilds: don't `ref.watch` at page level and rebuild
header/footer on every counter tick; isolate the watching leaf widget
(`_CounterDisplay extends ConsumerWidget`) inside a const scaffold. Decision
rule: the widget that watches is the smallest widget that needs the value.

## 5. State management: BLoC/Cubit

Cubit for simple/synchronous-ish state, full BLoC when events need
transformation (debounce, restartable). Emit sealed states; never mutate.

```dart
class AuthCubit extends Cubit<AuthState> {
  AuthCubit(this._authService) : super(const AuthState.initial());
  final AuthService _authService;

  Future<void> login(String email, String password) async {
    emit(const AuthState.loading());
    try {
      emit(AuthState.authenticated(await _authService.login(email, password)));
    } on AuthException catch (e) {
      emit(AuthState.error(e.message));
    }
  }
  void logout() { _authService.logout(); emit(const AuthState.initial()); }
}
// Widget: BlocBuilder switching exhaustively over AuthInitial / AuthLoading /
// AuthAuthenticated(:final user) / AuthError(:final message).
```

Guard `emit` after `close()` in long async paths (check `isClosed`), and keep
business logic in the cubit/service, not in builder callbacks.

## 6. State management: Riverpod

Code-generated providers: `@riverpod Future<List<Product>> products(Ref ref)`
for async data (auto-dispose by default), notifier classes for mutations,
derived providers as selectors:

```dart
@riverpod
class CartNotifier extends _$CartNotifier {
  @override
  List<CartItem> build() => [];
  void add(Product product) {
    final existing = state.where((i) => i.productId == product.id).firstOrNull;
    state = existing != null
        ? [for (final item in state)
             if (item.productId == product.id)
               item.copyWith(quantity: item.quantity + 1) else item]
        : [...state, CartItem(productId: product.id, quantity: 1)];
  }
  void remove(String productId) =>
      state = state.where((i) => i.productId != productId).toList();
  void clear() => state = [];
}
@riverpod
int cartCount(Ref ref) => ref.watch(cartNotifierProvider).length;
@riverpod
double cartTotal(Ref ref) {
  final cart = ref.watch(cartNotifierProvider);
  final products = ref.watch(productsProvider).valueOrNull ?? [];
  return cart.fold(0.0, (total, item) {
    // firstWhereOrNull (collection pkg): missing product contributes 0,
    // never throws StateError into a build method.
    final product = products.firstWhereOrNull((p) => p.id == item.productId);
    return total + (product?.price ?? 0) * item.quantity;
  });
}
```

Always assign a new list instance; mutating `state` in place notifies nobody.
Provider (the older package) remains fine in existing codebases — the same
immutable-state and scoped-rebuild rules apply; don't mix two state systems
in one feature.

**Choosing**: BLoC where event traceability/audit matters or the team knows
it; Riverpod where compile-safe DI + derived state shine; Provider for small
apps/legacy. One coherent approach per app beats best-of-both.

## 7. Navigation: GoRouter with auth guards

Reactive redirect: `refreshListenable` re-evaluates `redirect` whenever auth
state changes, so login/logout reroutes without manual navigation calls:

```dart
final router = GoRouter(
  initialLocation: '/',
  refreshListenable: GoRouterRefreshStream(authCubit.stream),
  redirect: (context, state) {
    final isLoggedIn = context.read<AuthCubit>().state is AuthAuthenticated;
    final isGoingToLogin = state.matchedLocation == '/login';
    if (!isLoggedIn && !isGoingToLogin) return '/login';
    if (isLoggedIn && isGoingToLogin) return '/';
    return null;
  },
  routes: [
    GoRoute(path: '/login', builder: (_, __) => const LoginPage()),
    ShellRoute(
      builder: (context, state, child) => AppShell(child: child),
      routes: [
        GoRoute(path: '/', builder: (_, __) => const HomePage()),
        GoRoute(path: '/products/:id',
            builder: (context, state) =>
                ProductDetailPage(id: state.pathParameters['id']!)),
      ],
    ),
  ],
);
```

Pitfalls: redirect loops (login route itself guarded), losing the intended
destination after login (carry a `from` parameter), deep links arriving while
unauthenticated, and reading auth state that hasn't finished restoring from
storage (add an "unknown/splash" state so users don't flash through /login).

## 8. Networking: Dio with token refresh

Configure once: base URL from `--dart-define` (`String.fromEnvironment`),
connect timeout ~10 s, receive ~30 s, JSON content type. Interceptors attach
the bearer token from secure storage per request, and on 401 attempt one
refresh + retry — guarded by an `_isRetry` flag in request extras so a second
401 fails instead of looping forever. Concurrent 401s should share a single
in-flight refresh future, or the refresh endpoint gets stampeded and tokens
rotate under each other. Repositories/data sources wrap Dio and return domain
models (`User.fromJson(response.data!)` after a null check), so widgets and
cubits never see `DioException` — map it to domain errors at this boundary.
Never log Authorization headers; redact in any logging interceptor.

## 9. Error handling architecture

Capture globally in `main()`: `FlutterError.onError` (present + report fatal
to Crashlytics), `PlatformDispatcher.instance.onError` (report, return true).
Set `ErrorWidget.builder` to a production error widget — the red screen is a
debug artifact, not a user experience. Layering: data layer maps transport
errors to domain errors, state layer turns them into error states, UI renders
error states with recovery actions. An error with no recovery path in the UI
is a dead end; every error view needs retry/back.

## 10. Testing

Fakes over mocks for repositories/services (behavioural, refactor-safe):

```dart
test('GetUserUseCase returns null for missing user', () async {
  expect(await GetUserUseCase(FakeUserRepository())('missing-id'), isNull);
});
blocTest<AuthCubit, AuthState>(
  'emits loading then error on failed login',
  build: () => AuthCubit(FakeAuthService(throwsOn: 'login')),
  act: (cubit) => cubit.login('user@test.com', 'wrong'),
  expect: () => [const AuthState.loading(), isA<AuthError>()],
);
testWidgets('CartBadge shows item count', (tester) async {
  await tester.pumpWidget(ProviderScope(
    overrides: [cartNotifierProvider.overrideWith(() => FakeCartNotifier(count: 3))],
    child: const MaterialApp(home: CartBadge()),
  ));
  expect(find.text('3'), findsOneWidget);
});
```

Cover: sealed-state exhaustiveness (compiler does it), auth redirect both
directions, 401-refresh-once behaviour, offline/timeout error states, and
golden tests for design-critical widgets. `flutter analyze` clean is a merge
gate, not a suggestion.

## 11. Review checklist

No `!` without a proof comment · no `late` escape hatches · states sealed/
immutable, new instances on change · concurrent awaits where independent ·
`mounted` checked after await · widget classes + const + scoped watches · one
state system per feature · auth redirect loop-free with splash state · Dio
timeouts, single-flight refresh, no header logging · global error capture +
production ErrorWidget · fakes-based tests for state, navigation, network
failure.

References: Effective Dart (Design), Flutter performance best practices,
Riverpod and BLoC docs, go_router and freezed on pub.dev; companion skill
flutter-dart-code-review for the full review checklist.
