import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { headersFor, robotsFor, finalize, CSP, mediaOutDir, MEDIA_OUT } from "../scripts/finalize.mjs";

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

test("robots: staging blocks all, production allows and names the sitemap", () => {
  assert.equal(robotsFor("staging"), "User-agent: *\nDisallow: /\n");
  assert.equal(robotsFor("production"), "User-agent: *\nAllow: /\nSitemap: https://indicharts.com/sitemap-index.xml\n");
});

// The rule blocks of a _headers text: { "/*": ["Content-Security-Policy: ...", ...], "/embed/*": [...] }.
const blocks = (h) => {
  const out = {};
  let cur = null;
  for (const line of h.split("\n")) {
    if (!line.trim()) continue;
    if (!/^\s/.test(line)) out[(cur = line)] = [];
    else out[cur].push(line.trim());
  }
  return out;
};

test("img-src allows blob: (share images) and connect-src the media host, on every page", () => {
  for (const env of ["staging", "production"]) {
    const csp = blocks(headersFor(env))["/*"].find((l) => l.startsWith("Content-Security-Policy:"));
    assert.match(csp, /img-src 'self' https:\/\/media\.indicharts\.com data: blob:;/);
    assert.match(csp, /connect-src 'self' https:\/\/media\.indicharts\.com[ ;]/);
    assert.match(csp, /frame-ancestors 'none'/, "/* keeps frame-ancestors 'none'");
  }
});

test("/embed/* detaches the global CSP, then sets its own with frame-ancestors *", () => {
  for (const env of ["staging", "production"]) {
    const b = blocks(headersFor(env))["/embed/*"];
    assert.ok(b, `${env}: an /embed/* block`);
    const detach = b.indexOf("! Content-Security-Policy");
    const own = b.findIndex((l) => l.startsWith("Content-Security-Policy:"));
    assert.ok(detach >= 0 && own > detach, `${env}: the detach line comes before the embed CSP`);
    assert.match(b[own], /frame-ancestors \*/);
    assert.match(b[own], /connect-src 'self' https:\/\/media\.indicharts\.com;/);
    assert.doesNotMatch(b[own], /frame-ancestors 'none'/);
  }
});

test("staging finalize copies the media build into dist/media; production leaves it out", () => {
  const media = mkdtempSync(join(tmpdir(), "media-"));
  mkdirSync(join(media, "cards"));
  writeFileSync(join(media, "cards", "x.1a2b3c4d.png"), "png");
  for (const env of ["staging", "production"]) {
    const d = mkdtempSync(join(tmpdir(), "fm-"));
    finalize(d, env, media);
    assert.equal(existsSync(join(d, "media", "cards", "x.1a2b3c4d.png")), env === "staging", env);
  }
});

test("staging finalize fails when the media build is missing", () => {
  const d = mkdtempSync(join(tmpdir(), "fm-"));
  assert.throws(() => finalize(d, "staging", join(d, "no-such-media")), /media/);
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

test("finalize refuses to overwrite a _headers or _redirects the site already has", () => {
  for (const name of ["_headers", "_redirects"]) {
    const d = mkdtempSync(join(tmpdir(), "fz-"));
    writeFileSync(join(d, name), "/embed/*\n  X-Frame-Options: ALLOWALL\n");
    assert.throws(() => finalize(d, "production"), new RegExp(name));
  }
});

test("production finalize removes the admin page; staging keeps it", () => {
  for (const env of ["staging", "production"]) {
    const d = mkdtempSync(join(tmpdir(), "fz-"));
    mkdirSync(join(d, "admin"));
    writeFileSync(join(d, "admin", "index.html"), "<p>admin</p>");
    finalize(d, env);
    assert.equal(existsSync(join(d, "admin")), env === "staging");
  }
});

test("MEDIA_OUT must be an absolute path; unset means site/.media", () => {
  assert.equal(mediaOutDir({}), MEDIA_OUT);
  assert.ok(MEDIA_OUT.endsWith(join("site", ".media") + "/") || MEDIA_OUT.endsWith(join("site", ".media")));
  assert.equal(mediaOutDir({ MEDIA_OUT: "/tmp/m" }), "/tmp/m");
  assert.throws(() => mediaOutDir({ MEDIA_OUT: "site/.media" }), /absolute/);
});

test("production CSP allows the Cloudflare Web Analytics beacon; staging and the embed page do not", () => {
  const prod = blocks(headersFor("production"))["/*"].find((l) => l.startsWith("Content-Security-Policy:"));
  assert.match(prod, /script-src 'self' https:\/\/static\.cloudflareinsights\.com;/);
  assert.match(prod, /connect-src 'self' https:\/\/media\.indicharts\.com https:\/\/cloudflareinsights\.com;/);
  for (const env of ["staging", "production"]) {
    const b = blocks(headersFor(env));
    const embed = b["/embed/*"].find((l) => l.startsWith("Content-Security-Policy:"));
    assert.doesNotMatch(embed, /cloudflareinsights/, `${env}: embed page`);
  }
  const stg = blocks(headersFor("staging"))["/*"].find((l) => l.startsWith("Content-Security-Policy:"));
  assert.doesNotMatch(stg, /cloudflareinsights/);
});
