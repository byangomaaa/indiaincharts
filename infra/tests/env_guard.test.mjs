import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync, mkdirSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { finalize } from "../scripts/finalize.mjs";
import { checkBuild, checkConfigs } from "../scripts/env_guard.mjs";

const EMBED = '<html><head><meta name="robots" content="noindex"></head></html>';
// Production pages carry the Cloudflare Web Analytics beacon (launch 2026-12-26); staging pages never do.
const BEACON = '<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token": "t"}\'></script>';

function site(env, files = {}) {
  const d = mkdtempSync(join(tmpdir(), "eg-"));
  const beacon = env === "production" ? BEACON : "";
  writeFileSync(join(d, "index.html"), `<html><head><meta name="indicharts-build" content="indicharts">${beacon}</head></html>`);
  mkdirSync(join(d, "embed"));
  writeFileSync(join(d, "embed", "index.html"), EMBED);
  for (const [p, body] of Object.entries(files)) {
    mkdirSync(join(d, p, ".."), { recursive: true });
    writeFileSync(join(d, p), body);
  }
  if (env) finalize(d, env);
  return d;
}

test("clean staging and production builds pass", () => {
  assert.deepEqual(checkBuild(site("staging"), "staging"), []);
  assert.deepEqual(checkBuild(site("production"), "production"), []);
});

test("staging build without noindex header fails", () => {
  const d = site("staging");
  writeFileSync(join(d, "_headers"), "/*\n  X-Content-Type-Options: nosniff\n");
  assert.ok(checkBuild(d, "staging").some((p) => /noindex/.test(p)));
});

test("staging build without Disallow robots fails", () => {
  const d = site("staging");
  writeFileSync(join(d, "robots.txt"), "User-agent: *\nAllow: /\n");
  assert.ok(checkBuild(d, "staging").some((p) => /robots/.test(p)));
});

test("missing _headers or robots.txt fails", () => {
  const d = site(null);
  const problems = checkBuild(d, "production");
  assert.ok(problems.some((p) => /_headers/.test(p)));
  assert.ok(problems.some((p) => /robots/.test(p)));
});

test("production build with noindex anywhere fails", () => {
  const d = site("production", { "a/index.html": '<meta name="robots" content="noindex">' });
  assert.ok(checkBuild(d, "production").some((p) => /noindex/.test(p) && /a\/index.html/.test(p)));
});

test("production requires noindex on the embed page", () => {
  const d = site("production", { "embed/index.html": "<html><head></head></html>" });
  assert.ok(checkBuild(d, "production").some((p) => /embed\/index\.html/.test(p) && /noindex/.test(p)));
  const gone = site("production");
  rmSync(join(gone, "embed"), { recursive: true });
  assert.ok(checkBuild(gone, "production").some((p) => /embed\/index\.html/.test(p)));
});

test("production allows noindex on the embed page only", () => {
  const meta = '<meta name="robots" content="noindex">';
  assert.deepEqual(checkBuild(site("production", { "embed/index.html": meta }), "production"), []);
  assert.ok(checkBuild(site("production", { "embed/other/index.html": meta }), "production").some((p) => /noindex/.test(p)));
});

test("production build with staging URL inside a .js file fails", () => {
  const d = site("production", { "js/app.js": 'fetch("https://staging.indicharts.com/x")' });
  assert.ok(checkBuild(d, "production").some((p) => /staging\.indicharts\.com/.test(p)));
});

test("production robots that block everything fails", () => {
  const d = site("production");
  writeFileSync(join(d, "robots.txt"), "User-agent: *\nDisallow: /\n");
  assert.ok(checkBuild(d, "production").some((p) => /robots/.test(p)));
});

test("binary files are not scanned", () => {
  const d = site("production", { "img/x.png": Buffer.from("noindex staging.indicharts.com") });
  assert.deepEqual(checkBuild(d, "production"), []);
});

test("unknown environment fails", () => {
  assert.throws(() => checkBuild(site("staging"), "prod"), /unknown environment/);
});

function cfg(obj) {
  const d = mkdtempSync(join(tmpdir(), "cfg-"));
  const p = join(d, "wrangler.test.json");
  writeFileSync(p, JSON.stringify(obj));
  return p;
}

test("config with workers_dev and preview_urls false passes", () => {
  assert.deepEqual(checkConfigs([cfg({ name: "x", workers_dev: false, preview_urls: false, assets: { directory: "d" } })]), []);
});

test("config with workers_dev true fails", () => {
  assert.equal(checkConfigs([cfg({ name: "x", workers_dev: true, preview_urls: false, assets: { directory: "d" } })]).length, 1);
});

test("config missing preview_urls fails", () => {
  assert.ok(checkConfigs([cfg({ name: "x", workers_dev: false, assets: { directory: "d" } })])[0].includes("preview_urls"));
});

test("config with a Worker script (main) fails", () => {
  assert.ok(checkConfigs([cfg({ name: "x", main: "w.js", workers_dev: false, preview_urls: false, assets: { directory: "d" } })])
    .some((p) => /main/.test(p)));
});

test("a site Worker (assets from site/dist) must keep html_handling auto-trailing-slash; relative links need it", () => {
  const site = (h) => cfg({ name: "x", workers_dev: false, preview_urls: false, assets: { directory: "../site/dist", ...(h ? { html_handling: h } : {}) } });
  assert.deepEqual(checkConfigs([site("auto-trailing-slash")]), []);
  for (const bad of [site(undefined), site("drop-trailing-slash"), site("none")])
    assert.ok(checkConfigs([bad]).some((p) => /html_handling must be "auto-trailing-slash"/.test(p)), bad);
  // the media Worker serves files, not pages: no rule
  assert.deepEqual(checkConfigs([cfg({ name: "m", workers_dev: false, preview_urls: false, assets: { directory: "./media/out" } })]), []);
  const root = join(import.meta.dirname, "..");
  assert.deepEqual(checkConfigs(["wrangler.production.json", "wrangler.staging.json", "wrangler.media.json"].map((f) => join(root, f))), []);
});

test("both environments need the CSP and HSTS headers on /*", () => {
  for (const env of ["staging", "production"]) {
    const d = site(env);
    writeFileSync(join(d, "_headers"), env === "staging" ? "/*\n  X-Robots-Tag: noindex\n" : "/*\n  X-Content-Type-Options: nosniff\n");
    const problems = checkBuild(d, env);
    assert.ok(problems.some((p) => /Content-Security-Policy/.test(p)), `${env}: CSP`);
    assert.ok(problems.some((p) => /Strict-Transport-Security/.test(p)), `${env}: HSTS`);
  }
});

test("production scans .csv, .map and .htm files too", () => {
  for (const f of ["data/x.csv", "a.js.map", "old.htm"]) {
    const d = site("production", { [f]: "see https://staging.indicharts.com/" });
    assert.ok(checkBuild(d, "production").some((p) => p.startsWith(f)), f);
  }
});

test("production build linking a workers.dev address fails", () => {
  const d = site("production", { "a/index.html": '<a href="https://indicharts.byangomaaa.workers.dev/">x</a>' });
  assert.ok(checkBuild(d, "production").some((p) => /workers\.dev/.test(p)));
});

test("production build with an admin page fails", () => {
  const d = site("production");
  mkdirSync(join(d, "admin"));
  writeFileSync(join(d, "admin", "index.html"), "<p>x</p>");
  assert.ok(checkBuild(d, "production").some((p) => /admin/.test(p)));
});

test("production build with an ad box fails; staging may have one", () => {
  const ad = '<div class="ad in" aria-hidden="true"></div>';
  assert.ok(checkBuild(site("production", { "a/index.html": ad }), "production").some((p) => /class="ad /.test(p) && /a\/index\.html/.test(p)));
  assert.deepEqual(checkBuild(site("staging", { "a/index.html": ad }), "staging"), []);
});

test("production build with a /media/ path fails; staging may use it", () => {
  for (const html of ['<img src="/media/cards/x.png">', '<a href="/media/csv/x.csv">x</a>']) {
    assert.ok(checkBuild(site("production", { "a/index.html": html }), "production").some((p) => /\/media\//.test(p)), html);
    assert.deepEqual(checkBuild(site("staging", { "a/index.html": html }), "staging"), [], html);
  }
});

test("production: every page but the embed page carries the analytics beacon", () => {
  assert.deepEqual(checkBuild(site("production", { "b/index.html": `<html>${BEACON}</html>` }), "production"), []);
  const p = checkBuild(site("production", { "a/index.html": "<html><head></head></html>" }), "production");
  assert.ok(p.some((x) => /a\/index\.html/.test(x) && /analytics beacon/.test(x)), p.join("; "));
});

test("staging: no page loads the analytics beacon (staging visits are never counted)", () => {
  const p = checkBuild(site("staging", { "a/index.html": `<html>${BEACON}</html>` }), "staging");
  assert.ok(p.some((x) => /a\/index\.html/.test(x) && /cloudflareinsights/.test(x)), p.join("; "));
});
