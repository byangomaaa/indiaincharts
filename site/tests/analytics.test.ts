// The built pages and the counting: production pages load the beacon (a module script from Cloudflare, no inline code),
// staging pages never; the Privacy page says how visits are counted.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const dist = new URL("../dist/", import.meta.url);
const page = (p: string) => readFileSync(new URL(p.replace(/^\//, "") + "index.html", dist), "utf8");
const env = process.env.INDICHARTS_ENV;
const built = env ? {} : { skip: "INDICHARTS_ENV is not set: these tests read a build of site/dist" };
const BEACON = /<script type="module" src="https:\/\/static\.cloudflareinsights\.com\/beacon\.min\.js" data-cf-beacon="\{&quot;token&quot;: &quot;[0-9a-f]{32}&quot;\}"><\/script>/;

test("production pages carry the beacon once; staging pages none", built, () => {
  for (const p of ["/", "/economy/gsdp/goa/", "/economy/richest-state/", "/tools/inflation-calculator/", "/privacy/"]) {
    const h = page(p), n = (h.match(/cloudflareinsights/g) ?? []).length;
    if (env === "production") { assert.match(h, BEACON, p); assert.equal(n, 1, p); }
    else assert.equal(n, 0, p);
  }
});

test("the Privacy page says visits are counted without cookies", built, () => {
  const h = page("/privacy/");
  assert.match(h, /Visits are counted with Cloudflare Web Analytics/);
  assert.match(h, /sets no cookies/);
  assert.doesNotMatch(h, /not counted yet|no analytics yet/);
});
