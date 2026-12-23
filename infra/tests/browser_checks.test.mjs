import { test } from "node:test";
import assert from "node:assert/strict";
import { parseHeaders, headersForPath, best, luminance, PAGES, WIDTHS, PHONES, reportName } from "../scripts/browser_checks.mjs";
import { headersFor, CSP, EMBED_CSP } from "../scripts/finalize.mjs";

test("parseHeaders on the staging _headers text gives the /* and /embed/* rules", () => {
  const rules = parseHeaders(headersFor("staging"));
  assert.deepEqual(rules.map((r) => r.pattern), ["/*", "/embed/*"]);
  assert.equal(rules[0].headers["content-security-policy"], CSP);
  assert.equal(rules[0].headers["x-robots-tag"], "noindex");
  assert.equal(rules[0].headers["strict-transport-security"], "max-age=31536000; includeSubDomains");
  assert.deepEqual(rules[0].detach, []);
  assert.deepEqual(rules[1].headers, { "content-security-policy": EMBED_CSP });
  assert.deepEqual(rules[1].detach, ["content-security-policy"]);
});

test("headersForPath(rules, '/embed/') merges both, with the /embed/* CSP winning", () => {
  const rules = parseHeaders(headersFor("staging"));
  const h = headersForPath(rules, "/embed/");
  assert.equal(h["content-security-policy"], EMBED_CSP);
  assert.equal(h["x-robots-tag"], "noindex");
  assert.equal(h["x-content-type-options"], "nosniff");
  const page = headersForPath(rules, "/economy/gsdp/assam/");
  assert.equal(page["content-security-policy"], CSP);
  assert.equal(page["x-robots-tag"], "noindex");
});

test("headersForPath joins a header two rules set without a detach, as Cloudflare does", () => {
  const rules = parseHeaders("/*\n  X-A: one\n/a/:part\n  X-A: two\n  X-B: b\n");
  assert.deepEqual(headersForPath(rules, "/a/x"), { "x-a": "one, two", "x-b": "b" });
  assert.deepEqual(headersForPath(rules, "/a/x/y"), { "x-a": "one" });
  assert.deepEqual(headersForPath(rules, "/a/x?q=1"), { "x-a": "one, two", "x-b": "b" });
});

test("parseHeaders skips comments and blank lines and rejects a header without a rule", () => {
  assert.deepEqual(parseHeaders("# note\n\n/x\n  X-A: 1\n"), [{ pattern: "/x", headers: { "x-a": "1" }, detach: [] }]);
  assert.throws(() => parseHeaders("  X-A: 1\n"), /before any rule/);
});

test("best takes the lowest LCP and the lowest CLS across runs", () => {
  assert.deepEqual(best([{ lcp: 2000, cls: 0.01 }, { lcp: 1500, cls: 0.2 }]), { lcp: 1500, cls: 0.01 });
});

test("luminance: relative luminance of a computed CSS colour", () => {
  assert.equal(luminance("rgb(0, 0, 0)"), 0);
  assert.equal(luminance("rgb(255, 255, 255)"), 1);
  assert.ok(luminance("rgb(232, 226, 214)") > luminance("rgb(60, 64, 70)"));
  assert.throws(() => luminance("var(--bar)"), /colour/);
});

test("the six pages, three widths and two phone sizes from the brief", () => {
  assert.deepEqual(PAGES.map((p) => p.path), [
    "/economy/gsdp/maharashtra/", "/economy/gsdp/assam/", "/economy/richest-state/",
    "/economy/poorest-state/", "/tools/inflation-calculator/", "/",
  ]);
  assert.deepEqual(PAGES.filter((p) => p.state).map((p) => p.path), ["/economy/gsdp/maharashtra/", "/economy/gsdp/assam/"]);
  assert.deepEqual(PAGES.filter((p) => !p.share).map((p) => p.path), ["/"]);
  assert.deepEqual(WIDTHS.map((w) => w.width), [360, 390, 1280]);
  assert.deepEqual(PHONES, [{ width: 390, height: 844 }, { width: 360, height: 740 }]);
  for (const ph of PHONES) assert.ok(WIDTHS.some((w) => w.width === ph.width && w.height === ph.height), `${ph.width} is a checked width`);
  assert.equal(reportName("/economy/gsdp/assam/", 360), "gsdp-assam-360.png");
  assert.equal(reportName("/", 1280), "home-1280.png");
});
