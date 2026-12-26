import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import * as ix from "../scripts/indexnow.mjs";
import { finalize } from "../scripts/finalize.mjs";
import { checkBuild } from "../scripts/env_guard.mjs";

const O = "https://indicharts.com";
const set = (e) => `<urlset>${Object.entries(e).map(([l, d]) => `<url><loc>${O}${l}</loc><lastmod>${d}</lastmod></url>`).join("\n")}</urlset>`;
const index = `<sitemapindex><sitemap><loc>${O}/sitemap-content.xml</loc><lastmod>2027-01-12</lastmod></sitemap></sitemapindex>`;
const res = (status, body = "") => ({ status, ok: status >= 200 && status < 300, text: async () => body });
const quiet = { wait: async () => {}, log: () => {} };

test("readLive reads every sitemap the index lists; a failed fetch throws", async () => {
  const f = async (u) => (u.endsWith("sitemap-index.xml") ? res(200, index) : res(200, set({ "/a/": "2026-12-22" })));
  assert.deepEqual(await ix.readLive(f), { [`${O}/a/`]: "2026-12-22" });
  await assert.rejects(ix.readLive(async () => res(302)), /302/);
  await assert.rejects(ix.readLive(async () => res(200, "<html>login</html>")), /no sitemaps/);
});

test("changed: new pages and new dates only; removed pages are announced too", () => {
  const before = { a: "1", b: "1", gone: "1" }, after = { a: "1", b: "2", c: "1" };
  assert.deepEqual(ix.changed(before, after), ["b", "c", "gone"]);
  assert.deepEqual(ix.changed(after, after), []);
});

test("submit: nothing to announce sends nothing", async () => {
  await ix.submit([], async () => assert.fail("no request expected"), quiet);
});

test("submit: waits until the key file is live, then posts the pages once", async () => {
  const posts = [];
  let tries = 0;
  const f = async (u, o) => {
    if (o?.method === "POST") { posts.push([u, JSON.parse(o.body)]); return res(202); }
    assert.equal(u, `${O}/${ix.KEY}.txt`);
    return ++tries < 3 ? res(404) : res(200, ix.KEY);
  };
  await ix.submit([`${O}/a/`], f, quiet);
  assert.equal(posts.length, 1);
  assert.deepEqual(posts[0], [ix.ENDPOINT, { host: "indicharts.com", key: ix.KEY, keyLocation: `${O}/${ix.KEY}.txt`, urlList: [`${O}/a/`] }]);
});

test("submit: a missing key file, a refused request or a foreign address is an error", async () => {
  await assert.rejects(ix.submit([`${O}/a/`], async () => res(404), quiet), /key file/);
  await assert.rejects(ix.submit([`${O}/a/`], async (u, o) => (o?.method === "POST" ? res(403) : res(200, ix.KEY)), quiet), /403/);
  await assert.rejects(ix.submit(["https://staging.indicharts.com/a/"], async () => assert.fail("no request expected"), quiet), /not a production address/);
});

test("the key file: written for production only, and env-guard requires exactly that", () => {
  assert.match(ix.KEY, /^[0-9a-f]{32}$/);
  for (const env of ["production", "staging"]) {
    const d = mkdtempSync(join(tmpdir(), "ix-"));
    finalize(d, env);
    const file = join(d, `${ix.KEY}.txt`);
    assert.equal(existsSync(file), env === "production", env);
    const hit = () => checkBuild(d, env).filter((p) => /IndexNow/.test(p)).length;
    assert.equal(hit(), 0, env);
    if (env === "production") assert.equal(readFileSync(file, "utf8"), ix.KEY);
    writeFileSync(file, env === "production" ? "wrong" : ix.KEY);
    assert.equal(hit(), 1, env);
  }
});

test("deploy-production: the live sitemap is read before the deploy, pages announced after it, and neither can fail it", () => {
  const y = readFileSync(new URL("../../.github/workflows/deploy-production.yml", import.meta.url), "utf8");
  const at = (s) => { const i = y.indexOf(s); assert.ok(i > 0, s); return i; };
  assert.ok(at("indexnow.mjs before") < at("wrangler.production.json\n      - name: Announce"));
  assert.ok(at("indexnow.mjs announce") > at("npx wrangler deploy -c ../infra/wrangler.production.json"));
  assert.equal(y.match(/continue-on-error: true/g).length, 2);
});
