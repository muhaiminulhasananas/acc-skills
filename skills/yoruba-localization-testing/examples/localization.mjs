// Minimal yo/en message handling demonstrating the invariants under test.
// Adapt to your i18n library; keep the normalization + fallback behavior.

export const catalogs = {
  en: {
    greeting: "Welcome, {name}",
    items: "{count} items",
    checkout: "Checkout",
  },
  yo: {
    greeting: "Káàbọ̀, {name}", // tone marks must survive intact
    items: "Ohun {count}",
    // checkout intentionally missing -> must fall back to English, not a raw key
  },
};

export const normalize = (s) => s.normalize("NFC");

export function translate(locale, key, values = {}) {
  const template = catalogs[locale]?.[key] ?? catalogs.en[key];
  if (template === undefined) return key; // last resort; tests should catch this
  return normalize(template.replace(/\{(\w+)\}/g, (_, name) =>
    name in values ? String(values[name]) : `{${name}}`));
}

export function placeholders(template) {
  return [...template.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort();
}
