import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { headersFor, robotsFor, finalize, CSP } from "../scripts/finalize.mjs";

test("staging headers carry noindex and every security header", () => {
  const h = headersFor("staging");
  assert.match(h, /^\/\*\n/);
  assert.match(h, /X-Robots-Tag: noindex/);
  assert.match(h, new RegExp(`Content-Security-Policy: ${CSP.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}`));
  assert.match(h, /Strict-Transport-Security: max-age=31536000; includeSubDomains/);
  assert.match(h, /X-Content-Type-Options: nosniff/);
  assert.match(h, /Referrer-Policy: strict-origin-when-cross-origin/);
  assert.match(h, /Permissions-Policy: camera=\(\), microphone=\(\), geolocation=\(\), payment=\(\), usb=\(\)/);
});

test("production headers have no noindex", () => {
  assert.doesNotMatch(headersFor("production"), /noindex/);
  assert.match(headersFor("production"), /Content-Security-Policy:/);
});

test("robots: staging blocks all, production allows", () => {
  assert.equal(robotsFor("staging"), "User-agent: *\nDisallow: /\n");
  assert.equal(robotsFor("production"), "User-agent: *\nAllow: /\n");
});

test("unknown environment is refused", () => {
  assert.throws(() => headersFor("prod"), /unknown environment/);
  assert.throws(() => robotsFor(""), /unknown environment/);
});

test("finalize writes both files into dist", () => {
  const dir = mkdtempSync(join(tmpdir(), "fin-"));
  finalize(dir, "staging");
  assert.equal(readFileSync(join(dir, "_headers"), "utf8"), headersFor("staging"));
  assert.equal(readFileSync(join(dir, "robots.txt"), "utf8"), robotsFor("staging"));
});
