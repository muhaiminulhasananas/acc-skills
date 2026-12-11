# Kotlin / Android Security Checklist

Load this file when the scope includes a Kotlin/Android app — for the user, that is
ExampleApp. Each item names what to look for and the concrete fix.

## 1. Secrets in the app

- **Look for:** API keys, tokens, passwords, or private keys hardcoded in
  `*.kt`, `*.xml`, `local.properties`, or `BuildConfig` fields shipped in the
  APK. A secret inside a shipped APK is public — anyone can decompile it.
- **Fix:** keep secrets out of the app entirely; call a backend that holds
  them, or use the Android Keystore for device-local keys. Never commit a
  real secret to the repo.

## 2. Firestore rules — the ExampleApp critical surface

- **Look for:** `allow read/write: if request.auth != null;` on a user
  collection, or any rule that does not compare `request.auth.uid` to the
  document owner. Read the `firestore.rules` file itself, not the app code's
  assumptions about it.
- **Fix:** owner-only rules, e.g.
  `allow read, write: if request.auth.uid == userId;` — and a rules test
  proving a second user is denied. Publish the rules; an unpublished rule
  change protects nothing.
- **Check:** partner-approval writes must be writable only through the
  approval flow, never directly by the restrained user.

## 3. PIN and partner approval

- **Look for:** the PIN stored in plaintext (SharedPreferences, Firestore,
  a file), the PIN readable by the user the PIN is meant to restrain, or an
  approval endpoint with no rate limiting.
- **Fix:** the PIN is set by the partner through the approval form, never
  known to the user, never stored in plaintext on his device; store only a
  salted hash server-side (or in Firestore with owner-only rules). Rate-limit
  PIN attempts; lock out after repeated failures.
- **Check:** turning blocking OFF must require partner-email approval — the
  PIN alone must never be able to do it. The partner email is locked once
  saved.

## 4. Blocker: Device Admin, Accessibility, local VPN/DNS

- **Look for:** a blocker that can be switched off from inside the app
  without partner approval; an Accessibility service that accepts commands
  from any caller; a local VPN/DNS filter that blocks banking apps.
- **Fix:** Simple Mode (Accessibility-only blocking) is the default; Strict
  Mode (local VPN/DNS) is optional. Pre-configure a per-app bypass for
  Bangladeshi banking and payment apps (bKash, Nagad, bank apps) — they stop
  working behind a VPN. Device Admin, once active, must only be removable
  through the partner-approved flow.

## 5. Exported components and intents

- **Look for:** activities, services, or receivers with
  `android:exported="true"` that accept intents carrying sensitive actions
  (toggle blocker, change partner, read state) without checking the caller.
- **Fix:** export only what another app genuinely needs; protect sensitive
  components with a custom permission or `exported="false"`.

## 6. Network and storage

- **Look for:** `android:usesCleartextTraffic="true"`, HTTP URLs, WebViews
  with `setJavaScriptEnabled(true)` plus `addJavascriptInterface`, sensitive
  data in `SharedPreferences` without encryption, logs (`Log.d`) printing
  tokens, emails, or PINs.
- **Fix:** HTTPS only; no JavaScript interface on a WebView that loads
  untrusted content; `EncryptedSharedPreferences` for sensitive local data;
  never log secrets — strip them before the log call.

## 7. Dependencies and build

- **Look for:** outdated dependencies with known advisories (`./gradlew
  dependencies`, Play Console warnings), `minSdk` far below what the code
  assumes, debug signing config shipped in a release build.
- **Fix:** update the flagged dependency, or record an accepted risk with
  the reason; release builds use the release signing config only.
