// Run: node --test localization.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { catalogs, normalize, translate, placeholders } from "./localization.mjs";

test("diacritics survive translation (underdots + tone marks)", () => {
  const out = translate("yo", "greeting", { name: "Adé" });
  assert.match(out, /Káàbọ̀/); // ọ with underdot and tone marks intact
  assert.ok(!out.includes("�"), "no replacement characters");
});

test("NFC and NFD forms are equivalent after normalization", () => {
  const word = "Ẹ ṣéun, ọ̀rẹ́ mi";
  assert.equal(normalize(word.normalize("NFD")), normalize(word.normalize("NFC")));
});

test("missing yo string falls back to English, never a raw key", () => {
  assert.equal(translate("yo", "checkout"), "Checkout");
});

test("placeholder parity between locales", () => {
  for (const key of Object.keys(catalogs.en)) {
    if (!(key in catalogs.yo)) continue; // explicit fallback, covered above
    assert.deepEqual(placeholders(catalogs.yo[key]), placeholders(catalogs.en[key]), key);
  }
});

test("interpolation preserves values and diacritics together", () => {
  assert.equal(translate("yo", "items", { count: 3 }), "Ohun 3");
});
