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

const media = () => JSON.parse(readFileSync(new URL("../.facts/media.json", import.meta.url), "utf8"));

test("production: og:image, the CSV address and the JSON-LD point to the media host", on, () => {
  const m = media()["gsdp-goa"];
  const h = readFileSync(new URL("../dist/economy/gsdp/goa/index.html", import.meta.url), "utf8");
  assert.ok(h.includes(`<meta property="og:image" content="https://media.indicharts.com/${m.card}">`));
  assert.ok(h.includes(`data-csv-url="https://media.indicharts.com/${m.csv}"`));
  assert.ok(h.includes(`"contentUrl":"https://media.indicharts.com/${m.csv}"`));
  assert.ok(h.includes(`"image":"https://media.indicharts.com/${m.card}"`));
  assert.doesNotMatch(h, /staging\.indicharts\.com/);
});
