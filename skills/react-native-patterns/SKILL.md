---
name: react-native-patterns
description: Build and review React Native / Expo apps — Expo Router screens, typed route params, separation of server, client, form and navigation state, validated data fetching, virtualized lists, one styling system, native API cleanup, and secure token storage. Use for any Expo or React Native screen, component, navigation, or data-layer work.
---

# React Native / Expo Patterns

## First, orient in the project
Check `app.json`/`app.config.*`, the Expo SDK version, whether routing is Expo Router or React Navigation, and which styling/data libraries are already installed. Match those choices; do not introduce a second router, styling system, or cache library beside the existing one.

## Where state lives (decide before writing code)
| Kind | Home | Example |
|---|---|---|
| Server data | Query cache (e.g. TanStack Query) | profile, feed, orders |
| Shareable / deep-linkable | Route params | `?tab=reviews`, selected id |
| Form draft | Form library state | checkout fields |
| Ephemeral UI | Local `useState` | sheet open, pressed |
| Cross-screen client | Small store (Zustand/Context) | theme, cart draft |
Copying server data into a client store creates two truths that drift. Derive instead.

## Workflow for a new screen
1. Add the route file; parse and validate params at the boundary (Zod or a hand-written guard) — params arrive as strings and may be missing or hostile via deep link. Render a recoverable "not found / go back" state for invalid params, never crash.
2. Fetch through a query hook keyed by every input (`['order', id]`); validate the response shape before trusting it, since mobile builds lag backend changes.
3. Design all four states explicitly: loading (skeleton matching layout), empty (with a next action), error (retry that refetches), and success. Offline is a fifth state for anything users open on the move.
4. Lists: use a virtualized list (`FlatList`/`FlashList`) for anything unbounded; stable `keyExtractor` from ids, memoized row components, `getItemLayout` when row height is fixed. Never `map` a large array inside `ScrollView`.
5. Native APIs (location, camera, sensors, notifications): wrap in a hook that requests permission, subscribes, and cleans up on unmount; handle the denied-permission path as UI, not a silent failure.
6. Tokens and secrets go in secure storage (`expo-secure-store` / Keychain / Keystore), never `AsyncStorage`, never in logs or analytics events.

## Example shape
```tsx
const params = useLocalSearchParams();
const id = OrderIdSchema.safeParse(params.id);
if (!id.success) return <InvalidLink />;
const order = useQuery({ queryKey: ['order', id.data],
  queryFn: () => fetchOrder(id.data) }); // fetchOrder validates with Zod
if (order.isPending) return <OrderSkeleton />;
if (order.isError) return <Retry onPress={() => order.refetch()} />;
return <OrderView order={order.data} />;
```

## Pitfalls
- Inline object/array props and inline `renderItem` defeat row memoization; hoist or `useCallback`.
- Keyboard covering inputs: use `KeyboardAvoidingView` with platform-correct behavior and test on the smaller platform.
- Images without fixed dimensions cause layout jump; reserve aspect ratio.
- Assuming iOS behavior on Android (back button, permissions, date pickers) and vice versa.
- Storing derived data in state and syncing with effects — compute during render.

## Verification gate
- Typecheck and lint pass; the screen renders in loading, empty, error, and success states (force each once).
- Deep link with a bogus id shows the recoverable state.
- Scroll a long list on a mid-range Android device/emulator; no blank rows or jank spikes.
- Kill and relaunch: session restores from secure storage; no token appears in logs.
