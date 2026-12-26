import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pageWeights, checkBudget } from "../scripts/budget.mjs";

function site(files) {
  const d = mkdtempSync(join(tmpdir(), "bud-"));
  for (const [p, body] of Object.entries(files)) {
    mkdirSync(join(d, p, ".."), { recursive: true });
    writeFileSync(join(d, p), body);
  }
  return d;
}

test("counts html, linked css and scripts per page", () => {
  const html = '<link rel="stylesheet" href="/s.css"><script src="/a.js"></script><script>xx</script>';
  const d = site({ "index.html": html, "s.css": "c".repeat(10), "a.js": "j".repeat(7) });
  const [w] = pageWeights(d);
  assert.equal(w.page, "index.html");
  assert.equal(w.htmlCss, Buffer.byteLength(html) + 10);
  assert.equal(w.scripts, 7 + 2);
});

test("page over 100,000 bytes of HTML+CSS fails; 99,999 passes", () => {
  assert.deepEqual(checkBudget(site({ "index.html": "a".repeat(99999) })), []);
  assert.equal(checkBudget(site({ "index.html": "a".repeat(100000) })).length, 1);
});

test("scripts over 50,000 bytes fail", () => {
  const d = site({ "p/index.html": '<script src="/big.js"></script>', "big.js": "j".repeat(50000) });
  assert.ok(checkBudget(d).some((p) => /p\/index.html/.test(p) && /scripts/.test(p)));
});

test("external scripts and styles are not counted", () => {
  const d = site({ "index.html": '<script src="https://x.example/a.js"></script><link rel="stylesheet" href="//x.example/s.css">' });
  assert.equal(pageWeights(d)[0].scripts, 0);
});

test("a missing local stylesheet is a problem", () => {
  assert.ok(checkBudget(site({ "index.html": '<link rel="stylesheet" href="/gone.css">' })).some((p) => /gone\.css/.test(p)));
});

// Headroom (Task 19 fix): a further data year must not push a page over the limit, so every built page keeps
// HTML+CSS spare (the map's vertices are whole display units for this). 10,000 bytes until the Pulse promo
// (2026-12-26) took about 5,800 on the largest state pages (in-content promo, sidebar promo, promo CSS); the promo's
// fix round trimmed that by about 1,500, so 6,000 since (largest page 93,947 in production after fix round 2): a data year adds about
// 830 bytes to a state page (a table row, two chart years), so about seven more years fit before the 100,000 limit
// (docs/decisions.md, 2026-12-26).
const DIST = join(import.meta.dirname, "..", "..", "site", "dist");
test("the real build keeps at least 6,000 bytes of HTML+CSS headroom on every page", { skip: !existsSync(join(DIST, "index.html")) && "site/dist is missing: build the site first" }, () => {
  const tight = pageWeights(DIST).filter((w) => w.htmlCss > 94000).map((w) => `${w.page} ${w.htmlCss}`);
  assert.deepEqual(tight, []);
});
