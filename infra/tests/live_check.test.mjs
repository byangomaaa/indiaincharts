import { test } from "node:test";
import assert from "node:assert/strict";
import { checkLocked, checkOpen, checkNotOurs, checkRedirect, checkMedia, checksFor, runChecks, MARKER } from "../scripts/live_check.mjs";

const res = (status, headers = {}, body = "") => async () => ({ status, headers: new Headers(headers), text: async () => body });
const boom = async () => { throw new TypeError("fetch failed"); };

test("locked: Access redirect passes; page or other redirect fails", async () => {
  assert.equal(await checkLocked("https://s/", res(302, { location: "https://team.cloudflareaccess.com/cdn-cgi/access/login/s" })), null);
  assert.match(await checkLocked("https://s/", res(200, {}, `<meta ${MARKER}>`)), /Access/);
  assert.match(await checkLocked("https://s/", res(302, { location: "https://evil.example/" })), /Access/);
  assert.match(await checkLocked("https://s/", res(302, { location: "https://x.cloudflareaccess.com.evil.example/" })), /Access/);
});

test("open: 200 without noindex passes; noindex header or meta fails", async () => {
  assert.equal(await checkOpen("https://p/", res(200, {}, "<html></html>")), null);
  assert.match(await checkOpen("https://p/", res(200, { "x-robots-tag": "noindex" })), /noindex/);
  assert.match(await checkOpen("https://p/", res(200, {}, '<meta name="robots" content="noindex">')), /noindex/);
  assert.match(await checkOpen("https://p/", res(302, { location: "https://t.cloudflareaccess.com/" })), /200/);
});

test("notOurs: network error, error page or 404 pass; our marker fails", async () => {
  assert.equal(await checkNotOurs("https://w/", boom), null);
  assert.equal(await checkNotOurs("https://w/", res(404, {}, "error code: 1042")), null);
  assert.equal(await checkNotOurs("https://w/", res(200, {}, "There is nothing here yet")), null);
  assert.match(await checkNotOurs("https://w/", res(200, {}, `<meta ${MARKER} content="indicharts">`)), /serves our site/);
});

test("redirect: exact 301 target only", async () => {
  assert.equal(await checkRedirect("https://www/", "https://indicharts.com/", res(301, { location: "https://indicharts.com/" })), null);
  assert.match(await checkRedirect("https://www/", "https://indicharts.com/", res(302, { location: "https://indicharts.com/" })), /301/);
  assert.match(await checkRedirect("https://www/", "https://indicharts.com/", res(301, { location: "http://indicharts.com/" })), /301/);
});

test("media: needs 200 and the immutable one-year header", async () => {
  assert.equal(await checkMedia("https://m/h", res(200, { "cache-control": "public, max-age=31536000, immutable" })), null);
  assert.match(await checkMedia("https://m/h", res(200, { "cache-control": "public, max-age=3600" })), /immutable/);
  assert.match(await checkMedia("https://m/h", res(404)), /immutable/);
});

test("checksFor switches production between locked and open, and covers every address", () => {
  const locked = checksFor({ productionLocked: true, workersSubdomain: "acct" });
  assert.deepEqual(locked.find(([, u]) => u === "https://indicharts.com/")[0], "locked");
  assert.deepEqual(checksFor({ productionLocked: false, workersSubdomain: "acct" }).find(([, u]) => u === "https://indicharts.com/")[0], "open");
  const urls = locked.map(([, u]) => u);
  for (const u of ["https://staging.indicharts.com/", "https://www.indicharts.com/", "https://media.indicharts.com/healthcheck.txt",
    "https://indicharts.acct.workers.dev/", "https://indicharts-staging.acct.workers.dev/", "https://indicharts-media.acct.workers.dev/healthcheck.txt"])
    assert.ok(urls.includes(u), u);
});

test("checksFor refuses a missing subdomain", () => {
  assert.throws(() => checksFor({ productionLocked: true, workersSubdomain: "" }), /WORKERS_SUBDOMAIN/);
});

test("runChecks collects every problem", async () => {
  const problems = await runChecks([["locked", "https://a/"], ["media", "https://b/"]], res(200, {}, "x"));
  assert.equal(problems.length, 2);
});

test("runChecks reports an unreachable site as a problem instead of crashing", async () => {
  const problems = await runChecks([["locked", "https://gone.example/"], ["media", "https://m/"]], boom);
  assert.equal(problems.length, 2);
  assert.match(problems[0], /gone\.example.*request failed.*fetch failed/);
});
