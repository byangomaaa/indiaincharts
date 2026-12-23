import { test } from "node:test";
import assert from "node:assert/strict";
import { parseCsv } from "../src/lib/csv.ts";

test("parses quotes, commas and doubled quotes", () => {
  assert.deepEqual(parseCsv('a,b\n1,"x, ""y"""\n2,\n'), [{ a: "1", b: 'x, "y"' }, { a: "2", b: "" }]);
});

test("empty file gives no rows", () => {
  assert.deepEqual(parseCsv(""), []);
});

test("toCsv quotes only where needed and ends lines with \\n", async () => {
  const { toCsv } = await import("../src/lib/csv.ts");
  assert.equal(toCsv(["a", "b"], [["1", "x, y"], ["2", 'say "hi"']]), 'a,b\n1,"x, y"\n2,"say ""hi"""\n');
  assert.deepEqual(parseCsv(toCsv(["a"], [["p\nq"]])), [{ a: "p\nq" }]);
});
