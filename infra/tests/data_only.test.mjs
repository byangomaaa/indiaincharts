import { test } from "node:test";
import assert from "node:assert/strict";
import { checkDataOnly } from "../scripts/data_only.mjs";

test("human branches always pass", () => {
  assert.deepEqual(checkDataOnly("feature/x", ["site/a.astro", "README.md"]), []);
  assert.deepEqual(checkDataOnly("staging", []), []);
});

test("robot branch changing only data/ passes", () => {
  assert.deepEqual(checkDataOnly("data/2026-12-20-mospi", ["data/gsdp/observations.csv", "data/releases.json"]), []);
});

test("robot branch touching anything else fails, naming the file", () => {
  const p = checkDataOnly("data/x", ["data/a.csv", "site/src/pages/index.astro"]);
  assert.equal(p.length, 1);
  assert.match(p[0], /site\/src\/pages\/index\.astro/);
});

test("look-alike paths are not data", () => {
  assert.equal(checkDataOnly("data/x", ["data-notes.md"]).length, 1);
  assert.equal(checkDataOnly("data/x", ["site/data/x.json"]).length, 1);
  assert.equal(checkDataOnly("data/x", ["./data/../site/x"]).length, 1);
});

test("robot branch with no changed files fails", () => {
  assert.equal(checkDataOnly("data/x", []).length, 1);
});
