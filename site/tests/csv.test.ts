import { test } from "node:test";
import assert from "node:assert/strict";
import { parseCsv } from "../src/lib/csv.ts";

test("parses quotes, commas and doubled quotes", () => {
  assert.deepEqual(parseCsv('a,b\n1,"x, ""y"""\n2,\n'), [{ a: "1", b: 'x, "y"' }, { a: "2", b: "" }]);
});

test("empty file gives no rows", () => {
  assert.deepEqual(parseCsv(""), []);
});
