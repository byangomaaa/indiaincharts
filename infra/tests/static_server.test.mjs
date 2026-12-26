import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { resolveFile, contentType, serve } from "../scripts/static_server.mjs";

const site = () => {
  const root = mkdtempSync(join(tmpdir(), "serve-"));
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
  assert.equal(contentType("x.webp"), "image/webp");  // the Pulse promo icon and screenshot
  assert.equal(contentType("x.woff2"), "font/woff2");
  assert.equal(contentType("x.json"), "application/json");
  assert.equal(contentType("x.csv"), "text/csv; charset=utf-8");
  assert.equal(contentType("x.bin"), "application/octet-stream");
});

test("serve answers files with their type and the extra headers for the path, and 404 otherwise", async () => {
  const { server, origin } = await serve(site(), { headers: (path) => ({ "x-path": path }) });
  try {
    const ok = await fetch(origin + "/economy/gsdp/assam/");
    assert.equal(ok.status, 200);
    assert.equal(await ok.text(), "assam");
    assert.equal(ok.headers.get("content-type"), "text/html; charset=utf-8");
    assert.equal(ok.headers.get("x-path"), "/economy/gsdp/assam/");
    assert.equal((await fetch(origin + "/nothing.css")).status, 404);
  } finally {
    server.close();
  }
});

test("serve fails with a clear message when its port is busy", async () => {
  const first = await serve(site());
  try {
    const port = first.server.address().port;
    await assert.rejects(serve(site(), { port }), new RegExp(`port ${port} is busy`));
  } finally {
    first.server.close();
  }
});

// Compression as Cloudflare serves the site (Task 19 fix: the Lighthouse check measured uncompressed bytes).
import { get as httpGet } from "node:http";
import { brotliDecompressSync, gunzipSync } from "node:zlib";
const raw = (url, enc) => new Promise((ok, fail) => {
  httpGet(url, { headers: enc === undefined ? {} : { "accept-encoding": enc } }, (res) => {
    const parts = [];
    res.on("data", (c) => parts.push(c));
    res.on("end", () => ok({ headers: res.headers, body: Buffer.concat(parts) }));
  }).on("error", fail);
});

test("serve compresses html, css, js, svg and json: br first, then gzip, with vary; not images or fonts", async () => {
  const root = site();
  const page = "<p>" + "assam ".repeat(500) + "</p>";
  writeFileSync(join(root, "economy", "gsdp", "assam", "index.html"), page);
  for (const f of ["a.css", "a.js", "a.svg", "a.json"]) writeFileSync(join(root, f), "x".repeat(2000));
  writeFileSync(join(root, "a.png"), "y".repeat(2000));
  const { server, origin } = await serve(root);
  try {
    const br = await raw(origin + "/economy/gsdp/assam/", "gzip, deflate, br");
    assert.equal(br.headers["content-encoding"], "br");
    assert.equal(br.headers.vary, "accept-encoding");
    assert.equal(brotliDecompressSync(br.body).toString(), page);
    const gz = await raw(origin + "/economy/gsdp/assam/", "gzip");
    assert.equal(gz.headers["content-encoding"], "gzip");
    assert.equal(gunzipSync(gz.body).toString(), page);
    const plain = await raw(origin + "/economy/gsdp/assam/");
    assert.equal(plain.headers["content-encoding"], undefined);
    assert.equal(plain.body.toString(), page);
    assert.equal((await raw(origin + "/economy/gsdp/assam/", "br;q=0, gzip")).headers["content-encoding"], "gzip");
    for (const f of ["a.css", "a.js", "a.svg", "a.json"]) assert.equal((await raw(origin + "/" + f, "br")).headers["content-encoding"], "br", f);
    const png = await raw(origin + "/a.png", "br, gzip");
    assert.equal(png.headers["content-encoding"], undefined);
    assert.equal(png.body.length, 2000);
  } finally {
    server.close();
  }
});
