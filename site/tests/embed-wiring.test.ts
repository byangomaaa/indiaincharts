// The embed page's script (public/js/embed.js), run against a stand-in DOM and fetch: no parameter, an unknown id,
// a failed fetch, a bad SVG, and a good SVG inserted with DOM calls.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const SRC = readFileSync(new URL("../public/js/embed.js", import.meta.url), "utf8");
const MANIFEST = { "gsdp-goa": "embed/gsdp-goa.abcd1234.svg" };
const GOOD = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"><script>x</script><rect/></svg>';

function run(query: string, files: Record<string, string | number>) {
  const attrs: Record<string, string> = { "data-media": "/media", "data-failed": "failed label" };
  const box = { children: [] as unknown[], getAttribute: (k: string) => attrs[k], appendChild(n: unknown) { this.children.push(n); } };
  const missing = { hidden: true, textContent: "Chart not found. Go home" };
  const failed = { hidden: true, textContent: "" };
  const nodes: Record<string, unknown> = { chart: box, missing, failed };
  const removed: string[] = [];
  const svgRoot = { localName: "svg", querySelectorAll: () => [{ remove: () => removed.push("script") }] };
  const DOMParser = class { parseFromString(t: string) {
    return t.startsWith("<svg") ? { documentElement: svgRoot, getElementsByTagName: () => [] }
      : { documentElement: { localName: "html" }, getElementsByTagName: () => [{}] }; } };
  const fetch = (u: string) => {
    const f = files[u.replace("/media", "")];
    return Promise.resolve(typeof f === "string" ? { ok: true, text: () => Promise.resolve(f), json: () => Promise.resolve(JSON.parse(f)) }
      : { ok: false, status: f ?? 404 });
  };
  vm.runInNewContext(SRC, { document: { getElementById: (id: string) => nodes[id], importNode: (n: unknown) => n },
    location: { search: query }, URLSearchParams, DOMParser, fetch, Object, JSON });
  return { box, missing, failed, removed };
}
const settle = () => new Promise((r) => setTimeout(r, 5));
const manifest = JSON.stringify(MANIFEST);

test("no chart parameter: not found", async () => {
  const r = run("", { "/embed/index.json": manifest });
  await settle();
  assert.equal(r.missing.hidden, false); assert.equal(r.failed.hidden, true);
});
test("unknown id: not found", async () => {
  const r = run("?chart=nope", { "/embed/index.json": manifest });
  await settle();
  assert.equal(r.missing.hidden, false); assert.equal(r.failed.hidden, true);
});
test("inherited names are unknown ids", async () => {
  const r = run("?chart=constructor", { "/embed/index.json": manifest });
  await settle();
  assert.equal(r.missing.hidden, false);
});
test("manifest fetch failure: the load-failure label, not 'not found'", async () => {
  const r = run("?chart=gsdp-goa", {});
  await settle();
  assert.equal(r.failed.hidden, false); assert.equal(r.failed.textContent, "failed label"); assert.equal(r.missing.hidden, true);
});
test("SVG fetch failure: the load-failure label", async () => {
  const r = run("?chart=gsdp-goa", { "/embed/index.json": manifest });
  await settle();
  assert.equal(r.failed.hidden, false);
});
test("bad SVG: the load-failure label, nothing inserted", async () => {
  const r = run("?chart=gsdp-goa", { "/embed/index.json": manifest, "/embed/gsdp-goa.abcd1234.svg": "<html>no</html>" });
  await settle();
  assert.equal(r.failed.hidden, false); assert.equal(r.box.children.length, 0);
});
test("good SVG: inserted, scripts removed", async () => {
  const r = run("?chart=gsdp-goa", { "/embed/index.json": manifest, "/embed/gsdp-goa.abcd1234.svg": GOOD });
  await settle();
  assert.equal(r.box.children.length, 1); assert.equal(r.missing.hidden, true); assert.equal(r.failed.hidden, true);
  assert.deepEqual(r.removed, ["script"]);
});
