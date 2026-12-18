// site/prototype/tests/calc.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const C = require("../options/calc.js");
const cases = JSON.parse(readFileSync(new URL("./cpi_cases.json", import.meta.url)));
const s = C.fromMonths(cases.series);

test("same results as the Python model", () => {
  for (const c of cases.ok) {
    const r = C.convert(s, c.amount, c.from, c.to);
    assert.equal(r.value, c.value, JSON.stringify(c));
    if ("annual_rate" in c) assert.equal(r.annual_rate, c.annual_rate);
  }
});

test("same error messages", () => {
  for (const c of cases.err) assert.throws(() => C.convert(s, c.amount, c.from, c.to), { message: c.msg });
});

test("amounts as people type them", () => {
  assert.equal(C.parseAmount("1,00,000"), 100000);
  assert.equal(C.parseAmount(" 250 "), 250);
  assert.equal(C.parseAmount("100000.50"), 100000.5);
  assert.ok(Number.isNaN(C.parseAmount("abc")));
  assert.ok(Number.isNaN(C.parseAmount("")));
  assert.ok(Number.isNaN(C.parseAmount("9".repeat(400))), "400 digits is Infinity, invalid");
  assert.ok(Number.isNaN(C.parseAmount("1000000000000001")), "above 1e15 is invalid");
  assert.equal(C.parseAmount("1000000000000000"), 1e15);
});

test("round matches Python round(), including negatives and -0", () => {
  for (const [x, d, expected] of cases.round) assert.ok(Object.is(C._round(x, d), expected), JSON.stringify([x, d, expected]));
});

test("shared links", () => {
  assert.deepEqual(C.readParams("?amount=500&from=2015"), { amount: 500, from: "2015" });
  assert.deepEqual(C.readParams("?amount=x&from=20"), {});
  assert.deepEqual(C.readParams("?amount=500&from=2015&to=2020"), { amount: 500, from: "2015", to: "2020" });
  assert.deepEqual(C.readParams("?to=2020-03&from=bad"), { to: "2020-03" });
  assert.deepEqual(C.readParams("?to=20x"), {});
});
