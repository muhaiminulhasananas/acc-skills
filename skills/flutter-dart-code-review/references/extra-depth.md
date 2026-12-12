# Extra depth: review examples and judgement calls

## Worked findings at each severity
**Critical** — `lib/auth/token_store.dart`: refresh token in
`SharedPreferences` plaintext. Any device backup/debug access exposes it.
Fix: secure storage (Keychain/encrypted preferences), migrate existing
tokens, force re-login on upgrade.
**High** — `lib/features/feed/feed_page.dart`: `setState` after `await`
without `mounted` check; navigating away mid-load crashes. Fix: guard
with `if (!mounted) return;` or move state to the manager with disposal.
**High** — subscription created in `build()` via `.listen()` with no
cancellation: every rebuild adds a listener, events multiply. Fix:
framework consumer widget or subscribe in `initState`, cancel in `dispose`.
**Medium** — list item widget rebuilds whole row on any cart change:
selector on the item's quantity, const subtrees for static parts.
**Medium** — `catch (e) { showError(e.toString()) }`: raw exception text
to users, no logging. Fix: map to friendly localised message, report with
stack trace.
**Low** — hardcoded `Colors.grey` and font sizes: theme tokens.

## Judgement calls reviewers get wrong
- **setState is not a smell** for ephemeral, local, single-widget state
  (expanded tile, checkbox, animation). Demanding a state manager there
  adds architecture without benefit. Flag setState when state is shared,
  business-critical, or lifted to root for leaf changes.
- **Const everywhere vs readability**: const constructors are free
  performance; contorting code to make a large literal const is not.
  Prefer the lint (`prefer_const_constructors`) to manual hunting.
- **Keys**: missing keys matter when list items hold state and reorder;
  static lists without state do not need keys. `UniqueKey` in build is
  always wrong; `ValueKey(id)` on stateful rows is usually right.
- **Generated code**: review the source annotations/models, not generated
  output; check generated files are regenerated in the PR when inputs
  changed, and never hand-edited.
- **Package additions**: a new dependency for a 20-line utility is a
  finding; a well-maintained package replacing 500 lines of hand-rolled
  crypto/date logic is good engineering. Judge by maintenance, licence,
  platform support, and transitive weight — not by count alone.
- **Platform channels / native code** in a Flutter PR: check threading
  (main vs background), error mapping to Dart exceptions, and disposal of
  event-channel subscriptions on both sides.

## Performance review with evidence
Ask for: profile-mode trace or DevTools timeline for jank claims, rebuild
counts for memoisation demands, image decode sizes for memory claims,
app-size diff for dependency additions. Frame budget is ~16ms at 60Hz
(~8ms at 120Hz): build/layout/paint overruns show as dropped frames in
the performance overlay. Shader compilation jank on first animation is a
known Flutter behaviour — warm-up/Impeller context matters before blaming
widget code. Review hot paths (scrolling lists, animations, typing)
harder than settings screens.

## Accessibility review in practice
Run the app with TalkBack/VoiceOver through the changed flow: focus order
logical, labels meaningful ("Delete item" not "button"), state announced
(selected/disabled), no traps. Check text scaling at 200%: overflow,
clipped labels, tap targets still ≥48×48. Colour-only status (red/green
dot) needs icon/text redundancy. These are merge-blocking for user-facing
flows in most teams — state the standard in the review, not personal taste.

## Review output format
Summary line (approve / request changes + why), critical/high findings
with file:line, evidence, fix; medium findings; low batch; what was
checked and clean; test/analyze evidence. Separate blocking from
non-blocking explicitly so authors can merge safely after fixes.
