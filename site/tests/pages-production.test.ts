// Reads site/dist after a production build: ad slots render nothing there.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const on = process.env.INDICHARTS_ENV === "production"
  ? {} : { skip: "INDICHARTS_ENV is not production: this test reads a production build of site/dist" };

test("production shows no ad boxes", on, () => {
  const h = readFileSync(new URL("../dist/economy/gsdp/goa/index.html", import.meta.url), "utf8");
  assert.doesNotMatch(h, /class="ad[ "]/);  // not the card's class="addr"
});
