# React Native / Expo Playbook — detail expansion

Companion to the main skill. Assumptions: managed Expo workflow (Expo
Router, EAS, `expo-*` modules) on the New Architecture (default in recent
SDKs, mandatory from SDK 55+). No browser DOM: no `<div>`, no URL bar, no
web data-fetching defaults — web patterns (URL-as-state, SWR-for-browser)
do not transfer. Libraries named (NativeWind, Zustand/Jotai, TanStack
Query, Zod, React Hook Form) are established options illustrating patterns;
equivalents are fine, second copies beside an existing choice are not.
First orient: `app.json`/`app.config.*`, SDK version, router in use,
installed styling/data libraries — match them.

## 1. Project structure (Expo Router)

File-based routing under `app/`; route files stay thin — read and validate
params, delegate to a screen component in `components/` or `features/`.

```text
app/
  _layout.tsx            root stack
  (tabs)/
    _layout.tsx          tab navigator
    index.tsx            Home
  user/[id].tsx          dynamic route
components/
features/
  user/UserProfile.tsx
```

## 2. Navigation: validate route params

Deep links and dynamic routes deliver untrusted strings; validate with Zod
(or a hand guard) before use, and render a recoverable state on failure:

```tsx
const Params = z.object({ id: z.string().uuid() });
export default function UserRoute() {
  const parsed = Params.safeParse(useLocalSearchParams());
  if (!parsed.success) { router.replace("/not-found"); return null; }
  return <UserProfile userId={parsed.data.id} />;
}
```

Never crash on a bogus deep link; test one deliberately. Params are strings
(or string arrays) — coerce numbers/booleans explicitly in the schema.

## 3. State separation

| Concern | Home |
|---|---|
| Server state (remote data) | Server-cache library (TanStack Query, SWR) |
| Client/UI state | Lightweight store (Zustand, Jotai) or Context |
| Route/navigation state | Expo Router params |
| Form state | Form library (React Hook Form) + schema validation |
| Secrets/tokens | `expo-secure-store` |
| Non-secret persistence | AsyncStorage / MMKV |

Prefer local `useState` until sharing is genuine. Copying server data into
a client store creates two truths that drift; derive from the cache instead.

## 4. Data fetching: cache library + Zod

No fetch-in-`useEffect`. Validate at the boundary, infer types from the
schema, handle loading/error/empty explicitly (offline is a fifth state):

```tsx
const User = z.object({ id: z.string(), email: z.string().email() });
type User = z.infer<typeof User>;

export function useUser(id: string) {
  return useQuery({
    queryKey: ["user", id],                       // keyed by every input
    queryFn: async (): Promise<User> => User.parse(await api.getUser(id)),
  });
}
export function useUpdateEmail(id: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (email: string) => api.updateEmail(id, email),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["user", id] }),
  });
}
```

Mobile builds lag backend changes, so response validation is what turns a
silent shape change into a handled error state. Optimistic updates need a
rollback path. Validate every external input the same way: API responses,
route params, push-notification payloads.

## 5. Lists: virtualise

Never map a big array inside `ScrollView` (no virtualisation, jank, memory).
`FlatList` with stable `keyExtractor` from ids, memoised `renderItem`
(`useCallback`), `initialNumToRender={10}`, `windowSize={5}` as starting
points; `getItemLayout` when row height is fixed; pull-to-refresh via
`onRefresh`/`refreshing`. `FlashList` (Shopify) for large or heterogeneous
lists. Memoised row components with stable props; inline object/array props
and inline `renderItem` defeat memoisation. Images reserve aspect ratio so
rows do not jump. Verify scrolling on a mid-range Android device/emulator:
no blank rows, no jank spikes.

## 6. Styling: one system

`StyleSheet.create()` (framework-native) or a utility-class library
(NativeWind: `<View className="p-4 rounded-2xl bg-white">`). Choose one,
stay consistent, never build style objects inline in JSX on hot paths —
module-scope styles or class names only. Respect safe areas, Dynamic Type
(font scaling must not break layouts), and dark mode from the start.

## 7. Native APIs in hooks, with cleanup

Expo SDK calls and subscriptions live in `use*` hooks, never in JSX; always
clean up and ignore stale results after unmount. Model permission as state,
not just data:

```tsx
type LocationState =
  | { status: "loading" }
  | { status: "denied" }
  | { status: "granted"; coords: Location.LocationObjectCoords };

export function useCurrentLocation() {
  const [state, setState] = useState<LocationState>({ status: "loading" });
  useEffect(() => {
    let active = true;
    (async () => {
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (status !== "granted") { if (active) setState({ status: "denied" }); return; }
      const pos = await Location.getCurrentPositionAsync({});
      if (active) setState({ status: "granted", coords: pos.coords });
    })();
    return () => { active = false; };
  }, []);
  return state;
}
```

Denied permission is UI with a next action (open settings, continue without
the feature), never a silent failure or a spinner forever. Same shape for
camera, notifications, sensors. Animation via `react-native-reanimated`
(UI thread); keep heavy work off the JS thread. Confirm New Architecture
compatibility for every native dependency before release.

## 8. Secure storage and bundle secrets

Tokens in `expo-secure-store` (Keychain/Keystore):
`setItemAsync("auth_token", token)` / `getItemAsync("auth_token")`. Never
AsyncStorage for tokens (unencrypted), never tokens in logs/analytics.
Never ship a real secret in the bundle (a privileged API key in JS is public
the moment the app ships): privileged calls go through your backend; ship
only public keys protected by backend rules, and never trust the client for
authorisation. Kill-and-relaunch must restore the session from secure
storage.

## 9. Full screen worked shape (route → query → list → states)

Orders tab: Zod order schema (`id`, `total`, `status`), `useOrders()` query
keyed `["orders"]` parsing the array response; memoised `OrderRow`;
`renderItem` via `useCallback`; explicit branches — loading, error with
`accessibilityRole="alert"`, empty ("No orders yet."), success `FlatList`
with refresh wired to `refetch`/`isRefetching`. Every screen owes all four
states; force each once in testing.

## 10. Form worked shape (React Hook Form + Zod)

Schema `z.object({ email: z.string().email("Invalid email") })`, inferred
form type, `useForm` with `zodResolver` and `defaultValues`; fields via
`Controller` wiring `value`/`onChangeText`/`onBlur` to `TextInput` with
`autoCapitalize="none"`, `keyboardType="email-address"`,
`accessibilityLabel`; error text with `accessibilityRole="alert"`; submit
via `handleSubmit(onSubmit)`. Keyboard must not cover inputs:
`KeyboardAvoidingView` with platform-correct behaviour, tested on the
smaller platform. Preserve input on failed submit.

## 11. Anti-patterns

- Large array mapped in `ScrollView` → FlatList/FlashList.
- Server data copied into a client store via `useEffect` → query cache owns
  it; derive.
- Tokens in AsyncStorage → secure store.
- Trusting deep-link params → validate before use.
- Inline style objects recreated per render on hot paths → StyleSheet/class.
- Real secret in the bundle → backend-mediated calls, public keys only.
- Spinner-only screens with no error/empty fallback.
- Assuming iOS behaviour on Android (back button, permissions, pickers) and
  vice versa; derived data stored in state and synced by effects.

## 12. Best practices checklist

Thin route files; logic in screens and `use*` hooks. Validate all external
input with Zod. Query library owns server state; client stores stay small.
Loading/error/empty always rendered. Virtualised lists, memoised
`renderItem`, stable `keyExtractor`. Reanimated for animation; JS thread
kept light. Secure store for tokens; client never trusted for authz. Safe
areas, Dynamic Type, accessibility roles/labels from the start. New
Architecture compatibility confirmed per native dependency.

## 13. Testing notes

Jest + React Native Testing Library for components/hooks (query by
accessibility label/role), Maestro/Detox for end-to-end flows on device.
Force loading/empty/error/offline states; deep-link with a bogus id;
scroll a long list on mid-range Android; kill/relaunch session restore; no
token in logs. Typecheck and lint pass before any of it counts.

## 14. Verification gate

- [ ] Router/styling/data libraries match the project; no duplicates added.
- [ ] Params validated; bogus deep link shows recoverable state.
- [ ] Server/client/route/form/secret state each in its proper home.
- [ ] Responses Zod-validated; mutations invalidate; optimistic rollback.
- [ ] All screen states rendered and forced once; offline considered.
- [ ] Lists virtualised, rows memoised, keys stable, scroll verified.
- [ ] Native hooks clean up; permission-denied is actionable UI.
- [ ] Tokens only in secure store; no bundle secrets; session restores.
- [ ] Safe areas, Dynamic Type, a11y labels/roles; both platforms checked.
