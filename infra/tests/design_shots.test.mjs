import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { resolveFile, contentType, shotName, builtName, plan, pairDiffs, pngSize, PAIRS, EXTRA, WIDTHS, THEMES, CARDS } from "../scripts/design_shots.mjs";

const site = () => {
  const root = mkdtempSync(join(tmpdir(), "shots-"));
  mkdirSync(join(root, "economy", "gsdp", "assam"), { recursive: true });
  writeFileSync(join(root, "index.html"), "home");
  writeFileSync(join(root, "economy", "gsdp", "assam", "index.html"), "assam");
  writeFileSync(join(root, "a-atlas.html"), "atlas");
  return root;
};

test("resolveFile maps directory URLs to index.html and files to themselves", () => {
  const root = site();
  assert.equal(resolveFile(root, "/"), join(root, "index.html"));
  assert.equal(resolveFile(root, "/economy/gsdp/assam/"), join(root, "economy", "gsdp", "assam", "index.html"));
  assert.equal(resolveFile(root, "/economy/gsdp/assam"), join(root, "economy", "gsdp", "assam", "index.html"));
  assert.equal(resolveFile(root, "/a-atlas.html?x=1#theme=dark"), join(root, "a-atlas.html"));
});

test("resolveFile returns null for missing files and for paths that leave the root", () => {
  const root = site();
  assert.equal(resolveFile(root, "/nothing.css"), null);
  assert.equal(resolveFile(root, "/economy/"), null);
  assert.equal(resolveFile(root, "/../../etc/passwd"), null);
  assert.equal(resolveFile(root, "/%2e%2e/%2e%2e/etc/passwd"), null);
});

test("contentType covers the site's file kinds", () => {
  assert.equal(contentType("a/index.html"), "text/html; charset=utf-8");
  assert.equal(contentType("x.css"), "text/css; charset=utf-8");
  assert.equal(contentType("x.js"), "text/javascript; charset=utf-8");
  assert.equal(contentType("x.mjs"), "text/javascript; charset=utf-8");
  assert.equal(contentType("x.svg"), "image/svg+xml");
  assert.equal(contentType("x.png"), "image/png");
  assert.equal(contentType("x.woff2"), "font/woff2");
  assert.equal(contentType("x.json"), "application/json");
  assert.equal(contentType("x.csv"), "text/csv; charset=utf-8");
  assert.equal(contentType("x.bin"), "application/octet-stream");
});

test("shot names: side, name, width, theme", () => {
  assert.equal(shotName("built", "gsdp-maharashtra", 390, "light"), "built-gsdp-maharashtra-390-light.png");
  assert.equal(shotName("proto", "a-atlas", 1280, "dark"), "proto-a-atlas-1280-dark.png");
  assert.equal(builtName("/"), "home");
  assert.equal(builtName("/economy/gsdp/maharashtra/"), "gsdp-maharashtra");
  assert.equal(builtName("/economy/richest-state/"), "richest-state");
  assert.equal(builtName("/tools/inflation-calculator/"), "inflation-calculator");
});

test("plan: 4 pairs and 2 extra pages at 2 widths and 2 themes = 40 page shots", () => {
  assert.deepEqual(WIDTHS.map((w) => w.width), [390, 1280]);
  assert.deepEqual(THEMES, ["light", "dark"]);
  assert.equal(PAIRS.length, 4);
  assert.deepEqual(EXTRA, ["/economy/gsdp/assam/", "/"]);
  assert.deepEqual(CARDS, ["gsdp-maharashtra", "richest-state", "poorest-state", "inflation-calculator"]);
  const shots = plan();
  assert.equal(shots.length, 40);
  assert.equal(new Set(shots.map((s) => s.file)).size, 40);
  assert.equal(shots.filter((s) => s.side === "proto").length, 16);
  const one = shots.find((s) => s.file === "proto-richest-state-390-dark.png");
  assert.deepEqual(one, { side: "proto", path: "/richest-state.html", file: "proto-richest-state-390-dark.png", width: 390, height: 844, theme: "dark" });
});

test("pairDiffs: built vs prototype height difference in percent, one decimal", () => {
  const heights = {};
  for (const s of plan()) heights[s.file] = 1000;
  heights["built-gsdp-maharashtra-390-light.png"] = 1123;
  heights["built-gsdp-maharashtra-1280-dark.png"] = 900;
  const d = pairDiffs(heights);
  assert.deepEqual(Object.keys(d), ["gsdp-maharashtra vs a-atlas", "richest-state vs richest-state", "poorest-state vs poorest-state", "inflation-calculator vs inflation-calculator"]);
  assert.deepEqual(d["gsdp-maharashtra vs a-atlas"]["390-light"], { built: 1123, proto: 1000, diff_pct: 12.3 });
  assert.deepEqual(d["gsdp-maharashtra vs a-atlas"]["1280-dark"], { built: 900, proto: 1000, diff_pct: -10 });
  assert.equal(d["richest-state vs richest-state"]["1280-light"].diff_pct, 0);
});

test("pngSize reads width and height from the PNG header", () => {
  const buf = Buffer.alloc(24);
  buf.writeUInt32BE(0x89504e47, 0);
  buf.writeUInt32BE(1200, 16);
  buf.writeUInt32BE(675, 20);
  assert.deepEqual(pngSize(buf), { width: 1200, height: 675 });
  assert.throws(() => pngSize(Buffer.alloc(24)), /not a PNG/);
});
