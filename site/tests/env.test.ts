import { test } from "node:test";
import assert from "node:assert/strict";

// env.ts reads INDICHARTS_ENV when it is first imported, so each case imports a fresh copy.
let n = 0;
async function load(value: string | undefined) {
  if (value === undefined) delete process.env.INDICHARTS_ENV;
  else process.env.INDICHARTS_ENV = value;
  return import(`../src/lib/env.ts?case=${n++}`);
}

test("an unset INDICHARTS_ENV fails", async () => {
  await assert.rejects(load(undefined), { message: 'INDICHARTS_ENV must be staging or production, got ""' });
});

test("any other value fails", async () => {
  await assert.rejects(load("dev"), { message: 'INDICHARTS_ENV must be staging or production, got "dev"' });
});

test("staging serves media from its own /media", async () => {
  const env = await load("staging");
  assert.equal(env.buildEnv(), "staging");
  assert.equal(env.MEDIA_BASE, "/media");
});

test("production serves media from the media host", async () => {
  const env = await load("production");
  assert.equal(env.buildEnv(), "production");
  assert.equal(env.MEDIA_BASE, "https://media.indicharts.com");
});

test("only production pages count visits: the Cloudflare Web Analytics beacon (launch 2026-12-26)", async () => {
  const prod = await load("production"), stg = await load("staging");
  assert.equal(prod.ANALYTICS?.src, "https://static.cloudflareinsights.com/beacon.min.js");
  assert.match(prod.ANALYTICS?.beacon ?? "", /^\{"token": "[0-9a-f]{32}"\}$/);
  assert.equal(stg.ANALYTICS, null);
});
